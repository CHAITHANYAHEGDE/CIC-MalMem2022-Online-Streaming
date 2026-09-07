# CIC-MalMem-2022 Online Streaming Malware Detection

> **Part of the CIC-MalMem-2022 Binary Malware Detection Research Project.**  
> This repository contains the **online/incremental learning component** only.  
> The offline preprocessing, feature selection, and SVM/LightGBM baseline models  
> are maintained in a separate offline pipeline repository.

---

## Overview

This repository implements and evaluates online/incremental malware detection techniques
on the CIC-MalMem-2022 volatile memory dataset using the [CapyMOA](https://capymoa.org)
streaming machine-learning framework.

The online pipeline consumes **frozen offline artefacts** — it does not retrain the
offline model or modify the dataset. All experiments run against a fixed, reproducible
test stream derived from the offline test partition.

**Authoritative configuration:**

| Parameter | Value |
|---|---|
| Features | **29 selected features** (exact order from `feature_schema (1).json`) |
| Full dataset | **58,062 cleaned instances** |
| Test stream | **9,955 instances** (frozen offline test partition) |
| Stream order | Fixed randomised — **seed 42** |
| Prequential semantics | Strict instance-level: *predict → evaluate → train* |
| CapyMOA version | **0.13.0** |
| Python | **3.11.15** |

> **Important:** The test stream is presented in a **fixed randomised order**, not a
> chronological or temporal sequence. The dataset does not carry time-series metadata.

---

## Research Objective

This component investigates the following online/incremental learning questions on the
CIC-MalMem-2022 malware classification task:

- **Incremental classification** — can streaming learners maintain high accuracy when
  processing one instance at a time without access to the full dataset?
- **Prequential evaluation** — test-before-train measurement that prevents the current
  instance's label from influencing its prediction.
- **Ensemble learning** — comparing single-tree vs. ensemble methods under streaming
  constraints.
- **Experience Replay** — reservoir-sampled historical instances used to augment
  per-instance training updates.
- **Concept drift detection** — monitoring the prediction-error stream with ADWIN.
- **Active Learning** — exploring reduced label-querying strategies under a fixed
  label budget.
- **Parallel ensemble investigation** — studying native per-instance parallelisation
  for applicable CapyMOA classifiers.
- **Throughput measurement** — instances processed per second for each configuration.

---

## Pipeline Architecture

```
Frozen offline artefacts
  (cleaned_dataset.csv, feature_schema (1).json, test_indices (2).npy)
          ↓
  29-feature schema enforcement
          ↓
  Frozen test partition (9,955 rows via test_indices)
          ↓
  OnlineStreamAdapter  ──►  NumpyStream
          ↓
  Prequential Evaluator  (predict → evaluate → train)
          ↓
  Online learners / experimental configurations
          ↓
  JSON result artefacts (outputs/)
          ↓
  Executed research notebook
```

> **Note:** The online CapyMOA tree/ensemble experiments do not load the offline SVM `preprocessor.joblib`. The online learners operate directly on the frozen 29-feature stream; the offline `StandardScaler` belongs to the separate offline SVM pipeline.

---

## Implemented Components

| # | Component | Description |
|---|---|---|
| 1 | **`OnlineStreamAdapter`** | Converts the offline test partition into a `NumpyStream`. Enforces exact 29-feature ordering, excludes metadata columns, and applies the offline label mapping (Benign=0, Malware=1) without re-fitting any preprocessor. |
| 2 | **`PrequentialEvaluator`** | Strict *predict → evaluate → train* loop. Tracks cumulative accuracy, windowed accuracy (w=1,000), throughput, and elapsed time. |
| 3 | **Hoeffding Tree** | Single-tree incremental learner. Serves as the single-model baseline. |
| 4 | **Adaptive Random Forest** | Ensemble of Hoeffding Trees with drift-aware background learners. Native per-instance parallelisation available via `number_of_jobs`. |
| 5 | **Online Bagging** | Oza & Russell incremental bagging using Poisson(1) weight simulation. Sequential (1-core) instance-level evaluation. |
| 6 | **Leveraging Bagging** | ADWIN-enhanced bagging variant with leveraging weights. Sequential (1-core) instance-level evaluation. |
| 7 | **`ExperienceReplay`** | Reservoir-sampling buffer (capacity configurable). Periodically re-trains the learner on a random sample of historical instances between stream updates. |
| 8 | **`PrequentialDriftEvaluator`** (ADWIN) | Passes per-instance prediction errors (0/1) to an ADWIN detector. Records detection positions in the prediction-error stream. |
| 9 | **`ActiveLearningStrategy`** | Margin-based uncertainty querying with deterministic warm-up. Label access is restricted by a fixed budget; training occurs only for queried instances. |
| 10 | **ARF 4-core (native parallel)** | `AdaptiveRandomForestClassifier` with `number_of_jobs=4`. Natively parallelises tree updates per instance without changing prequential semantics. |

---

## Experimental Results

All results were generated on the **9,955-instance frozen test stream** using the
**29-feature schema**, **seed 42**, and strict instance-level prequential evaluation.

### Baseline Learner Benchmark

| Learner | Evaluated | Correct | Accuracy | Throughput (inst/s) |
|---|---|---|---|---|
| AdaptiveRandomForest | 9,955 | 9,916 | **99.61%** | 10,106 |
| OnlineBagging | 9,955 | 9,908 | **99.53%** | 15,833 |
| HoeffdingTree | 9,955 | 4,726 | **47.47%** | 32,241 |

> HoeffdingTree accuracy reflects its learning curve on a randomised stream.
> Window 1 accuracy (first 1,000 instances) is ~1.9%; it climbs to ~52% by window 10.

### Experience Replay

Configuration: buffer=500, replay batch=5, replay interval=10, seed=42.

| Learner | Baseline Acc | Replay Acc | Δ (pp) | Replay Updates |
|---|---|---|---|---|
| HoeffdingTree | 47.47% | 49.59% | +2.12 | 995 |
| AdaptiveRandomForest | 99.61% | 99.72% | +0.11 | 995 |
| OnlineBagging | 99.53% | 99.53% | 0.00 | 995 |

> **Note:** Online Bagging achieved the same final accuracy in the baseline and replay runs (99.53%), although their window trajectories differ; this equality is reported descriptively and is not interpreted as evidence that replay has no effect.

> Observed differences are descriptive. No statistical significance testing was performed.

### Concept Drift Detection (ADWIN)

Configuration: ADWIN delta=0.002, monitoring prediction-error stream.

| Learner | Accuracy | Drift Detections | Drift Position(s) |
|---|---|---|---|
| HoeffdingTree | 47.47% | 1 | [127] |
| AdaptiveRandomForest | 99.61% | 0 | — |
| OnlineBagging | 99.53% | 0 | — |

> ADWIN detected a change in HoeffdingTree's **prediction-error stream** at instance 127.
> This reflects the learner's internal warm-up phase on a randomised stream and does
> **not** constitute evidence of real-world malware concept drift.

### Active Learning

Configuration: label budget=2,000, uncertainty threshold=0.5, warm-up=100 instances, seed=42.

| Learner | AL Accuracy | Labels Queried | Query Rate |
|---|---|---|---|
| HoeffdingTree | 85.85% | 1,400 | 14.06% |
| AdaptiveRandomForest | 99.03% | 108 | 1.08% |
| OnlineBagging | 98.98% | 119 | 1.20% |

> **Note:** The substantially higher accuracy observed for Hoeffding Tree under active learning is an unexpected result. A plausible explanation is reduced exposure to less informative instances after the warm-up period, but the present experiments do not isolate this mechanism through a controlled training-volume ablation. Therefore, no causal improvement claim is made.

> These results measure **label-query behaviour** under the specified warm-up and
> uncertainty policy. Because label access is deliberately restricted, these results
> are **not** a directly controlled comparison against the fully supervised baseline.

### Parallel Ensemble Configurations

| Learner | Cores | Ensemble Size | Evaluated | Correct | Accuracy | Throughput (inst/s) |
|---|---|---|---|---|---|---|
| LeveragingBagging | 1 | 15 | 9,955 | 9,915 | **99.60%** | 8,588 |
| AdaptiveRandomForest | 4 | 15 | 9,955 | 9,916 | **99.61%** | 9,906 |

> Note: Configuration differences (learner type, ensemble size) exist across baseline and
> parallel experiments. Throughput differences should not be attributed solely to
> parallelisation.

---

## Methodological Limitation: Parallel OB/LB

CapyMOA 0.13.0 does **not** natively support per-instance parallelisation for
`OnlineBagging` and `LeveragingBagging`. Requesting `number_of_jobs > 1` routes
these models through internal MiniBatch implementations (`OzaBagMB`,
`LeveragingBagMB`), which require a `minibatch_size` parameter.

**Why this matters:** A `minibatch_size=50` configuration means the model's weights
remain frozen for 50-instance blocks. This fundamentally changes the prequential
update semantics from the strict 1-by-1 protocol used in all other experiments.
Block-update results therefore cannot be fairly compared against the strict
instance-level baselines.

**Decisions made:**

| Configuration | Status | Reason |
|---|---|---|
| LB 1-core, instance-level | ✅ Completed | Compatible with strict prequential semantics |
| ARF 4-core, instance-level | ✅ Completed | Native per-instance parallel supported |
| OB 4-core, `minibatch_size=50` | ⛔ Not performed | Block-update semantics differ from baseline |
| LB 4-core, `minibatch_size=50` | ⛔ Not performed | Block-update semantics differ from baseline |

This is a deliberate methodological decision to preserve comparability, not a gap in
the implementation.

---

## Results Integrity

> All reported online results in this repository were generated using the current
> **29-feature methodology**. Legacy 14-feature experimental results are not reused
> as current results.

The previous 14-feature configuration was used only as a methodological coverage
checklist to ensure no important experimental category was accidentally omitted
from the current pipeline design.

---

## Repository Structure

```
.
├── 10_capymoa_streaming.py             # Core streaming pipeline (all evaluators & learners)
├── 11_concept_drift_detection.py       # Standalone ADWIN/DDM drift-detection utilities
├── config.py                           # Project configuration (JAVA_HOME, seed, paths)
├── requirements.txt                    # Python package dependencies
├── README.md                           # This file
├── CIC_MalMem2022_Online_Streaming_Full.ipynb   # Executed research notebook
└── outputs/
    ├── online_streaming_results.json                    # Baseline benchmark results
    ├── online_streaming_replay_results.json             # Experience Replay results
    ├── online_streaming_drift_results.json              # ADWIN drift detection results
    ├── online_streaming_active_learning_results.json    # Active Learning results
    └── online_streaming_parallel_ensembles_results.json # Parallel ensemble results
```

---

## External Artefacts (Not in Repository)

The online pipeline consumes three **frozen offline artefacts** that are not tracked in
this repository (large files owned by the offline pipeline):

| File | Description |
|---|---|
| `cleaned_dataset.csv` | 58,062-row cleaned dataset with all features and class labels |
| `feature_schema (1).json` | Exact ordered list of 29 selected features + metadata |
| `test_indices (2).npy` | Row indices defining the frozen 9,955-instance test partition |

The online code reads `HANDOFF_DIR` from the environment. Set this variable to the
directory containing the three frozen offline artefacts before running the experiments.

---

## Notebook

The executed research notebook is available at:
[`CIC_MalMem2022_Online_Streaming_Full.ipynb`](./CIC_MalMem2022_Online_Streaming_Full.ipynb)

It integrates all five JSON result artefacts and provides:
- Artefact integrity verification (feature count, stream size, schema order)
- Prequential stream construction demonstration
- Result tables and visualisations for all five experiment types
- Methodology coverage and status table
- Limitations and reproducibility documentation

> **Note:** Launch Jupyter from the repository root directory so that
> `pathlib.Path.cwd()` correctly resolves `10_capymoa_streaming.py` when
> re-running notebook cells.

---

## Reproducibility

| Item | Value |
|---|---|
| Python | 3.11.15 |
| CapyMOA | 0.13.0 |
| NumPy | 2.4.6 |
| Pandas | 2.3.3 |
| Java (OpenJDK) | 21 (configured via `JAVA_HOME` in `config.py`) |
| Random seed | 42 |
| Stream | Frozen `test_indices (2).npy` applied to `cleaned_dataset.csv` |
| Feature order | `feature_schema (1).json` |

To reproduce any experiment:
1. Ensure the three external artefacts are available locally.
2. Set the `HANDOFF_DIR` environment variable to point to the directory containing
   the three frozen offline artefacts:
   ```bash
   export HANDOFF_DIR="/path/to/offline-artefacts"
   ```
3. Activate a Python 3.11 environment with the packages listed in `requirements.txt`.
4. Ensure `JAVA_HOME` in `config.py` points to a valid OpenJDK 21 installation.
5. Run `python run_experiments.py --experiment all` to reproduce the experiments, or
   open the executed notebook to inspect and verify the complete set of frozen
   experimental results and methodology documentation.

---

## Limitations

- **Fixed frozen test stream**: Results reflect a single fixed evaluation partition;
  cross-validation was not performed in the online component.
- **Randomised stream, not chronological**: The stream order is randomised and does not
  represent real-world temporal malware evolution.
- **ADWIN detects prediction-error shifts**: Detected changes indicate statistical
  shifts in the learner's error stream, not confirmed real-world concept drift events.
- **Active Learning vs. fully supervised**: The active-learning evaluation uses
  restricted label access and is not an equivalent comparison against the fully
  supervised baseline.
- **Parallel OB/LB excluded**: CapyMOA 0.13.0 minibatch semantics prevent a fair
  comparison of 4-core OB/LB against the strict instance-level baseline (see
  Methodological Limitation section).
- **No statistical significance testing**: Observed accuracy differences across
  configurations have not been validated via McNemar's test or equivalent.

---

## Project Context

This repository is part of the broader **CIC-MalMem-2022 Binary Malware Detection**
research project. The full project covers offline preprocessing, feature engineering,
SVM/LightGBM modelling, and this online streaming component.

---

## License

No license file is currently included in this repository.
Licensing terms can be added separately as appropriate for the project.
