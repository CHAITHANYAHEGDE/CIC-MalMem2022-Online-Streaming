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
import config
os.environ['JAVA_HOME'] = config.JAVA_HOME

import time
import numpy as np
import capymoa
from capymoa.stream import NumpyStream
from capymoa.classifier import HoeffdingTree, AdaptiveRandomForestClassifier, OnlineBagging
import random as stdlib_random
import pandas as pd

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

import time
from typing import Dict, Any, List

class PrequentialEvaluator:
    """
    Custom Prequential Evaluation Engine.
    Guarantees strict Predict-then-Train ordering.
    """
    def __init__(self, window_size: int = 1000, max_instances: int = None, store_predictions: bool = False):
        self.window_size = window_size
        self.max_instances = max_instances
        self.store_predictions = store_predictions

    def evaluate(self, stream, learner) -> Dict[str, Any]:
        evaluated_count = 0
        correct_predictions = 0
        
        predictions = []
        ground_truths = []
        
        window_correct = 0
        window_count = 0
        windowed_accuracies = []
        
        start_time = time.time()
        
        while stream.has_more_instances():
            if self.max_instances is not None and evaluated_count >= self.max_instances:
                break
                
            inst = stream.next_instance()
            
            # 1. Predict BEFORE training
            pred = learner.predict(inst)
            
            # 2. Compare and record
            is_correct = (pred == inst.y_index)
            if is_correct:
                correct_predictions += 1
                window_correct += 1
                
            if self.store_predictions:
                predictions.append(pred)
                ground_truths.append(inst.y_index)
            
            window_count += 1
            evaluated_count += 1
            
            if window_count == self.window_size:
                windowed_accuracies.append(window_correct / window_count)
                window_correct = 0
                window_count = 0
                
            # 3. Train AFTER prediction
            learner.train(inst)
            
        elapsed_time = time.time() - start_time
        
        # Handle partial last window
        if window_count > 0:
            windowed_accuracies.append(window_correct / window_count)
            
        accuracy = correct_predictions / evaluated_count if evaluated_count > 0 else 0.0
        throughput = evaluated_count / elapsed_time if elapsed_time > 0 else 0.0
        
        result = {
            "evaluated_instances": evaluated_count,
            "correct_predictions": correct_predictions,
            "accuracy": accuracy,
            "windowed_accuracies": windowed_accuracies,
            "prediction_count": len(predictions) if self.store_predictions else evaluated_count,
            "ground_truth_count": len(ground_truths) if self.store_predictions else evaluated_count,
            "elapsed_time": elapsed_time,
            "throughput_instances_per_sec": throughput
        }
        
        if self.store_predictions:
            result["predictions"] = predictions
            result["ground_truths"] = ground_truths
            
        return result

class OnlineLearnerBenchmarkEngine:
    """
    Evaluates CapyMOA online classifiers through the PrequentialEvaluator.
    Guarantees isolation by restarting the stream and using fresh learner instances.
    """
    def __init__(self, window_size: int = 1000, max_instances: int = None, store_predictions: bool = False, random_seed: int = 42):
        self.window_size = window_size
        self.max_instances = max_instances
        self.store_predictions = store_predictions
        self.random_seed = random_seed

    def run_benchmark(self, stream) -> Dict[str, Dict[str, Any]]:
        """
        Evaluates HoeffdingTree, AdaptiveRandomForest, and OnlineBagging on the given stream.
        """
        results = {}
        schema = stream.get_schema()
        
        # Strict factory definitions for fresh instantiation and isolation
        learners = {
            "HoeffdingTree": lambda: HoeffdingTree(schema=schema),
            "AdaptiveRandomForest": lambda: AdaptiveRandomForestClassifier(
                schema=schema, 
                ensemble_size=10, 
                random_seed=self.random_seed
            ),
            "OnlineBagging": lambda: OnlineBagging(
                schema=schema, 
                ensemble_size=15, 
                number_of_jobs=1, 
                random_seed=self.random_seed
            )
        }
        
        for name, learner_factory in learners.items():
            # 1. Guarantee a fresh/restarted stream from the very beginning
            stream.restart()
            
            # 2. Guarantee a fresh learner instance
            learner = learner_factory()
            
            # 3. Instantiate the evaluator
            evaluator = PrequentialEvaluator(
                window_size=self.window_size,
                max_instances=self.max_instances,
                store_predictions=self.store_predictions
            )
            
            # 4. Evaluate using strictly predict-before-train
            res = evaluator.evaluate(stream, learner)
            res["learner_name"] = name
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
    def __init__(self, replay_buffer: ExperienceReplay, replay_interval: int = 10, window_size: int = 1000, max_instances: int = None, store_predictions: bool = False):
        self.replay_buffer = replay_buffer
        self.replay_interval = replay_interval
        self.window_size = window_size
        self.max_instances = max_instances
        self.store_predictions = store_predictions

    def evaluate(self, stream, learner) -> Dict[str, Any]:
        evaluated_count = 0
        correct_predictions = 0
        
        predictions = []
        ground_truths = []
        
        window_correct = 0
        window_count = 0
        windowed_accuracies = []
        
        replay_updates_performed = 0
        replay_instances_trained = 0
        
        start_time = time.time()
        
        while stream.has_more_instances():
            if self.max_instances is not None and evaluated_count >= self.max_instances:
                break
                
            inst = stream.next_instance()
            
            # 1. Predict BEFORE training on current instance
            pred = learner.predict(inst)
            
            # 2. Evaluate prediction
            is_correct = (pred == inst.y_index)
            if is_correct:
                correct_predictions += 1
                window_correct += 1
                
            if self.store_predictions:
                predictions.append(pred)
                ground_truths.append(inst.y_index)
            
            window_count += 1
            evaluated_count += 1
            
            if window_count == self.window_size:
                windowed_accuracies.append(window_correct / window_count)
                window_correct = 0
                window_count = 0
                
            # 3. Train on current instance
            learner.train(inst)
            
            # 4. Add current instance to replay buffer
            self.replay_buffer.add(inst)
            
            # 5. Periodically sample and train on historical instances
            if evaluated_count % self.replay_interval == 0:
                sampled = self.replay_buffer.sample()
                if sampled:
                    replay_updates_performed += 1
                    replay_instances_trained += len(sampled)
                    for past_inst in sampled:
                        learner.train(past_inst)
            
        elapsed_time = time.time() - start_time
        
        # Handle partial last window
        if window_count > 0:
            windowed_accuracies.append(window_correct / window_count)
            
        accuracy = correct_predictions / evaluated_count if evaluated_count > 0 else 0.0
        throughput = evaluated_count / elapsed_time if elapsed_time > 0 else 0.0
        
        result = {
            "evaluated_instances": evaluated_count,
            "correct_predictions": correct_predictions,
            "accuracy": accuracy,
            "windowed_accuracies": windowed_accuracies,
            "prediction_count": len(predictions) if self.store_predictions else evaluated_count,
            "ground_truth_count": len(ground_truths) if self.store_predictions else evaluated_count,
            "elapsed_time": elapsed_time,
            "throughput_instances_per_sec": throughput,
            "replay_updates_performed": replay_updates_performed,
            "replay_instances_trained": replay_instances_trained
        }
        
        if self.store_predictions:
            result["predictions"] = predictions
            result["ground_truths"] = ground_truths
            
        return result

class ConceptDriftDetector:
    """
    Wrapper for CapyMOA drift detectors to track drift/warning counts and positions.
    """
    def __init__(self, detector):
        self.detector = detector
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
            if hasattr(self.detector, 'reset'):
                self.detector.reset()

class PrequentialDriftEvaluator:
    """
    Evaluator that passes prediction errors to a ConceptDriftDetector before training the learner.
    """
    def __init__(self, drift_detector: ConceptDriftDetector, window_size: int = 1000, max_instances: int = None):
        self.drift_detector = drift_detector
        self.window_size = window_size
        self.max_instances = max_instances

    def evaluate(self, stream, learner) -> Dict[str, Any]:
        evaluated_count = 0
        correct_predictions = 0
        
        window_correct = 0
        window_count = 0
        windowed_accuracies = []
        
        start_time = time.time()
        
        while stream.has_more_instances():
            if self.max_instances is not None and evaluated_count >= self.max_instances:
                break
                
            inst = stream.next_instance()
            
            # 1. Predict BEFORE training
            pred = learner.predict(inst)
            
            # 2. Evaluate prediction
            is_correct = (pred == inst.y_index)
            if is_correct:
                correct_predictions += 1
                window_correct += 1
                
            # Error is 0.0 if correct, 1.0 if wrong (standard for ADWIN tracking error rate)
            error = 0.0 if is_correct else 1.0
            
            # 3. Drift Detection (after evaluation, before training)
            # Evaluated count here is the index (0-based) for the stream position
            self.drift_detector.update(error, evaluated_count)
            
            # 4. Train AFTER prediction and drift detection
            learner.train(inst)
            
            window_count += 1
            evaluated_count += 1
            
            if window_count == self.window_size:
                windowed_accuracies.append(window_correct / window_count)
                window_correct = 0
                window_count = 0
                
        elapsed_time = time.time() - start_time
        
        # Handle partial last window
        if window_count > 0:
            windowed_accuracies.append(window_correct / window_count)
            
        accuracy = correct_predictions / evaluated_count if evaluated_count > 0 else 0.0
        throughput = evaluated_count / elapsed_time if elapsed_time > 0 else 0.0
        
        result = {
            "evaluated_instances": evaluated_count,
            "correct_predictions": correct_predictions,
            "accuracy": accuracy,
            "windowed_accuracies": windowed_accuracies,
            "elapsed_time": elapsed_time,
            "throughput_instances_per_sec": throughput,
            "warning_count": self.drift_detector.warning_count,
            "drift_count": self.drift_detector.drift_count,
            "warning_positions": self.drift_detector.warning_positions,
            "drift_positions": self.drift_detector.drift_positions
        }
        
        return result

class ActiveLearningStrategy:
    """
    Uncertainty-based active learning component.
    Decides whether to query the label of an instance based on prediction uncertainty.
    """
    def __init__(self, label_budget: int, uncertainty_threshold: float = None, warmup_instances: int = 100, random_seed: int = 42):
        self.label_budget = label_budget
        self.labels_queried = 0
        self.instances_seen = 0
        self.uncertainty_threshold = uncertainty_threshold
        self.warmup_instances = warmup_instances
        self.rng = stdlib_random.Random(random_seed)

    def should_query(self, learner, instance) -> bool:
        self.instances_seen += 1
        
        if self.labels_queried >= self.label_budget:
            return False
            
        # Deterministic warm-up phase: unconditionally query to mitigate cold-start traps
        if self.instances_seen <= self.warmup_instances:
            self.labels_queried += 1
            return True
            
        # Estimate uncertainty using prediction probabilities if available
        uncertainty = 1.0 # Default to max uncertainty if unknown
        if hasattr(learner, 'predict_proba'):
            proba = learner.predict_proba(instance)
            if proba is not None and len(proba) > 0:
                # Calculate margin-based uncertainty: 1.0 - (top1_prob - top2_prob)
                if len(proba) >= 2:
                    sorted_proba = sorted(proba, reverse=True)
                    margin = sorted_proba[0] - sorted_proba[1]
                    uncertainty = 1.0 - margin
                else:
                    uncertainty = 1.0 - proba[0]
                    
        if self.uncertainty_threshold is not None:
            if uncertainty < self.uncertainty_threshold:
                return False
                
        self.labels_queried += 1
        return True

class PrequentialActiveLearningEvaluator:
    """
    Evaluator that queries labels using an ActiveLearningStrategy before training.
    """
    def __init__(self, active_learning_strategy: ActiveLearningStrategy, window_size: int = 1000, max_instances: int = None):
        self.active_learning = active_learning_strategy
        self.window_size = window_size
        self.max_instances = max_instances

    def evaluate(self, stream, learner) -> Dict[str, Any]:
        evaluated_count = 0
        correct_predictions = 0
        
        window_correct = 0
        window_count = 0
        windowed_accuracies = []
        
        start_time = time.time()
        
        while stream.has_more_instances():
            if self.max_instances is not None and evaluated_count >= self.max_instances:
                break
                
            inst = stream.next_instance()
            
            # 1. Predict BEFORE training
            pred = learner.predict(inst)
            
            # 2. Evaluate prediction
            if pred == inst.y_index:
                correct_predictions += 1
                window_correct += 1
                
            # 3. Active Learning Query Decision
            if self.active_learning.should_query(learner, inst):
                # 4. Train ONLY if queried
                learner.train(inst)
            
            window_count += 1
            evaluated_count += 1
            
            if window_count == self.window_size:
                windowed_accuracies.append(window_correct / window_count)
                window_correct = 0
                window_count = 0
                
        elapsed_time = time.time() - start_time
        
        if window_count > 0:
            windowed_accuracies.append(window_correct / window_count)
            
        accuracy = correct_predictions / evaluated_count if evaluated_count > 0 else 0.0
        throughput = evaluated_count / elapsed_time if elapsed_time > 0 else 0.0
        query_rate = self.active_learning.labels_queried / evaluated_count if evaluated_count > 0 else 0.0
        
        result = {
            "total_stream_instances": evaluated_count,
            "evaluated_instances": evaluated_count,
            "correct_predictions": correct_predictions,
            "accuracy": accuracy,
            "windowed_accuracies": windowed_accuracies,
            "queried_instances": self.active_learning.labels_queried,
            "query_rate": query_rate,
            "label_budget_used": self.active_learning.labels_queried,
            "remaining_label_budget": self.active_learning.label_budget - self.active_learning.labels_queried,
            "elapsed_time": elapsed_time,
            "throughput_instances_per_sec": throughput
        }
        
        return result

def main():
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
    
    output_dir = "outputs"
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

