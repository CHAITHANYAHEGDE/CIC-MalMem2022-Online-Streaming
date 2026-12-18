"""
Phase 2B Priority 1: Controlled Active Learning Comparison
CIC-MalMem-2022 Online Streaming Pipeline

Compares repaired Uncertainty Sampling (query_on_abstention=False, adaptive_threshold=True)
against matched-budget Uniform Random Querying (5 seeds) and a Warmup-Only control
across two comparable label budgets (B=200 and B=500) on identical learners and streams.

Writes strictly to outputs/phase2b/active_learning_comparison.{json,csv}.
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
    OnlineBagging,
)

_PIPELINE_PATH = os.path.join(REPO_DIR, "10_capymoa_streaming.py")
_capy = SourceFileLoader("capy_p2b_al", _PIPELINE_PATH).load_module()

OnlineStreamAdapter = _capy.OnlineStreamAdapter
ActiveLearningStrategy = _capy.ActiveLearningStrategy
RandomQueryStrategy = _capy.RandomQueryStrategy
PrequentialActiveLearningEvaluator = _capy.PrequentialActiveLearningEvaluator

OUT_DIR = os.path.join(REPO_DIR, "outputs", "phase2b")
SEED = 42
WARMUP = 50
BUDGETS = [200, 500]
RANDOM_SEEDS = [42, 43, 44, 45, 46]
WINDOW_SIZE = 1000


def _load_stream():
    h = os.environ.get("HANDOFF_DIR")
    if not h:
        raise EnvironmentError("HANDOFF_DIR environment variable must be set.")
    with open(os.path.join(h, "feature_schema (1).json"), "r") as f:
        feats = json.load(f)["features"]
    ti = np.load(os.path.join(h, "test_indices (2).npy"))
    df_test = pd.read_csv(os.path.join(h, "cleaned_dataset.csv")).iloc[ti].copy()
    return OnlineStreamAdapter(feature_list=feats, preprocessor=None).create_stream(
        df_test, dataset_name="CIC_MalMem_Phase2B_AL"
    )


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    stream = _load_stream()
    schema = stream.get_schema()
    n_stream = 9955

    learner_specs = {
        "HoeffdingTree_MajorityClass": (
            lambda: HoeffdingTree(schema=schema, leaf_prediction="MajorityClass"),
            {"classifier": "HoeffdingTree", "leaf_prediction": "MajorityClass", "random_seed": 0},
        ),
        "AdaptiveRandomForest_15": (
            lambda: AdaptiveRandomForestClassifier(
                schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED
            ),
            {"classifier": "AdaptiveRandomForestClassifier", "ensemble_size": 15, "number_of_jobs": 1, "random_seed": SEED},
        ),
        "OnlineBagging_15": (
            lambda: OnlineBagging(
                schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED
            ),
            {"classifier": "OnlineBagging", "ensemble_size": 15, "number_of_jobs": 1, "random_seed": SEED},
        ),
    }

    records = []

    # 1. Separate diagnostic of default HoeffdingTree with query_on_abstention=False
    #    to verify None abstentions are NOT treated as uncertainty queries.
    stream.restart()
    ht_def_al = ActiveLearningStrategy(
        label_budget=500,
        uncertainty_threshold=0.5,
        warmup_instances=WARMUP,
        random_seed=SEED,
        query_on_abstention=False,
        adaptive_threshold=True,
    )
    ht_def_res = PrequentialActiveLearningEvaluator(ht_def_al, window_size=WINDOW_SIZE).evaluate(
        stream, HoeffdingTree(schema=schema)
    )
    ht_def_diag = {
        "learner": "HoeffdingTree (default NBA)",
        "budget_requested": 500,
        "warmup": WARMUP,
        "queried_instances": ht_def_res["queried_instances"],
        "queries_by_reason": ht_def_res["queries_by_reason"],
        "skipped_abstentions": ht_def_res["skipped_abstentions"],
        "abstentions_seen_post_warmup": ht_def_res["abstentions_seen_post_warmup"],
        "accuracy": ht_def_res["accuracy"],
        "macro_f1": ht_def_res["macro_f1"],
        "coverage": ht_def_res["coverage"],
    }

    for lname, (factory, cfg) in learner_specs.items():
        # Warmup-only baseline (B = 50, 0 post-warmup queries)
        stream.restart()
        wu_strat = RandomQueryStrategy(
            label_budget=WARMUP, stream_length=n_stream, warmup_instances=WARMUP, random_seed=SEED
        )
        wu_res = PrequentialActiveLearningEvaluator(wu_strat, window_size=WINDOW_SIZE).evaluate(
            stream, factory()
        )
        assert wu_res["queried_instances"] == WARMUP
        records.append({
            "learner": lname,
            "strategy": "warmup_only",
            "budget_target": WARMUP,
            "matched_queries": WARMUP,
            "seed_info": "deterministic_prefix",
            "accuracy": wu_res["accuracy"],
            "malware_recall": wu_res["malware_recall"],
            "macro_f1": wu_res["macro_f1"],
            "coverage": wu_res["coverage"],
            "abstention_count": wu_res["abstention_count"],
            "queries_by_reason": wu_res["queries_by_reason"],
            "skipped_abstentions": wu_res["skipped_abstentions"],
            "elapsed_time_sec": wu_res["elapsed_time"],
            "predict_time_sec": wu_res["predict_time_sec"],
            "train_time_sec": wu_res["train_time_sec"],
            "query_decision_time_sec": wu_res["query_decision_time_sec"],
            "configuration": cfg,
        })

        for budget in BUDGETS:
            # Uncertainty sampling (query_on_abstention=False, adaptive_threshold=True)
            stream.restart()
            unc_strat = ActiveLearningStrategy(
                label_budget=budget,
                uncertainty_threshold=0.5,
                warmup_instances=WARMUP,
                random_seed=SEED,
                query_on_abstention=False,
                adaptive_threshold=True,
                threshold_step=0.02,
                min_threshold=0.005,
                max_threshold=0.99,
            )
            unc_res = PrequentialActiveLearningEvaluator(
                unc_strat, window_size=WINDOW_SIZE
            ).evaluate(stream, factory())
            exact_q = unc_res["queried_instances"]

            records.append({
                "learner": lname,
                "strategy": "uncertainty_adaptive_margin",
                "budget_target": budget,
                "matched_queries": exact_q,
                "seed_info": f"stream_seed={SEED}",
                "accuracy": unc_res["accuracy"],
                "malware_recall": unc_res["malware_recall"],
                "macro_f1": unc_res["macro_f1"],
                "coverage": unc_res["coverage"],
                "abstention_count": unc_res["abstention_count"],
                "queries_by_reason": unc_res["queries_by_reason"],
                "skipped_abstentions": unc_res["skipped_abstentions"],
                "elapsed_time_sec": unc_res["elapsed_time"],
                "predict_time_sec": unc_res["predict_time_sec"],
                "train_time_sec": unc_res["train_time_sec"],
                "query_decision_time_sec": unc_res["query_decision_time_sec"],
                "final_adaptive_threshold": unc_strat.current_threshold,
                "configuration": cfg,
            })

            # Matched-budget Random Querying across 5 seeds with EXACT same label count
            rnd_runs = []
            for rseed in RANDOM_SEEDS:
                stream.restart()
                rnd_strat = RandomQueryStrategy(
                    label_budget=exact_q,
                    stream_length=n_stream,
                    warmup_instances=WARMUP,
                    random_seed=rseed,
                )
                rres = PrequentialActiveLearningEvaluator(
                    rnd_strat, window_size=WINDOW_SIZE
                ).evaluate(stream, factory())
                assert rres["queried_instances"] == exact_q, (
                    f"Exact label count mismatch: {rres['queried_instances']} != {exact_q}"
                )
                rnd_runs.append(rres)

            records.append({
                "learner": lname,
                "strategy": "random_matched_5seeds_mean",
                "budget_target": budget,
                "matched_queries": exact_q,
                "seed_info": f"query_seeds={RANDOM_SEEDS}",
                "accuracy": float(np.mean([x["accuracy"] for x in rnd_runs])),
                "accuracy_std": float(np.std([x["accuracy"] for x in rnd_runs], ddof=1)),
                "malware_recall": float(np.mean([x["malware_recall"] for x in rnd_runs])),
                "malware_recall_std": float(np.std([x["malware_recall"] for x in rnd_runs], ddof=1)),
                "macro_f1": float(np.mean([x["macro_f1"] for x in rnd_runs])),
                "macro_f1_std": float(np.std([x["macro_f1"] for x in rnd_runs], ddof=1)),
                "coverage": float(np.mean([x["coverage"] for x in rnd_runs])),
                "abstention_count": float(np.mean([x["abstention_count"] for x in rnd_runs])),
                "queries_by_reason": rnd_runs[0]["queries_by_reason"],
                "skipped_abstentions": 0,
                "elapsed_time_sec": float(np.mean([x["elapsed_time"] for x in rnd_runs])),
                "predict_time_sec": float(np.mean([x["predict_time_sec"] for x in rnd_runs])),
                "train_time_sec": float(np.mean([x["train_time_sec"] for x in rnd_runs])),
                "query_decision_time_sec": float(np.mean([x["query_decision_time_sec"] for x in rnd_runs])),
                "per_seed_macro_f1": [x["macro_f1"] for x in rnd_runs],
                "configuration": cfg,
            })

    out_json = os.path.join(OUT_DIR, "active_learning_comparison.json")
    with open(out_json, "w") as f:
        json.dump({"default_ht_abstention_diagnostic": ht_def_diag, "comparisons": records}, f, indent=2)

    out_csv = os.path.join(OUT_DIR, "active_learning_comparison.csv")
    csv_fields = [
        "learner", "strategy", "budget_target", "matched_queries",
        "accuracy", "malware_recall", "macro_f1", "macro_f1_std",
        "coverage", "abstention_count", "skipped_abstentions",
        "elapsed_time_sec", "predict_time_sec", "train_time_sec", "query_decision_time_sec",
        "queries_by_reason",
    ]
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=csv_fields)
        w.writeheader()
        for r in records:
            w.writerow({
                "learner": r["learner"],
                "strategy": r["strategy"],
                "budget_target": r["budget_target"],
                "matched_queries": r["matched_queries"],
                "accuracy": f"{r['accuracy']:.6f}",
                "malware_recall": f"{r['malware_recall']:.6f}",
                "macro_f1": f"{r['macro_f1']:.6f}",
                "macro_f1_std": f"{r.get('macro_f1_std', 0.0):.6f}",
                "coverage": f"{r['coverage']:.6f}",
                "abstention_count": r["abstention_count"],
                "skipped_abstentions": r["skipped_abstentions"],
                "elapsed_time_sec": f"{r['elapsed_time_sec']:.4f}",
                "predict_time_sec": f"{r['predict_time_sec']:.4f}",
                "train_time_sec": f"{r['train_time_sec']:.4f}",
                "query_decision_time_sec": f"{r['query_decision_time_sec']:.4f}",
                "queries_by_reason": json.dumps(r["queries_by_reason"]),
            })

    print(f"Saved -> {out_json}")
    print(f"Saved -> {out_csv}")
    print("Default HT AL diagnostic:", ht_def_diag)
    for r in records:
        print(
            f"  {r['learner']:27s} | {r['strategy']:27s} | B={r['budget_target']:3d} "
            f"| Q={r['matched_queries']:3d} | acc={r['accuracy']:.4f} | rec={r['malware_recall']:.4f} "
            f"| macF1={r['macro_f1']:.4f} | cov={r['coverage']:.4f}"
        )


if __name__ == "__main__":
    main()
