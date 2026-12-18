# Chaithanya R Hegde — Evidence-Based Cross-Review of Shivani’s Components

**Reviewer:** Chaithanya R Hegde  
**Partner / Component Lead:** Shivani  
**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Repository:** `CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Date:** 2026-12-18  
**Roadmap Scope:** [CIC_MalMem_Complete_Research_Roadmap.pdf](../../Downloads/CIC_MalMem_Complete_Research_Roadmap.pdf) (§4 & §6 *Technical Audit B*: Online Neural Network, Welford Normalization, ADWIN, `mintClock`, PSO, Experience Replay, Active Learning, Computational Cost)

> **Cross-Review Principle:** Every statement below distinguishes directly inspected code/CSV evidence from unverified or conflicting legacy reports. Saving an output CSV or PDF is **not** accepted as proof of independent verification.

---

## Summary Verification Matrix Across Shivani’s 8 Components

| # | Component | Code Location(s) | Output File(s) Observed | Verification Status | Critical Bugs / Limitations Observed |
|---|---|---|---|---|---|
| **1** | **Online Neural Network (sklearn & PyTorch)** | `run_nn_experiment.py` (`L93–129`), `run_nn_pytorch_experiment.py` (`L104–195`) | `outputs/online_streaming_nn_experiment_*.{csv,json}`, `outputs/online_streaming_nn_pytorch_experiment_*.{csv,json}` | **Partially Verified (`Legacy / Excluded from Main Paper`)** | Baseline comparator loop coerces `None -> 0` (`L248`); single seed `42` only; PyTorch audit `get_params_copy()` every step inflates latency; not migrated to `metrics_utils.py`. |
| **2** | **Welford Online Normalization** | `WelfordOnlineNormalizer` in `run_nn_experiment.py` (`L69`), `run_nn_pytorch_experiment.py` (`L81`), `run_pso_optimization.py` (`L62`) | Same NN/PSO output files | **Implemented in Code (`Legacy Scope`)** | `train()` updates normalizer after `predict()` (`n == forward_count`), and PyTorch `StrictPrequentialPyTorchNN` asserts order (`L145, L194`); however, `run_pso_optimization.py` lacks those assertions, and `run_nn_pytorch_experiment.py::predict()` caches `instance.y_index` early (`L170`). |
| **3** | **ADWIN Drift Detection** | `10_capymoa_streaming.py` (`ConceptDriftDetector`, `L488`), `11_concept_drift_detection.py` (`L24`), `phase2b_constructed_drift_experiment.py` (`L89`) | `outputs/verified_v2/online_streaming_drift_results.json`, `outputs/phase2b/constructed_regime_shift_drift.{csv,json}` | **Verified (Phase 2/2B ADWIN); Unreconciled Legacy** | Phase 2B constructed-shift ADWIN (`RegimeShift A/B`, `0`-based indexing, `reset_on_drift=False`) & Phase 2 drift verified; `11_concept_drift_detection.py` uses `1`-based indexing and has no saved output. |
| **4** | **`mintClock` & Window Sensitivity** | `run_adwin_clock_experiment.py` (`L138–230`), `run_window_experiment.py` (`L134–225`) | `outputs/online_streaming_adwin_clock_experiment_*.{csv,json}`, `outputs/online_streaming_window_experiment_*.{csv,json}` | **Implemented/Migrated Code vs. Stale Legacy CSVs (`Defect`)** | Source scripts were migrated to `metrics_utils.py` & `0`-based index `[127]`, **but saved CSVs still contain stale `1`-based (`[128]`/`[122]`) and coerced `HT F1 = 0.9153` outputs**. |
| **5** | **Particle Swarm Optimization (PSO)** | `run_pso_optimization.py` (`L136–355`); *no script found for `_corrected`* | `outputs/online_streaming_nn_pso_*.{csv,json}`, `outputs/online_streaming_nn_pso_corrected_*.{csv,json}` | **Unverified / Methodologically Flawed (`Legacy`)** | Hardcodes `"drifts": 0` (`L334`); dev split shuffles `train + validation` (`L147–152`) instead of `validation_indices`; blank `elapsed_time`; **`nn_pso_corrected` lacks generating source code in repo**. |
| **6** | **Experience Replay** | `10_capymoa_streaming.py` (`ExperienceReplay`, `L332`; `PrequentialReplayEvaluator`, `L365`) | `outputs/verified_v2/online_streaming_replay_results.json`, `outputs/phase2b/performance_benchmark.{csv,json}` | **Verified for Throughput/Aggregate Acc; `RQ4` Unimplemented** | `K=500` reservoir, `batch=5` every `10` steps adds `4,975` extra `train()` calls and reduces throughput by `-10.0%` to `-17.6%`. **No backward-transfer / forgetting retention experiment implemented (`RQ4` deferred).** |
| **7** | **Active Learning (AL)** | `10_capymoa_streaming.py` (`ActiveLearningStrategy`, `L616`; `RandomQueryStrategy`, `L710`), `phase2b_active_learning_experiment.py` | `outputs/verified_v2/online_streaming_active_learning_results.json`, `outputs/phase2b/active_learning_comparison.{csv,json}` | **Phase 2B Fix Verified; Multi-Seed & Cross-Regime `Pending / LOCKED`** | Abstention decoupling (`query_on_abstention=False`) & exact `random_matched` passed pytest, **but uncertainty AL is single-seed (`s=42`) on `Baseline_29` (`raw`) only**; `HT_MajClass` collapses (`0.3587`); `OB-15` stops early (`62` queries). Does **NOT** establish AL superiority. |
| **8** | **Computational Cost (Shivani Scope)** | `phase2b_performance_benchmark.py` (Replay timing), `phase2b_active_learning_experiment.py` (AL timing), NN/PSO scripts | `outputs/phase2b/performance_benchmark.csv`, `active_learning_comparison.csv`, NN/PSO CSVs | **Verified (Phase 2B Replay & Single-Seed AL); Unverified (NN/PSO/RAM)** | Phase 2B proves Replay overhead `-10.0%` to `-17.6%` (`perf_counter`); AL double-predicts via `learner.predict_proba()` inside `should_query()` (`0.1176 s` query decision overhead on `ARF-15`). Zero RAM/GPU profiling; NN/PSO timings unrepeated. |

---

## Component-by-Component Evidence & Questions for Shivani

### 1. Online Neural Network (`run_nn_experiment.py`, `run_nn_pytorch_experiment.py`)
- **Existing Evidence & Implementation:** `OnlineNeuralNetworkWrapper` uses `sklearn.neural_network.MLPClassifier(hidden_layer_sizes=(64, 32), solver='sgd', lr=0.01, max_iter=1)` (`L99–107`). `StrictPrequentialPyTorchNN` defines `29 → 64 → 32 → 1` (`4,033` parameters, `BCEWithLogitsLoss`, `SGD lr=0.01`, `clip_grad_norm_=1.0`) with explicit parameter-equality checks (`get_params_copy()`, `L148–166`) proving inference does not mutate weights.
- **Outputs:** Single-seed (`s=42`) raw stream runs report `OnlineNeuralNetwork` at `56.04%` accuracy (`F1 = 0.6779`, `1,353 inst/s`, `3` ADWIN drifts) and `StrictPrequentialPyTorchNN` at `99.04%` accuracy (`F1 = 0.9914`, `4,353 inst/s`, `0` drifts).
- **Scientific Limitations:** (1) Comparator baselines (`HT`, `ARF`, `OB`) inside `run_nn_pytorch_experiment.py` (`L248`) coerce `pred=None` into `0`, yielding legacy `HT F1 = 0.9153` and `BN/Macro-F1` confusion; (2) only seed `42` is run; (3) `predict()` reads `instance.y_index` to store `self.last_y` (`L170`), which is bad encapsulation (even though not backpropagated until `train()`); (4) deep `get_params_copy()` every step inflates `229.71 µs` latency; (5) recommended for **exclusion from manuscript scope** per `Phase_3_Experimental_Execution_Plan.md` (`Scope 4`, preserving scripts untouched in repository).
- **Questions for Shivani:**
  1. Do you agree with `Scope 4` excluding legacy `NN/PSO` scripts from the main manuscript while preserving them in the repository audit trail?
  2. Why was `OnlineNeuralNetwork` (`sklearn MLP`) preserved alongside PyTorch after achieving `56.04%` accuracy (`F1=0.6779`), and were `learning_rate` / feature-scaling diagnostics attempted for it?

### 2. Welford Online Normalization (`WelfordOnlineNormalizer`)
- **Existing Evidence:** Implemented identically across `run_nn_experiment.py` (`L69`), `run_nn_pytorch_experiment.py` (`L81`), and `run_pso_optimization.py` (`L62`). Returns zeros for `n < 2` (`self.M2 / self.n` population variance formula + `epsilon = 1e-8`) and updates running mean/`M2` only inside `train()` after backpropagation (`L193`).
- **Verification Status & Limitations:** Strict call ordering (`normalizer.n == forward_count`) is asserted in `run_nn_pytorch_experiment.py` (`L145, L194`) only; `run_pso_optimization.py` omits those assertions. Using population `M2 / n` instead of sample `M2 / (n - 1)` for early `n >= 2` introduces slight early-step variance bias, and zero-vector output on `n = 0, 1` discards input signal for the first two instances.
- **Questions for Shivani:**
  1. Can you confirm why `WelfordOnlineNormalizer` used `M2 / n` rather than unbiased `M2 / (n - 1)` for `n >= 2`?

### 3. ADWIN Concept Drift Detection (`10_capymoa_streaming.py`, `11_concept_drift_detection.py`, Phase 2B Constructed Drift)
- **Existing Evidence:** Phase 2 verified `online_streaming_drift_results.json` (`delta = 0.002`, `0`-based index `[127]` for `HT (NBA)`, `0` alerts for `HT_MajClass`, `ARF-10`, `OB-15`). Phase 2B `phase2b_constructed_drift_experiment.py` tested `RegimeShift A` (`RegimeShift_A_Category_Abrupt`, Spyware → Ransomware → Trojan shifts at `t=[3000, 6000]`: `0` ADWIN alerts across all four learners `HT_MajClass`, `ARF-15`, `OB-15`, and `ARF-15_Replay`) and `RegimeShift B` (`RegimeShift_B_ServiceMasking_FeatureShift`, Service Masking at `t=3000`: `HT_MajClass` emitted `3` ADWIN alerts at `[3039, 3071, 3103]` [detection delay `39`, recovery accuracy `98.4%`], while `ARF-15`, `OB-15`, and `ARF-15_Replay` had `0` alerts).
- **Limitations:** Standalone `11_concept_drift_detection.py` (`58` lines) uses `1`-based indexing (`total += 1`, `L44`), coerces `None` (`pred == inst.y_index` treats `None` as error implicitly but mixes conventions), and has zero saved output files. Constructed shifts in Phase 2B simulate structural shocks, **not authentic chronological malware drift**.
- **Questions for Shivani:**
  1. Should `11_concept_drift_detection.py` be formally archived/marked deprecated in documentation since `10_capymoa_streaming.py` (`PrequentialDriftEvaluator`) and Phase 2B superseded it?

### 4. Window Size & `ADWIN mintClock` Sensitivity (`run_window_experiment.py`, `run_adwin_clock_experiment.py`)
- **Existing Evidence & Observed Discrepancy:** Both scripts exist in repo root (`644` & `730` lines) and show code edits migrating them to `metrics_utils.compute_classification_metrics` and `0`-based indexing (`pos_0based = len(y_true_list) - 1`, `L215`). **HOWEVER, direct inspection of the saved summary CSVs on disk** shows:
  - `outputs/online_streaming_window_experiment_summary.csv` and `outputs/online_streaming_adwin_clock_experiment_summary.csv` still contain **pre-migration legacy outputs**: `HT F1 = 0.9153100775` (binary legacy F1 after `None -> 0` or covered confusion fallacy) and `1`-based `drift_positions = [128]` / `[122]` instead of `0`-based `[127]`/`[121]`!
- **Questions for Shivani:**
  1. Do you confirm that `outputs/online_streaming_window_experiment_summary.csv` and `outputs/online_streaming_adwin_clock_experiment_summary.csv` predate the `metrics_utils.py` and `0`-based indexing code migration in those scripts, and remain stale legacy files excluded from `outputs/verified_v2/`?

### 5. Particle Swarm Optimization (`run_pso_optimization.py`)
- **Existing Evidence:** `10` particles × `10` iterations (`W=0.7, C1=1.5, C2=1.5`) maximizing `0.6 * F1 + 0.4 * Recall` (penalty `0.0` if `lat > 1000 µs`) over `lr ∈ [1e-4, 1e-1]`, `l1 ∈ [16, 128]`, `l2 ∈ [8, 64]`, `clip ∈ [0.1, 5.0]`. Reports `OptimizedPyTorchNN` accuracy `0.997589` (`lr=0.02724, l1=96, l2=54, clip=5.0`).
- **Critical Defects Verified in Code:**
  1. `load_datasets()` (`L147–152`) constructs `dev_indices` by shuffling `all_idx - test_idx_set` (`train + validation` pooled, **not** `validation_indices (2).npy`) using NumPy seed `42`.
  2. `main()` (`L334`) **hardcodes `"drifts": 0, "drift_positions": []`** in the saved JSON with comment *`"we omit detailed drift here for brevity"`* instead of executing ADWIN (`L308` instantiates `adwin = ADWIN(...)` and never calls it!).
  3. `"elapsed_time"` is completely empty (`,,`) in both `nn_pso_summary.csv` and `nn_pso_corrected_summary.csv`.
  4. **Missing Source Provenance:** `outputs/online_streaming_nn_pso_corrected_summary.csv` (`OptimizedPyTorchNN_Corrected`, throughput `5,896.9 inst/s`) has **no corresponding generating Python script** in the repository.
  5. Evaluates `y_true`/`y_pred` via `sklearn` after `ConfigurableOnlineNN.predict()` stores `instance.y_index` inside `predict()` (`L117`).
- **Questions for Shivani:**
  1. Where is the source script that generated `online_streaming_nn_pso_corrected_results.json` and `_summary.csv`, and what specifically was "corrected" between `OptimizedPyTorchNN` (`6,118.7 inst/s`) and `OptimizedPyTorchNN_Corrected` (`5,896.9 inst/s`)?
  2. Do you confirm `run_pso_optimization.py` hardcoded `drifts: 0` and pooled `train + validation` indices, justifying its exclusion from the main paper?

### 6. Experience Replay (`ExperienceReplay`, `PrequentialReplayEvaluator`)
- **Existing Evidence:** Verified code in `10_capymoa_streaming.py` (`L332–485`): reservoir buffer `K = 500`, `batch_size = 5`, `replay_interval = 10` (`seed = 42`). Phase 2 outputs (`outputs/verified_v2/online_streaming_replay_results.json`) show `995` replay updates (`4,975` historical instances trained) on `N = 9,955`. Phase 2B 5-repeat JVM-warmed benchmark confirms median throughput drops by `-10.02%` (`OB-15`) to `-17.56%` (`ARF-15 1-core`).
- **Scientific Limitation:** Reservoir replay updates *uniformly* over past instances of an already-stationary/shuffled stream; **no earlier-category or earlier-regime backward-transfer / forgetting retention experiment was ever executed** (`RQ4` deferred pending supervisor sign-off). Therefore, replay **cannot be claimed to prevent catastrophic forgetting**.
- **Questions for Shivani:**
  1. Since `ExperienceReplay` adds uniform training passes without per-category BWT retention tests, do you concur with retaining Replay strictly as a secondary throughput/constructed-shift diagnostic (`Scope 3`) rather than conducting `RQ4` unless supervisor approves?

### 7. Active Learning (`ActiveLearningStrategy`, `RandomQueryStrategy`, `PrequentialActiveLearningEvaluator`)
- **Existing Evidence:** Repaired in Phase 2B (`10_capymoa_streaming.py`, `L616–871`; `phase2b_active_learning_experiment.py`): cleanly decouples `predict_proba() == None` abstentions from uncertainty margin (`query_on_abstention = False`, adaptive threshold step `0.02` in `[0.005, 0.99]`), logs `queries_by_reason` (`warmup`, `margin_uncertainty`, `abstention`, `random`), and matches `RandomQueryStrategy` to exact realized total queries `Q` (`R = 5` random seeds `[42..46]`). Phase 2B single-seed uncertainty results on `Baseline_29` (`raw`, `s=42`):
  - `ARF-15`: `B=200` → `Q=200` (`Macro-F1 = 0.9914`, `20` skipped abstentions vs. `5`-seed `random_matched` `0.9729 ± 0.0080`); `B=500` → `Q=335` (`Macro-F1 = 0.9933` vs. random `0.9746 ± 0.0109`); `warmup_only (50)` → `0.9665`.
  - `OB-15`: `B=200` & `B=500` both stopped querying after `62` queries (`12` post-warmup queries, `66` skipped abstentions), slightly trailing `warmup_only (50)` (`0.9846` vs. `0.9852` Macro-F1) while exceeding `5`-seed `random_matched (62)` (`0.9786 ± 0.0016` Macro-F1) on single seed `42`.
  - `HT_MajClass`: Collapsed to majority-class prediction (`Macro-F1 = 0.3587` at `B=200` and `B=500` uncertainty; only `1` of `5` random seeds escaped collapse).
  - `HT (NBA)`: Skipped all `9,905` post-warmup instances (`50` warmup queries only, `0.0019` Macro-F1 [`0.001905`], `0.27%` coverage).
- **Critical Limitation:** Because `uncertainty_adaptive_margin` ran on **`1` seed (`s = 42`) only**, and cross-regime (`E2, E3a, E3b, E4`) multi-seed AL has not yet executed (`Phase 3 LOCKED`), **current results do NOT establish statistically reliable superiority of uncertainty AL over random AL**. Additionally, calling `learner.predict_proba(instance)` inside `should_query()` re-evaluates the MOA learner after `learner.predict()` has already executed, adding query-decision latency (`0.1176 s` on `ARF-15` `B=500`).
- **Questions for Shivani:**
  1. Have we confirmed why `OB-15` stopped triggering `margin_uncertainty` queries after `12` post-warmup queries on `s=42` (`adaptive_threshold` drifting up too fast vs. confident margin collapse), and do we expect this behavior to repeat across seeds `[42..51]` in Phase 3?
  2. Before unlocking Phase 3, please review and confirm `Phase_3_Experimental_Execution_Plan.md` Designs `D1–D5` and the `m_global = 20` vs. `30` Holm threshold constraint (`p_holm_global_rq3b`).

### 8. Computational Cost (Shivani-Led Components)
- **Existing Evidence:** Replay (`5`-repeat JVM-warmed) and single-seed AL decomposed wall-clock times (`predict_time_sec`, `train_time_sec`, `query_decision_time_sec`) exist in `outputs/phase2b/performance_benchmark.csv` and `active_learning_comparison.csv`.
- **Limitations:** Peak RAM, JVM heap RSS, CPU thread utilization under `4`-core `ARF`, and NN/PSO `5`-repeat warmed timings were never collected; `query_decision_time_sec` reflects double MOA evaluation (`predict` + `predict_proba`).
- **Questions for Shivani:**
  1. Should `phase3_active_learning_multiseed.py` log total `query_decision_time_sec` as already specified in `§3.1` telemetry so AL annotation-selection overhead vs. `random_matched` can be fairly quantified?
