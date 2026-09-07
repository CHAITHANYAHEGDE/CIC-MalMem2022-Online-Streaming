"""
run_experiments.py
------------------
Reproducibility runner for the CIC-MalMem2022 online streaming pipeline.

All evaluator/classifier logic lives in 10_capymoa_streaming.py.
This file is a pure entry-point caller — no logic is duplicated here.

Usage
-----
    python run_experiments.py --experiment baseline
    python run_experiments.py --experiment replay
    python run_experiments.py --experiment drift
    python run_experiments.py --experiment active_learning
    python run_experiments.py --experiment parallel_ensembles
    python run_experiments.py --experiment all

Authoritative configuration
----------------------------
    Features      : 29 (from feature_schema (1).json)
    Dataset       : cleaned_dataset.csv (58,062 rows)
    Test stream   : test_indices (2).npy -> 9,955 instances
    Stream order  : randomised, seed = 42
    CapyMOA       : 0.13.0
    Python        : 3.11

WARNING
-------
Running any experiment OVERWRITES the corresponding output JSON.
The frozen verified results are committed in outputs/.
Only run this file when you intend to reproduce an experiment from scratch.

Environment
-----------
    HANDOFF_DIR  : path to the frozen offline artefacts directory.
                   Defaults to the original local path; override via
                   the environment variable before running:

                       export HANDOFF_DIR="/path/to/artefacts"
                       python run_experiments.py --experiment baseline
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, Any

# -- JAVA_HOME must be set before any capymoa import --------------------------
import config
os.environ["JAVA_HOME"] = config.JAVA_HOME

import numpy as np
import pandas as pd

from capymoa.classifier import (
    HoeffdingTree,
    AdaptiveRandomForestClassifier,
    OnlineBagging,
    LeveragingBagging,
)
from capymoa.drift.detectors import ADWIN

# -- Import all evaluator classes from the pipeline module --------------------
# Uses SourceFileLoader so that 10_capymoa_streaming.py is the single source
# of truth for all evaluator implementations.  Nothing is reimplemented here.
from importlib.machinery import SourceFileLoader as _SFL

_PIPELINE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "10_capymoa_streaming.py")
_capy = _SFL("capy", _PIPELINE_PATH).load_module()

OnlineStreamAdapter                = _capy.OnlineStreamAdapter
OnlineLearnerBenchmarkEngine       = _capy.OnlineLearnerBenchmarkEngine
ExperienceReplay                   = _capy.ExperienceReplay
PrequentialReplayEvaluator         = _capy.PrequentialReplayEvaluator
ConceptDriftDetector               = _capy.ConceptDriftDetector
PrequentialDriftEvaluator          = _capy.PrequentialDriftEvaluator
ActiveLearningStrategy             = _capy.ActiveLearningStrategy
PrequentialActiveLearningEvaluator = _capy.PrequentialActiveLearningEvaluator
PrequentialEvaluator               = _capy.PrequentialEvaluator

# -- Authoritative paths ------------------------------------------------------
# HANDOFF_DIR must be set as an environment variable pointing to the directory
# that contains the three frozen offline artefacts:
#   - cleaned_dataset.csv
#   - feature_schema (1).json
#   - test_indices (2).npy
HANDOFF_DIR = os.environ.get("HANDOFF_DIR")
if not HANDOFF_DIR:
    raise EnvironmentError(
        "\n\nHANDOFF_DIR environment variable is not set.\n"
        "Before running experiments, export the variable to point at the\n"
        "directory containing the three frozen offline artefacts:\n"
        "  - cleaned_dataset.csv\n"
        "  - feature_schema (1).json\n"
        "  - test_indices (2).npy\n\n"
        "Example (bash):\n"
        "  export HANDOFF_DIR=\"/path/to/offline-artefacts\"\n"
    )
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")

# -- Fixed methodology constants ----------------------------------------------
SEED        = 42
WINDOW_SIZE = 1000


# =============================================================================
# Shared helpers
# =============================================================================

def _load_stream():
    """
    Load and return the frozen 9,955-instance test stream.
    Called fresh at the start of every experiment to guarantee isolation.
    """
    schema_path  = os.path.join(HANDOFF_DIR, "feature_schema (1).json")
    indices_path = os.path.join(HANDOFF_DIR, "test_indices (2).npy")
    dataset_path = os.path.join(HANDOFF_DIR, "cleaned_dataset.csv")

    for p in (schema_path, indices_path, dataset_path):
        if not os.path.exists(p):
            raise FileNotFoundError(
                f"Required artefact not found: {p}\n"
                "Set the HANDOFF_DIR environment variable to the directory "
                "containing the frozen offline artefacts."
            )

    with open(schema_path) as f:
        feature_list = json.load(f)["features"]

    test_indices = np.load(indices_path)
    df_all       = pd.read_csv(dataset_path)
    df_test      = df_all.iloc[test_indices].copy()

    print(f"  Stream loaded: {len(df_test):,} instances, "
          f"{len(feature_list)} features.")
    assert len(df_test) == 9955, (
        f"Expected 9,955 test instances; got {len(df_test)}. "
        "Check test_indices (2).npy."
    )
    assert len(feature_list) == 29, (
        f"Expected 29 features; got {len(feature_list)}. "
        "Check feature_schema (1).json."
    )

    adapter = OnlineStreamAdapter(feature_list=feature_list, preprocessor=None)
    return adapter.create_stream(df_test, dataset_name="CIC_MalMem_Online_Test_Stream")


def _baseline_learner_factories(schema):
    """
    Canonical learner factories shared by baseline, replay, and drift experiments.
    Configurations are frozen at the values used to produce the authoritative results.
    """
    return {
        "HoeffdingTree": lambda: HoeffdingTree(schema=schema),
        "AdaptiveRandomForest": lambda: AdaptiveRandomForestClassifier(
            schema=schema,
            ensemble_size=10,
            random_seed=SEED,
        ),
        "OnlineBagging": lambda: OnlineBagging(
            schema=schema,
            ensemble_size=15,
            number_of_jobs=1,
            random_seed=SEED,
        ),
    }


def _save(results: dict, filename: str) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, filename)
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Saved -> {out_path}")


# =============================================================================
# Experiment A -- Baseline
# =============================================================================

def run_baseline() -> None:
    """
    Baseline prequential benchmark: HoeffdingTree, ARF (10 trees), OnlineBagging (15 trees).
    Uses OnlineLearnerBenchmarkEngine which handles stream restart and learner isolation.
    Output: outputs/online_streaming_results.json
    """
    print("=== Experiment A: Baseline Benchmark ===")
    stream  = _load_stream()
    engine  = OnlineLearnerBenchmarkEngine(
        window_size=WINDOW_SIZE,
        random_seed=SEED,
    )
    results = engine.run_benchmark(stream)
    _save(results, "online_streaming_results.json")


# =============================================================================
# Experiment B -- Experience Replay
# =============================================================================

def run_replay() -> None:
    """
    Experience Replay: reservoir buffer (size=500, batch=5) replayed every 10 instances.
    Same three learners as baseline, each with a fresh ExperienceReplay buffer.
    Output: outputs/online_streaming_replay_results.json

    Configuration verified against frozen results:
        replay_updates_performed = 995  (= 9955 // 10)
        replay_instances_trained = 4975 (= 995 x 5)
    """
    print("=== Experiment B: Experience Replay ===")
    stream  = _load_stream()
    schema  = stream.get_schema()
    results = {}

    for name, factory in _baseline_learner_factories(schema).items():
        print(f"  {name} ...")
        stream.restart()
        learner = factory()
        buf = ExperienceReplay(
            buffer_size=500,
            replay_batch_size=5,
            random_seed=SEED,
        )
        evaluator = PrequentialReplayEvaluator(
            replay_buffer=buf,
            replay_interval=10,
            window_size=WINDOW_SIZE,
        )
        res = evaluator.evaluate(stream, learner)
        res["learner_name"] = name
        results[name] = res

    _save(results, "online_streaming_replay_results.json")


# =============================================================================
# Experiment C -- ADWIN Concept-Drift Detection
# =============================================================================

def run_drift() -> None:
    """
    Concept-drift detection with ADWIN (delta=0.002) applied to the
    prediction-error binary signal.  Same three learners as baseline.
    Output: outputs/online_streaming_drift_results.json

    Note: ADWIN monitors the error stream of a randomised test stream.
    A detected change does not imply real-world malware concept drift.

    Configuration verified against frozen results:
        HoeffdingTree : drift_count=1, drift_positions=[127]
        ARF / OB      : drift_count=0
    """
    print("=== Experiment C: ADWIN Drift Detection ===")
    stream  = _load_stream()
    schema  = stream.get_schema()
    results = {}

    for name, factory in _baseline_learner_factories(schema).items():
        print(f"  {name} ...")
        stream.restart()
        learner   = factory()
        detector  = ConceptDriftDetector(ADWIN(delta=0.002))
        evaluator = PrequentialDriftEvaluator(
            drift_detector=detector,
            window_size=WINDOW_SIZE,
        )
        res = evaluator.evaluate(stream, learner)
        res["learner_name"]        = name
        res["drift_configuration"] = {"detector_type": "ADWIN"}
        results[name] = res

    _save(results, "online_streaming_drift_results.json")


# =============================================================================
# Experiment D -- Active Learning
# =============================================================================

def run_active_learning() -> None:
    """
    Active Learning: uncertainty-based label querying
    (budget=2000, threshold=0.5, warmup=100, seed=42).
    Delegates entirely to main() in 10_capymoa_streaming.py -- no duplication.
    Output: outputs/online_streaming_active_learning_results.json
    """
    print("=== Experiment D: Active Learning ===")
    _capy.main()


# =============================================================================
# Experiment E -- Parallel Ensembles
# =============================================================================

def run_parallel_ensembles() -> None:
    """
    Parallel ensemble comparison:
        LeveragingBagging         -- ensemble_size=15, number_of_jobs=1
        AdaptiveRandomForest      -- ensemble_size=15, number_of_jobs=4

    NOTE: 4-core OnlineBagging and 4-core LeveragingBagging are deliberately
    excluded.  CapyMOA 0.13.0 implements those variants with MB (MiniBatch)
    semantics which change the update protocol and are incompatible with strict
    instance-level predict -> evaluate -> train prequential evaluation.

    Output: outputs/online_streaming_parallel_ensembles_results.json
    """
    print("=== Experiment E: Parallel Ensembles ===")
    stream = _load_stream()
    schema = stream.get_schema()

    learners = {
        "LeveragingBagging": lambda: LeveragingBagging(
            schema=schema,
            ensemble_size=15,
            number_of_jobs=1,
            random_seed=SEED,
        ),
        "AdaptiveRandomForest (4-core)": lambda: AdaptiveRandomForestClassifier(
            schema=schema,
            ensemble_size=15,
            number_of_jobs=4,
            random_seed=SEED,
        ),
    }
    results = {}

    for name, factory in learners.items():
        print(f"  {name} ...")
        stream.restart()
        learner   = factory()
        evaluator = PrequentialEvaluator(
            window_size=WINDOW_SIZE,
            store_predictions=False,
        )
        res = evaluator.evaluate(stream, learner)
        res["learner_name"] = name
        res["configuration"] = {
            "ensemble_size": 15,
            "number_of_jobs": 1 if "LeveragingBagging" in name else 4,
            "random_seed": SEED,
        }
        results[name] = res
        print(f"    -> {name}: {res['accuracy']*100:.4f}% "
              f"over {res['evaluated_instances']:,} instances")

    _save(results, "online_streaming_parallel_ensembles_results.json")


# =============================================================================
# CLI entry point
# =============================================================================

_DISPATCH = {
    "baseline":           run_baseline,
    "replay":             run_replay,
    "drift":              run_drift,
    "active_learning":    run_active_learning,
    "parallel_ensembles": run_parallel_ensembles,
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=(
            "CIC-MalMem2022 Online Streaming -- Reproducibility Runner\n\n"
            "Reproduces the five online streaming experiments using the frozen\n"
            "29-feature, 9,955-instance test stream (seed=42).\n\n"
            "WARNING: each experiment overwrites the corresponding JSON in outputs/."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--experiment",
        required=True,
        choices=list(_DISPATCH.keys()) + ["all"],
        metavar="{" + ",".join(list(_DISPATCH.keys()) + ["all"]) + "}",
        help="Which experiment to run. Use 'all' to run all five sequentially.",
    )
    args = parser.parse_args()

    if args.experiment == "all":
        for fn in _DISPATCH.values():
            fn()
    else:
        _DISPATCH[args.experiment]()
