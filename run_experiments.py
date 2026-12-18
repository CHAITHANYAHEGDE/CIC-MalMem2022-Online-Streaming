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
RandomQueryStrategy                = _capy.RandomQueryStrategy
PrequentialActiveLearningEvaluator = _capy.PrequentialActiveLearningEvaluator
PrequentialEvaluator               = _capy.PrequentialEvaluator
shutdown_moa_executor              = _capy.shutdown_moa_executor

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

# -- Authoritative paths ------------------------------------------------------
# HANDOFF_DIR must be set as an environment variable pointing to the directory
# that contains the three frozen offline artefacts:
#   - cleaned_dataset.csv
#   - feature_schema (1).json
#   - test_indices (2).npy
HANDOFF_DIR = os.environ.get("HANDOFF_DIR")
LEGACY_OUTPUT_DIR = os.path.join(REPO_DIR, "outputs")
DEFAULT_OUTPUT_DIR = os.path.join(LEGACY_OUTPUT_DIR, "verified_v2")


def _require_handoff_dir() -> str:
    handoff_dir = os.environ.get("HANDOFF_DIR") or HANDOFF_DIR
    if not handoff_dir:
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
    return handoff_dir


def resolve_output_dir(output_dir: str, allow_overwrite_legacy: bool = False) -> str:
    """Resolve output directory and block accidental overwrites of historical outputs/."""
    abs_out = os.path.abspath(output_dir)
    abs_legacy = os.path.abspath(LEGACY_OUTPUT_DIR)
    if abs_out == abs_legacy and not allow_overwrite_legacy:
        raise PermissionError(
            f"Refusing to write directly into historical output directory {abs_legacy}. "
            "Use --output-dir outputs/verified_v2 (default) or pass --allow-overwrite-legacy explicitly."
        )
    return abs_out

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
    handoff_dir = _require_handoff_dir()
    schema_path  = os.path.join(handoff_dir, "feature_schema (1).json")
    indices_path = os.path.join(handoff_dir, "test_indices (2).npy")
    dataset_path = os.path.join(handoff_dir, "cleaned_dataset.csv")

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


def _baseline_learner_factories(schema, include_ht_majority: bool = True):
    """
    Canonical learner factories shared by baseline, replay, drift, and active learning.
    Default HoeffdingTree, ARF(10), and OB(15) configurations are preserved unchanged;
    HoeffdingTree_MajorityClass is exposed as a separately identified configuration.
    """
    factories = {
        "HoeffdingTree": (
            lambda: HoeffdingTree(schema=schema),
            {
                "classifier": "HoeffdingTree",
                "leaf_prediction": "NaiveBayesAdaptive (CapyMOA default)",
                "random_seed": 0,
            },
        ),
        "AdaptiveRandomForest": (
            lambda: AdaptiveRandomForestClassifier(
                schema=schema,
                ensemble_size=10,
                random_seed=SEED,
            ),
            {
                "classifier": "AdaptiveRandomForestClassifier",
                "ensemble_size": 10,
                "number_of_jobs": 1,
                "random_seed": SEED,
            },
        ),
        "OnlineBagging": (
            lambda: OnlineBagging(
                schema=schema,
                ensemble_size=15,
                number_of_jobs=1,
                random_seed=SEED,
            ),
            {
                "classifier": "OnlineBagging",
                "ensemble_size": 15,
                "number_of_jobs": 1,
                "random_seed": SEED,
            },
        ),
    }
    if include_ht_majority:
        factories["HoeffdingTree_MajorityClass"] = (
            lambda: HoeffdingTree(schema=schema, leaf_prediction="MajorityClass"),
            {
                "classifier": "HoeffdingTree",
                "leaf_prediction": "MajorityClass",
                "random_seed": 0,
            },
        )
    return factories


def _stream_metadata() -> dict:
    return {
        "stream_size": 9955,
        "feature_count": 29,
        "window_size": WINDOW_SIZE,
        "stream_seed": SEED,
        "stream_order": "fixed_randomized_test_indices",
    }


def _save(results: dict, filename: str, output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, filename)
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Saved -> {out_path}")


# =============================================================================
# Experiment A -- Baseline
# =============================================================================

def run_baseline(output_dir: str = DEFAULT_OUTPUT_DIR, include_ht_majority: bool = True) -> None:
    """
    Baseline prequential benchmark: HoeffdingTree, HoeffdingTree_MajorityClass,
    ARF (10 trees), OnlineBagging (15 trees).
    Uses OnlineLearnerBenchmarkEngine which handles stream restart and learner isolation.
    Output: <output_dir>/online_streaming_results.json
    """
    print("=== Experiment A: Baseline Benchmark ===")
    stream  = _load_stream()
    engine  = OnlineLearnerBenchmarkEngine(
        window_size=WINDOW_SIZE,
        random_seed=SEED,
        include_ht_majority_class=include_ht_majority,
    )
    results = engine.run_benchmark(stream)
    for res in results.values():
        res["stream_metadata"] = _stream_metadata()
    _save(results, "online_streaming_results.json", output_dir)


# =============================================================================
# Experiment B -- Experience Replay
# =============================================================================

def run_replay(output_dir: str = DEFAULT_OUTPUT_DIR, include_ht_majority: bool = True) -> None:
    """
    Experience Replay: reservoir buffer (size=500, batch=5) replayed every 10 instances.
    Same learners as baseline, each with a fresh ExperienceReplay buffer.
    Output: <output_dir>/online_streaming_replay_results.json
    """
    print("=== Experiment B: Experience Replay ===")
    stream  = _load_stream()
    schema  = stream.get_schema()
    results = {}

    replay_cfg = {
        "buffer_size": 500,
        "replay_batch_size": 5,
        "replay_interval": 10,
        "random_seed": SEED,
    }

    for name, (factory, learner_cfg) in _baseline_learner_factories(
        schema, include_ht_majority=include_ht_majority
    ).items():
        print(f"  {name} ...")
        stream.restart()
        learner = factory()
        buf = ExperienceReplay(
            buffer_size=replay_cfg["buffer_size"],
            replay_batch_size=replay_cfg["replay_batch_size"],
            random_seed=replay_cfg["random_seed"],
        )
        evaluator = PrequentialReplayEvaluator(
            replay_buffer=buf,
            replay_interval=replay_cfg["replay_interval"],
            window_size=WINDOW_SIZE,
        )
        res = evaluator.evaluate(stream, learner)
        res["learner_name"] = name
        res["configuration"] = learner_cfg
        res["replay_configuration"] = dict(replay_cfg)
        res["stream_metadata"] = _stream_metadata()
        results[name] = res

    _save(results, "online_streaming_replay_results.json", output_dir)


# =============================================================================
# Experiment C -- ADWIN Concept-Drift Detection
# =============================================================================

def run_drift(output_dir: str = DEFAULT_OUTPUT_DIR, include_ht_majority: bool = True) -> None:
    """
    Concept-drift detection with ADWIN (delta=0.002) applied to the
    prediction-error binary signal.
    Output: <output_dir>/online_streaming_drift_results.json

    Note: ADWIN monitors the error stream of a randomised test stream.
    A detected change does not imply real-world malware concept drift.
    """
    print("=== Experiment C: ADWIN Drift Detection ===")
    stream  = _load_stream()
    schema  = stream.get_schema()
    results = {}

    drift_cfg = {
        "detector_type": "ADWIN",
        "delta": 0.002,
        "reset_on_drift": False,
        "index_convention": "0-based",
    }

    for name, (factory, learner_cfg) in _baseline_learner_factories(
        schema, include_ht_majority=include_ht_majority
    ).items():
        print(f"  {name} ...")
        stream.restart()
        learner   = factory()
        detector  = ConceptDriftDetector(ADWIN(delta=0.002), reset_on_drift=False)
        evaluator = PrequentialDriftEvaluator(
            drift_detector=detector,
            window_size=WINDOW_SIZE,
        )
        res = evaluator.evaluate(stream, learner)
        res["learner_name"]        = name
        res["configuration"]       = learner_cfg
        res["drift_configuration"] = dict(drift_cfg)
        res["stream_metadata"]     = _stream_metadata()
        results[name] = res

    _save(results, "online_streaming_drift_results.json", output_dir)


# =============================================================================
# Experiment D -- Active Learning
# =============================================================================

def run_active_learning(output_dir: str = DEFAULT_OUTPUT_DIR, include_ht_majority: bool = True) -> None:
    """
    Active Learning: uncertainty-based label querying
    (budget=2000, threshold=0.5, warmup=100, seed=42).
    Output: <output_dir>/online_streaming_active_learning_results.json
    """
    print("=== Experiment D: Active Learning ===")
    stream  = _load_stream()
    schema  = stream.get_schema()
    results = {}

    al_cfg = {
        "label_budget": 2000,
        "uncertainty_threshold": 0.5,
        "warmup_instances": 100,
        "random_seed": SEED,
    }

    for name, (factory, learner_cfg) in _baseline_learner_factories(
        schema, include_ht_majority=include_ht_majority
    ).items():
        print(f"  {name} ...")
        stream.restart()
        learner = factory()
        al_strategy = ActiveLearningStrategy(
            label_budget=al_cfg["label_budget"],
            uncertainty_threshold=al_cfg["uncertainty_threshold"],
            warmup_instances=al_cfg["warmup_instances"],
            random_seed=al_cfg["random_seed"],
        )
        evaluator = PrequentialActiveLearningEvaluator(
            active_learning_strategy=al_strategy,
            window_size=WINDOW_SIZE,
        )
        res = evaluator.evaluate(stream, learner)
        res["learner_name"] = name
        res["configuration"] = learner_cfg
        res["active_learning_configuration"] = dict(al_cfg)
        res["stream_metadata"] = _stream_metadata()
        results[name] = res

    _save(results, "online_streaming_active_learning_results.json", output_dir)


# =============================================================================
# Experiment E -- Parallel Ensembles
# =============================================================================

def run_parallel_ensembles(output_dir: str = DEFAULT_OUTPUT_DIR, include_ht_majority: bool = True) -> None:
    """
    Parallel ensemble comparison:
        LeveragingBagging         -- ensemble_size=15, number_of_jobs=1
        AdaptiveRandomForest      -- ensemble_size=15, number_of_jobs=4

    Output: <output_dir>/online_streaming_parallel_ensembles_results.json
    """
    print("=== Experiment E: Parallel Ensembles ===")
    stream = _load_stream()
    schema = stream.get_schema()

    learners = {
        "LeveragingBagging": (
            lambda: LeveragingBagging(
                schema=schema,
                ensemble_size=15,
                number_of_jobs=1,
                random_seed=SEED,
            ),
            {
                "classifier": "LeveragingBagging",
                "ensemble_size": 15,
                "number_of_jobs": 1,
                "random_seed": SEED,
            },
        ),
        "AdaptiveRandomForest (4-core)": (
            lambda: AdaptiveRandomForestClassifier(
                schema=schema,
                ensemble_size=15,
                number_of_jobs=4,
                random_seed=SEED,
            ),
            {
                "classifier": "AdaptiveRandomForestClassifier",
                "ensemble_size": 15,
                "number_of_jobs": 4,
                "random_seed": SEED,
            },
        ),
    }
    results = {}

    for name, (factory, cfg) in learners.items():
        print(f"  {name} ...")
        stream.restart()
        learner   = factory()
        try:
            evaluator = PrequentialEvaluator(
                window_size=WINDOW_SIZE,
                store_predictions=False,
            )
            res = evaluator.evaluate(stream, learner)
            res["learner_name"]    = name
            res["configuration"]   = cfg
            res["stream_metadata"] = _stream_metadata()
            results[name] = res
            print(f"    -> {name}: {res['accuracy']*100:.4f}% "
                  f"over {res['evaluated_instances']:,} instances")
        finally:
            shutdown_moa_executor(learner)

    _save(results, "online_streaming_parallel_ensembles_results.json", output_dir)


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
            "29-feature, 9,955-instance test stream (seed=42)."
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
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for output JSONs (default: outputs/verified_v2).",
    )
    parser.add_argument(
        "--allow-overwrite-legacy",
        action="store_true",
        help="Required explicitly if writing directly into legacy outputs/.",
    )
    parser.add_argument(
        "--exclude-ht-majority",
        action="store_true",
        help="Exclude the separate HoeffdingTree_MajorityClass configuration.",
    )
    args = parser.parse_args()

    resolved_out = resolve_output_dir(
        args.output_dir,
        allow_overwrite_legacy=args.allow_overwrite_legacy,
    )
    include_ht_maj = not args.exclude_ht_majority

    if args.experiment == "all":
        for fn in _DISPATCH.values():
            fn(output_dir=resolved_out, include_ht_majority=include_ht_maj)
    else:
        _DISPATCH[args.experiment](
            output_dir=resolved_out,
            include_ht_majority=include_ht_maj,
        )
