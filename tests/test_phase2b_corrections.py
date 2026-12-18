"""
Unit and integration tests for Phase 2B scientific validity corrections:
  - Active Learning abstention vs margin-uncertainty separation & query reason tracking
  - Matched-budget RandomQueryStrategy parity
  - MOA multi-core Java ExecutorService shutdown
  - ADWIN 0-based indexing & reset_on_drift policy
  - Decomposed predict/train timing fields across all 4 evaluators
"""

from __future__ import annotations

import json
import os
import sys
from importlib.machinery import SourceFileLoader

import numpy as np
import pytest

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import config

os.environ["JAVA_HOME"] = config.JAVA_HOME

from capymoa.classifier import AdaptiveRandomForestClassifier, HoeffdingTree
from capymoa.stream import NumpyStream

_PIPELINE_PATH = os.path.join(REPO_DIR, "10_capymoa_streaming.py")
_capy = SourceFileLoader("capy_phase2b_test", _PIPELINE_PATH).load_module()

PrequentialEvaluator = _capy.PrequentialEvaluator
PrequentialReplayEvaluator = _capy.PrequentialReplayEvaluator
PrequentialDriftEvaluator = _capy.PrequentialDriftEvaluator
PrequentialActiveLearningEvaluator = _capy.PrequentialActiveLearningEvaluator
ExperienceReplay = _capy.ExperienceReplay
ConceptDriftDetector = _capy.ConceptDriftDetector
ActiveLearningStrategy = _capy.ActiveLearningStrategy
RandomQueryStrategy = _capy.RandomQueryStrategy
shutdown_moa_executor = _capy.shutdown_moa_executor


class _MockInst:
    def __init__(self, idx: int, y_index: int):
        self.idx = idx
        self.y_index = y_index


class _MockStream:
    def __init__(self, labels: list[int]):
        self._items = [_MockInst(i, y) for i, y in enumerate(labels)]
        self._pos = 0

    def has_more_instances(self) -> bool:
        return self._pos < len(self._items)

    def next_instance(self) -> _MockInst:
        item = self._items[self._pos]
        self._pos += 1
        return item

    def restart(self) -> None:
        self._pos = 0


class _ProbaScheduleLearner:
    def __init__(self, probas: list):
        self._probas = probas
        self.trained_indices: list[int] = []

    def predict(self, inst: _MockInst):
        p = self._probas[inst.idx]
        if p is None:
            return None
        return int(np.argmax(p))

    def predict_proba(self, inst: _MockInst):
        return self._probas[inst.idx]

    def train(self, inst: _MockInst) -> None:
        self.trained_indices.append(inst.idx)


class _ToggleChangeDetector:
    def __init__(self, trigger_at: set[int]):
        self._trigger_at = trigger_at
        self._step = -1
        self.reset_calls = 0

    def add_element(self, error: float) -> None:
        self._step += 1

    def detected_warning(self) -> bool:
        return False

    def detected_change(self) -> bool:
        return self._step in self._trigger_at

    def reset(self) -> None:
        self.reset_calls += 1


def test_active_learning_abstention_vs_margin_separation():
    # 10 instances: warmup=2, then indices 2..5 return None, 6..7 low-margin, 8..9 high-margin
    labels = [0, 1] * 5
    probas = [
        [0.9, 0.1],  # 0: warmup
        [0.1, 0.9],  # 1: warmup
        None,        # 2: abstention
        None,        # 3: abstention
        None,        # 4: abstention
        None,        # 5: abstention
        [0.55, 0.45],  # 6: margin=0.10 -> uncertainty=0.90 >= 0.5 (query)
        [0.60, 0.40],  # 7: margin=0.20 -> uncertainty=0.80 >= 0.5 (query)
        [0.95, 0.05],  # 8: margin=0.90 -> uncertainty=0.10 < 0.5 (skip)
        [0.99, 0.01],  # 9: margin=0.98 -> uncertainty=0.02 < 0.5 (skip)
    ]

    # Default query_on_abstention=False: must NOT treat None as uncertainty=1.0
    al_skip = ActiveLearningStrategy(
        label_budget=10,
        uncertainty_threshold=0.5,
        warmup_instances=2,
        query_on_abstention=False,
    )
    res_skip = PrequentialActiveLearningEvaluator(al_skip, window_size=5).evaluate(
        _MockStream(labels), _ProbaScheduleLearner(probas)
    )
    assert res_skip["queried_instances"] == 4  # 2 warmup + 2 margin_uncertainty
    assert res_skip["skipped_abstentions"] == 4
    assert res_skip["abstentions_seen_post_warmup"] == 4
    assert res_skip["queries_by_reason"] == {
        "warmup": 2,
        "margin_uncertainty": 2,
        "abstention": 0,
        "random": 0,
    }

    # Explicit query_on_abstention=True: logs under "abstention", NEVER "margin_uncertainty"
    al_query = ActiveLearningStrategy(
        label_budget=10,
        uncertainty_threshold=0.5,
        warmup_instances=2,
        query_on_abstention=True,
    )
    res_query = PrequentialActiveLearningEvaluator(al_query, window_size=5).evaluate(
        _MockStream(labels), _ProbaScheduleLearner(probas)
    )
    assert res_query["queried_instances"] == 8
    assert res_query["skipped_abstentions"] == 0
    assert res_query["queries_by_reason"] == {
        "warmup": 2,
        "margin_uncertainty": 2,
        "abstention": 4,
        "random": 0,
    }


def test_matched_budget_random_query_strategy_exact_parity():
    labels = [0, 1] * 25
    # Varying valid probabilities after warmup=5
    probas = [[0.52 + (i % 10) * 0.04, 0.48 - (i % 10) * 0.04] for i in range(len(labels))]

    unc = ActiveLearningStrategy(
        label_budget=20,
        uncertainty_threshold=0.5,
        warmup_instances=5,
        query_on_abstention=False,
        adaptive_threshold=True,
        threshold_step=0.05,
    )
    res_unc = PrequentialActiveLearningEvaluator(unc, window_size=25).evaluate(
        _MockStream(labels), _ProbaScheduleLearner(probas)
    )
    exact_q = res_unc["queried_instances"]
    assert 5 <= exact_q <= 20

    rnd = RandomQueryStrategy(
        label_budget=exact_q,
        stream_length=len(labels),
        warmup_instances=5,
        random_seed=42,
    )
    res_rnd = PrequentialActiveLearningEvaluator(rnd, window_size=25).evaluate(
        _MockStream(labels), _ProbaScheduleLearner(probas)
    )
    assert res_rnd["queried_instances"] == exact_q
    assert res_rnd["queries_by_reason"]["warmup"] == 5
    assert res_rnd["queries_by_reason"]["random"] == exact_q - 5


def test_shutdown_moa_executor_multicore_arf():
    X = np.random.default_rng(42).normal(size=(20, 4))
    y = np.array([0, 1] * 10, dtype=int)
    stream = NumpyStream(X, y, dataset_name="exec_test")
    schema = stream.get_schema()

    arf2 = AdaptiveRandomForestClassifier(
        schema=schema, ensemble_size=4, number_of_jobs=2, random_seed=42
    )
    arf2.train(stream.next_instance())
    assert shutdown_moa_executor(arf2) is True

    ht = HoeffdingTree(schema=schema)
    assert shutdown_moa_executor(ht) is False


def test_drift_detector_zero_based_and_reset_policy():
    labels = [0, 1] * 5
    probas = [[0.9, 0.1]] * 10

    det_no_reset = _ToggleChangeDetector(trigger_at={3, 7})
    w_no = ConceptDriftDetector(det_no_reset, reset_on_drift=False)
    res_no = PrequentialDriftEvaluator(w_no, window_size=5).evaluate(
        _MockStream(labels), _ProbaScheduleLearner(probas)
    )
    assert res_no["drift_positions"] == [3, 7]
    assert res_no["index_convention"] == "0-based"
    assert res_no["reset_on_drift"] is False
    assert det_no_reset.reset_calls == 0

    det_reset = _ToggleChangeDetector(trigger_at={3, 7})
    w_yes = ConceptDriftDetector(det_reset, reset_on_drift=True)
    res_yes = PrequentialDriftEvaluator(w_yes, window_size=5).evaluate(
        _MockStream(labels), _ProbaScheduleLearner(probas)
    )
    assert res_yes["drift_positions"] == [3, 7]
    assert res_yes["reset_on_drift"] is True
    assert det_reset.reset_calls == 2


def test_decomposed_timing_fields_and_clock_zero_based_convention():
    labels = [0, 1] * 10
    probas = [[0.8, 0.2] if y == 0 else [0.2, 0.8] for y in labels]

    r_base = PrequentialEvaluator(window_size=10).evaluate(
        _MockStream(labels), _ProbaScheduleLearner(probas)
    )
    r_rep = PrequentialReplayEvaluator(
        ExperienceReplay(buffer_size=10, replay_batch_size=2, random_seed=42),
        replay_interval=5,
        window_size=10,
    ).evaluate(_MockStream(labels), _ProbaScheduleLearner(probas))
    r_dr = PrequentialDriftEvaluator(
        ConceptDriftDetector(_ToggleChangeDetector(set()), reset_on_drift=False),
        window_size=10,
    ).evaluate(_MockStream(labels), _ProbaScheduleLearner(probas))
    r_al = PrequentialActiveLearningEvaluator(
        ActiveLearningStrategy(label_budget=20, uncertainty_threshold=0.5, warmup_instances=5),
        window_size=10,
    ).evaluate(_MockStream(labels), _ProbaScheduleLearner(probas))

    for res in (r_base, r_rep, r_dr, r_al):
        assert res["predict_time_sec"] >= 0.0
        assert res["train_time_sec"] >= 0.0
        assert res["predict_latency_us"] >= 0.0
        assert res["train_latency_us"] >= 0.0
        assert res["predict_time_sec"] + res["train_time_sec"] <= res["elapsed_time"] + 1e-4

    assert "replay_train_time_sec" in r_rep
    assert "query_decision_time_sec" in r_al

    boundary_labels = [0, 1] * 65
    boundary_probas = [[0.9, 0.1]] * 130
    r_boundary = PrequentialDriftEvaluator(
        ConceptDriftDetector(_ToggleChangeDetector(trigger_at={0, 127}), reset_on_drift=False),
        window_size=50,
    ).evaluate(_MockStream(boundary_labels), _ProbaScheduleLearner(boundary_probas))
    assert r_boundary["drift_positions"] == [0, 127]
    assert r_boundary["drift_count"] == 2
    assert r_boundary["index_convention"] == "0-based"

    drift_json_path = os.path.join(REPO_DIR, "outputs", "verified_v2", "online_streaming_drift_results.json")
    with open(drift_json_path, "r") as f:
        drift_data = json.load(f)
    assert drift_data["HoeffdingTree"]["drift_positions"] == [127]
    assert drift_data["HoeffdingTree"]["drift_count"] == 1
    assert drift_data["HoeffdingTree"]["drift_configuration"]["index_convention"] == "0-based"
