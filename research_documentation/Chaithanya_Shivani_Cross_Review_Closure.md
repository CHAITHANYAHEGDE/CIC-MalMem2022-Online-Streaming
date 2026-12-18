# Chaithanya–Shivani Technical Cross-Review Closure

**Reviewer:** Chaithanya R Hegde  
**Partner / Component Lead:** Shivani  
**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Date:** 2026-12-18  
**Verification Standard:** Every finding below cites directly inspected code lines, JSON/CSV artifacts, and a fresh read-only `OB-15` vs. `ARF-15` margin diagnostic. Items requiring Shivani’s confirmation are marked **`PENDING SHIVANI CONFIRMATION`** — partner sign-off is **NOT** assumed or fabricated.

---

## 1. Executive Classification Across Issues A–E

| Area | Summary Finding | Audit Category |
|---|---|---|
| **A. PSO Experiment** | `run_pso_optimization.py` hardcodes `"drifts": 0` (`L334`), pools `train + validation` (`L147–152`), omits `elapsed_time` in CSV, caches `instance.y_index` inside `predict()` (`L117`), uses pre-`metrics_utils` positive-class sklearn metrics (`None` not checked), and lacks source code for `online_streaming_nn_pso_corrected_*`. | **Confirmed Defects (`EXCLUDE`)** + **Missing Source Provenance (`PENDING SHIVANI`)** |
| **B. Neural Network Experiments** | Both `run_nn_experiment.py` and `run_nn_pytorch_experiment.py` coerce comparator `None -> 0` (`L180`, `L248`), producing internally inconsistent `HT` `acc=0.4747` vs `F1=0.9153` (`metrics_utils` forced `Macro-F1 = 0.3224`); `predict()` caches `instance.y_index` (`L170`) though `backward()` runs strictly in `train()` (`L185`); `sklearn MLP` failed at `56.04%`. | **Confirmed Defects (`EXCLUDE` from Main Manuscript)** *(Weight-immutability check in PyTorch `L148–166` is valid)* |
| **C. ADWIN & Window Experiments** | Migrated scripts (`run_window_experiment.py`, `run_adwin_clock_experiment.py`) now import `metrics_utils` and use `0`-based indexing (`[127]`, `[121]` read-only verified!), **but** never re-executed into `outputs/verified_v2/`, leaving `Sep 15` legacy CSVs stale; **`mintClock = 16` was never in `CLOCK_VALUES = [1, 8, 32, 64, 128, 256, 512, 1000, 2000, 5000]`** (`L98`). | **Code Fixed / Stale Top-Level CSVs** (`ARCHIVE` / re-run optional outside manuscript core) |
| **D. `OB-15` Early Stopping in AL** | Read-only diagnostic (`seed=42`, `B=500`, `W=50`) proves `OB-15` stops querying at `Q=62` (`50` warmup + `12` margin, `66` skipped abstentions) because `98.81%` (`9,720 / 9,837`) of post-warmup `OB-15` predictions have **`margin == 1.0`** (`uncertainty = 0.0`) while `adaptive_threshold` decays to `0.005`. | **Valid Expected Model+Strategy Behavior (`RETAIN` in Manuscript & Phase 3)** |
| **E. Experience Replay** | Phase 2B 5-repeat JVM-warmed benchmark proves `-10.02%` to `-17.56%` median throughput overhead (`perf_counter`); zero backward-transfer (`BWT`) or forgetting-prevention measurements exist (`RQ4` deferred). | **Valid Benchmark for Overhead Only (`RETAIN` as Secondary Diagnostic; Forgetting Claims `EXCLUDED`)** |

---

## 2. Detailed Issue-by-Issue Technical Closure

### Issue A — PSO Optimization Experiment (`run_pso_optimization.py`)
1. **Confirmed Defects:**
   - **Hardcoded Zero Drift (`run_pso_optimization.py:308–335`):** `adwin = ADWIN(delta=ADWIN_DELTA)` is instantiated on `L308`, never updated on stream errors, and `L334` literally writes `"drifts": 0, "drift_positions": []` with inline comment *"we omit detailed drift here for brevity"*.
   - **Train + Validation Split Pooling (`L147–152`):** Constructs `dev_indices` from shuffled `set(range(len(df_all))) - set(test_indices)` (`train_indices + validation_indices = 48,107` rows) rather than isolating `validation_indices (2).npy` (`8,795` rows), conflating offline `StandardScaler` training pool with online hyperparameter tuning.
   - **`predict()` Caches Ground-Truth Label (`L117`) & Positive-Class Only Metrics (`L185–191`):** Stores `self.last_y = float(instance.y_index)` inside `predict()` (poor interface encapsulation even though loss/step executes inside `train()`); reports positive-class `sklearn` F1 rather than Macro-F1 or abstentions; leaves `elapsed_time` blank (`,,`) in `outputs/online_streaming_nn_pso_summary.csv`.
   - **Missing Generating Script for `_corrected` Artifacts:** `outputs/online_streaming_nn_pso_corrected_results.json` and `_summary.csv` (`OptimizedPyTorchNN_Corrected`, rounded `"learning_rate": 0.02724`, throughput `5,896.91` vs. `6,118.68 inst/s`, identical `0.997589` accuracy and `"drifts": 0`) have **no generating `.py` file** anywhere in the working tree or `git log`.
2. **Reproducibility & Validity Assessment:** The `PSO` hyperparameter selection loop is single-seed (`seed=42`, unrepeated timing via `time.time()`), contains missing source code for `_corrected`, hardcodes `"drifts": 0`, and sits outside verified `metrics_utils.py`. It is **NOT scientifically defensible** for primary manuscript claims (`Scope 4`: `EXCLUDE` from manuscript, preserve scripts/outputs untouched).

### Issue B — Neural Network Experiments (`run_nn_experiment.py`, `run_nn_pytorch_experiment.py`)
1. **Confirmed Defects vs. Valid Elements:**
   - **Invalid Baseline Metric Comparison (`run_nn_experiment.py:175–200`, `run_nn_pytorch_experiment.py:243–278`):** When evaluating CapyMOA comparators (`HoeffdingTree`, `ARF-10`, `OB-15`) in the same script, `correct += 1` only triggers when `pred == inst.y_index` (`None != label` → accuracy `47.47%` for `HT`), **yet `y_pred.append(pred if pred is not None else 0)` coerces every `None` into Benign class `0` before `precision_score/recall_score/f1_score`**! Because `4,355 / 4,385` Benign instances returned `None`, coercing `None -> 0` artificially turned them into True Negatives for `sklearn`, yielding binary `HT F1 = 0.915310` despite `Accuracy = 47.47%`, and never computing `Macro-F1`, `Benign F1`, or `abstention_count`. Contrast with centralized `metrics_utils.py`: `HoeffdingTree` forced `Macro-F1 = 0.322413` (`coverage = 47.74%`, `5,202` abstentions).
   - **1-Based Drift Indexing:** `drift_positions.append(len(y_true))` (`run_nn_experiment.py:187`, `run_nn_pytorch_experiment.py:257`) logs `1`-based `[128]` rather than `0`-based `[127]`.
   - **`predict()` Caching `instance.y_index` (`run_nn_pytorch_experiment.py:170`):** `StrictPrequentialPyTorchNN.predict()` reads `instance.y_index` to cache `self.last_y`, breaking strict blind-prediction encapsulation (`train(instance)` already receives `instance`), **though Valid Behaviour** is confirmed for parameter immutability during `predict()` (`get_params_copy()` equality assertions `L148–166`, plus `normalizer.n == forward_count` and `WelfordOnlineNormalizer.update()` running post-step in `train()` `L193`).
   - **Timing & Single Seed:** Uses `time.time()` single pass (`seed=42` only); per-step `get_params_copy()` tensor cloning inflates `StrictPrequentialPyTorchNN` latency (`229.71 µs`).
2. **Disposition:** Preserved in repository audit trail only (`Scope 4`: `sklearn MLP` rejected at `56.04%`; PyTorch NN excluded from CIC-MalMem-2022 paper scope without Phase 3 re-implementation).

### Issue C — ADWIN & Window Sensitivity Experiments (`11_concept_drift_detection.py`, `run_window_experiment.py`, `run_adwin_clock_experiment.py`)
1. **Verified Code vs. Stale CSV Mismatch:**
   - Both `run_window_experiment.py` (`W ∈ {500, 1000, 2000, 5000}`) and `run_adwin_clock_experiment.py` (`CLOCK_VALUES = [1, 8, 32, 64, 128, 256, 512, 1000, 2000, 5000]`) **were migrated** in code to `compute_classification_metrics` (`metrics_utils.py`), `0`-based drift indexing (`pos_0based = len(y_true_list) - 1`), and `OUTPUT_DIR = outputs/verified_v2/`.
   - **Why `mintClock = 16` was absent:** `CLOCK_VALUES` (`run_adwin_clock_experiment.py:98`) was defined as `[1, 8, 32, 64, 128, 256, 512, 1000, 2000, 5000]` — **`16` was never included in the grid** (a documentation typo/omission expectation in earlier review notes, not a missing script value).
   - **Why historical CSVs diverge from current scripts:** Neither migrated script was re-run into `outputs/verified_v2/` (`outputs/verified_v2/` has zero `window` or `adwin_clock` files). Thus, top-level `outputs/online_streaming_adwin_clock_experiment_summary.csv` and `outputs/online_streaming_window_experiment_summary.csv` (dated Sep 15) still carry stale `HT` positive-class `F1 = 0.9153100775` and `1`-based `[128]`/`[122]` indices (`adwin_clock` JSON also has `[122]` at `clock=1` and `[128]` at `clock=8..1000`), while `online_streaming_window_experiment_results.json` already recorded `0`-based `[127]`.
   - **Read-Only Reproducibility Check Executed (non-mutating):** Direct read-only run of `HoeffdingTree + ADWIN(delta=0.002)` at `mintClock = 1, 8, 32` using `PrequentialDriftEvaluator` reproduced `acc = 0.474736`, `Macro-F1 = 0.322413`, `abst = 5,202`, `drifts_0based = [121], [127], [127]` (`= 1`-based `[122], [128], [128]`) — proving `100%` exact algorithmic equivalence without altering protected files.
   - **`11_concept_drift_detection.py` (`58` lines):** Standalone `1`-based (`total += 1`, `L44`) stub with no saved output files; superseded by `PrequentialDriftEvaluator` and Phase 2B constructed-regime shifts (`RegimeShift A/B`, `E4`).

### Issue D — `OB-15` Early Stopping in Active Learning (`Valid Expected Behavior`)
1. **Direct Read-Only Diagnostic Verification (`stream_seed = 42`, `unshuffled test_indices` matching `phase2b_active_learning_experiment.py`, `B = 500`, `W = 50`, `threshold_step = 0.02`, `min_threshold = 0.005`, `query_on_abstention = False`):**
   - Verified numbers from `outputs/phase2b/active_learning_comparison.json`:
     - `OB-15`: `warmup_only (50)` → `Macro-F1 = 0.985218`; `uncertainty_adaptive_margin (B=200 & B=500)` → stops at **`Q = 62` queries** (`50` warmup + `12` margin_uncertainty, `66` skipped abstentions, `Macro-F1 = 0.984608`); `random_matched (Q=62, 5 seeds)` → `Macro-F1 = 0.978645 ± 0.001577`. *(Note: earlier draft `Chaithanya_Shivani_Cross_Review.md` accidentally misquoted `OB-15` AL/warmup/HT numbers from an older draft table; exact `active_learning_comparison.json` values are verified here and corrected.)*
     - `ARF-15`: `warmup_only (50)` → `Macro-F1 = 0.966500`; `uncertainty (B=200)` → `Q=200` (`Macro-F1 = 0.991439`, `20` skipped abstentions); `uncertainty (B=500)` → **`Q=335` queries** (`Macro-F1 = 0.993275`, `20` skipped abstentions).
     - `HT (NBA)` (`B=500`): `Q = 50` warmup only, `9,905` post-warmup abstentions skipped, `Macro-F1 = 0.001905` (`coverage = 0.002712`).
   - **Root Cause Proved Empirically:** Logging `learner.predict_proba(inst)` across all `9,955` instances explains `OB-15`'s `62`-query cap completely:
     - In `OB-15` (non-subspace `15`-tree bagging on strongly separable `svcscan` features), **`9,720 / 9,837` (`98.81%`)** of valid post-warmup predictions receive unanimous vote probability **`margin = 1.000000` (`uncertainty = 0.0`)** (`median = 1.0`, `p5 = 1.0`, `p1 = 0.999635`).
     - Across the entire `9,837`-instance post-warmup stream, only `97` instances ever have `uncertainty >= 0.005` (`min_threshold`); most occur early while `current_threshold` is still decaying geometrically (`× 0.98` per confident instance from `0.5` down to `0.005`), leaving only **`12` threshold crossings** (`steps 58..8347`: first `5` at `steps 58, 129, 132, 140, 284`, last at `step 8,347`).
     - By contrast, `ARF-15`'s per-split random feature subspaces diversify tree votes (`8,307` with `margin = 1.0`, `314` post-warmup instances with `uncertainty >= 0.005`), enabling `285` post-warmup uncertainty queries (`Q = 335`).
2. **Disposition:** **Valid expected interaction between unanimous bagging ensemble confidence and `min_threshold = 0.005`**, NOT an implementation bug. **`OB-15` MUST remain in the manuscript and Phase 3 (`Protocol 3A + 3B`)**, because exposing how ensemble diversity (`ARF` vs. `OB`) governs AL query utilization is directly scientifically informative!

### Issue E — Experience Replay (`10_capymoa_streaming.py`, `Phase 2B`)
1. **Verified Facts:** `ExperienceReplay(buffer_size=500, replay_batch_size=5, random_seed=42)` + `PrequentialReplayEvaluator(replay_interval=10)` executes `995` replay bursts (`4,975` additional `train()` calls) over `N = 9,955`. Under `5`-repeat JVM-warmed benchmarking (`outputs/phase2b/performance_benchmark.csv`), Replay reduces median throughput consistently across all `6` baselines by **`-10.02%` (`OB-15`) to `-17.56%` (`ARF-15 1-core`)**, resolving the single-run Phase 2 cold-JVM timing anomaly.
2. **Supported vs. Excluded Claims:** Computational overhead and aggregate prequential accuracy shifts are **verified and supported**. Catastrophic-forgetting prevention and earlier-category backward transfer (`BWT`) were **never measured** (`RQ4` deferred per Scope 1) and **MUST remain excluded**.

---

## 3. Unresolved Questions Requiring Shivani’s Confirmation (`PENDING SHIVANI`)

*(Nothing below has been signed off by Shivani yet.)*
1. **Source provenance of `55 -> 29` feature selection:** Confirm exact script/notebook from `/Users/shivanimr/...` that generated `feature_schema (1).json` (and whether its logic matches our reconstructed train-only 3-stage pipeline).
2. **Missing source script for `online_streaming_nn_pso_corrected_*`:** Supply or confirm archival/exclusion of the missing `_corrected` PSO script and confirm Scope 4 exclusion of all legacy NN/PSO scripts from the manuscript.
3. **Stale `mintClock` / Window CSVs & `11_concept_drift_detection.py`:** Confirm that top-level `Sep 15` `window` / `adwin_clock` CSVs and `11_concept_drift_detection.py` remain archived outside `outputs/verified_v2/`.
4. **Scope 3 (`Replay`/`ADWIN` secondary only) & Phase 3 AL parity (`OB-15` behavior, `WelfordOnlineNormalizer` `M2 / n` legacy deprecation):** Confirm concurrence prior to Phase 3 launch once supervisor `D1–D6` approvals are received.
