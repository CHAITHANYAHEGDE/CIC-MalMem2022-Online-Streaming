"""
Phase 2B Priority 4: Warmed-Up Repeated Performance Benchmark
CIC-MalMem-2022 Online Streaming Pipeline

Performs explicit JVM JIT warm-up passes (discarded) followed by 5 repeated timed
runs for Baseline vs Experience Replay across matched configurations, reporting
median, IQR, mean, std, and decomposed predict / train / total latency.

Writes strictly to outputs/phase2b/performance_benchmark.{json,csv}.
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
_capy = SourceFileLoader("capy_p2b_perf", _PIPELINE_PATH).load_module()

OnlineStreamAdapter = _capy.OnlineStreamAdapter
PrequentialEvaluator = _capy.PrequentialEvaluator
ExperienceReplay = _capy.ExperienceReplay
PrequentialReplayEvaluator = _capy.PrequentialReplayEvaluator
shutdown_moa_executor = _capy.shutdown_moa_executor

OUT_DIR = os.path.join(REPO_DIR, "outputs", "phase2b")
SEED = 42
WARMUP_PASSES = 2
TIMED_REPEATS = 5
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
        df_test, dataset_name="CIC_MalMem_Phase2B_Perf"
    )


def _stats(vals: list[float]) -> dict:
    arr = np.asarray(vals, dtype=float)
    q25, q75 = np.percentile(arr, [25, 75])
    return {
        "median": float(np.median(arr)),
        "iqr": float(q75 - q25),
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
    }


def _run_once(stream, factory, mode: str) -> dict:
    stream.restart()
    learner = factory()
    try:
        if mode == "baseline":
            return PrequentialEvaluator(window_size=WINDOW_SIZE).evaluate(stream, learner)
        buf = ExperienceReplay(buffer_size=500, replay_batch_size=5, random_seed=SEED)
        return PrequentialReplayEvaluator(
            replay_buffer=buf, replay_interval=10, window_size=WINDOW_SIZE
        ).evaluate(stream, learner)
    finally:
        shutdown_moa_executor(learner)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    stream = _load_stream()
    schema = stream.get_schema()

    learner_factories = {
        "HoeffdingTree": lambda: HoeffdingTree(schema=schema, random_seed=0),
        "HoeffdingTree_MajorityClass": lambda: HoeffdingTree(
            schema=schema, leaf_prediction="MajorityClass", random_seed=0
        ),
        "AdaptiveRandomForest_15_1core": lambda: AdaptiveRandomForestClassifier(
            schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED
        ),
        "AdaptiveRandomForest_15_4core": lambda: AdaptiveRandomForestClassifier(
            schema=schema, ensemble_size=15, number_of_jobs=4, random_seed=SEED
        ),
        "OnlineBagging_15_1core": lambda: OnlineBagging(
            schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED
        ),
        "LeveragingBagging_15_1core": lambda: LeveragingBagging(
            schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED
        ),
    }

    # Explicit JVM JIT warm-up passes (discarded)
    print(f"Running {WARMUP_PASSES} discarded JVM JIT warm-up passes across all learners...")
    for w_idx in range(WARMUP_PASSES):
        for lname, factory in learner_factories.items():
            for mode in ("baseline", "replay"):
                _run_once(stream, factory, mode)
        print(f"  Warm-up pass {w_idx + 1}/{WARMUP_PASSES} complete.")

    summary_rows = []
    raw_trials = []

    for lname, factory in learner_factories.items():
        for mode in ("baseline", "replay"):
            trials = []
            for rep in range(TIMED_REPEATS):
                res = _run_once(stream, factory, mode)
                trials.append(res)
                raw_trials.append({
                    "learner": lname,
                    "mode": mode,
                    "repeat": rep + 1,
                    "elapsed_time_sec": res["elapsed_time"],
                    "throughput_inst_sec": res["throughput_instances_per_sec"],
                    "total_latency_us": res["latency_us_per_instance"],
                    "predict_latency_us": res["predict_latency_us"],
                    "train_latency_us": res["train_latency_us"],
                    "replay_train_time_sec": res.get("replay_train_time_sec", 0.0),
                })

            summary_rows.append({
                "learner": lname,
                "mode": mode,
                "repeats": TIMED_REPEATS,
                "warmup_passes": WARMUP_PASSES,
                "throughput_inst_sec": _stats([t["throughput_instances_per_sec"] for t in trials]),
                "total_latency_us": _stats([t["latency_us_per_instance"] for t in trials]),
                "predict_latency_us": _stats([t["predict_latency_us"] for t in trials]),
                "train_latency_us": _stats([t["train_latency_us"] for t in trials]),
                "elapsed_time_sec": _stats([t["elapsed_time"] for t in trials]),
            })

    # Compute Replay overhead & 4-core speedup ratios from medians
    by_key = {(r["learner"], r["mode"]): r for r in summary_rows}
    derived = {}
    for lname in learner_factories:
        b_lat = by_key[(lname, "baseline")]["total_latency_us"]["median"]
        r_lat = by_key[(lname, "replay")]["total_latency_us"]["median"]
        derived[f"{lname}_replay_overhead_pct"] = float(((r_lat - b_lat) / b_lat) * 100.0)
    arf1 = by_key[("AdaptiveRandomForest_15_1core", "baseline")]["total_latency_us"]["median"]
    arf4 = by_key[("AdaptiveRandomForest_15_4core", "baseline")]["total_latency_us"]["median"]
    derived["arf15_4core_vs_1core_speedup"] = float(arf1 / arf4)

    out_json = os.path.join(OUT_DIR, "performance_benchmark.json")
    with open(out_json, "w") as f:
        json.dump({"summary": summary_rows, "derived": derived, "raw_trials": raw_trials}, f, indent=2)

    out_csv = os.path.join(OUT_DIR, "performance_benchmark.csv")
    fields = [
        "learner", "mode", "repeats",
        "thru_median", "thru_iqr", "thru_mean", "thru_std",
        "total_lat_median_us", "total_lat_iqr_us",
        "predict_lat_median_us", "train_lat_median_us",
        "elapsed_median_sec",
    ]
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in summary_rows:
            w.writerow({
                "learner": r["learner"],
                "mode": r["mode"],
                "repeats": r["repeats"],
                "thru_median": f"{r['throughput_inst_sec']['median']:.1f}",
                "thru_iqr": f"{r['throughput_inst_sec']['iqr']:.1f}",
                "thru_mean": f"{r['throughput_inst_sec']['mean']:.1f}",
                "thru_std": f"{r['throughput_inst_sec']['std']:.1f}",
                "total_lat_median_us": f"{r['total_latency_us']['median']:.2f}",
                "total_lat_iqr_us": f"{r['total_latency_us']['iqr']:.2f}",
                "predict_lat_median_us": f"{r['predict_latency_us']['median']:.2f}",
                "train_lat_median_us": f"{r['train_latency_us']['median']:.2f}",
                "elapsed_median_sec": f"{r['elapsed_time_sec']['median']:.4f}",
            })

    print(f"Saved -> {out_json}")
    print(f"Saved -> {out_csv}")
    for r in summary_rows:
        print(
            f"  {r['learner']:29s} | {r['mode']:8s} | thru_med={r['throughput_inst_sec']['median']:8.1f} "
            f"(IQR={r['throughput_inst_sec']['iqr']:6.1f}) | pred={r['predict_latency_us']['median']:5.2f}us "
            f"| train={r['train_latency_us']['median']:5.2f}us"
        )
    print("Derived ratios:", derived)


if __name__ == "__main__":
    main()
