"""
Phase 2B Priority 3: Fair Model Comparison & Multi-Seed Variability Suite
CIC-MalMem-2022 Online Streaming Pipeline

Evaluates matched 15-member ensemble configurations + 1-core vs 4-core ARF control
+ default & MajorityClass HoeffdingTree across 5 seeds [42, 43, 44, 45, 46].

Writes strictly to outputs/phase2b/fair_comparison_multiseed.{json,csv}.
"""

from __future__ import annotations

import csv
import json
import os
import sys
from importlib.machinery import SourceFileLoader

import numpy as np
import pandas as pd

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import config

os.environ["JAVA_HOME"] = config.JAVA_HOME

from capymoa.classifier import (
    AdaptiveRandomForestClassifier,
    HoeffdingTree,
    LeveragingBagging,
    OnlineBagging,
)

_PIPELINE_PATH = os.path.join(REPO_DIR, "10_capymoa_streaming.py")
_capy = SourceFileLoader("capy_p2b_fair", _PIPELINE_PATH).load_module()

OnlineStreamAdapter = _capy.OnlineStreamAdapter
PrequentialEvaluator = _capy.PrequentialEvaluator
shutdown_moa_executor = _capy.shutdown_moa_executor

OUT_DIR = os.path.join(REPO_DIR, "outputs", "phase2b")
SEEDS = [42, 43, 44, 45, 46]
WINDOW_SIZE = 1000


def _load_base_test_df():
    h = os.environ.get("HANDOFF_DIR")
    if not h:
        raise EnvironmentError("HANDOFF_DIR environment variable must be set.")
    with open(os.path.join(h, "feature_schema (1).json"), "r") as f:
        feats = json.load(f)["features"]
    ti = np.load(os.path.join(h, "test_indices (2).npy"))
    df_test = pd.read_csv(os.path.join(h, "cleaned_dataset.csv")).iloc[ti].copy()
    return feats, df_test


def _summary(vals: list[float]) -> dict:
    arr = np.asarray(vals, dtype=float)
    return {
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
        "median": float(np.median(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    feats, df_base_test = _load_base_test_df()
    adapter = OnlineStreamAdapter(feature_list=feats, preprocessor=None)

    per_seed_records = []

    for seed in SEEDS:
        if seed == 42:
            df_ordered = df_base_test
        else:
            perm = np.random.default_rng(seed).permutation(len(df_base_test))
            df_ordered = df_base_test.iloc[perm].copy()

        stream = adapter.create_stream(df_ordered, dataset_name=f"CIC_MalMem_Seed_{seed}")
        schema = stream.get_schema()

        learners = {
            "HoeffdingTree": (
                lambda: HoeffdingTree(schema=schema, random_seed=0),
                {"classifier": "HoeffdingTree", "leaf_prediction": "NaiveBayesAdaptive", "random_seed": 0},
            ),
            "HoeffdingTree_MajorityClass": (
                lambda: HoeffdingTree(schema=schema, leaf_prediction="MajorityClass", random_seed=0),
                {"classifier": "HoeffdingTree", "leaf_prediction": "MajorityClass", "random_seed": 0},
            ),
            "AdaptiveRandomForest_15_1core": (
                lambda s=seed: AdaptiveRandomForestClassifier(
                    schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=s
                ),
                {"classifier": "AdaptiveRandomForestClassifier", "ensemble_size": 15, "number_of_jobs": 1, "random_seed": seed},
            ),
            "AdaptiveRandomForest_15_4core": (
                lambda s=seed: AdaptiveRandomForestClassifier(
                    schema=schema, ensemble_size=15, number_of_jobs=4, random_seed=s
                ),
                {"classifier": "AdaptiveRandomForestClassifier", "ensemble_size": 15, "number_of_jobs": 4, "random_seed": seed},
            ),
            "OnlineBagging_15_1core": (
                lambda s=seed: OnlineBagging(
                    schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=s
                ),
                {"classifier": "OnlineBagging", "ensemble_size": 15, "number_of_jobs": 1, "random_seed": seed},
            ),
            "LeveragingBagging_15_1core": (
                lambda s=seed: LeveragingBagging(
                    schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=s
                ),
                {"classifier": "LeveragingBagging", "ensemble_size": 15, "number_of_jobs": 1, "random_seed": seed},
            ),
        }

        for lname, (factory, cfg) in learners.items():
            stream.restart()
            learner = factory()
            try:
                res = PrequentialEvaluator(window_size=WINDOW_SIZE).evaluate(stream, learner)
            finally:
                shutdown_moa_executor(learner)
            per_seed_records.append({
                "learner": lname,
                "seed": seed,
                "accuracy": res["accuracy"],
                "malware_recall": res["malware_recall"],
                "malware_precision": res["malware_precision"],
                "malware_f1": res["malware_f1"],
                "benign_recall": res["benign_recall"],
                "macro_f1": res["macro_f1"],
                "coverage": res["coverage"],
                "abstention_count": res["abstention_count"],
                "abstention_rate": res["abstention_rate"],
                "confusion_matrix": res["confusion_matrix"],
                "configuration": cfg,
            })

    summary_rows = []
    learner_names = [
        "HoeffdingTree",
        "HoeffdingTree_MajorityClass",
        "AdaptiveRandomForest_15_1core",
        "AdaptiveRandomForest_15_4core",
        "OnlineBagging_15_1core",
        "LeveragingBagging_15_1core",
    ]
    for lname in learner_names:
        sub = [r for r in per_seed_records if r["learner"] == lname]
        acc_s = _summary([r["accuracy"] for r in sub])
        rec_s = _summary([r["malware_recall"] for r in sub])
        mf1_s = _summary([r["macro_f1"] for r in sub])
        cov_s = _summary([r["coverage"] for r in sub])
        abs_s = _summary([r["abstention_rate"] for r in sub])
        summary_rows.append({
            "learner": lname,
            "n_seeds": len(sub),
            "seeds": SEEDS,
            "configuration": sub[0]["configuration"],
            "accuracy": acc_s,
            "malware_recall": rec_s,
            "macro_f1": mf1_s,
            "coverage": cov_s,
            "abstention_rate": abs_s,
        })

    out_json = os.path.join(OUT_DIR, "fair_comparison_multiseed.json")
    with open(out_json, "w") as f:
        json.dump({"summary": summary_rows, "per_seed": per_seed_records}, f, indent=2)

    out_csv = os.path.join(OUT_DIR, "fair_comparison_multiseed.csv")
    fields = [
        "learner", "n_seeds",
        "acc_mean", "acc_std", "acc_median",
        "mal_recall_mean", "mal_recall_std",
        "macro_f1_mean", "macro_f1_std", "macro_f1_median", "macro_f1_min", "macro_f1_max",
        "coverage_mean", "abstention_rate_mean",
    ]
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in summary_rows:
            w.writerow({
                "learner": row["learner"],
                "n_seeds": row["n_seeds"],
                "acc_mean": f"{row['accuracy']['mean']:.6f}",
                "acc_std": f"{row['accuracy']['std']:.6f}",
                "acc_median": f"{row['accuracy']['median']:.6f}",
                "mal_recall_mean": f"{row['malware_recall']['mean']:.6f}",
                "mal_recall_std": f"{row['malware_recall']['std']:.6f}",
                "macro_f1_mean": f"{row['macro_f1']['mean']:.6f}",
                "macro_f1_std": f"{row['macro_f1']['std']:.6f}",
                "macro_f1_median": f"{row['macro_f1']['median']:.6f}",
                "macro_f1_min": f"{row['macro_f1']['min']:.6f}",
                "macro_f1_max": f"{row['macro_f1']['max']:.6f}",
                "coverage_mean": f"{row['coverage']['mean']:.6f}",
                "abstention_rate_mean": f"{row['abstention_rate']['mean']:.6f}",
            })

    print(f"Saved -> {out_json}")
    print(f"Saved -> {out_csv}")
    for row in summary_rows:
        print(
            f"  {row['learner']:29s} | acc={row['accuracy']['mean']*100:.2f}±{row['accuracy']['std']*100:.2f}% "
            f"| macF1={row['macro_f1']['mean']:.4f}±{row['macro_f1']['std']:.4f} "
            f"| cov={row['coverage']['mean']*100:.2f}%"
        )


if __name__ == "__main__":
    main()
