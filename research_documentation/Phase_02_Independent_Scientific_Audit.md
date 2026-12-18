# Phase 2 Independent Scientific Validation Audit

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming`  
**Git Branch / HEAD:** `research-audit-fixes` @ `8a86578d8bc993d60cb1225834673912f73649c3`  
**Audit Date:** 17 December 2026  
**Audit Mode:** Strictly read-only inspection and independent verification (zero source-code edits, zero output regeneration, zero changes to historical results)

---

## A. Executive Summary

**Phase 2 Approval Recommendation: `APPROVED WITH LIMITATIONS`**

An independent scientific validation audit of the Phase 2 implementation (`metrics_utils.py`, `10_capymoa_streaming.py`, `run_experiments.py`, `run_window_experiment.py`, `run_adwin_clock_experiment.py`) and all generated outputs under `outputs/verified_v2/` confirms that **the core metric, abstention-accounting, and prequential-ordering defects identified in Phase 1 have been genuinely resolved**, and all reported confusion-matrix and classification arithmetic is **100% reproducible and internally consistent**.

Specifically, independent verification established:
- **Zero synthetic label fabrication & exact conservation equations (`VERIFIED`):** Across all `18` rows in `outputs/verified_v2/consolidated_verified_results.{json,csv}`, independent recomputation from raw 2×3 outcomes matches reported accuracy, Malware P/R/F1, Benign P/R/F1, Macro P/R/F1, coverage, and abstention rates to `< 1e-12`, with `TP + FN = 5,570`, `TN + FP = 4,385`, and `TN + FP + FN + TP = 9,955` holding universally.
- **Cryptographic provenance (`VERIFIED`):** All `3` external dataset artifacts and all `10` verified outputs in `outputs/verified_v2/` match the SHA-256 and MD5 checksums recorded in `reproducibility_manifest.json` (`0` mismatches).
- **Strict prequential `predict -> evaluate -> train` ordering (`VERIFIED`):** Confirmed by source inspection across all four evaluators in `10_capymoa_streaming.py` and verified by unit tests (`8/8` passing).

However, **important scientific limitations and confounders remain** and prohibit making publication-level comparative claims from Phase 2 outputs without Phase 3 follow-up:
1. **Throughput/latency confounding (HIGH):** In `outputs/verified_v2/`, Replay achieves `2.05×` higher throughput than Baseline on `HoeffdingTree` (`60,261.6` vs `29,412.1 inst/s`) despite `+50%` more `train()` calls (`14,930` vs `9,955`), caused by cold-vs-warm JVM JIT compilation across sequential suites inside a single Python process.
2. **Active Learning query confound (CRITICAL FOR AL CLAIMS):** Independent tracing proves `100%` (`1,300/1,300`) of `HoeffdingTree` post-warm-up queries and `63.2%` (`12/19`) of `OnlineBagging` post-warm-up queries are triggered by `predict_proba() == None` fallback (`uncertainty = 1.0`), not margin uncertainty; moreover, `92.6%` (`100/108`) of ARF queries and `84.0%` (`100/119`) of OB queries come from unconditional warm-up, with no matched-budget random-querying baseline.
3. **Intrinsic single-feature dataset separability (HIGH):** On the `9,955`-instance test stream, `svcscan.nservices` alone achieves `99.76%` 1-threshold accuracy (`AUC = 0.996899`), explaining why `ARF` (`99.61%`) and `OB` (`99.53%`) exceed `99.5%` without streaming leakage—leaving only `0.39 pp` headroom on a stationary stream.
4. **Unfair / incomplete experimental controls (HIGH):** Unequal ensemble sizes (`ARF=10`, `OB=15`, `ARF 4-core=15` with no 1-core `ARF(15)` control), single seed (`42`), non-chronological i.i.d.-shuffled stream (zero true concept drift), unverified offline feature-selection provenance inside this repository, and a process-exit hang on `AdaptiveRandomForestClassifier(number_of_jobs=4)`.

---

## B. Files and Code Sections Inspected

| File | Functions / Classes / Sections Inspected | Lines / Scope | Role |
|---|---|---|---|
| [metrics_utils.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/metrics_utils.py) | `VALID_ABSTENTION_POLICIES`, `FORCED_DECISION_CONVENTION`, `_validate_binary_label`, `validate_raw_predictions`, `_metrics_from_cm`, `compute_classification_metrics` | L1–236 (full file) | Centralized metric, coverage & abstention engine |
| [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py) | `OnlineStreamAdapter`, `_finalize_prequential_metrics`, `PrequentialEvaluator`, `OnlineLearnerBenchmarkEngine`, `ExperienceReplay`, `PrequentialReplayEvaluator`, `ConceptDriftDetector`, `PrequentialDriftEvaluator`, `ActiveLearningStrategy`, `PrequentialActiveLearningEvaluator`, `main` | L1–787 (full file) | Core stream adapter and 4 prequential evaluators |
| [run_experiments.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py) | `resolve_output_dir`, `_load_stream`, `_baseline_learner_factories`, `run_baseline`, `run_replay`, `run_drift`, `run_active_learning`, `run_parallel_ensembles` | L1–509 (full file) | Primary experiment CLI runner |
| [run_window_experiment.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_window_experiment.py) | `ExtendedPrequentialDriftEvaluator`, `save_results`, `compare_with_existing` | L75–390 | Standalone window-size script (migrated) |
| [run_adwin_clock_experiment.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_adwin_clock_experiment.py) | `make_adwin_with_clock`, `run_single`, `save_results` | L85–390 | Standalone `mintClock` script (migrated) |
| [11_concept_drift_detection.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/11_concept_drift_detection.py) | `monitor_drift` | L1–58 | Standalone ADWIN/DDM utility |
| [diagnostics/generate_phase2_verified_report.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/generate_phase2_verified_report.py) | `_file_hashes`, `_build_consolidated_rows`, `_compare_against_legacy`, `main` | L1–328 | Consolidated table & manifest generator |
| [tests/test_metrics_and_evaluators.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/tests/test_metrics_and_evaluators.py) | All 8 test functions | L1–324 | Unit test suite |
| `outputs/verified_v2/*` | All 5 suite JSONs, `consolidated_verified_results.{json,csv}`, `reproducibility_manifest.json`, `phase2_verification_report.md`, `phase1_ht_diagnostic.json` | All records (18 rows) | Phase 2 outputs |
| External Handoff Artifacts (`/Users/chaithanyahegde/Downloads/Final offline cicmalmem/`) | `cleaned_dataset.csv`, `feature_schema (1).json`, `train_indices (2).npy`, `validation_indices (2).npy`, `test_indices (2).npy`, `dataset_info.json`, `split_audit (3).json`, `leakage_audit (2).json`, `offline_metrics.json` | Full metadata & arrays | Offline dataset & split provenance |

---

## C. Verification Methodology

All audit checks were executed read-only without modifying source files or outputs:
1. **Line-by-line code review** of metric calculation, abstention accounting, loop ordering (`predict -> evaluate -> train`), replay buffer updates, ADWIN calls, and active-learning triggers.
2. **Independent arithmetic recomputation** across all `18` rows in `consolidated_verified_results.json` and `consolidated_verified_results.csv`, checking raw 2×3 cell sums, forced-decision confusion matrices, accuracy, Malware P/R/F1, Benign P/R/F1, Macro P/R/F1, and coverage/abstention conservation.
3. **Cryptographic hash verification** recomputing SHA-256 and MD5 digests for all `3` dataset artifacts and all `10` verified outputs listed in `reproducibility_manifest.json`.
4. **Independent dataset & leakage audit** checking row counts, split index disjointness, 29-feature duplicate/collision counts across train/validation/test, and single-feature ROC-AUC / 1-threshold accuracy across all 29 features on the `9,955`-instance test stream.
5. **Independent simulation & execution traces:**
   - Pure-Python replay simulation of `ExperienceReplay(buffer_size=500, replay_batch_size=5, random_seed=42)` over `9,955` steps to quantify duplicate instance exposure and same-step re-training.
   - Read-only `ActiveLearningStrategy` trace across all 4 learners recording exact query positions, warm-up vs post-warm-up counts, and `predict_proba() is None` vs margin-uncertainty triggers.
   - Direct inspection of CapyMOA `0.13.0` `__init__` signatures via Python `inspect.signature`.

---

## D. Findings for All Nine Audit Areas

### 1. Metric Correctness — `VERIFIED`
- **Raw `None` retention & no synthetic predictions:** `validate_raw_predictions` (`metrics_utils.py:38–66`) validates `y_true` in `{0, 1}` and `y_pred_raw` in `{0, 1, None}`, explicitly keeping `None` unmodified. Inside `10_capymoa_streaming.py` (`PrequentialEvaluator` L159–166, `PrequentialReplayEvaluator` L347–354, `PrequentialDriftEvaluator` L483–491, `PrequentialActiveLearningEvaluator` L616–623), `raw_pred = None if pred is None else int(pred)` is appended to `y_pred_raw_list` (and stored verbatim in `result["predictions"]` when `store_predictions=True`). No synthetic labels are generated or exposed as model predictions.
- **Abstention, coverage, covered-only & forced-decision separation:** `compute_classification_metrics` (`metrics_utils.py:108–236`) tallies the exact 6-cell `raw_outcome_matrix_2x3` (`tn_raw, fp_raw, abst_benign, fn_raw, tp_raw, abst_malware`), computes `coverage = predicted_instances / evaluated_instances` and `abstention_rate = abstention_count / evaluated_instances`, computes `covered_only_metrics` strictly from `(tn_raw, fp_raw, fn_raw, tp_raw)`, and applies the documented `FORCED_DECISION_CONVENTION` (`fp_fd = fp_raw + abst_benign`, `fn_fd = fn_raw + abst_malware`) for primary forced-decision metrics.
- **Independent recomputation:** Verified across all `18` consolidated rows (`max_error = 0.0`, `< 1e-12`). Every row satisfies `tp_fd + fn_fd == 5,570`, `tn_fd + fp_fd == 4,385`, `tn_fd + fp_fd + fn_fd + tp_fd == 9,955`, `predicted_instances + abstention_count == 9,955`, and `coverage + abstention_rate == 1.0`.
- **Minor schema clarity note:** Top-level `"confusion_matrix"` holds the forced-decision matrix (`[[tn_fd, fp_fd], [fn_fd, tp_fd]]`) while raw non-abstaining predictions reside in `"raw_outcome_matrix_2x3"` and `"covered_only_metrics"`. Any paper table citing `"confusion_matrix"` must explicitly label it *Forced-Decision Confusion Matrix (abstentions counted as errors)* alongside `Coverage (%)` and `Abstentions`.

### 2. Dataset and Leakage — `VERIFIED` (local splits/separability); `UNVERIFIED` (offline feature-selection provenance)
- **Dimensions & class distribution (`VERIFIED`):** `cleaned_dataset.csv` has `58,062` rows and `58` columns (`29,231` Benign, `28,831` Malware), `0` nulls across the `29` selected features in `feature_schema (1).json`, and `0` exact full-row duplicates. Note: external `dataset_info.json:81` erroneously states `columns: 59` including `"malware_family"`, whereas `cleaned_dataset.csv` actually has `58` columns and no `malware_family` column.
- **Index separation (`VERIFIED`):** `train_indices (2).npy` (`39,312`), `validation_indices (2).npy` (`8,795`), and `test_indices (2).npy` (`9,955`) sum to `58,062` with **`0` overlapping row indices** across all three pairs. Test class counts are `4,385` Benign (`44.05%`) and `5,570` Malware (`55.95%`: `Spyware-180solutions=2,000`, `Ransomware-Ako=2,000`, `Trojan-Reconyc=1,570`).
- **Duplicate 29-feature vectors across splits (`VERIFIED` finding — undisclosed in Phase 2 report):** When projected onto the **29 selected features**, independent hashing revealed:
  - `14` internal duplicate 29-feature vectors within the `9,955`-instance test stream.
  - **`28` unique 29-feature signatures (`31` test rows, `0.31%`) colliding with `train_indices`** (all matching signatures have identical labels across train and test).
  - **`11` unique 29-feature signatures (`13` test rows, `0.13%`) colliding with `validation_indices`**, and `32` colliding between train and validation.
  - *(External `leakage_audit (2).json:19–25` only checked 55-feature collisions and reported `2` train–test collisions; projecting down to 29 features increases train–test collisions from `2` to `28` unique signatures / `31` rows.)* Because the online streaming pipeline does not train on `train_indices` (`39,312`), those `31` cross-split collisions do not leak into online learners, though the `14` internal test duplicates represent ~`0.14%` exact repeats within the stream.
- **Offline feature-selection leakage (`UNVERIFIED`):** The script that produced `cleaned_dataset.csv`, `feature_schema (1).json`, and the family-aware splits is **not in this repository**. Thus, the claim that the 29 features were selected strictly on `train_indices` without using test data cannot be independently verified from this repo alone.
- **Why ARF (`99.61%`) and OB (`99.53%`) exceed `99.5%` (`VERIFIED`):** Independent single-feature ROC-AUC and 1-threshold decision-stump evaluation on the `9,955`-instance test stream proves this accuracy is **credible and driven by extreme linear/threshold separability of CIC-MalMem-2022 Volatility features**, not streaming leakage:
  - `svcscan.nservices`: **`AUC = 0.996899`**, single-threshold accuracy = **`99.76%`**
  - `svcscan.kernel_drivers`: **`AUC = 0.994932`**, single-threshold accuracy = **`99.67%`**
  - `dlllist.avg_dlls_per_proc`: **`AUC = 0.999007`**, single-threshold accuracy = **`99.31%`**
  - `handles.nmutant`: `AUC = 0.989928` (`98.84%`), `handles.avg_handles_per_proc`: `AUC = 0.983238` (`98.12%`), `handles.nsection`: `AUC = 0.984242` (`98.01%`), `handles.nkey`: `AUC = 0.979568` (`97.72%`).

### 3. Stream Construction — `PARTIALLY VERIFIED` (randomization confirmed; seed `42` creation `UNVERIFIED` locally)
- **Order & randomization (`VERIFIED`):** `OnlineStreamAdapter.create_stream` (`10_capymoa_streaming.py:41–93`) preserves exact row order of `df_all.iloc[test_indices]` with `preprocessor=None`. Direct inspection of `test_indices (2).npy` confirms non-monotonic shuffled ordering (`is_sorted_asc=False`, `4,832` alternating Benign/Malware runs, per-1,000-window Malware share stationary between `52.1%` and `59.0%`). It is **definitely not chronological**.
- **Seed `42` provenance (`UNVERIFIED`):** Because the offline split script is external, that `test_indices (2).npy` was generated specifically with `seed=42` is attested only in external `split_audit (3).json:13`, not verifiable from code in this repository.
- **No external test leakage (`VERIFIED`):** `run_experiments.py` and `10_capymoa_streaming.py` load only `test_indices (2).npy` (`9,955` rows) and feed each instance strictly through `predict -> evaluate -> train`.
- **Drift claim boundary:** Only statistical shifts in a learner's **prediction-error stream** on a stationary randomized stream can be claimed; **real-world or chronological malware concept drift cannot be claimed**.

### 4. Baseline Models — `PARTIALLY VERIFIED` (fairness & config metadata discrepancies)
- **Verified CapyMOA `0.13.0` signatures & effective configurations:**
  - `HoeffdingTree` (`run_experiments.py:182–190`): instantiates `HoeffdingTree(schema=schema)` with CapyMOA defaults `random_seed=0`, `grace_period=200`, `confidence=0.001`, `tie_threshold=0.05`, `leaf_prediction='NaiveBayesAdaptive'`, `numeric_attribute_observer='GaussianNumericAttributeClassObserver'`. **Metadata bug:** `run_experiments.py:187` logs `"random_seed": None` instead of `0`.
  - `HoeffdingTree_MajorityClass` (`run_experiments.py:216–224`): instantiates `HoeffdingTree(schema=schema, leaf_prediction="MajorityClass")` (`93.75%` acc, `0.9354` Macro-F1, `1` cold-start abstention).
  - `AdaptiveRandomForest` (`run_experiments.py:191–202`): `ensemble_size=10, number_of_jobs=1, random_seed=42` (CapyMOA default is `100`, `max_features=0.6`, `lambda_param=6.0`).
  - `OnlineBagging` (`run_experiments.py:204–215`): `ensemble_size=15, number_of_jobs=1, random_seed=42` (CapyMOA default is `100`).
  - Parallel suite (`run_experiments.py:428–453`): `LeveragingBagging(ensemble_size=15, number_of_jobs=1, random_seed=42)` vs `AdaptiveRandomForestClassifier(ensemble_size=15, number_of_jobs=4, random_seed=42)`.
- **Ordering & identical stream (`VERIFIED`):** All baseline models receive the identical unscaled 29-feature `NumpyStream` (`stream.restart()`) under strict `predict -> evaluate -> train`.
- **Fairness deficiencies:**
  1. **Unequal ensemble sizes:** `ARF(10)` vs `OB(15)` vs `LeveragingBagging(15)` vs `ARF 4-core(15)`, with **no 1-core `ARF(15)` baseline** to isolate parallel scaling from ensemble size.
  2. **Cold-vs-warm JVM bias in baseline timing:** `HoeffdingTree` runs first (`29,412 inst/s`, `0.3385s`) on a cold JVM, whereas `HoeffdingTree_MajorityClass` runs fourth (`55,146 inst/s`, `0.1805s`) on a warm JVM.

### 5. Experience Replay — `VERIFIED` (mechanics), `WEAK / UNSUBSTANTIATED` (scientific effect)
- **Implementation (`VERIFIED`):** `ExperienceReplay` (`10_capymoa_streaming.py:286–317`) uses Vitter's Algorithm R reservoir sampling (`buffer_size=500, replay_batch_size=5, random_seed=42`). In `PrequentialReplayEvaluator` (L345–372), the current instance is **never** added before prediction (`predict -> evaluate -> train(inst) -> add(inst) -> periodic sample() & train(past_inst)` every `replay_interval=10`).
- **Additional training calls & duplicate exposure (`VERIFIED` by simulation):**
  - Performs `995` replay updates × `5` samples = `4,975` extra `train()` calls (`14,930` total `train()` calls, **+50.0% training volume**).
  - Because `add(inst)` executes immediately before `sample()`, `2 / 995` replay steps immediately re-train the just-seen instance on the same step.
  - Across `9,955` instances: `1,353` instances are trained `>1×`, `519` are trained `≥5×`, `108` are trained `≥10×` (max `19×`). Because reservoir sampling over a small early buffer heavily favors early arrivals, the first `100` instances receive **`4.32×` mean training exposure** vs `1.03×` for the last `1,000` instances.
- **Scientific assessment:** On a stationary i.i.d. stream, `ARF` gains `+11` instances (`99.61% -> 99.72%`, `+0.11 pp`), `OB` shows `0.00 pp` net accuracy change (`99.53%`), `HT_MajorityClass` gains `+2.04 pp` (`93.75% -> 95.79%`, plausibly from `4.32×` early exposure accelerating initial splits), and default `HT` gains `+2.12 pp` while still abstaining on `4,997` instances. Without a non-stationary forgetting test or multi-seed significance testing, `+0.11 pp` on ARF is **not scientifically conclusive**.

### 6. Active Learning — `CRITICAL CONFOUND IDENTIFIED`
- **Strategy & accounting (`VERIFIED`):** `ActiveLearningStrategy` (`10_capymoa_streaming.py:540–582`) uses `label_budget=2000`, `uncertainty_threshold=0.5`, `warmup_instances=100`, `random_seed=42` (note: `self.rng` at L551 is **never used**). Margin uncertainty is `1.0 - (top1 - top2)` via `predict_proba()`, defaulting to `uncertainty = 1.0` whenever `predict_proba()` returns `None`.
- **Root explanation of `1,400` vs `108` vs `119` queries (independently traced):**
  - `HoeffdingTree` (default): `1,400` queries = **exact contiguous indices `0..1399`** (`W1=1,000, W2=400, W3–W10=0`). Of these, `100` are warm-up and **`1,300/1,300` (100%) post-warm-up queries were triggered solely by `predict_proba() == None`**, with **`0` genuine margin-uncertainty queries**. At instance `1,400` (`7 × grace_period=200`), the tree makes a split where Naive Bayes / Majority fallback stops returning `None`, margin exceeds `0.5`, querying stops permanently, and the frozen tree preserves `85.85%` forced-decision accuracy (`covered_macro_f1 = 0.9957`) instead of collapsing later.
  - `HoeffdingTree_MajorityClass`: `1,400` queries = **exact same indices `0..1399`** (`100` warm-up + `1,300` root-leaf majority-class margin `< 0.5`), then `0` queries after splitting at `1,400` → identical `93.75%` (`[[3770,615],[7,5563]]`) as full supervision.
  - `AdaptiveRandomForest`: `108` queries = `100` warm-up (`92.6%`) + `2` `None`-triggered + only **`6` actual margin-triggered queries** (`W1=105, W2=2, W8=1`).
  - `OnlineBagging`: `119` queries = `100` warm-up (`84.0%`) + **`12` `None`-triggered (`63.2%` of post-warm-up queries!)** + only **`7` actual margin-triggered queries**.
- **Fairness verdict:** **NOT scientifically fair.** Comparisons mix learners using `1,400` vs `108` vs `119` labels, are dominated by unconditional `100`-instance warm-up (`92.6%` for ARF, `84.0%` for OB), and conflate CapyMOA `None` underflow with uncertainty sampling.
- **Exact experiments required to compare uncertainty sampling vs random querying at matched budgets:**
  1. **Warm-up-only baseline:** `warmup=100, budget=100` (`0` post-warm-up queries) to isolate how much of ARF's `99.03%` / OB's `98.98%` comes solely from the first 100 random warm-up instances.
  2. **Matched-budget uniform random querying:** Sample exact matching budgets (`B ∈ {108, 119, 250, 500, 1000, 1400}`) or Bernoulli query rates (`p ∈ {0.01, 0.02, 0.05, 0.10, 0.15}`) across `≥ 5` seeds per learner.
  3. **Pure uncertainty sampling with smaller warm-up:** Use `warmup ∈ {20, 50}` across matched total budgets (`B ∈ {100, 200, 500, 1000, 1400}`) and log `None`-triggered vs margin-triggered queries separately (and do **not** treat `NaiveBayesAdaptive` underflow `None`s as uncertainty).
  4. Evaluate both on stationary and non-stationary (family-shift) streams.

### 7. Drift Detection — `VERIFIED` (mechanics), `INCONSISTENT` (across scripts), `INVALID` (for physical drift)
- **Implementation (`VERIFIED`):** `ConceptDriftDetector` (`10_capymoa_streaming.py:426–448`) wraps `ADWIN(delta=0.002)`, calls `add_element(0.0 if is_correct else 1.0)` after evaluation and before `train()`, logs **0-based** `evaluated_count`, and calls `self.detector.reset()` on `detected_change()`.
- **Cross-script inconsistency (`CONFIRMED`):** `run_experiments.py` / `10_capymoa_streaming.py` use **0-based** indices (`[127]`) and call `reset()`, whereas `run_adwin_clock_experiment.py:216–224` uses **1-based** indices (`[128]`) and **does not** call `reset()`, and `11_concept_drift_detection.py:34–52` uses 1-based indexing without `reset()` and includes unexecuted `DDM()`.
- **Explanation of `1` HT alert vs `0` others:** Default `HoeffdingTree` experiences ~`95%` error/abstention rate over its first `~128` instances under `NaiveBayesAdaptive` underflow, triggering `1` ADWIN change at index `127`. `HoeffdingTree_MajorityClass`, `ARF`, and `OB` maintain stable low error rates (`0` alerts).
- **Limitation:** A stationary shuffled stream contains zero true concept drift, so ADWIN detection delay, recall of true drift events, and false-positive behavior under non-stationarity remain completely untested.

### 8. Performance and Reproducibility — `CONFOUNDED TIMING` / `PARTIALLY REPRODUCED`
- **Timing boundaries & throughput arithmetic (`VERIFIED`):** `_finalize_prequential_metrics` (`10_capymoa_streaming.py:97–121`) uses `time.perf_counter()` over the per-instance stream loop (`next_instance + predict + evaluate [+ replay/adwin/al] + train`), excluding dataset load, learner init, and file I/O. Arithmetic `9955 / elapsed_time` matches all `18` consolidated rows.
- **Unusually high Replay throughput (`CONFIRMED CONFOUND`):**
  - `HoeffdingTree`: Baseline `29,412.1 inst/s` (`0.3385s`) vs Replay **`60,261.6 inst/s`** (`0.1652s`, **`2.05×` faster** despite `+50%` `train()` calls).
  - `AdaptiveRandomForest`: Baseline `12,197.4 inst/s` (`0.8162s`) vs Replay **`13,613.4 inst/s`** (`0.7313s`, **`1.12×` faster**).
  - `HoeffdingTree_MajorityClass`: Baseline `55,145.6 inst/s` (`0.1805s`) vs Replay **`62,125.0 inst/s`** (`0.1602s`, **`1.13×` faster**).
  - **Cause:** All 5 suites execute sequentially in one JVM process under `--experiment all`. `baseline` absorbs cold JVM / JIT compilation overhead while later suites (`replay`, `drift`, `active_learning`) run hot-compiled Java code. Therefore, **throughput and latency numbers in `outputs/verified_v2/` cannot be used for cross-suite or cross-model speed comparisons**.
- **Process hang on 4-core ARF (`CONFIRMED BUG`):** `AdaptiveRandomForestClassifier(number_of_jobs=4)` leaves MOA's non-daemon Java `ExecutorService` thread pool alive after `online_streaming_parallel_ensembles_results.json` is written, preventing `run_experiments.py` from exiting cleanly.
- **Hashes, versions & config provenance (`VERIFIED` with minor env note):** All `3` dataset SHA-256/MD5 hashes and all `10` `verified_v2` output hashes match `reproducibility_manifest.json` (`0` mismatches). Minor discrepancy: `reproducibility_manifest.json:57` records `JAVA_HOME=/Library/Java/JavaVirtualMachines/temurin-21.jdk/Contents/Home` (shell env override) whereas `config.py:16–19` defaults to `/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home`.

### 9. Research Validity — `MAJOR LIMITATIONS FOR PUBLICATION`
- **Unsupported claims if stated without Phase 3:**
  - Claiming real-world or chronological concept-drift adaptation (stream is shuffled stationary data).
  - Claiming Experience Replay prevents catastrophic forgetting (tested only on i.i.d. stationary data; ARF `+0.11 pp` on 1 seed is not statistically validated).
  - Claiming uncertainty-based Active Learning outperforms random querying or avoids poor splits via margin selection (`92.6%` of ARF labels are warm-up; `100%` of HT post-warm-up queries are `None` abstentions).
  - Claiming speedups or latency regressions across models/suites (confounded by JVM JIT warm-up and `ARF(10)` vs `OB(15)` vs `ARF 4-core(15)` mismatch).
- **Support for proposed title:** Phase 2 establishes a **leak-free, abstention-aware, prequential benchmark foundation**, but **does not yet substantiate a continual-learning / concept-drift research paper** without non-stationary family-shift streams, matched-budget AL baselines, matched ensemble controls, and multi-seed statistical testing.

---

## E. Confirmed Issues and Their Severity

| ID | Severity | Status | File & Location | Evidence & Impact |
|---|---|---|---|---|
| **SCI-1** | **CRITICAL** | `VERIFIED` | [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py#L540-L582) (`ActiveLearningStrategy.should_query`) | `100%` (`1,300/1,300`) of default `HoeffdingTree` and `63.2%` (`12/19`) of `OB` post-warm-up AL queries are triggered by `predict_proba() == None` fallback (`uncertainty=1.0`), not margin uncertainty; `92.6%` of `ARF` queries are unconditional warm-up (`100/108`); `self.rng` (L551) is unused dead code; no random-query baseline exists. |
| **SCI-2** | **HIGH** | `VERIFIED` | [run_experiments.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py#L253-L479), [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py#L97-L121) | JVM cold-vs-warm JIT compilation inside single-process `--experiment all` makes Replay appear `2.05×` faster than Baseline (`60.3k` vs `29.4k inst/s`) despite `+50%` more `train()` calls, invalidating throughput/latency comparisons. |
| **SCI-3** | **HIGH** | `VERIFIED` | [run_experiments.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py#L419-L485), `AdaptiveRandomForestClassifier(number_of_jobs=4)` | Non-daemon Java `ExecutorService` thread pool hangs `run_experiments.py` at exit after saving `online_streaming_parallel_ensembles_results.json`, breaking unattended CLI reproducibility. |
| **SCI-4** | **HIGH** | `VERIFIED` | [run_experiments.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py#L176-L228) & external dataset | Stationarity + extreme single-feature separability (`svcscan.nservices` `99.76%` 1-split accuracy) + single seed (`42`) + unequal ensemble sizes (`ARF=10`, `OB=15`, `ARF 4-core=15`, no 1-core `ARF(15)` control) prevent statistical superiority, parallel scaling, or drift claims. |
| **SCI-5** | **MEDIUM** | `VERIFIED` | [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py#L426-L448) vs [run_adwin_clock_experiment.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_adwin_clock_experiment.py#L216-L224) & [11_concept_drift_detection.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/11_concept_drift_detection.py#L34-L52) | Drift index convention (`0-based` `[127]` vs `1-based` `[128]`) and `ADWIN.reset()` behavior differ across scripts in the same repo. |
| **SCI-6** | **MEDIUM** | `VERIFIED` | [run_experiments.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py#L187) & [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py#L232) | Default `HoeffdingTree` logs `"random_seed": None` when CapyMOA `HoeffdingTree.__init__` defaults `random_seed=0`. Also `28` unique 29-feature collisions (`31` test rows) exist with `train_indices` and `14` duplicates exist inside the test stream (undisclosed). |
| **SCI-7** | **MEDIUM** | `UNVERIFIED` | External offline pipeline (absent from repo) | Feature selection (`feature_schema (1).json`), exact deduplication (`58,596 -> 58,062`), and `seed=42` split creation (`test_indices (2).npy`) cannot be audited from source code in this repository; `dataset_info.json` claims `59` columns (`malware_family`) while `cleaned_dataset.csv` has `58`. |
| **SCI-8** | **LOW** | `VERIFIED` | `outputs/verified_v2/reproducibility_manifest.json` vs `config.py` | Manifest records shell `JAVA_HOME` (`temurin-21.jdk`) rather than `config.py`'s Homebrew default, and `ExperienceReplay` (`add` before `sample`) causes `2/995` same-step immediate re-training and `4.32×` early-instance exposure bias. |

---

## F. Results Independently Reproduced

1. **All `18` consolidated rows' arithmetic & conservation equations** (`accuracy`, `malware_precision/recall/f1`, `benign_precision/recall/f1`, `macro_precision/recall/f1`, `coverage`, `abstention_rate`, `forced_decision` & `raw_2x3` confusion matrices) — **reproduced identically (`0` errors)** from the 5 JSON files in `outputs/verified_v2/`.
2. **All `13` cryptographic checksum sets** (`3` dataset artifacts + `10` `outputs/verified_v2/` files) — **reproduced identically (`0` SHA-256/MD5 mismatches)**.
3. **Exact prequential accuracy & drift positions matching historical `outputs/` JSONs and Phase 1 diagnostic:**
   - Baseline: `HoeffdingTree` (`47.4736%`, `4,726/9,955`, `5,202` abstentions), `ARF(10)` (`99.6082%`, `9,916/9,955`, `6` abstentions), `OB(15)` (`99.5279%`, `9,908/9,955`, `12` abstentions).
   - Replay accuracy: `HT` (`49.5932%`), `ARF` (`99.7187%`), `OB` (`99.5279%`).
   - Drift: `HT` (`47.4736%`, `1` drift @ `[127]`), `ARF` (`0`), `OB` (`0`).
   - Active Learning accuracy & query counts: `HT` (`85.8463%`, `1,400` queries), `ARF` (`99.0256%`, `108` queries), `OB` (`98.9754%`, `119` queries).
   - Parallel Ensembles accuracy: `LeveragingBagging(15, 1c)` (`99.5982%`), `ARF(15, 4c)` (`99.6082%`).
4. **Active Learning query index trace** (`0..1399` for both `HT` configurations; `108` for `ARF`; `119` for `OB`) — **independently reproduced** in a separate read-only trace.

---

## G. Results Not Independently Reproduced / Generated Only Once / Unverified

1. **Single-run execution without independent rerun (`GENERATED ONCE`):**
   - The `outputs/verified_v2/` full-stream `9,955`-instance JSONs themselves were generated once in Phase 2 (though their `HoeffdingTree`, `ARF`, and `OB` baseline metrics independently match the Phase 1 full-stream diagnostic `phase1_ht_diagnostic.json`).
   - `HoeffdingTree_MajorityClass` across `replay` (`95.79%`), `drift` (`93.75%`), and `active_learning` (`93.75%`), plus `LeveragingBagging` and `ARF (4-core)` abstention/Macro-F1 metrics, were generated once in Phase 2.
   - All `elapsed_time`, `throughput_instances_per_sec`, and `latency_us_per_instance` values in `outputs/verified_v2/` were generated once and are **non-reproducible across cold/warm JVM states**.
2. **Migrated standalone scripts not re-executed in Phase 2 (`NOT EXECUTED POST-MIGRATION`):**
   - `run_window_experiment.py` and `run_adwin_clock_experiment.py` were migrated to `metrics_utils` and import-tested only; full sweeps into `outputs/verified_v2/` have not been run.
   - `11_concept_drift_detection.py` (`DDM`) has no saved outputs.
3. **Excluded legacy/advanced scripts (`NOT AUDITED FOR CORRECTNESS IN PHASE 2 / UNVERIFIED`):**
   - `run_nn_experiment.py`, `run_nn_pytorch_experiment.py`, `run_pso_optimization.py`, legacy `outputs/authoritative_*`, `outputs/online_streaming_nn_*`, `outputs/final_figures/*`, and the PDF reports remain uncorrected/unverified per Phase 2 scope.
4. **External offline dataset provenance (`UNVERIFIED` in this repo):**
   - Feature selection (`55 -> 29` features), deduplication (`58,596 -> 58,062`), and `seed=42` split generation (`test_indices (2).npy`) reside outside this repository.

---

## H. Scientific Limitations

1. **Static Snapshot Benchmark, Not Temporal Telemetry:** CIC-MalMem-2022 lacks wall-clock timestamps; the test stream is i.i.d.-shuffled, so real concept drift cannot be observed.
2. **Extreme Single-Feature Separability Ceiling:** One Volatility feature (`svcscan.nservices`) yields `99.76%` accuracy on the test partition, leaving negligible headroom for differentiating strong online ensembles on stationary data.
3. **Single-Seed Determinism (`seed=42`):** Zero multi-seed mean ± std estimates and zero statistical hypothesis tests (McNemar / Wilcoxon).
4. **Immediate Label Oracle:** Standard prequential evaluation assumes instantaneous zero-delay ground truth after every snapshot.
5. **Cross-Split 29-Feature Collisions:** `28` unique 29-feature vectors (`31` test rows) collide with offline training rows, and `14` duplicates exist within the test stream.
6. **Binary Scope Only:** Evaluated only on Benign vs Malware; multi-class family attribution and unseen-family regime shifts remain untested.

---

## I. Required Corrections, Ranked by Priority

### Priority 0 (Mandatory Before Any Paper Claims / Phase 3 Core)
1. **Fix JVM timing & 4-core ARF exit hang:** Add an explicit JVM warm-up pass before timing (and/or isolate benchmarks cleanly) in `run_experiments.py` so throughput/latency is free of JIT cold-start distortion; shut down or daemonize MOA's `ExecutorService` (or cleanly handle shutdown) so `run_experiments.py --experiment all` exits with code `0`.
2. **Overhaul Active Learning protocol:** Separate `predict_proba() == None` abstentions from margin uncertainty, add a **warm-up-only control** and **matched-budget uniform random querying** baselines (`1%`, `5%`, `10%`, `15%`), and remove unused `self.rng` in `ActiveLearningStrategy`.
3. **Equalize ensemble & parallel controls:** Match `ensemble_size=15` across `ARF`, `OB`, and `LeveragingBagging`, and add a **1-core `ARF(15)`** baseline for fair parallel speedup attribution.

### Priority 1 (Required for Publication Quality in Phase 3)
4. **Construct non-stationary malware-family drift streams:** Use `Category` in `cleaned_dataset.csv` to build abrupt, gradual, and recurring family-shift streams with known ground-truth change points to genuinely evaluate ADWIN, `mintClock`, Experience Replay (forgetting mitigation), and frozen offline vs online adaptation.
5. **Multi-seed evaluation & statistical testing:** Run `≥ 5` (ideally `10`) stream seeds and report `mean ± std`, paired McNemar's test, and Wilcoxon signed-rank tests.
6. **Unify ADWIN convention & audit remaining scripts:** Align `run_adwin_clock_experiment.py`, `run_window_experiment.py`, `11_concept_drift_detection.py`, and `run_experiments.py` on one ADWIN `reset()` and indexing convention; rerun migrated window/clock scripts into `outputs/verified_v2/`.
7. **Fix `HoeffdingTree` logged `random_seed` metadata (`0` vs `None`)** and document the `28` cross-split and `14` internal 29-feature duplicate signatures.

### Priority 2 (Hygiene & Final Paper Assembly)
8. Cleanly resolve/retire untraceable legacy NN/PSO artifacts, fix `Academic_Report_FINAL.pdf` Figure 1 (`AEGIS PQC` screenshot) and dataset column-count discrepancies, pin `requirements.txt`, and record the offline feature-selection script / provenance link in `reproducibility_manifest.json`.

---

## J. Phase 2 Approval Recommendation

**Verdict: `APPROVED WITH LIMITATIONS`**

- **What IS approved:** Phase 2's centralized metric engine (`metrics_utils.py`), abstention/coverage reporting, all four repaired evaluators (`10_capymoa_streaming.py`), unit test suite (`8/8` passing), legacy overwrite protection, cryptographic manifest, and verified primary accuracy/confusion-matrix/Macro-F1 results in `outputs/verified_v2/` are **scientifically sound, bug-free, and approved as the verified engineering baseline**.
- **Conditions / Limitations carried into Phase 3:** Do **not** cite Phase 2 throughput/latency values, Active Learning comparisons (`HT` `85.85%` / `ARF` `99.03%`), single-seed Replay deltas (`+0.11 pp`), or ADWIN drift counts as research findings until **Priority 0 and Priority 1** items above are executed and verified in Phase 3.
