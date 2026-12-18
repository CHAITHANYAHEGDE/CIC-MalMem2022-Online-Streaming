# Phase 2B — Scientific Validity Corrections

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming`  
**Git Branch / Base Commit:** `research-audit-fixes` @ `8a86578d8bc993d60cb1225834673912f73649c3`  
**Phase 2B Output Directory:** `outputs/phase2b/`  
**Safety Guarantee:** Zero historical files in `outputs/` and zero Phase 2 files in `outputs/verified_v2/` were modified, overwritten, or deleted (all MD5 checksums verified identical before and after Phase 2B). Phase 3 has not been started.

---

## Summary of Code & Artifact Changes

| File | Role / Type | Summary of Phase 2B Changes |
|---|---|---|
| [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py) | Core Pipeline (Modified) | Added `shutdown_moa_executor()` (`L97–L117`), decomposed `predict`/`train` timing in `_finalize_prequential_metrics()` (`L120–L159`) and all 4 evaluators (`L162–L869`), fixed `HoeffdingTree` `"random_seed": 0` (`L284, L307`), standardized `ConceptDriftDetector(reset_on_drift=False)` + `"index_convention": "0-based"` (`L488–L614`), separated abstention vs margin uncertainty in `ActiveLearningStrategy` (`L616–L707`), added `RandomQueryStrategy` (`L710–L766`). |
| [run_experiments.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py) | CLI Runner (Modified) | Imported `RandomQueryStrategy` and `shutdown_moa_executor` (`L81–L85`), fixed `HoeffdingTree` `"random_seed": 0` (`L190, L227`), updated `run_drift` to `reset_on_drift=False` (`L344–L354`), added `try/finally: shutdown_moa_executor(learner)` in `run_parallel_ensembles` (`L469–L482`). |
| [run_adwin_clock_experiment.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_adwin_clock_experiment.py) | Standalone Drift Script (Modified) | Standardized `FROZEN_BASELINE` and `run_single` to `0-based` drift indexing (`pos_0based = len(y_true_list) - 1`, `L105–L109, L215–L220`) and logged `index_convention="0-based"`, `reset_on_drift=False` (`L253–L254`). |
| [run_window_experiment.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_window_experiment.py) | Standalone Window Script (Modified) | Logged `index_convention="0-based"`, `reset_on_drift=False` (`L221–L222`). |
| [tests/test_phase2b_corrections.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/tests/test_phase2b_corrections.py) | Unit Tests (Created) | 5 new unit/integration tests covering AL abstention separation, matched-budget random parity, multi-core ARF shutdown, ADWIN 0-based/reset policy, and decomposed timing. |
| `diagnostics/phase2b_*.py` | Phase 2B Suites (Created) | 5 dedicated diagnostic/experiment scripts generating all artifacts in `outputs/phase2b/`. |

---

## Priority 1 — Active Learning (Critical)

### 1.1 Original Audit Finding (`SCI-1`)
In Phase 2 (`10_capymoa_streaming.py`), `ActiveLearningStrategy.should_query()` defaulted to `uncertainty = 1.0` whenever `predict_proba()` returned `None`. On the `9,955`-instance stream, `100%` (`1,300/1,300`) of default `HoeffdingTree` post-warm-up queries and `63.2%` (`12/19`) of `OnlineBagging` post-warm-up queries were triggered by `None` abstentions rather than margin uncertainty; `92.6%` (`100/108`) of `ARF` queries came from unconditional warm-up; `self.rng` was unused dead code; and there was no matched-budget random-querying baseline.

### 1.2 Correction Implemented
- **File & Lines:** [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py#L616-L869) (`ActiveLearningStrategy`, `RandomQueryStrategy`, `PrequentialActiveLearningEvaluator`).
- **Mechanism:**
  - `ActiveLearningStrategy` now checks `proba = learner.predict_proba(instance)` and explicitly detects `proba is None` / empty / non-finite values (`L666–L676`).
  - With `query_on_abstention=False` (default), `None` is **not** mapped to `uncertainty = 1.0`; it increments `abstentions_seen_post_warmup` and `skipped_abstentions` and returns `False`. With `query_on_abstention=True`, it is logged strictly under `queries_by_reason["abstention"]`, never `"margin_uncertainty"`.
  - Genuine valid probabilities are scored via margin uncertainty `1.0 - (p_top1 - p_top2)` and logged under `queries_by_reason["margin_uncertainty"]`, with optional `adaptive_threshold=True` to utilize a target label budget fairly across confident ensembles.
  - Added `RandomQueryStrategy` (`L710–L766`) sharing the identical `warmup_instances` prefix and selecting the **exact** remaining post-warm-up count uniformly at random without replacement so `rnd_res["queried_instances"] == unc_res["queried_instances"]` holds identically.
  - Added [diagnostics/phase2b_active_learning_experiment.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/phase2b_active_learning_experiment.py) comparing `warmup_only (B=50)`, `uncertainty_adaptive_margin`, and 5-seed `random_matched_5seeds_mean` across two budgets (`B=200` and `B=500`) on `HoeffdingTree_MajorityClass`, `AdaptiveRandomForest_15`, and `OnlineBagging_15` (`warmup=50`), plus a standalone `query_on_abstention=False` diagnostic on default `HoeffdingTree`.

### 1.3 Tests & Verification
- `test_active_learning_abstention_vs_margin_separation` and `test_matched_budget_random_query_strategy_exact_parity` in [tests/test_phase2b_corrections.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/tests/test_phase2b_corrections.py#L97-L168) — **PASSED**.
- Experimental script verified `assert rres["queried_instances"] == exact_q` for all `5` random seeds at every `(learner, budget)` pair.

### 1.4 Before-and-After Results (`outputs/phase2b/active_learning_comparison.{json,csv}`)
- **Default `HoeffdingTree (NBA)` Abstention Fix:**
  - *Before (Phase 2):* `1,400` queries (`100` warm-up + `1,300` `None` triggers conflated with uncertainty), `Acc = 85.85%`, `Macro-F1 = 0.8570`.
  - *After (Phase 2B, `B=500, warmup=50, query_on_abstention=False`):* **`50` queries** (`warmup=50, margin_uncertainty=0, abstention=0`), **`skipped_abstentions = 9,905`**, `Acc = 0.19%`, `Macro-F1 = 0.0019`, `Coverage = 0.27%` — confirming conclusively that default `HoeffdingTree` had **zero** genuine margin queries.
- **Controlled Comparison (`9,955` instances, `warmup=50`, matched exact label counts):**

| Learner | Strategy | Target B | Actual Queries (`Q`) | Query Breakdown (`wu/marg/rnd`) | Skipped Abst. | Accuracy | Malware Recall | Macro-F1 (± std) | Coverage | Elapsed (s) |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `HoeffdingTree_MajorityClass` | `warmup_only` | 50 | 50 | `50/0/0` | 0 | 55.94% | 99.98% | 0.3587 | 99.99% | 0.2346 |
| `HoeffdingTree_MajorityClass` | `uncertainty_adaptive` | 200 | 200 | `50/150/0` | 0 | 55.94% | 99.98% | 0.3587 | 99.99% | 0.1388 |
| `HoeffdingTree_MajorityClass` | `random_matched (5s)` | 200 | 200 | `50/0/150` | 0 | 55.94% | 99.98% | 0.3587 ± 0.0000 | 99.99% | 0.1433 |
| `HoeffdingTree_MajorityClass` | `uncertainty_adaptive` | 500 | 500 | `50/450/0` | 0 | 55.94% | 99.98% | 0.3587 | 99.99% | 0.1394 |
| `HoeffdingTree_MajorityClass` | `random_matched (5s)` | 500 | 500 | `50/0/450` | 0 | 58.02% | 99.70% | 0.4034 ± 0.1000 | 99.99% | 0.1437 |
| `AdaptiveRandomForest_15` | `warmup_only` | 50 | 50 | `50/0/0` | 0 | 96.69% | 95.55% | 0.9665 | 98.79% | 0.3687 |
| `AdaptiveRandomForest_15` | `uncertainty_adaptive` | 200 | **200** | `50/150/0` | 20 | **99.16%** | **99.34%** | **0.9914** | 99.65% | 0.3886 |
| `AdaptiveRandomForest_15` | `random_matched (5s)` | 200 | **200** | `50/0/150` | 0 | 97.32% | 97.30% | 0.9729 ± 0.0080 | 99.12% | 0.3283 |
| `AdaptiveRandomForest_15` | `uncertainty_adaptive` | 500 | **335** | `50/285/0` | 20 | **99.34%** | **99.43%** | **0.9933** | 99.77% | 0.4950 |
| `AdaptiveRandomForest_15` | `random_matched (5s)` | 500 | **335** | `50/0/285` | 0 | 97.50% | 97.84% | 0.9746 ± 0.0109 | 99.32% | 0.3335 |
| `OnlineBagging_15` | `warmup_only` | 50 | 50 | `50/0/0` | 0 | 98.54% | 98.89% | 0.9852 | 99.38% | 0.3023 |
| `OnlineBagging_15` | `uncertainty_adaptive` | 200 | **62** | `50/12/0` | 66 | **98.48%** | **98.78%** | **0.9846** | 99.32% | 0.5161 |
| `OnlineBagging_15` | `random_matched (5s)` | 200 | **62** | `50/0/12` | 0 | 97.89% | 97.72% | 0.9786 ± 0.0016 | 98.73% | 0.3026 |
| `OnlineBagging_15` | `uncertainty_adaptive` | 500 | **62** | `50/12/0` | 66 | **98.48%** | **98.78%** | **0.9846** | 99.32% | 0.4779 |
| `OnlineBagging_15` | `random_matched (5s)` | 500 | **62** | `50/0/12` | 0 | 97.89% | 97.72% | 0.9786 ± 0.0016 | 98.73% | 0.2935 |

### 1.5 Remaining Limitations & Unverified Items
- Under `grace_period=200`, `HoeffdingTree_MajorityClass` cannot split before accumulating sufficient instances across leaves, so `B=200` and `B=500` remain at majority-class baseline (`0.3587` Macro-F1); `OnlineBagging_15` becomes highly confident after `warmup=50` and plateaus at `Q=62` even with `min_threshold=0.005` (`0.9846` vs `0.9852` warmup-only). Only `AdaptiveRandomForest_15` cleanly demonstrates substantial uncertainty-sampling gains over matched random querying (`+1.85 pp` Macro-F1 at `Q=200`, `+1.87 pp` at `Q=335`).
- Single stream order (`seed=42`) used for uncertainty runs; multi-seed uncertainty curves remain for Phase 3.

---

## Priority 2 — Dataset Separability & Collision Audit

### 2.1 Original Audit Finding
`ARF` (`99.61%`) and `OnlineBagging` (`99.53%`) achieved `>99.5%` accuracy while `28` unique 29-feature vectors (`31` test rows) collided with offline `train_indices`, `14` internal duplicates existed inside the `9,955`-instance test stream, and offline feature-selection provenance was unverified.

### 2.2 Investigation & Evidence ([diagnostics/phase2b_dataset_separability_audit.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/phase2b_dataset_separability_audit.py) → `outputs/phase2b/dataset_separability_audit.json`)
- **`svcscan.nservices` distribution & single-feature separability (`VERIFIED`):**
  - Full `58,062`: Benign (`n=29,231`): `min=388, p5=392, median=395, p95=395, max=395, mean=394.21, std=1.35` (`21,455` at `395`; `7,238` at `392`; `99.51%` are `>= 392`). Malware (`n=28,831`): `min=94, p5=385, median=389, p95=389, max=395, mean=388.49, std=4.81` (`26,820` = `93.02%` have exact `svcscan.nservices = 389`; `1,403` at `385`). Across all 15 malware families (Spyware, Ransomware, Trojan), median is uniformly `389.0`.
  - Simple threshold `Malware if svcscan.nservices <= 391`:
    - Full `58,062`: **`99.62%` accuracy** (`[[29087, 144], [75, 28756]]`).
    - Test `9,955`: **`99.68%` accuracy** (`[[4362, 23], [9, 5561]]`; best threshold on test ROC scan reaches **`99.76%`**, `AUC = 0.996899`).
  - **Assessment:** Legitimate Volatility 3 service-count telemetry amplified by **homogeneous Windows VM capture baselines** in CIC-MalMem-2022 (Benign captures consistently run `392–395` registered Windows services; Malware VM snapshots overwhelmingly report `389`). It is **not target leakage**, and features were **not** removed to suppress accuracy.
- **29-Feature Collisions & Duplicates (`VERIFIED`):**
  - `28` unique 29-feature train–test collisions (`31` test rows: `15` Spyware-180solutions, `7` Benign, `7` Ransomware-Ako, `2` Trojan-Reconyc; matching `44` train rows). Only **`2`** of those `31` test rows also collide across all `55` numeric features; `29` differ on the excluded `26` features. Because online learners never touch `train_indices`, **zero cross-split leakage occurs**.
  - Inside the `9,955` test stream: `14` extra rows (`0.14%`; `26` total rows involved across `Trojan-Reconyc=11`, `Spyware-180solutions=10`, `Benign=5`) share an identical 29-feature vector (`3` collide on all `55` features).
- **Offline Scaler & Feature-Selection Leakage Check:**
  - `preprocessor.joblib` (`VERIFIED`): `max_mean_diff_vs_train_indices = 0.0`, `max_std_diff_vs_train_indices = 0.0` (vs `50.33` against full dataset) — **strictly fitted on `train_indices` (`39,312`) only**.
  - 29-feature selection code (`EXPLICITLY UNVERIFIED`): Absent from this repository; sibling repository `/Users/chaithanyahegde/CIC-MalMem2022-Binary-Malware-Detection/03_feature_engineering_and_selection.py` implements an older `14`-feature selector (`SELECTED_14_FEATURES`).

### 2.3 Remaining Limitations & Unverified Items
- Because a single Volatility feature separates `99.76%` of the stationary benchmark, stationary accuracy alone cannot differentiate strong streaming learners; non-stationary/service-masked stress tests are essential.
- **Unverified:** Exact offline script that produced the `29`-feature schema (`feature_schema (1).json`).

---

## Priority 3 — Fair Model Comparison & Multi-Seed Variability

### 3.1 Original Audit Finding (`SCI-4`, `SCI-6`)
Baseline used unequal ensemble sizes (`ARF=10`, `OB=15`, `ARF 4-core=15` with no `1-core ARF(15)` control), relied on a single seed (`42`), and logged `"random_seed": None` for `HoeffdingTree` instead of `0`.

### 3.2 Correction Implemented
- Fixed `"random_seed": 0` metadata in [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py#L284,L307) and [run_experiments.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py#L190,L227).
- Executed [diagnostics/phase2b_fair_comparison_multiseed.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/phase2b_fair_comparison_multiseed.py) across **5 seeds (`[42, 43, 44, 45, 46]`)** on matched `15`-member ensembles (`AdaptiveRandomForest_15_1core`, `AdaptiveRandomForest_15_4core`, `OnlineBagging_15_1core`, `LeveragingBagging_15_1core`) plus `HoeffdingTree` and `HoeffdingTree_MajorityClass`.

### 3.3 Results (`outputs/phase2b/fair_comparison_multiseed.{json,csv}`)

| Learner (Matched Config) | Seeds | Accuracy (Mean ± Std) | Malware Recall (Mean ± Std) | Macro-F1 (Mean ± Std) | Macro-F1 Range `[Min, Max]` | Coverage (Mean) | Abstention Rate (Mean) |
|---|---:|---:|---:|---:|---|---:|---:|
| `HoeffdingTree` (default NBA) | 5 | 51.01% ± 5.22% | 87.96% ± 3.68% | 0.3651 ± 0.0818 | `[0.3224, 0.5107]` | 51.21% | 48.79% |
| `HoeffdingTree_MajorityClass` | 5 | 94.87% ± 1.73% | 99.67% ± 0.23% | 0.9471 ± 0.0180 | `[0.9339, 0.9728]` | 99.99% | 0.01% |
| `AdaptiveRandomForest_15_1core` | 5 | **99.69% ± 0.07%** | **99.80% ± 0.04%** | **0.9968 ± 0.0007** | `[0.9960, 0.9980]` | 99.91% | 0.09% |
| `AdaptiveRandomForest_15_4core` | 5 | **99.69% ± 0.07%** | **99.80% ± 0.04%** | **0.9968 ± 0.0007** | `[0.9960, 0.9980]` | 99.91% | 0.09% |
| `OnlineBagging_15_1core` | 5 | 99.48% ± 0.08% | 99.73% ± 0.12% | 0.9948 ± 0.0009 | `[0.9935, 0.9955]` | 99.84% | 0.16% |
| `LeveragingBagging_15_1core` | 5 | 99.59% ± 0.08% | 99.75% ± 0.06% | 0.9959 ± 0.0008 | `[0.9947, 0.9966]` | 99.86% | 0.14% |

- `AdaptiveRandomForest_15_1core` and `AdaptiveRandomForest_15_4core` produce **bit-identical predictive metrics** across all 5 seeds (`0.9968 ± 0.0007` Macro-F1), confirming multi-threading preserves prequential determinism.

### 3.4 Remaining Limitations & Unverified Items
- Formal paired statistical tests (Wilcoxon / McNemar) across 10+ seeds remain deferred until Phase 3 final paper tables.

---

## Priority 4 — Performance Measurement & Java Thread Shutdown

### 4.1 Original Audit Finding (`SCI-2`, `SCI-3`)
In Phase 2, cold-vs-warm JVM JIT compilation caused Replay (`60,261.6 inst/s`) to look `2.05×` faster than Baseline (`29,412.1 inst/s`) on `HoeffdingTree` despite `+50%` more `train()` calls; prediction and training latencies were bundled together; and `AdaptiveRandomForestClassifier(number_of_jobs=4)` hung Python exit due to MOA's non-daemon Java `ExecutorService`.

### 4.2 Correction Implemented
- Added `shutdown_moa_executor()` ([10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py#L97-L117)) and wired it into `run_experiments.py:482` and all Phase 2B benchmarks.
- Decomposed per-instance `predict_time_sec` / `predict_latency_us` and `train_time_sec` / `train_latency_us` across all 4 evaluators (`10_capymoa_streaming.py:120–159, 187–246, 397–473, 540–607, 793–860`).
- Executed isolated [diagnostics/phase2b_performance_benchmark.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/phase2b_performance_benchmark.py) with **`2` discarded full JVM JIT warm-up passes** followed by **`5` repeated timed runs** per `(learner, mode)`.

### 4.3 Tests & Before-and-After Results (`outputs/phase2b/performance_benchmark.{json,csv}`)
- **Exit Hang Fixed (`VERIFIED`):** `test_shutdown_moa_executor_multicore_arf` passed, `phase2b_fair_comparison_multiseed.py` exited with code `0`, and `phase2b_performance_benchmark.py` exited with code `0`.
- **Decomposed Median Latencies & Throughput (Warmed-Up, `R=5` Repeats):**

| Learner | Mode | Phase 2 Cold Thru (inst/s) | Phase 2B Median Thru (IQR) | Total Lat Median (µs) | Predict Lat Median (µs) | Train Lat Median (µs) | Replay Overhead vs Baseline |
|---|---|---:|---:|---:|---:|---:|---:|
| `HoeffdingTree` | `baseline` | 29,412.1 | **67,155.8** (13,608.3) | 14.89 | 10.24 | 2.64 | — |
| `HoeffdingTree` | `replay` | 60,261.6 *(confounded)* | **56,874.2** (10,429.9) | 17.58 | 10.28 | 3.74 | **+18.08%** |
| `HoeffdingTree_MajorityClass` | `baseline` | 55,145.6 | **66,908.2** (12,777.4) | 14.95 | 10.70 | 2.22 | — |
| `HoeffdingTree_MajorityClass` | `replay` | 62,125.0 *(confounded)* | **59,982.8** (10,241.6) | 16.67 | 10.92 | 2.90 | **+11.55%** |
| `AdaptiveRandomForest_15_1core` | `baseline` | *(absent)* | **11,376.9** (778.8) | 87.90 | 19.09 | 64.37 | — |
| `AdaptiveRandomForest_15_1core` | `replay` | *(absent)* | **9,379.2** (258.0) | 106.62 | 22.70 | 84.37 | **+21.30%** |
| `AdaptiveRandomForest_15_4core` | `baseline` | 10,454.6 | **9,790.0** (29.5) | 102.15 | 27.40 | 71.55 | — |
| `AdaptiveRandomForest_15_4core` | `replay` | *(absent)* | **8,409.3** (119.8) | 118.92 | 24.41 | 90.65 | **+16.42%** |
| `OnlineBagging_15_1core` | `baseline` | 16,150.9 | **16,142.9** (609.3) | 61.95 | 21.80 | 37.72 | — |
| `OnlineBagging_15_1core` | `replay` | 15,090.2 | **14,524.9** (560.3) | 68.85 | 17.09 | 47.35 | **+11.14%** |
| `LeveragingBagging_15_1core` | `baseline` | 13,072.7 | **12,937.8** (393.3) | 77.29 | 15.57 | 58.45 | — |
| `LeveragingBagging_15_1core` | `replay` | *(absent)* | **10,854.9** (685.0) | 92.12 | 19.04 | 70.72 | **+19.19%** |

- **Key Physical Findings:**
  1. Warmed-up Experience Replay consistently incurs **`+11.1%` to `+21.3%`** latency overhead across all 6 models (completely eliminating the Phase 2 cold-JVM inversion).
  2. Comparing `AdaptiveRandomForest_15_4core` (`9,790.0 inst/s`) against `AdaptiveRandomForest_15_1core` (`11,376.9 inst/s`) yields a speedup of **`0.861×`** (`~14%` *slower*), proving per-instance Java thread-pool dispatch overhead outweighs multi-core parallelism for 15 lightweight Hoeffding trees.

### 4.4 Remaining Limitations & Unverified Items
- Python/JPype timing on single-instance loops includes ~`2–5 µs` Python loop/call overhead per step; absolute throughput still shows moderate macOS/JVM GC variance on fast single-tree models (`IQR ≈ 10k–13k inst/s` on `~0.15s` runs).

---

## Priority 5 — Drift Methodology & Constructed Regime-Shift Suite

### 5.1 Original Audit Finding (`SCI-5`)
`10_capymoa_streaming.py` used 0-based indexing (`[127]`) with `ADWIN.reset()`, whereas `run_adwin_clock_experiment.py` used 1-based indexing (`[128]`) without `reset()`, and zero non-stationary streams existed to evaluate true drift detection delay.

### 5.2 Correction Implemented
- Standardized `0-based` indexing and `reset_on_drift=False` (preserving MOA's native ADWIN adaptive window shrinking) across `10_capymoa_streaming.py` (`L488–L614`), `run_experiments.py` (`L344–L354`), `run_adwin_clock_experiment.py` (`L105–L109, L215–L254`), and `run_window_experiment.py` (`L221–L222`).
- Created and executed [diagnostics/phase2b_constructed_drift_experiment.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/phase2b_constructed_drift_experiment.py) (`outputs/phase2b/constructed_regime_shift_drift.{json,csv}`).
- **Explicit Labeling:** Both scenarios are **CONSTRUCTED REGIME-SHIFT EXPERIMENTS**, **NOT authentic chronological malware drift**.

### 5.3 Tests & Results (`outputs/phase2b/constructed_regime_shift_drift.{json,csv}`)
- `test_drift_detector_zero_based_and_reset_policy` in `tests/test_phase2b_corrections.py` — **PASSED**.
- **Scenario A — Abrupt Malware-Category Shift (`N=9,000`, `Spyware [0..2999] -> Ransomware [3000..5999] -> Trojan [6000..8999]`):**
  - Because all 3 malware categories share the `svcscan.nservices = 389` signature, ensembles maintain `>99.4%` post-shift accuracy (`ARF_15=0.9969`, `OB_15=0.9940`, `ARF_15_Replay=0.9958`, `HT_MajorityClass=0.9189` Macro-F1) with **`0` ADWIN alerts**.
- **Scenario B — Constructed Service-Masking Feature Shift (`N=6,000`, change point at `t=3,000` where Malware `svcscan.nservices` & `kernel_drivers` are replaced with Benign empirical draws):**

| Learner | Pre-Shift Macro-F1 (`2000..2999`) | Post-Shift Macro-F1 (`3000..3499`) | Recovery Macro-F1 (`5000..5999`) | Overall Accuracy | Overall Macro-F1 | ADWIN Drifts (0-based) | Pre-Shift False Alarms | Detection Delay |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| `HoeffdingTree_MajorityClass` | 0.9970 | **0.8780** (`rec=78.29%`) | 0.9838 | 88.45% | 0.8780 | `3` @ `[3039, 3071, 3103]` | **0** | **39 inst.** |
| `OnlineBagging_15` | 0.9970 | 0.9818 (`rec=97.15%`) | 0.9970 | 99.20% | 0.9918 | `0` @ `[]` | 0 | `None` |
| `AdaptiveRandomForest_15` | 0.9949 | 1.0000 (`rec=100.0%`) | 0.9970 | 99.33% | 0.9932 | `0` @ `[]` | 0 | `None` |
| `AdaptiveRandomForest_15_Replay` | 0.9980 | 1.0000 (`rec=100.0%`) | **0.9990** | **99.60%** | **0.9959** | `0` @ `[]` | 0 | `None` |

- Under constructed service-masking drift (`t=3,000`), `HoeffdingTree_MajorityClass` suffers a `-11.9 pp` Macro-F1 drop (`0.9970 -> 0.8780`), triggering **zero false alarms** before `t=3,000` and **ADWIN detection within `39` instances (`t=3,039`)** followed by recovery to `0.9838`. Ensembles absorb the 2-feature masking seamlessly via the remaining 27 features.

### 5.4 Remaining Limitations & Unverified Items
- Post-migration sweeps of `run_window_experiment.py` and `run_adwin_clock_experiment.py` were not re-executed in Phase 2B (unit-verified only); `11_concept_drift_detection.py` (`DDM`) remains unexecuted standalone utility code.
- Regime-shift scenarios remain constructed approximations rather than real timestamped telemetry.
