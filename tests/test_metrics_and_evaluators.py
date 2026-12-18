"""
Unit tests for centralized classification metrics, abstention/coverage reporting,
all four repaired prequential evaluators in 10_capymoa_streaming.py, and
script migration/safety guards.
"""

from __future__ import annotations

import os
import random
import sys
from importlib.machinery import SourceFileLoader

import pytest
from sklearn.metrics import confusion_matrix as sk_confusion_matrix
from sklearn.metrics import precision_recall_fscore_support

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

from metrics_utils import compute_classification_metrics, validate_raw_predictions

_PIPELINE_PATH = os.path.join(REPO_DIR, "10_capymoa_streaming.py")
_capy = SourceFileLoader("capy_pipeline_under_test", _PIPELINE_PATH).load_module()

PrequentialEvaluator = _capy.PrequentialEvaluator
PrequentialReplayEvaluator = _capy.PrequentialReplayEvaluator
PrequentialDriftEvaluator = _capy.PrequentialDriftEvaluator
PrequentialActiveLearningEvaluator = _capy.PrequentialActiveLearningEvaluator
ExperienceReplay = _capy.ExperienceReplay
ConceptDriftDetector = _capy.ConceptDriftDetector
ActiveLearningStrategy = _capy.ActiveLearningStrategy


class _MockInstance:
    def __init__(self, idx: int, x: list[float], y_index: int):
        self.idx = idx
        self.x = x
        self.y_index = y_index


class _MockStream:
    def __init__(self, labels: list[int]):
        self._instances = [
            _MockInstance(idx=i, x=[float(i), float(y)], y_index=y)
            for i, y in enumerate(labels)
        ]
        self._pos = 0

    def has_more_instances(self) -> bool:
        return self._pos < len(self._instances)

    def next_instance(self) -> _MockInstance:
        inst = self._instances[self._pos]
        self._pos += 1
        return inst

    def restart(self) -> None:
        self._pos = 0


class _SpyLearner:
    """Tracks exact predict/train ordering and ensures labels are unseen before predict."""

    def __init__(self, pred_schedule: list):
        self._pred_schedule = pred_schedule
        self.events: list[tuple[str, int]] = []
        self.seen_indices: set[int] = set()
        self.predicted_indices: set[int] = set()

    def predict(self, inst: _MockInstance):
        assert inst.idx not in self.seen_indices, (
            f"Leakage: instance {inst.idx} was trained before predict!"
        )
        self.events.append(("predict", inst.idx))
        self.predicted_indices.add(inst.idx)
        return self._pred_schedule[inst.idx]

    def predict_proba(self, inst: _MockInstance):
        assert inst.idx in self.predicted_indices, (
            f"predict_proba called before predict for instance {inst.idx}"
        )
        assert inst.idx not in self.seen_indices, (
            f"Leakage: predict_proba called after train for instance {inst.idx}"
        )
        return [0.5, 0.5]

    def train(self, inst: _MockInstance) -> None:
        assert inst.idx in self.predicted_indices, (
            f"Ordering violation: train called before predict for instance {inst.idx}"
        )
        self.events.append(("train", inst.idx))
        self.seen_indices.add(inst.idx)


class _SpyDriftDetector:
    """Records drift updates relative to predict/train events."""

    def __init__(self, events_sink: list):
        self._events_sink = events_sink
        self.count = 0

    def add_element(self, error: float) -> None:
        self._events_sink.append(("drift_update", self.count, error))
        self.count += 1

    def detected_warning(self) -> bool:
        return False

    def detected_change(self) -> bool:
        return False

    def reset(self) -> None:
        pass


def test_normal_binary_predictions():
    # TP=3, FP=1, FN=2, TN=4 -> N=10, actual_malware=5, actual_benign=5
    y_true = [1, 1, 1, 1, 1, 0, 0, 0, 0, 0]
    y_pred = [1, 1, 1, 0, 0, 1, 0, 0, 0, 0]

    res = compute_classification_metrics(y_true, y_pred)

    assert res["evaluated_instances"] == 10
    assert res["predicted_instances"] == 10
    assert res["coverage"] == pytest.approx(1.0)
    assert res["correct_predictions"] == 7
    assert res["forced_decision_accuracy"] == pytest.approx(0.7)
    assert res["accuracy"] == pytest.approx(0.7)
    assert res["confusion_matrix"] == {"tn": 4, "fp": 1, "fn": 2, "tp": 3}
    assert res["confusion_matrix_2x2"] == [[4, 1], [2, 3]]
    assert res["raw_outcome_matrix_2x3"] == {
        "benign": {"pred_benign": 4, "pred_malware": 1, "abstained": 0},
        "malware": {"pred_benign": 2, "pred_malware": 3, "abstained": 0},
    }
    assert res["abstention_count"] == 0
    assert res["abstention_rate"] == 0.0
    assert res["covered_only_metrics"]["covered_instances"] == 10
    assert res["covered_only_metrics"]["accuracy"] == pytest.approx(0.7)

    # Cross-check against sklearn
    p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, labels=[0, 1], zero_division=0)
    cm = sk_confusion_matrix(y_true, y_pred, labels=[0, 1])
    assert res["confusion_matrix_2x2"] == cm.tolist()
    assert res["benign_precision"] == pytest.approx(p[0])
    assert res["benign_recall"] == pytest.approx(r[0])
    assert res["benign_f1"] == pytest.approx(f1[0])
    assert res["malware_precision"] == pytest.approx(p[1])
    assert res["malware_recall"] == pytest.approx(r[1])
    assert res["malware_f1"] == pytest.approx(f1[1])
    assert res["macro_precision"] == pytest.approx((p[0] + p[1]) / 2.0)
    assert res["macro_recall"] == pytest.approx((r[0] + r[1]) / 2.0)
    assert res["macro_f1"] == pytest.approx((f1[0] + f1[1]) / 2.0)


def test_none_predictions_abstention_and_coverage():
    # Abstentions on 2 Benign and 1 Malware; raw None must be preserved and counted separately
    y_true = [0, 0, 0, 1, 1, 1]
    y_pred = [None, None, 0, None, 1, 1]

    yt_val, yp_val = validate_raw_predictions(y_true, y_pred)
    assert yt_val == y_true
    assert yp_val == y_pred  # None entries remain None

    res = compute_classification_metrics(y_true, y_pred, abstention_policy="incorrect")
    # Raw 2x3: benign=(tn=1, fp=0, abst=2), malware=(fn=0, tp=2, abst=1)
    assert res["raw_outcome_matrix_2x3"] == {
        "benign": {"pred_benign": 1, "pred_malware": 0, "abstained": 2},
        "malware": {"pred_benign": 0, "pred_malware": 2, "abstained": 1},
    }
    assert res["predicted_instances"] == 3
    assert res["coverage"] == pytest.approx(0.5)
    assert res["abstention_count"] == 3
    assert res["abstention_rate"] == pytest.approx(0.5)
    assert res["abstentions_by_true_class"] == {"benign": 2, "malware": 1}

    # Forced-decision CM: tn=1, fp=0+2=2, fn=0+1=1, tp=2 -> accuracy=3/6=0.5
    assert res["confusion_matrix"] == {"tn": 1, "fp": 2, "fn": 1, "tp": 2}
    assert res["forced_decision_accuracy"] == pytest.approx(0.5)
    assert res["accuracy"] == pytest.approx(0.5)
    assert res["malware_precision"] == pytest.approx(0.5)
    assert res["malware_recall"] == pytest.approx(2.0 / 3.0)
    assert res["malware_f1"] == pytest.approx(4.0 / 7.0)
    assert res["benign_precision"] == pytest.approx(0.5)
    assert res["benign_recall"] == pytest.approx(1.0 / 3.0)
    assert res["benign_f1"] == pytest.approx(0.4)
    assert res["macro_f1"] == pytest.approx(0.5 * (4.0 / 7.0 + 0.4))

    # Covered-only (actual non-None predictions only: tn=1, fp=0, fn=0, tp=2)
    cov = res["covered_only_metrics"]
    assert cov["covered_instances"] == 3
    assert cov["confusion_matrix"] == {"tn": 1, "fp": 0, "fn": 0, "tp": 2}
    assert cov["accuracy"] == pytest.approx(1.0)
    assert cov["macro_f1"] == pytest.approx(1.0)

    with pytest.raises(ValueError, match="Abstention"):
        compute_classification_metrics(y_true, y_pred, abstention_policy="raise")


def test_all_benign_predictions():
    y_true = [0, 0, 0, 1, 1]
    y_pred = [0, 0, 0, 0, 0]

    res = compute_classification_metrics(y_true, y_pred)
    assert res["confusion_matrix"] == {"tn": 3, "fp": 0, "fn": 2, "tp": 0}
    assert res["coverage"] == pytest.approx(1.0)
    assert res["accuracy"] == pytest.approx(0.6)
    assert res["malware_precision"] == 0.0
    assert res["malware_recall"] == 0.0
    assert res["malware_f1"] == 0.0
    assert res["benign_precision"] == pytest.approx(0.6)
    assert res["benign_recall"] == pytest.approx(1.0)
    assert res["benign_f1"] == pytest.approx(0.75)
    assert res["macro_f1"] == pytest.approx(0.375)


def test_all_malware_predictions():
    y_true = [0, 0, 1, 1, 1]
    y_pred = [1, 1, 1, 1, 1]

    res = compute_classification_metrics(y_true, y_pred)
    assert res["confusion_matrix"] == {"tn": 0, "fp": 2, "fn": 0, "tp": 3}
    assert res["coverage"] == pytest.approx(1.0)
    assert res["accuracy"] == pytest.approx(0.6)
    assert res["malware_precision"] == pytest.approx(0.6)
    assert res["malware_recall"] == pytest.approx(1.0)
    assert res["malware_f1"] == pytest.approx(0.75)
    assert res["benign_precision"] == 0.0
    assert res["benign_recall"] == 0.0
    assert res["benign_f1"] == 0.0
    assert res["macro_f1"] == pytest.approx(0.375)


def test_confusion_matrix_arithmetic_invariants():
    rng = random.Random(42)
    for _ in range(25):
        n = rng.randint(1, 200)
        y_true = [rng.choice([0, 1]) for _ in range(n)]
        y_pred = [rng.choice([0, 1, None]) for _ in range(n)]
        res = compute_classification_metrics(y_true, y_pred)
        cm = res["confusion_matrix"]
        raw = res["raw_outcome_matrix_2x3"]

        assert cm["tp"] + cm["fn"] == sum(y_true)
        assert cm["tn"] + cm["fp"] == n - sum(y_true)
        assert cm["tp"] + cm["fp"] + cm["tn"] + cm["fn"] == n
        assert res["predicted_instances"] + res["abstention_count"] == n
        assert res["coverage"] + res["abstention_rate"] == pytest.approx(1.0)
        assert raw["benign"]["pred_benign"] + raw["benign"]["pred_malware"] + raw["benign"]["abstained"] == n - sum(y_true)
        assert raw["malware"]["pred_benign"] + raw["malware"]["pred_malware"] + raw["malware"]["abstained"] == sum(y_true)
        assert res["accuracy"] == pytest.approx((cm["tp"] + cm["tn"]) / n)
        assert res["macro_f1"] == pytest.approx(
            0.5 * (res["malware_f1"] + res["benign_f1"])
        )

    # Empty stream edge case
    empty = compute_classification_metrics([], [])
    assert empty["evaluated_instances"] == 0
    assert empty["coverage"] == 0.0
    assert empty["accuracy"] == 0.0
    assert empty["macro_f1"] == 0.0

    # Invalid inputs rejected
    with pytest.raises(ValueError):
        compute_classification_metrics([0, 1], [0])
    with pytest.raises(ValueError):
        compute_classification_metrics([0, 2], [0, 1])
    with pytest.raises(ValueError):
        compute_classification_metrics([0, 1], [0, -1])


def test_prequential_predict_before_train_order_all_evaluators():
    labels = [0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0]
    preds = [0, 1, 1, 1, 0, 0, 1, None, 0, 1, None, 0]

    # 1. PrequentialEvaluator
    learner1 = _SpyLearner(preds)
    res1 = PrequentialEvaluator(window_size=5, store_predictions=True).evaluate(
        _MockStream(labels), learner1
    )
    assert learner1.events == [
        ev for i in range(len(labels)) for ev in (("predict", i), ("train", i))
    ]
    assert res1["predictions"] == preds  # raw None retained!
    assert res1["abstention_count"] == 2
    assert res1["coverage"] == pytest.approx(10.0 / 12.0)

    # 2. PrequentialReplayEvaluator (replay must only retrain already-predicted past indices)
    learner2 = _SpyLearner(preds)
    buf = ExperienceReplay(buffer_size=5, replay_batch_size=2, random_seed=42)
    res2 = PrequentialReplayEvaluator(
        replay_buffer=buf, replay_interval=3, window_size=5, store_predictions=True
    ).evaluate(_MockStream(labels), learner2)
    max_predicted = -1
    for kind, idx in learner2.events:
        if kind == "predict":
            assert idx == max_predicted + 1
            max_predicted = idx
        else:
            assert idx <= max_predicted, f"Replay trained on future instance {idx}"
    assert res2["predictions"] == preds
    assert res2["replay_updates_performed"] == len(labels) // 3
    assert res2["abstention_count"] == 2

    # 3. PrequentialDriftEvaluator (predict -> drift_update -> train)
    learner3 = _SpyLearner(preds)
    spy_det = _SpyDriftDetector(learner3.events)
    det_wrapper = ConceptDriftDetector(spy_det)
    res3 = PrequentialDriftEvaluator(drift_detector=det_wrapper, window_size=5).evaluate(
        _MockStream(labels), learner3
    )
    expected_events = []
    for i in range(len(labels)):
        expected_err = 0.0 if preds[i] == labels[i] else 1.0
        expected_events.extend([
            ("predict", i),
            ("drift_update", i, expected_err),
            ("train", i),
        ])
    assert learner3.events == expected_events
    assert res3["abstention_count"] == 2

    # 4. PrequentialActiveLearningEvaluator (predict -> query -> train only if queried)
    learner4 = _SpyLearner(preds)
    al = ActiveLearningStrategy(label_budget=6, uncertainty_threshold=0.5, warmup_instances=2)
    res4 = PrequentialActiveLearningEvaluator(
        active_learning_strategy=al, window_size=5
    ).evaluate(_MockStream(labels), learner4)
    assert res4["queried_instances"] == 6
    assert learner4.events == [
        ev
        for i in range(len(labels))
        for ev in ([("predict", i), ("train", i)] if i < 6 else [("predict", i)])
    ]
    assert res4["abstention_count"] == 2


def test_evaluators_handle_none_predictions_consistently():
    labels = [0, 0, 0, 0, 1, 1, 1, 1]
    preds = [None, None, None, 0, 1, 1, None, 0]

    expected = compute_classification_metrics(labels, preds)
    assert expected["confusion_matrix"] == {"tn": 1, "fp": 3, "fn": 2, "tp": 2}
    assert expected["accuracy"] == pytest.approx(0.375)
    assert expected["abstention_count"] == 4
    assert expected["coverage"] == pytest.approx(0.5)

    eval_results = [
        PrequentialEvaluator(window_size=4).evaluate(_MockStream(labels), _SpyLearner(preds)),
        PrequentialReplayEvaluator(
            ExperienceReplay(buffer_size=4, replay_batch_size=2, random_seed=42),
            replay_interval=4,
            window_size=4,
        ).evaluate(_MockStream(labels), _SpyLearner(preds)),
        PrequentialDriftEvaluator(
            ConceptDriftDetector(_SpyDriftDetector([])), window_size=4
        ).evaluate(_MockStream(labels), _SpyLearner(preds)),
        PrequentialActiveLearningEvaluator(
            ActiveLearningStrategy(label_budget=8, uncertainty_threshold=0.5, warmup_instances=8),
            window_size=4,
        ).evaluate(_MockStream(labels), _SpyLearner(preds)),
    ]

    for res in eval_results:
        assert res["confusion_matrix"] == expected["confusion_matrix"]
        assert res["raw_outcome_matrix_2x3"] == expected["raw_outcome_matrix_2x3"]
        assert res["accuracy"] == pytest.approx(expected["accuracy"])
        assert res["malware_precision"] == pytest.approx(expected["malware_precision"])
        assert res["malware_recall"] == pytest.approx(expected["malware_recall"])
        assert res["malware_f1"] == pytest.approx(expected["malware_f1"])
        assert res["macro_f1"] == pytest.approx(expected["macro_f1"])
        assert res["abstention_count"] == 4
        assert res["coverage"] == pytest.approx(0.5)


def test_runner_legacy_guard_and_standalone_script_migration():
    run_exp = SourceFileLoader(
        "run_exp_under_test", os.path.join(REPO_DIR, "run_experiments.py")
    ).load_module()
    with pytest.raises(PermissionError, match="Refusing to write directly"):
        run_exp.resolve_output_dir(os.path.join(REPO_DIR, "outputs"), allow_overwrite_legacy=False)

    legacy_allowed = run_exp.resolve_output_dir(
        os.path.join(REPO_DIR, "outputs"), allow_overwrite_legacy=True
    )
    assert legacy_allowed == os.path.abspath(os.path.join(REPO_DIR, "outputs"))

    verified_out = run_exp.resolve_output_dir(os.path.join(REPO_DIR, "outputs", "verified_v2"))
    assert verified_out.endswith(os.path.join("outputs", "verified_v2"))
    assert verified_out == os.path.abspath(run_exp.DEFAULT_OUTPUT_DIR)

    assert _capy.compute_classification_metrics is compute_classification_metrics

    p1_mod = SourceFileLoader(
        "p1_diag_under_test",
        os.path.join(REPO_DIR, "diagnostics", "phase1_diagnostic_and_smoke.py"),
    ).load_module()
    assert p1_mod.compute_classification_metrics is compute_classification_metrics

    sens_mod = SourceFileLoader(
        "sens_study_under_test",
        os.path.join(REPO_DIR, "diagnostics", "run_sensitivity_study.py"),
    ).load_module()
    assert sens_mod.compute_classification_metrics is compute_classification_metrics
    assert sens_mod.OUT_DIR.endswith(os.path.join("outputs", "sensitivity_study"))
