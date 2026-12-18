"""
Phase 1 Controlled Diagnostic and Evaluator Smoke Test
CIC-MalMem-2022 Online Streaming Pipeline

Writes strictly to outputs/verified_v2/ without touching any historical outputs.
"""

from __future__ import annotations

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
from capymoa.drift.detectors import ADWIN
from capymoa.stream import NumpyStream
from sklearn.metrics import f1_score, precision_score, recall_score

from metrics_utils import compute_classification_metrics

_PIPELINE_PATH = os.path.join(REPO_DIR, "10_capymoa_streaming.py")
_capy = SourceFileLoader("capy_phase1_smoke", _PIPELINE_PATH).load_module()

OnlineStreamAdapter = _capy.OnlineStreamAdapter
PrequentialEvaluator = _capy.PrequentialEvaluator
ExperienceReplay = _capy.ExperienceReplay
PrequentialReplayEvaluator = _capy.PrequentialReplayEvaluator
ConceptDriftDetector = _capy.ConceptDriftDetector
PrequentialDriftEvaluator = _capy.PrequentialDriftEvaluator
ActiveLearningStrategy = _capy.ActiveLearningStrategy
PrequentialActiveLearningEvaluator = _capy.PrequentialActiveLearningEvaluator


def _require_handoff_dir() -> str:
    handoff_dir = os.environ.get("HANDOFF_DIR")
    if not handoff_dir:
        raise EnvironmentError(
            "HANDOFF_DIR environment variable must be set to the frozen offline artefacts directory."
        )
    return handoff_dir


def _load_test_dataframe(handoff_dir: str):
    schema_path = os.path.join(handoff_dir, "feature_schema (1).json")
    indices_path = os.path.join(handoff_dir, "test_indices (2).npy")
    dataset_path = os.path.join(handoff_dir, "cleaned_dataset.csv")

    with open(schema_path, "r") as f:
        feature_list = json.load(f)["features"]
    test_indices = np.load(indices_path)
    df_all = pd.read_csv(dataset_path)
    df_test = df_all.iloc[test_indices].copy()
    return feature_list, df_test


def _welford_online_scale(X: np.ndarray) -> np.ndarray:
    """Strict online Welford z-score scaling (transform before update, zero vector for n < 2)."""
    n, d = X.shape
    mean = np.zeros(d, dtype=float)
    M2 = np.zeros(d, dtype=float)
    X_scaled = np.zeros_like(X, dtype=float)
    for i in range(n):
        if i >= 2:
            std = np.sqrt(M2 / i) + 1e-8
            X_scaled[i] = (X[i] - mean) / std
        delta = X[i] - mean
        mean += delta / (i + 1)
        M2 += delta * (X[i] - mean)
    return X_scaled


def _legacy_coerced_metrics(y_true: list[int], y_pred_raw: list) -> dict:
    """Reproduces the legacy bug where None was coerced to class 0 for sklearn metrics."""
    y_coerced = [0 if p is None else int(p) for p in y_pred_raw]
    acc_raw = sum(1 for yt, yp in zip(y_true, y_pred_raw) if yp == yt) / len(y_true)
    return {
        "accuracy_from_raw": acc_raw,
        "legacy_coerced_precision": float(precision_score(y_true, y_coerced, zero_division=0)),
        "legacy_coerced_recall": float(recall_score(y_true, y_coerced, zero_division=0)),
        "legacy_coerced_f1": float(f1_score(y_true, y_coerced, zero_division=0)),
    }


def _run_diagnostic_case(name: str, stream: NumpyStream, learner_factory, inspect_votes: bool = False) -> dict:
    stream.restart()
    learner = learner_factory(stream.get_schema())

    y_true: list[int] = []
    y_pred_raw: list = []
    window_abstentions = [0] * 10
    vote_failure_reasons = {"empty": 0, "le_1e-2": 0, "zero": 0, "nan": 0, "inf": 0}
    sample_none_votes = []

    idx = 0
    while stream.has_more_instances():
        inst = stream.next_instance()
        pred = learner.predict(inst)
        yt = int(inst.y_index)
        raw_pred = None if pred is None else int(pred)

        if raw_pred is None:
            window_abstentions[min(idx // 1000, 9)] += 1
            if inspect_votes:
                votes = np.array(learner.moa_learner.getVotesForInstance(inst.java_instance))
                total = float(np.sum(votes)) if len(votes) > 0 else 0.0
                if len(votes) == 0:
                    vote_failure_reasons["empty"] += 1
                elif np.isnan(total):
                    vote_failure_reasons["nan"] += 1
                elif np.isinf(total):
                    vote_failure_reasons["inf"] += 1
                elif total == 0.0:
                    vote_failure_reasons["zero"] += 1
                elif total <= 1e-2:
                    vote_failure_reasons["le_1e-2"] += 1
                if len(sample_none_votes) < 5 and idx >= 2000:
                    sample_none_votes.append({
                        "index": idx,
                        "true_label": yt,
                        "votes": [float(v) for v in votes],
                        "vote_sum": total,
                    })

        y_true.append(yt)
        y_pred_raw.append(raw_pred)
        learner.train(inst)
        idx += 1

    repaired = compute_classification_metrics(y_true, y_pred_raw, abstention_policy="incorrect")
    legacy = _legacy_coerced_metrics(y_true, y_pred_raw)

    out = {
        "configuration": name,
        "window_abstentions_w1_to_w10": window_abstentions,
        "legacy_buggy_metrics": legacy,
        "repaired_metrics": repaired,
    }
    if inspect_votes:
        out["vote_failure_reasons"] = vote_failure_reasons
        out["sample_late_none_votes"] = sample_none_votes
    return out


def run_part_a_diagnostic(feature_list: list[str], df_test: pd.DataFrame) -> dict:
    adapter = OnlineStreamAdapter(feature_list=feature_list, preprocessor=None)
    raw_stream = adapter.create_stream(df_test, dataset_name="CIC_MalMem_Diag_Raw")

    X_raw = df_test[feature_list].to_numpy(dtype=float)
    y_num = df_test["Class"].map({"Benign": 0, "Malware": 1}).to_numpy(dtype=int)
    welford_stream = NumpyStream(_welford_online_scale(X_raw), y_num, dataset_name="CIC_MalMem_Diag_Welford")

    cases = [
        _run_diagnostic_case(
            "HoeffdingTree_Default_Raw",
            raw_stream,
            lambda s: HoeffdingTree(schema=s),
            inspect_votes=True,
        ),
        _run_diagnostic_case(
            "HoeffdingTree_MajorityClass_Raw",
            raw_stream,
            lambda s: HoeffdingTree(schema=s, leaf_prediction="MajorityClass"),
            inspect_votes=True,
        ),
        _run_diagnostic_case(
            "HoeffdingTree_NaiveBayes_Raw",
            raw_stream,
            lambda s: HoeffdingTree(schema=s, leaf_prediction="NaiveBayes"),
            inspect_votes=True,
        ),
        _run_diagnostic_case(
            "HoeffdingTree_VFMLObserver_Raw",
            raw_stream,
            lambda s: HoeffdingTree(schema=s, numeric_attribute_observer="VFMLNumericAttributeClassObserver"),
            inspect_votes=True,
        ),
        _run_diagnostic_case(
            "HoeffdingTree_Default_WelfordScaled",
            welford_stream,
            lambda s: HoeffdingTree(schema=s),
            inspect_votes=True,
        ),
        _run_diagnostic_case(
            "AdaptiveRandomForest_10_Raw",
            raw_stream,
            lambda s: AdaptiveRandomForestClassifier(schema=s, ensemble_size=10, random_seed=42),
            inspect_votes=True,
        ),
        _run_diagnostic_case(
            "OnlineBagging_15_Raw",
            raw_stream,
            lambda s: OnlineBagging(schema=s, ensemble_size=15, number_of_jobs=1, random_seed=42),
            inspect_votes=True,
        ),
    ]
    return {
        "description": "Controlled Phase 1 HoeffdingTree None-prediction root-cause diagnostic",
        "stream_instances": len(df_test),
        "cases": cases,
    }


def run_part_b_smoke_test(feature_list: list[str], df_test: pd.DataFrame, max_instances: int = 500) -> dict:
    adapter = OnlineStreamAdapter(feature_list=feature_list, preprocessor=None)
    stream = adapter.create_stream(df_test, dataset_name="CIC_MalMem_Smoke_500")
    schema = stream.get_schema()

    learner_factories = {
        "HoeffdingTree_Default": lambda: HoeffdingTree(schema=schema),
        "HoeffdingTree_MajorityClass": lambda: HoeffdingTree(schema=schema, leaf_prediction="MajorityClass"),
        "AdaptiveRandomForest_10": lambda: AdaptiveRandomForestClassifier(
            schema=schema, ensemble_size=10, random_seed=42
        ),
    }

    smoke_results = {}
    for lname, factory in learner_factories.items():
        smoke_results[lname] = {}

        stream.restart()
        smoke_results[lname]["baseline"] = PrequentialEvaluator(
            window_size=250, max_instances=max_instances
        ).evaluate(stream, factory())

        stream.restart()
        replay_buf = ExperienceReplay(buffer_size=100, replay_batch_size=5, random_seed=42)
        smoke_results[lname]["replay"] = PrequentialReplayEvaluator(
            replay_buffer=replay_buf, replay_interval=10, window_size=250, max_instances=max_instances
        ).evaluate(stream, factory())

        stream.restart()
        detector = ConceptDriftDetector(ADWIN(delta=0.002))
        smoke_results[lname]["drift"] = PrequentialDriftEvaluator(
            drift_detector=detector, window_size=250, max_instances=max_instances
        ).evaluate(stream, factory())

        stream.restart()
        al_strategy = ActiveLearningStrategy(
            label_budget=150, uncertainty_threshold=0.5, warmup_instances=50, random_seed=42
        )
        smoke_results[lname]["active_learning"] = PrequentialActiveLearningEvaluator(
            active_learning_strategy=al_strategy, window_size=250, max_instances=max_instances
        ).evaluate(stream, factory())

        for mode, res in smoke_results[lname].items():
            cm = res["confusion_matrix"]
            assert res["evaluated_instances"] == max_instances
            assert cm["tp"] + cm["fn"] == res["actual_malware_count"]
            assert cm["tn"] + cm["fp"] == res["actual_benign_count"]
            assert cm["tp"] + cm["fp"] + cm["tn"] + cm["fn"] == max_instances

    return {
        "description": "Phase 1 smoke test across all 4 repaired evaluators",
        "max_instances": max_instances,
        "results": smoke_results,
    }


def main():
    handoff_dir = _require_handoff_dir()
    feature_list, df_test = _load_test_dataframe(handoff_dir)

    out_dir = os.path.join(REPO_DIR, "outputs", "verified_v2")
    os.makedirs(out_dir, exist_ok=True)

    diag = run_part_a_diagnostic(feature_list, df_test)
    diag_path = os.path.join(out_dir, "phase1_ht_diagnostic.json")
    with open(diag_path, "w") as f:
        json.dump(diag, f, indent=2)

    smoke = run_part_b_smoke_test(feature_list, df_test, max_instances=500)
    smoke_path = os.path.join(out_dir, "phase1_evaluator_smoke_test.json")
    with open(smoke_path, "w") as f:
        json.dump(smoke, f, indent=2)

    print(f"Saved diagnostic -> {diag_path}")
    print(f"Saved smoke test -> {smoke_path}")
    for c in diag["cases"]:
        rm = c["repaired_metrics"]
        lm = c["legacy_buggy_metrics"]
        print(
            f"  {c['configuration']:38s} | acc={rm['accuracy']:.4f} "
            f"| mal_f1={rm['malware_f1']:.4f} (legacy_f1={lm['legacy_coerced_f1']:.4f}) "
            f"| macro_f1={rm['macro_f1']:.4f} | abst={rm['abstention_count']} ({rm['abstention_rate']*100:.2f}%)"
        )


if __name__ == "__main__":
    main()
