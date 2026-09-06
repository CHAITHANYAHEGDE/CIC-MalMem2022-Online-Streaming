# CIC-MalMem-2022 Online Streaming Malware Detection

## Project Purpose
This repository implements an online/streaming binary malware detection pipeline using CapyMOA. It is based on the CIC-MalMem-2022 dataset and evaluates continuous learning techniques for malware detection.

## Online Pipeline and External Dependency
This online repository intentionally does **not** contain the raw dataset or offline model artifacts. It depends entirely on a frozen offline handoff which provides:
* `cleaned_dataset.csv`
* `feature_schema (1).json`
* `test_indices (2).npy`

The online adapter extracts the predefined offline test partition using `test_indices (2).npy`. Features are consumed in the exact ordered schema defined in `feature_schema (1).json`. The online adapter does not fit any new offline preprocessing or alter the raw data before passing it to the learners.

## Evaluation Methodology
The evaluation relies on the **prequential evaluation** (Interleaved Test-Then-Train) methodology. 
* **Exact sequence:** Predict -> Evaluate -> Train.
* **Stream Ordering:** The test partition is presented in a fixed randomized order (using random seed 42) to simulate a stream. **Note:** This is *not* a chronological or temporal stream, as the dataset does not preserve time-series metadata. It is a category-aware/group-separated offline test partition evaluated sequentially.

## Online Learners
The pipeline evaluates three streaming classifiers:
1. **Hoeffding Tree** 
2. **Adaptive Random Forest**
3. **Online Bagging**

## Advanced Streaming Techniques

### Experience Replay
We implement a reservoir-based replay buffer. Replay is performed periodically during the online stream to allow models to revisit past instances incrementally.

### Concept-Drift Detection
The pipeline utilizes **ADWIN** (Adaptive Windowing) to monitor the prediction-error stream of the models. *(Note: Detected changes indicate statistical shifts in the simulated randomized stream order, and do not constitute proof of real-world chronological malware concept drift).*

### Active Learning
We implement an Active Learning strategy using margin-based uncertainty for label querying. 
* **Configuration:** Deterministic 100-instance warm-up. The label budget and uncertainty threshold are fully configurable.
*(Note: Active learning fundamentally limits the number of labels the model receives compared to fully supervised prequential learning. The evaluation setups are not directly equivalent, and one should not claim that active learning structurally improves accuracy over a fully supervised baseline in identical settings without accounting for this constrained budget).*

## Result Files
The complete numerical results from the online experiments are provided in the `outputs/` directory as self-contained JSON artifacts:
* `outputs/online_streaming_results.json`
* `outputs/online_streaming_replay_results.json`
* `outputs/online_streaming_drift_results.json`
* `outputs/online_streaming_active_learning_results.json`

## Environment and Reproducibility
The online pipeline was implemented and validated using the following environment inside a standard `.venv` virtual environment:
* **Python:** 3.11.x
* **CapyMOA:** 0.13.0
* **Java/OpenJDK:** 21
