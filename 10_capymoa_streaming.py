"""
Module:
  10_capymoa_streaming.py
Extracted from:
  Notebook: CIC_MalMem2022_Advanced_Binary_Malware_CRH_FINAL_3.ipynb
  Original notebook cells: Cells 378 – 394
Purpose:
  Converts volatile memory data into CapyMOA NumpyStream with random permutation (seed=42),
  evaluates HoeffdingTree, Adaptive Random Forest + Experience Replay (K=500), and Parallel Ensembles.
Dependencies:
  - config.py
  - 02_data_preprocessing.py
"""

import os
import sys
import config
os.environ['JAVA_HOME'] = config.JAVA_HOME

_REPO_DIR = os.path.dirname(os.path.abspath(__file__))
if _REPO_DIR not in sys.path:
    sys.path.insert(0, _REPO_DIR)

import time
import numpy as np
import capymoa
from capymoa.stream import NumpyStream
from capymoa.classifier import HoeffdingTree, AdaptiveRandomForestClassifier, OnlineBagging
import random as stdlib_random
import pandas as pd

from metrics_utils import compute_classification_metrics

class OnlineStreamAdapter:
    """
    Adapter to strictly control the mapping of offline data formats to CapyMOA NumpyStreams.
    Enforces feature ordering, metadata exclusion, deterministic label mapping, and prevents data leakage 
    by ensuring the preprocessor is never fitted online.
    """
    def __init__(self, feature_list: list, preprocessor=None):
        """
        :param feature_list: Ordered list of feature names required.
        :param preprocessor: Fitted offline preprocessor (must have .transform()). If None, identity is used.
        """
        self.feature_list = feature_list
        self.preprocessor = preprocessor

    def create_stream(self, df: pd.DataFrame, dataset_name="CIC_MalMem_Online_Stream") -> NumpyStream:
        # 1. Enforce every required feature exists
        missing_features = [f for f in self.feature_list if f not in df.columns]
        if missing_features:
            raise ValueError(f"Missing required features: {missing_features}")
        
        # 2. Reorder features explicitly (also inherently excludes metadata if not in feature_list)
        X_df = df[self.feature_list].copy()
        
        # 3. Explicit check that no metadata column slipped into the feature list
        for meta in ['Class', 'Category', 'Filename']:
            if meta in X_df.columns:
                raise ValueError(f"Metadata column '{meta}' found in feature matrix.")
                
        # 4. Feature count strict match
        if len(X_df.columns) != len(self.feature_list):
            raise ValueError("Feature count mismatch after reordering.")

        # 5. Preprocess WITHOUT fitting
        if self.preprocessor is not None:
            if not hasattr(self.preprocessor, 'transform'):
                raise AttributeError("Preprocessor must have a 'transform' method.")
            if hasattr(self.preprocessor, 'fit') and not hasattr(self.preprocessor, 'transform'):
                raise ValueError("Preprocessor appears invalid.")
            X_numeric = self.preprocessor.transform(X_df)
        else:
            X_numeric = X_df.to_numpy(dtype=float)
            
        # 6. Label mapping
        if 'Class' not in df.columns:
            raise ValueError("Target column 'Class' is missing from DataFrame.")
            
        label_map = {'Benign': 0, 'Malware': 1}
        unique_labels = set(df['Class'].unique())
        unknown_labels = unique_labels - set(label_map.keys())
        if unknown_labels:
            raise ValueError(f"Unknown labels found: {unknown_labels}")
            
        y_numeric = df['Class'].map(label_map).to_numpy(dtype=int)
        
        # 7. Output shapes match
        if len(X_numeric) != len(y_numeric):
            raise ValueError("X and y row counts do not match.")
            
        # Return deterministic stream (preserving exact input row order)
        return NumpyStream(X_numeric, y_numeric, dataset_name=dataset_name)

from typing import Dict, Any, List, Optional

def shutdown_moa_executor(learner) -> bool:
    """Shut down MOA's non-daemon Java ExecutorService thread pool if present.

    Multi-core CapyMOA learners (e.g. AdaptiveRandomForestClassifier with
    number_of_jobs > 1) allocate a Java ThreadPoolExecutor whose non-daemon
    worker threads block Python/JVM process exit unless explicitly shut down.
    """
    moa_learner = getattr(learner, "moa_learner", None)
    if moa_learner is None:
        return False
    try:
        cls = moa_learner.getClass()
        field = cls.getDeclaredField("executor")
        field.setAccessible(True)
        executor = field.get(moa_learner)
        if executor is not None:
            executor.shutdown()
            return True
    except Exception:
        return False
    return False


def _finalize_prequential_metrics(
    y_true_list: List[int],
    y_pred_raw_list: List[Optional[int]],
    windowed_accuracies: List[float],
    elapsed_time: float,
    abstention_policy: str,
    timing_boundary: str,
    predict_time_sec: Optional[float] = None,
    train_time_sec: Optional[float] = None,
    extra_timing: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Assemble centralized classification metrics with decomposed timing and window stats."""
    metrics = compute_classification_metrics(
        y_true_list,
        y_pred_raw_list,
        abstention_policy=abstention_policy,
    )
    evaluated_count = metrics["evaluated_instances"]
    throughput = evaluated_count / elapsed_time if elapsed_time > 0 else 0.0
    latency_us = (elapsed_time / evaluated_count) * 1e6 if evaluated_count > 0 else 0.0
    metrics.update({
        "windowed_accuracies": windowed_accuracies,
        "elapsed_time": elapsed_time,
        "throughput_instances_per_sec": throughput,
        "latency_us_per_instance": latency_us,
        "timing_boundary": timing_boundary,
    })
    if predict_time_sec is not None:
        metrics["predict_time_sec"] = predict_time_sec
        metrics["predict_latency_us"] = (
            (predict_time_sec / evaluated_count) * 1e6 if evaluated_count > 0 else 0.0
        )
    if train_time_sec is not None:
        metrics["train_time_sec"] = train_time_sec
        metrics["train_latency_us"] = (
            (train_time_sec / evaluated_count) * 1e6 if evaluated_count > 0 else 0.0
        )
    if extra_timing:
        metrics.update(extra_timing)
    return metrics


class PrequentialEvaluator:
    """
    Custom Prequential Evaluation Engine.
    Guarantees strict Predict-then-Train ordering.
    """
    def __init__(
        self,
        window_size: int = 1000,
        max_instances: int = None,
        store_predictions: bool = False,
        abstention_policy: str = "incorrect",
    ):
        self.window_size = window_size
        self.max_instances = max_instances
        self.store_predictions = store_predictions
        self.abstention_policy = abstention_policy

    def evaluate(self, stream, learner) -> Dict[str, Any]:
        evaluated_count = 0
        y_true_list: List[int] = []
        y_pred_raw_list: List[Optional[int]] = []

        window_correct = 0
        window_count = 0
        windowed_accuracies: List[float] = []
        predict_time_sec = 0.0
        train_time_sec = 0.0

        start_time = time.perf_counter()

        while stream.has_more_instances():
            if self.max_instances is not None and evaluated_count >= self.max_instances:
                break

            inst = stream.next_instance()

            # 1. Predict BEFORE training
            t_p0 = time.perf_counter()
            pred = learner.predict(inst)
            predict_time_sec += time.perf_counter() - t_p0
            true_label = int(inst.y_index)
            raw_pred = None if pred is None else int(pred)

            # 2. Evaluate prediction (abstentions are not treated as correct)
            if raw_pred is not None and raw_pred == true_label:
                window_correct += 1

            y_true_list.append(true_label)
            y_pred_raw_list.append(raw_pred)

            window_count += 1
            evaluated_count += 1

            if window_count == self.window_size:
                windowed_accuracies.append(window_correct / window_count)
                window_correct = 0
                window_count = 0

            # 3. Train AFTER prediction
            t_t0 = time.perf_counter()
            learner.train(inst)
            train_time_sec += time.perf_counter() - t_t0

        elapsed_time = time.perf_counter() - start_time

        # Handle partial last window
        if window_count > 0:
            windowed_accuracies.append(window_correct / window_count)

        result = _finalize_prequential_metrics(
            y_true_list,
            y_pred_raw_list,
            windowed_accuracies,
            elapsed_time,
            self.abstention_policy,
            timing_boundary=(
                "Per-stream wall-clock (perf_counter): next_instance + predict + "
                "evaluate + window_track + train; excludes stream loading, learner init, and file I/O."
            ),
            predict_time_sec=predict_time_sec,
            train_time_sec=train_time_sec,
        )
        result["prediction_count"] = len(y_pred_raw_list) if self.store_predictions else evaluated_count
        result["ground_truth_count"] = len(y_true_list) if self.store_predictions else evaluated_count

        if self.store_predictions:
            result["predictions"] = y_pred_raw_list
            result["ground_truths"] = y_true_list

        return result

class OnlineLearnerBenchmarkEngine:
    """
    Evaluates CapyMOA online classifiers through the PrequentialEvaluator.
    Guarantees isolation by restarting the stream and using fresh learner instances.
    """
    def __init__(
        self,
        window_size: int = 1000,
        max_instances: int = None,
        store_predictions: bool = False,
        random_seed: int = 42,
        include_ht_majority_class: bool = False,
    ):
        self.window_size = window_size
        self.max_instances = max_instances
        self.store_predictions = store_predictions
        self.random_seed = random_seed
        self.include_ht_majority_class = include_ht_majority_class

    def run_benchmark(self, stream) -> Dict[str, Dict[str, Any]]:
        """
        Evaluates HoeffdingTree, AdaptiveRandomForest, and OnlineBagging on the given stream
        (plus HoeffdingTree_MajorityClass when include_ht_majority_class=True).
        """
        results = {}
        schema = stream.get_schema()

        # Strict factory definitions for fresh instantiation and isolation
        learners = {
            "HoeffdingTree": (
                lambda: HoeffdingTree(schema=schema),
                {"classifier": "HoeffdingTree", "leaf_prediction": "NaiveBayesAdaptive (CapyMOA default)", "random_seed": 0},
            ),
            "AdaptiveRandomForest": (
                lambda: AdaptiveRandomForestClassifier(
                    schema=schema,
                    ensemble_size=10,
                    random_seed=self.random_seed,
                ),
                {"classifier": "AdaptiveRandomForestClassifier", "ensemble_size": 10, "number_of_jobs": 1, "random_seed": self.random_seed},
            ),
            "OnlineBagging": (
                lambda: OnlineBagging(
                    schema=schema,
                    ensemble_size=15,
                    number_of_jobs=1,
                    random_seed=self.random_seed,
                ),
                {"classifier": "OnlineBagging", "ensemble_size": 15, "number_of_jobs": 1, "random_seed": self.random_seed},
            ),
        }
        if self.include_ht_majority_class:
            learners["HoeffdingTree_MajorityClass"] = (
                lambda: HoeffdingTree(schema=schema, leaf_prediction="MajorityClass"),
                {"classifier": "HoeffdingTree", "leaf_prediction": "MajorityClass", "random_seed": 0},
            )

        for name, (learner_factory, cfg) in learners.items():
            # 1. Guarantee a fresh/restarted stream from the very beginning
            stream.restart()

            # 2. Guarantee a fresh learner instance
            learner = learner_factory()

            # 3. Instantiate the evaluator
            evaluator = PrequentialEvaluator(
                window_size=self.window_size,
                max_instances=self.max_instances,
                store_predictions=self.store_predictions,
            )

            # 4. Evaluate using strictly predict-before-train
            res = evaluator.evaluate(stream, learner)
            res["learner_name"] = name
            res["configuration"] = cfg
            results[name] = res

        return results

class ExperienceReplay:
    """
    Reservoir sampling-based replay buffer for online learning.
    """
    def __init__(self, buffer_size: int = 500, replay_batch_size: int = 5, random_seed: int = 42):
        self.buffer_size = buffer_size
        self.replay_batch_size = replay_batch_size
        self.buffer = []
        self.seen_count = 0
        self.rng = stdlib_random.Random(random_seed)
        
    def add(self, instance):
        self.seen_count += 1
        if len(self.buffer) < self.buffer_size:
            self.buffer.append(instance)
        else:
            j = self.rng.randint(0, self.seen_count - 1)
            if j < self.buffer_size:
                self.buffer[j] = instance
                
    def sample(self) -> List[Any]:
        if not self.buffer:
            return []
        k = min(self.replay_batch_size, len(self.buffer))
        return self.rng.sample(self.buffer, k)
        
    def __len__(self):
        return len(self.buffer)
        
    def clear(self):
        self.buffer = []
        self.seen_count = 0

class PrequentialReplayEvaluator:
    """
    Prequential Evaluator augmented with Experience Replay.
    Guarantees strict Predict-before-Train ordering for the stream instances.
    """
    def __init__(
        self,
        replay_buffer: ExperienceReplay,
        replay_interval: int = 10,
        window_size: int = 1000,
        max_instances: int = None,
        store_predictions: bool = False,
        abstention_policy: str = "incorrect",
    ):
        self.replay_buffer = replay_buffer
        self.replay_interval = replay_interval
        self.window_size = window_size
        self.max_instances = max_instances
        self.store_predictions = store_predictions
        self.abstention_policy = abstention_policy

    def evaluate(self, stream, learner) -> Dict[str, Any]:
        evaluated_count = 0
        y_true_list: List[int] = []
        y_pred_raw_list: List[Optional[int]] = []

        window_correct = 0
        window_count = 0
        windowed_accuracies: List[float] = []

        replay_updates_performed = 0
        replay_instances_trained = 0
        predict_time_sec = 0.0
        primary_train_time_sec = 0.0
        replay_train_time_sec = 0.0

        start_time = time.perf_counter()

        while stream.has_more_instances():
            if self.max_instances is not None and evaluated_count >= self.max_instances:
                break

            inst = stream.next_instance()

            # 1. Predict BEFORE training on current instance
            t_p0 = time.perf_counter()
            pred = learner.predict(inst)
            predict_time_sec += time.perf_counter() - t_p0
            true_label = int(inst.y_index)
            raw_pred = None if pred is None else int(pred)

            # 2. Evaluate prediction
            if raw_pred is not None and raw_pred == true_label:
                window_correct += 1

            y_true_list.append(true_label)
            y_pred_raw_list.append(raw_pred)

            window_count += 1
            evaluated_count += 1

            if window_count == self.window_size:
                windowed_accuracies.append(window_correct / window_count)
                window_correct = 0
                window_count = 0

            # 3. Train on current instance
            t_t0 = time.perf_counter()
            learner.train(inst)
            primary_train_time_sec += time.perf_counter() - t_t0

            # 4. Add current instance to replay buffer
            self.replay_buffer.add(inst)

            # 5. Periodically sample and train on historical instances
            if evaluated_count % self.replay_interval == 0:
                sampled = self.replay_buffer.sample()
                if sampled:
                    replay_updates_performed += 1
                    replay_instances_trained += len(sampled)
                    t_r0 = time.perf_counter()
                    for past_inst in sampled:
                        learner.train(past_inst)
                    replay_train_time_sec += time.perf_counter() - t_r0

        elapsed_time = time.perf_counter() - start_time

        # Handle partial last window
        if window_count > 0:
            windowed_accuracies.append(window_correct / window_count)

        total_train_time_sec = primary_train_time_sec + replay_train_time_sec
        result = _finalize_prequential_metrics(
            y_true_list,
            y_pred_raw_list,
            windowed_accuracies,
            elapsed_time,
            self.abstention_policy,
            timing_boundary=(
                "Per-stream wall-clock (perf_counter): next_instance + predict + "
                "evaluate + train + replay_buffer_add + periodic_replay_train; "
                "excludes stream loading, learner init, and file I/O."
            ),
            predict_time_sec=predict_time_sec,
            train_time_sec=total_train_time_sec,
            extra_timing={
                "primary_train_time_sec": primary_train_time_sec,
                "replay_train_time_sec": replay_train_time_sec,
            },
        )
        result.update({
            "prediction_count": len(y_pred_raw_list) if self.store_predictions else evaluated_count,
            "ground_truth_count": len(y_true_list) if self.store_predictions else evaluated_count,
            "replay_updates_performed": replay_updates_performed,
            "replay_instances_trained": replay_instances_trained,
        })

        if self.store_predictions:
            result["predictions"] = y_pred_raw_list
            result["ground_truths"] = y_true_list

        return result

class ConceptDriftDetector:
    """
    Wrapper for CapyMOA drift detectors to track drift/warning counts and 0-based positions.

    By default ``reset_on_drift=False`` preserves MOA/ADWIN's native adaptive window
    pruning behavior upon drift detection (consistent with standalone ADWIN loops).
    """
    def __init__(self, detector, reset_on_drift: bool = False):
        self.detector = detector
        self.reset_on_drift = reset_on_drift
        self.warning_count = 0
        self.drift_count = 0
        self.warning_positions = []
        self.drift_positions = []

    def update(self, error: float, position: int):
        self.detector.add_element(error)

        if hasattr(self.detector, 'detected_warning') and self.detector.detected_warning():
            self.warning_count += 1
            self.warning_positions.append(position)

        if hasattr(self.detector, 'detected_change') and self.detector.detected_change():
            self.drift_count += 1
            self.drift_positions.append(position)
            if self.reset_on_drift and hasattr(self.detector, 'reset'):
                self.detector.reset()

class PrequentialDriftEvaluator:
    """
    Evaluator that passes prediction errors to a ConceptDriftDetector before training the learner.
    """
    def __init__(
        self,
        drift_detector: ConceptDriftDetector,
        window_size: int = 1000,
        max_instances: int = None,
        abstention_policy: str = "incorrect",
    ):
        self.drift_detector = drift_detector
        self.window_size = window_size
        self.max_instances = max_instances
        self.abstention_policy = abstention_policy

    def evaluate(self, stream, learner) -> Dict[str, Any]:
        evaluated_count = 0
        y_true_list: List[int] = []
        y_pred_raw_list: List[Optional[int]] = []

        window_correct = 0
        window_count = 0
        windowed_accuracies: List[float] = []
        predict_time_sec = 0.0
        train_time_sec = 0.0

        start_time = time.perf_counter()

        while stream.has_more_instances():
            if self.max_instances is not None and evaluated_count >= self.max_instances:
                break

            inst = stream.next_instance()

            # 1. Predict BEFORE training
            t_p0 = time.perf_counter()
            pred = learner.predict(inst)
            predict_time_sec += time.perf_counter() - t_p0
            true_label = int(inst.y_index)
            raw_pred = None if pred is None else int(pred)

            # 2. Evaluate prediction
            is_correct = (raw_pred is not None and raw_pred == true_label)
            if is_correct:
                window_correct += 1

            y_true_list.append(true_label)
            y_pred_raw_list.append(raw_pred)

            # Error is 0.0 if correct, 1.0 if wrong or abstained (standard for ADWIN tracking error rate)
            error = 0.0 if is_correct else 1.0

            # 3. Drift Detection (after evaluation, before training)
            # Evaluated count here is the index (0-based) for the stream position
            self.drift_detector.update(error, evaluated_count)

            # 4. Train AFTER prediction and drift detection
            t_t0 = time.perf_counter()
            learner.train(inst)
            train_time_sec += time.perf_counter() - t_t0

            window_count += 1
            evaluated_count += 1

            if window_count == self.window_size:
                windowed_accuracies.append(window_correct / window_count)
                window_correct = 0
                window_count = 0

        elapsed_time = time.perf_counter() - start_time

        # Handle partial last window
        if window_count > 0:
            windowed_accuracies.append(window_correct / window_count)

        result = _finalize_prequential_metrics(
            y_true_list,
            y_pred_raw_list,
            windowed_accuracies,
            elapsed_time,
            self.abstention_policy,
            timing_boundary=(
                "Per-stream wall-clock (perf_counter): next_instance + predict + "
                "evaluate + adwin_update + train; excludes stream loading, learner init, and file I/O."
            ),
            predict_time_sec=predict_time_sec,
            train_time_sec=train_time_sec,
        )
        result.update({
            "warning_count": self.drift_detector.warning_count,
            "drift_count": self.drift_detector.drift_count,
            "warning_positions": self.drift_detector.warning_positions,
            "drift_positions": self.drift_detector.drift_positions,
            "index_convention": "0-based",
            "reset_on_drift": getattr(self.drift_detector, "reset_on_drift", False),
        })

        return result

class ActiveLearningStrategy:
    """
    Uncertainty-based active learning component.

    Separates CapyMOA ``predict_proba() == None`` abstentions from genuine
    margin uncertainty rather than silently conflating ``None`` with ``uncertainty=1.0``.
    """
    def __init__(
        self,
        label_budget: int,
        uncertainty_threshold: float = 0.5,
        warmup_instances: int = 100,
        random_seed: int = 42,
        query_on_abstention: bool = False,
        adaptive_threshold: bool = False,
        threshold_step: float = 0.01,
        min_threshold: float = 0.01,
        max_threshold: float = 0.99,
    ):
        self.label_budget = label_budget
        self.labels_queried = 0
        self.instances_seen = 0
        self.uncertainty_threshold = uncertainty_threshold
        self.current_threshold = uncertainty_threshold if uncertainty_threshold is not None else 0.5
        self.warmup_instances = warmup_instances
        self.random_seed = random_seed
        self.query_on_abstention = query_on_abstention
        self.adaptive_threshold = adaptive_threshold
        self.threshold_step = threshold_step
        self.min_threshold = min_threshold
        self.max_threshold = max_threshold

        self.abstentions_seen_post_warmup = 0
        self.skipped_abstentions = 0
        self.queries_by_reason = {
            "warmup": 0,
            "margin_uncertainty": 0,
            "abstention": 0,
            "random": 0,
        }
        self.query_log: List[tuple[int, str]] = []

    def should_query(self, learner, instance) -> bool:
        stream_idx = self.instances_seen
        self.instances_seen += 1

        if self.labels_queried >= self.label_budget:
            return False

        # Deterministic warm-up phase: unconditionally query to mitigate cold-start traps
        if self.instances_seen <= self.warmup_instances:
            self.labels_queried += 1
            self.queries_by_reason["warmup"] += 1
            self.query_log.append((stream_idx, "warmup"))
            return True

        proba = learner.predict_proba(instance) if hasattr(learner, "predict_proba") else None
        if proba is None or len(proba) == 0 or not np.all(np.isfinite(proba)):
            self.abstentions_seen_post_warmup += 1
            if not self.query_on_abstention:
                self.skipped_abstentions += 1
                return False
            self.labels_queried += 1
            self.queries_by_reason["abstention"] += 1
            self.query_log.append((stream_idx, "abstention"))
            return True

        if len(proba) >= 2:
            sorted_proba = sorted((float(p) for p in proba), reverse=True)
            margin = sorted_proba[0] - sorted_proba[1]
            uncertainty = 1.0 - margin
        else:
            uncertainty = 1.0 - float(proba[0])

        threshold = self.current_threshold if self.adaptive_threshold else self.uncertainty_threshold
        if threshold is not None and uncertainty < threshold:
            if self.adaptive_threshold:
                self.current_threshold = max(
                    self.min_threshold,
                    self.current_threshold * (1.0 - self.threshold_step),
                )
            return False

        if self.adaptive_threshold:
            self.current_threshold = min(
                self.max_threshold,
                self.current_threshold * (1.0 + self.threshold_step),
            )
        self.labels_queried += 1
        self.queries_by_reason["margin_uncertainty"] += 1
        self.query_log.append((stream_idx, "margin_uncertainty"))
        return True


class RandomQueryStrategy:
    """
    Matched-budget uniform random querying baseline for Active Learning.

    Queries the identical deterministic ``warmup_instances`` prefix and selects the
    exact remaining ``label_budget - warmup_instances`` post-warm-up indices uniformly
    at random without replacement across ``stream_length``.
    """
    def __init__(
        self,
        label_budget: int,
        stream_length: int,
        warmup_instances: int = 50,
        random_seed: int = 42,
    ):
        self.label_budget = label_budget
        self.stream_length = stream_length
        self.warmup_instances = warmup_instances
        self.random_seed = random_seed
        self.labels_queried = 0
        self.instances_seen = 0
        self.abstentions_seen_post_warmup = 0
        self.skipped_abstentions = 0
        self.queries_by_reason = {
            "warmup": 0,
            "margin_uncertainty": 0,
            "abstention": 0,
            "random": 0,
        }
        self.query_log: List[tuple[int, str]] = []

        warmup_used = min(warmup_instances, label_budget, stream_length)
        remaining_budget = max(0, min(label_budget, stream_length) - warmup_used)
        post_pool = list(range(warmup_used, stream_length))
        rng = stdlib_random.Random(random_seed)
        self._selected_post_indices = set(rng.sample(post_pool, min(remaining_budget, len(post_pool))))

    def should_query(self, learner, instance) -> bool:
        stream_idx = self.instances_seen
        self.instances_seen += 1

        if self.labels_queried >= self.label_budget:
            return False

        if self.instances_seen <= self.warmup_instances:
            self.labels_queried += 1
            self.queries_by_reason["warmup"] += 1
            self.query_log.append((stream_idx, "warmup"))
            return True

        if stream_idx in self._selected_post_indices:
            self.labels_queried += 1
            self.queries_by_reason["random"] += 1
            self.query_log.append((stream_idx, "random"))
            return True

        return False


class PrequentialActiveLearningEvaluator:
    """
    Evaluator that queries labels using an ActiveLearningStrategy or RandomQueryStrategy before training.
    """
    def __init__(
        self,
        active_learning_strategy: Any,
        window_size: int = 1000,
        max_instances: int = None,
        abstention_policy: str = "incorrect",
    ):
        self.active_learning = active_learning_strategy
        self.window_size = window_size
        self.max_instances = max_instances
        self.abstention_policy = abstention_policy

    def evaluate(self, stream, learner) -> Dict[str, Any]:
        evaluated_count = 0
        y_true_list: List[int] = []
        y_pred_raw_list: List[Optional[int]] = []

        window_correct = 0
        window_count = 0
        windowed_accuracies: List[float] = []
        predict_time_sec = 0.0
        train_time_sec = 0.0
        query_decision_time_sec = 0.0

        start_time = time.perf_counter()

        while stream.has_more_instances():
            if self.max_instances is not None and evaluated_count >= self.max_instances:
                break

            inst = stream.next_instance()

            # 1. Predict BEFORE training
            t_p0 = time.perf_counter()
            pred = learner.predict(inst)
            predict_time_sec += time.perf_counter() - t_p0
            true_label = int(inst.y_index)
            raw_pred = None if pred is None else int(pred)

            # 2. Evaluate prediction
            if raw_pred is not None and raw_pred == true_label:
                window_correct += 1

            y_true_list.append(true_label)
            y_pred_raw_list.append(raw_pred)

            # 3. Active Learning Query Decision
            t_q0 = time.perf_counter()
            do_query = self.active_learning.should_query(learner, inst)
            query_decision_time_sec += time.perf_counter() - t_q0
            if do_query:
                # 4. Train ONLY if queried
                t_t0 = time.perf_counter()
                learner.train(inst)
                train_time_sec += time.perf_counter() - t_t0

            window_count += 1
            evaluated_count += 1

            if window_count == self.window_size:
                windowed_accuracies.append(window_correct / window_count)
                window_correct = 0
                window_count = 0

        elapsed_time = time.perf_counter() - start_time

        if window_count > 0:
            windowed_accuracies.append(window_correct / window_count)

        query_rate = self.active_learning.labels_queried / evaluated_count if evaluated_count > 0 else 0.0

        result = _finalize_prequential_metrics(
            y_true_list,
            y_pred_raw_list,
            windowed_accuracies,
            elapsed_time,
            self.abstention_policy,
            timing_boundary=(
                "Per-stream wall-clock (perf_counter): next_instance + predict + "
                "evaluate + al_should_query + conditional_train; "
                "excludes stream loading, learner init, and file I/O."
            ),
            predict_time_sec=predict_time_sec,
            train_time_sec=train_time_sec,
            extra_timing={"query_decision_time_sec": query_decision_time_sec},
        )
        result.update({
            "total_stream_instances": evaluated_count,
            "queried_instances": self.active_learning.labels_queried,
            "query_rate": query_rate,
            "label_budget_used": self.active_learning.labels_queried,
            "remaining_label_budget": self.active_learning.label_budget - self.active_learning.labels_queried,
            "queries_by_reason": dict(getattr(self.active_learning, "queries_by_reason", {})),
            "skipped_abstentions": getattr(self.active_learning, "skipped_abstentions", 0),
            "abstentions_seen_post_warmup": getattr(self.active_learning, "abstentions_seen_post_warmup", 0),
        })

        return result

def main(output_dir: str = os.path.join("outputs", "verified_v2")):
    """
    Main entry point for the CapyMOA Online Streaming Evaluation Pipeline.
    Runs strictly the Active Learning experiment.
    """
    print("=== Module 10: CapyMOA Online Streaming Engine (Active Learning) ===")
    
    import json
    import numpy as np
    import pandas as pd
    import os
    from capymoa.classifier import HoeffdingTree, AdaptiveRandomForestClassifier, OnlineBagging

    # HANDOFF_DIR must be set as an environment variable pointing to the directory
    # that contains: cleaned_dataset.csv, feature_schema (1).json, test_indices (2).npy
    handoff_dir = os.environ.get("HANDOFF_DIR")
    if not handoff_dir:
        raise EnvironmentError(
            "\n\nHANDOFF_DIR environment variable is not set.\n"
            "Set it to the directory containing the three frozen offline artefacts:\n"
            "  - cleaned_dataset.csv\n"
            "  - feature_schema (1).json\n"
            "  - test_indices (2).npy\n\n"
            "Example (bash):\n"
            "  export HANDOFF_DIR=\"/path/to/offline-artefacts\"\n"
        )
    
    print("Loading authoritative offline artifacts...")
    with open(os.path.join(handoff_dir, "feature_schema (1).json"), "r") as f:
        schema = json.load(f)
    feature_list = schema["features"]
    
    test_indices = np.load(os.path.join(handoff_dir, "test_indices (2).npy"))
    
    df_all = pd.read_csv(os.path.join(handoff_dir, "cleaned_dataset.csv"))
    df_test = df_all.iloc[test_indices].copy()
    
    print(f"Loaded testing partition: {len(df_test)} instances.")
    
    print("Initializing OnlineStreamAdapter...")
    adapter = OnlineStreamAdapter(feature_list=feature_list, preprocessor=None)
    stream = adapter.create_stream(df_test, dataset_name="CIC_MalMem_Online_Test_Stream")
    
    os.makedirs(output_dir, exist_ok=True)
    
    print("Running Online Streaming Benchmarks with ACTIVE LEARNING...")
    al_results = {}
    capy_schema = stream.get_schema()
    
    learners = {
        "HoeffdingTree": lambda: HoeffdingTree(schema=capy_schema),
        "AdaptiveRandomForest": lambda: AdaptiveRandomForestClassifier(
            schema=capy_schema, ensemble_size=10, random_seed=42
        ),
        "OnlineBagging": lambda: OnlineBagging(
            schema=capy_schema, ensemble_size=15, number_of_jobs=1, random_seed=42
        )
    }
    
    # Active Learning Configuration
    label_budget = 2000
    uncertainty_threshold = 0.5
    warmup_instances = 100
    random_seed = 42

    for name, learner_factory in learners.items():
        print(f"  Evaluating {name} with Active Learning...")
        stream.restart()
        learner = learner_factory()
        
        # Instantiate Active Learning Strategy
        al_strategy = ActiveLearningStrategy(
            label_budget=label_budget, 
            uncertainty_threshold=uncertainty_threshold, 
            warmup_instances=warmup_instances,
            random_seed=random_seed
        )
        
        evaluator = PrequentialActiveLearningEvaluator(
            active_learning_strategy=al_strategy,
            window_size=1000
        )
        
        res = evaluator.evaluate(stream, learner)
        res["learner_name"] = name
        
        # Inject configuration and budget info
        res["active_learning_configuration"] = {
            "label_budget": label_budget,
            "uncertainty_threshold": uncertainty_threshold,
            "warmup_instances": warmup_instances,
            "random_seed": random_seed
        }
        
        al_results[name] = res

    al_out_file = os.path.join(output_dir, "online_streaming_active_learning_results.json")
    with open(al_out_file, "w") as f:
        json.dump(al_results, f, indent=2)
        
    print(f"Active Learning execution complete. Results saved to {al_out_file}")

if __name__ == "__main__":
    main()

