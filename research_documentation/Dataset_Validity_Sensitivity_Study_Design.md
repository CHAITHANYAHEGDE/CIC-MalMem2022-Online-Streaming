# Dataset Validity Sensitivity Study Design (CIC-MalMem-2022)

**Document Status:** Experimental Design Only (**NOT Executed** — Cleared Pre-Execution Check, Pending Execution Authorization)  
**Target Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Prerequisite Audit:** [Stage_1B_CIC_MalMem_Dataset_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_CIC_MalMem_Dataset_Audit.md)  
**Pre-Execution Verification:** [Stage_1B_Final_PreExecution_Check.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_Final_PreExecution_Check.md)  
**Baseline Reference Runs (Must Remain Untouched):** `outputs/verified_v2/` and `outputs/phase2b/`

---

## 1. Study Purpose, Preservation Rules, and Common Controls

### 1.1 Purpose
This study specifies five controlled sensitivity experiments (**E1–E5**) plus a binary-hash sensitivity check (**S1**) to empirically quantify how key structural properties identified in the Stage 1B audit of Carrier et al. (2022) affect our verified online streaming results on CIC-MalMem-2022:
1. Dependency on `svcscan.nservices` and the four `svcscan.*` service-count features (**E1**, **E2**, **E5**).
2. Sensitivity to `10×` repeated snapshots per malware execution and shuffled vs. contiguous execution ordering (**E3**, **E4**).
3. Sensitivity to the `7` cross-category SHA-256 hashes (`70` test malware observations) shared between offline `train_indices` (`Trojan-Emotet`) and `test_indices` (`Spyware-180solutions`) (**S1**).

### 1.2 Benchmark Preservation Guarantees
- **Zero Modification of Existing Benchmarks:** Historical `outputs/`, Phase 2 `outputs/verified_v2/`, Phase 2B `outputs/phase2b/`, frozen split indices (`train_indices (2).npy`, `validation_indices (2).npy`, `test_indices (2).npy`), and `preprocessor.joblib` MUST remain unmodified.
- **Output Isolation:** When approved for future execution, all outputs from E1–E5 shall be written exclusively under a dedicated directory such as `outputs/sensitivity_study/`.

### 1.3 Common Controlled Variables (Held Constant Unless Varied by Experiment Design)
- **Learners (Matched Fair Controls from Phase 2B):**
  1. `HoeffdingTree` (`default` / `NaiveBayesAdaptive`)
  2. `HoeffdingTree` (`leaf_prediction="MajorityClass"`)
  3. `AdaptiveRandomForest` (`n_estimators=15`, `n_jobs=1` single-core deterministic control)
  4. `OnlineBagging` (`ensemble_size=15`)
  - *Optional Secondary Check:* Attach `ADWIN` drift monitoring (`reset_on_drift=False`, 0-based indexing) in E1–E5 to empirically test whether feature removal/masking or execution grouping alters ADWIN alert counts (without assuming causality in advance).
- **Base Feature Schema & `svcscan` Scope:** Frozen 29-feature schema ([feature_schema (1).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/feature_schema%20(1).json)). Although the released 55-feature CSV contains `7` `svcscan.*` columns (`svcscan.nservices`, `svcscan.kernel_drivers`, `svcscan.fs_drivers`, `svcscan.process_services`, `svcscan.shared_process_services`, `svcscan.interactive_process_services`, `svcscan.nactive`), three (`fs_drivers`, `shared_process_services`, `interactive_process_services`) are **already absent** from the 29-feature schema. The remaining **`4` `svcscan.*` features in the 29-feature schema** are `svcscan.nservices` (`index 0`), `svcscan.kernel_drivers` (`index 1`), `svcscan.nactive` (`index 13`), and `svcscan.process_services` (`index 16`), alongside **`25` non-`svcscan` behavioral/memory features** (`dlllist` [2], `handles` [5], `pslist` [3], `ldrmodules` [3], `malfind` [3], `psxview` [6], `callbacks` [2], `modules` [1]).
- **Dual-Representation Preprocessing Protocol (`std` vs. `raw`) & Train-Only Fit Boundaries:**
  - *Existing Benchmarks Preserved:* The existing Phase 2 (`outputs/verified_v2/`) and Phase 2B (`outputs/phase2b/fair_comparison_multiseed.json`) online tree benchmarks operate on **raw unscaled features (`preprocessor=None`)**, while the frozen `preprocessor.joblib` (`StandardScaler` fitted exclusively on `train_indices`, `39,312` rows) defines the **standardized representation**. Both representations are evaluated cleanly here:
  - **`std` (Standardized Representation):** Frozen `preprocessor.joblib` is used **untouched** for all 29-feature experiments (`Baseline-29`, `E3`, `E4`, `E5`, `S1`). For `E1` (`28` features) and `E2` (`25` features), dedicated feature-specific `StandardScaler` instances (`scaler_e1`, `scaler_e2`) are fitted **exclusively on `train_indices` (`39,312` rows)** in memory and verified via runtime assertions (`max|mean_diff| < 1e-12`, `max|scale_diff| < 1e-12` vs. the corresponding slices of `preprocessor.joblib`). No test-stream statistics are ever used to fit or refit any preprocessor.
  - **`raw` (Unscaled Representation, `preprocessor=None`):** Preserves direct apples-to-apples alignment with untouched Phase 2 / Phase 2B benchmarks (with `E5` masking defined affinely consistently in raw space via `mu_train` and raw `train_indices` draws).
  - *Cross-Split Binary Hash Provenance Disclosure:* `7` SHA-256 binaries in `test_indices` (`Spyware-180solutions`, `70` test rows) also appear under `Trojan-Emotet` in `train_indices` (`67 / 39,312 = 0.17%` of `train_indices`, used only for unsupervised `StandardScaler` fitting and never seen by online learners; all `557` test malware runs have unique SHA-256 hashes).
- **Evaluation Protocol:** Strict **predict → evaluate → train** prequential ordering; centralized `metrics_utils.py` (`evaluate_predictions` with forced-decision metrics, covered-only metrics, raw 6-cell outcome matrix, abstention count/rate, and coverage); `shutdown_moa_executor()` cleanup.
- **Multi-Seed Replication:** Run every arm across **`5` random seeds (`42, 43, 44, 45, 46`)**. Report `mean ± SD`, `median [min, max]`, and paired seed-matched deltas ($\Delta = \text{Condition} - \text{Original 29-Feature Baseline}$).

---

## 2. Experiment Specifications (E1–E5)

### Experiment E1 — All 29 Features vs. Excluding `svcscan.nservices`

- **Research Question:** To what extent does online streaming detection performance across the `9,955`-instance test stream depend specifically on the single top univariate discriminator `svcscan.nservices`?
- **Hypothesis:**
  - $H_{0}$ (Redundant Signal): Excluding `svcscan.nservices` produces negligible degradation ($\le 0.005$ drop in Macro-F1 across ARF-15 and OB-15) because correlated service/library features (`svcscan.kernel_drivers`, `dlllist.avg_dlls_per_proc`, `handles.*`) compensate.
  - $H_{1}$ (Single-Feature Dependency): Excluding `svcscan.nservices` degrades performance, particularly for single-tree `HoeffdingTree` models or abstention rates.
- **Independent Variable:** Feature subset with two levels:
  - `Baseline-29`: All `29` features in `feature_schema (1).json`.
  - `Ablated-28`: `28` features (`Baseline-29` minus the single feature **`['svcscan.nservices']`**, `index 0`).
- **Controlled Variables:** Identical `9,955`-instance test stream (`4,385` Benign, `5,570` Malware across `557` runs), identical per-seed shuffle order (`seeds 42..46`), identical learner hyperparameters, identical `train_indices`-fit scaling parameters on retained columns, and identical prequential predict → evaluate → train loop. (Note: Feature-count reduction from `29` to `28` leaves $\lfloor\sqrt{29}\rfloor = \lfloor\sqrt{28}\rfloor = 5$, avoiding subspace-size change in ARF-15—verify exact subspace parameter in CapyMOA.)
- **Evaluation Metrics:** Accuracy (forced-decision), Macro-F1, Malware Precision/Recall/F1, Benign Precision/Recall/F1, Abstention count/rate, Coverage, Covered-only Accuracy/Macro-F1, paired seed-by-seed $\Delta\text{Macro-F1}$ vs. `Baseline-29`, and per-instance timing (predict + train ms).
- **Expected Interpretation:**
  - *If performance remains near-unchanged ($\approx 99\%$):* Performance is not solely brittle to removing `svcscan.nservices` alone, because redundant features in `Baseline-29` (such as `svcscan.kernel_drivers` or `dlllist.*`) preserve separability.
  - *If performance drops substantially or `HoeffdingTree` abstentions rise:* `svcscan.nservices` acts as a primary structural shortcut for online trees.
- **Limitations:** Removing `svcscan.nservices` drops one column (`d = 28` vs. `d = 29`) rather than keeping input dimensionality identical (addressed in **E5**), and leaves the remaining three `svcscan.*` features—especially `svcscan.kernel_drivers` (`AUC = 0.9949`)—active (addressed in **E2**).

---

### Experiment E2 — All 29 Features vs. Excluding All `svcscan.*` Features

- **Research Question:** How accurately do online streaming models detect unseen malware families when all Windows Service Control Manager (`svcscan.*`) features are removed, leaving only the `25` process, DLL, handle, loader, injection, module, and callback features?
- **Hypothesis:**
  - $H_{0}$ (Multi-Plugin Behavioral Separability): Excluding all `4` `svcscan.*` features still yields strong Macro-F1 because `dlllist.avg_dlls_per_proc` (`AUC = 0.9990`), `handles.*`, `ldrmodules.*`, `malfind.*`, and `psxview.*` capture malware memory anomalies.
  - $H_{1}$ (Service-Baseline Reliance): Removing all `svcscan.*` features produces measurable accuracy/recall reduction or slower prequential convergence, exposing reliance on service-count artifacts.
- **Independent Variable:** Feature subset with two levels:
  - `Baseline-29`: All `29` features.
  - `No-Svcscan-25`: `25` features (`Baseline-29` minus **all 4** `svcscan.*` features present in the 29-feature schema: **`['svcscan.nservices', 'svcscan.kernel_drivers', 'svcscan.nactive', 'svcscan.process_services']`**, `indices 0, 1, 13, 16`). Note that `svcscan.fs_drivers`, `svcscan.shared_process_services`, and `svcscan.interactive_process_services` are already outside the 29-feature baseline.
- **Controlled Variables:** Identical `9,955`-instance stream, identical per-seed stream orderings (`seeds 42..46`), identical learner configurations, identical `StandardScaler` statistics on retained columns, and strict prequential ordering.
- **Evaluation Metrics:** Same full metric suite as E1 (`metrics_utils.py`), plus optional ADWIN alert count tracking to test whether non-`svcscan` error streams trigger drift alerts differently, and comparison across the three held-out test families (`Ransomware-Ako`, `Spyware-180solutions`, `Trojan-Reconyc`).
- **Expected Interpretation:**
  - *If ARF-15 / OB-15 remain high (e.g., $>97\%$ Macro-F1):* Online ensembles genuinely learn multi-plugin memory signatures beyond `svcscan.*`, though feature-distribution separation (e.g., in `dlllist.avg_dlls_per_proc`) still warrants separate inspection.
  - *If performance drops materially or diverges across families:* Service-count telemetry accounted for a substantial share of baseline performance, and obfuscation-related plugins provide harder, more variable signal.
- **Limitations:** Changing dimensionality from `29` to `25` alters ARF's default random subspace count ($\sqrt{d}$), confounding dimensionality reduction with feature-content removal—a limitation specifically controlled in **E5**. Removing `svcscan.*` also cannot rule out environment differences reflected in non-service plugins (`dlllist`, `handles`).

---

### Experiment E3 — Original Repeated Malware Observations vs. One Selected Dump per Malware Execution

- **Research Question:** How does prequential performance targeting **Estimand 2** (generalization to unseen malware executions, using 1 observation per execution) compare against the original mixed-estimand stream containing all `10` repeated snapshots per malware execution?
- **Hypothesis:**
  - $H_{0}$: Restricting malware to 1 dump per execution yields similar Macro-F1 to a length-matched repeated-observation control (differences driven primarily by `N = 995` stream length rather than within-run repetition).
  - $H_{1}$: Restricting malware to 1 dump per execution yields lower Macro-F1 and higher cross-seed variance than the length-matched repeated-malware control, quantifying the optimistic effect of repeatedly observing the same execution in the original stream.
- **Independent Variable:** Malware execution sampling regime with multiple levels:
  - `Full-10x-Stream` (`N = 9,955`): Original stream (`5,570` malware from `557` runs × `10` dumps + `4,385` benign).
  - `Malware-1Dump-Fixed-Early` (`-1.raw` only), `Malware-1Dump-Fixed-Mid` (`-5.raw` only), `Malware-1Dump-Fixed-Late` (`-10.raw` only), and `Malware-1Dump-Random` (1 dump drawn uniformly at random per `run_id` using each seed `42..46`), each containing exactly `557` distinct malware executions (`1` per `run_id`).
  - **`E3a-LengthMatched-10x` (`N = 1,000`):** Randomly sample **`56` complete malware `run_id`s × `10` dumps = `560` malware rows** (preserving the exact `10×` within-run repetition structure of the full stream) + **`440` benign rows** per seed (`56.00%` Malware, closely matching `N = 995` and the `55.95%` test-stream malware prior), so shorter online learning horizon is cleanly separated from execution deduplication.
- **CRITICAL — Explicit Benign Class Handling Protocol:**
  - Because every benign row in `cleaned_dataset.csv` has `Filename == "Benign"` (session IDs and real-vs-SMOTE provenance are absent and cannot be reconstructed), benign executions **cannot** be deduplicated to one dump per session.
  - To avoid confounding execution deduplication with extreme class shift or missing benign controls, evaluate two complementary, separately reported sub-designs:
    - **E3a (Prior-Matched & Length-Controlled — Primary):** Pair the `557` deduplicated malware rows with **`438` randomly sampled benign rows** per seed (`N = 995`; `55.98%` Malware vs. `55.95%` in full test split) alongside **`E3a-LengthMatched-10x`** (`N = 1,000`).
    - **E3b (Full Benign Pool Retained — Secondary):** Pair the `557` deduplicated malware rows with all **`4,385` benign rows** (`N = 4,942`, constructed `11.27%` Malware ratio — not representative of real-world prevalence) to measure performance under a constructed benign-heavy imbalance while keeping malware execution-unique.
- **CRITICAL — Non-Execution-Independence Disclosure:**
  - **E3 enforces one-observation-per-execution independence ONLY for the malware class (`557` unique `run_id`s / `557` unique SHA-256 hashes).** Because benign session IDs and SMOTE provenance are unknown in CIC-MalMem-2022, benign rows may still contain multiple captures from the same session or synthetic SMOTE neighbors. **E3 MUST NEVER be described or reported as "fully execution-independent."**
- **Controlled Variables:** Same 4 learners, `Baseline-29` features (plus optional check with `No-Svcscan-25`), same `StandardScaler`, `seeds 42..46`, and predict → evaluate → train protocol.
- **Evaluation Metrics & Stratified Repeated-Observation Reporting:** Accuracy, Macro-F1 (primary under E3b imbalance), Malware Precision/Recall/F1, Benign Precision/Recall/F1, Abstention rate/coverage, across-seed SD, paired deltas between `Malware-1Dump-*` and both `Full-10x-Stream` and `E3a-LengthMatched-10x` (reported separately for `E3a` and `E3b`), **and explicit 4-block repeated-observation decomposition** (`first_malware_obs`, `subsequent_malware_obs`, `all_malware_obs`, and `benign_only`, with missing benign execution identities disclosed on every record). Note that in shuffled `E3a-LengthMatched-10x`, `first_malware_obs` identifies the **first-seen occurrence in shuffled stream order** (not chronological Dump 1), whereas in single-dump `E3a`/`E3b` variants `subsequent_malware_obs = 0` so no repeated-observation comparison exists within those arms.
- **Expected Interpretation:**
  - Comparing `Malware-1Dump-*` (`N = 995`) vs. `E3a-LengthMatched-10x` (`N = 1,000`) isolates the true effect of within-execution repetition (Estimands 1+3 vs. Estimand 2) while controlling for total sample count and class balance.
  - Comparing `-1.raw` vs. `-5.raw` vs. `-10.raw` tests whether malware behavioral visibility changes over the ~2.25-minute capture window.
- **Limitations:** Asymmetric design (malware deduplicated by execution; benign ungrouped and provenance-unknown); reduced malware training signal (`557` vs `5,570`) limits long-horizon online tree growth.

---

### Experiment E4 — Shuffled vs. Contiguous Execution-Grouped Malware Observations

- **Research Question:** How do prequential trajectories, unseen-execution performance (dump `#1`), within-execution adaptation (dumps `#2`→`#10`), and ADWIN drift alerts differ when all 10 dumps of each malware execution arrive contiguously in temporal capture order (`-1.raw` → `-10.raw`) rather than randomly interleaved across the stream?
- **Hypothesis:**
  - $H_{0}$: Contiguous execution grouping does not change cumulative Macro-F1 or ADWIN behavior relative to row shuffling.
  - $H_{1}$: Under contiguous execution grouping, dump `#1` (unseen execution) exhibits lower accuracy than dumps `#2`–`#10` (intra-execution adaptation), and bursty run-block errors alter ADWIN alert behavior compared with smoothed row-shuffled errors.
- **Independent Variable:** Stream ordering regime (`N = 9,955` total instances preserved):
  - `Shuffled-Baseline`: All `9,955` rows randomly shuffled per seed (`42..46`).
  - `Contiguous-Grouped`: All `557` malware executions kept as contiguous 10-dump blocks ordered `-1.raw` through `-10.raw` (`run_id` block sequence permuted randomly per seed `42..46`).
- **CRITICAL — Explicit Benign Class Handling Protocol:**
  - Because benign session identities do not exist in `cleaned_dataset.csv`, benign rows cannot be formed into true benign execution blocks. Constructing a naive `4,385`-benign-then-`5,570`-malware stream would create an artificial single class-switch regime shift rather than testing execution grouping.
  - Therefore, **E4a (Uniform Block-Boundary Benign Interleaving — Primary)** places a random partition of benign rows into the `558` inter-block slots surrounding the `557` ordered malware execution blocks (`479` slots × `8` benign rows + `79` slots × `7` benign rows = `4,385` benign rows total, with slot assignment and malware block order permuted independently per seed), preserving the `557` intact malware blocks, preserving global `N = 9,955` and `4,385 : 5,570` class proportions, and preventing artificial pure-class macro-regimes.
  - **E4b (Estimand-Separated Scoring Within E4a):** Compute metrics **both globally (`9,955`) and stratified by dump index (`k = 1` vs. `k = 2..10`)**: dump `k = 1` measures **Estimand 2** (unseen-execution generalization), while `k = 2..10` measures **Estimands 1 & 3** (repeated-snapshot tracking & within-run adaptation).
- **CRITICAL — Non-Execution-Independence Disclosure:**
  - Contiguous execution grouping applies **only to malware runs**. Benign instances remain ungrouped random draws from `cleaned_dataset.csv` with unknown session grouping and unknown real-vs-SMOTE provenance. **E4 MUST NOT be described as fully execution-grouped across both classes.**
- **Controlled Variables:** Exact same `9,955` instances (`4,385` Benign, `5,570` Malware), same 4 learners + ADWIN monitor (`reset_on_drift=False`, 0-based indexing), same `Baseline-29` feature space (plus optional `No-Svcscan-25` arm), `seeds 42..46`.
- **Evaluation Metrics & Stratified Repeated-Observation Reporting:** Global forced-decision Accuracy & Macro-F1; **4-block repeated-observation decomposition** reported separately for `first_malware_obs` (strictly **Dump 1** [`-1.raw`, `557` instances] **only in `E4`**, because `E4` preserves chronological `-1.raw`..`-10.raw` block order, vs. first-seen in shuffled `Baseline_29`), `subsequent_malware_obs` (**Dumps 2–10** [`5,013` instances] in `E4`), `all_malware_obs` (`5,570` instances), and `benign_only` (`4,385` instances, explicitly disclosing missing benign session IDs); slope of recall across dump indices `1..10`; abstention rate; and **ADWIN drift alert count & alert indices**.
- **Expected Interpretation:**
  - A positive gap `Recall(dumps 2–10) - Recall(dump 1) > 0` provides direct, controlled evidence of online within-execution adaptation (Estimand 3).
  - Differences in ADWIN alert counts between `Shuffled-Baseline` and `Contiguous-Grouped` directly test (without prior assumption) whether interleaving repeated runs masks or alters drift detection dynamics.
- **Limitations:** Asymmetric handling of benign rows (block-boundary interleaving is constructed, not observed session timing); block-level burstiness (`10` consecutive malware instances followed by `~8` benign instances) still induces short-term class autocorrelation that could trigger ADWIN even without true concept drift.

---

### Experiment E5 — Controlled Service-Feature Masking Condition (Fixed 29-Feature Dimensionality)

- **Research Question:** When input dimensionality (`d = 29`) and random-subspace geometry in tree ensembles are held strictly constant, how does neutralizing all signal from the `4` `svcscan.*` features (via constant neutral masking or train-marginal sampling with zero future-test information) affect prequential accuracy, abstention behavior, and `ADWIN` alerts?
- **Hypothesis:**
  - $H_{0}$: Masking `svcscan.*` values at fixed `d = 29` does not significantly degrade ARF-15 / OB-15 compared with `Baseline-29` (non-service features carry sufficient redundant signal, and differences from E2 were partly dimensional or minor).
  - $H_{1}$: Neutralizing `svcscan.*` while keeping `d = 29` reduces accuracy/recall or increases `HoeffdingTree` abstentions/variance, isolating pure loss of service-feature information without changing model geometry or capacity.
- **Independent Variable:** Input transformation applied to `{svcscan.nservices, svcscan.kernel_drivers, svcscan.nactive, svcscan.process_services}` (`indices 0, 1, 13, 16`), with exact affine consistency across `std` and `raw` spaces:
  - `Unmasked-29`: Original values (`Baseline-29` in `std` or `raw` space).
  - `Masked-Zero-29` (**E5a**): In **`std` space**, set the `4` standardized `svcscan.*` columns to **`0.0`** (the `train_indices` mean); in **`raw` space**, set those exact `4` columns to **`mu_train` (`scaler_29.mean_[j]`)** rather than raw `0.0` (avoiding extreme out-of-distribution `z ≈ -80` values for `svcscan.nservices`), guaranteeing exact affine equivalence `E5a_std == (E5a_raw - mu_train) / scale_train`.
  - `TrainMarginal-Masked-29` (**E5b**): For each masked column $j \in \{0, 1, 13, 16\}$ and step $t$, draw training index $r_{t,j} \sim \text{Uniform}(\{0, \dots, 39311\})$ **independently per column** via `rng(seed)` (`seeds 42..46`) from `train_indices` (`39,312` rows) and substitute `X_train_raw[r_{t,j}, j]` (`raw`) or `X_train_std[r_{t,j}, j]` (`std`) using the **identical sampled index matrix $r_{t,j}$**. That is, E5b samples each of the `4` `svcscan.*` features **independently from its 1D training marginal distribution** rather than sampling a complete 4-feature vector from a single training row, breaking both label correlation (`E[AUC] ≈ 0.50`) and joint cross-feature correlations while ensuring cross-representation equivalence and **zero future test features or future test labels** ever influence any step $t$.
- **Controlled Variables:** Exact same `9,955` instances, identical feature count (`d = 29`) and subspace split size in ARF-15, identical stream order per seed (`42..46`), identical learner hyperparameters, identical values on all `25` non-`svcscan` features, and strict zero-future-test-info preprocessing.
- **Evaluation Metrics:** Full `metrics_utils.py` suite (Accuracy, Macro-F1, Malware/Benign P/R/F1, Abstention rate, Coverage, Covered-only metrics), paired deltas vs. `Unmasked-29` and vs. `No-Svcscan-25` (E2), and **ADWIN alert counts**.
- **Expected Interpretation:**
  - Comparing **E5a** (zero-variance constant columns) vs. **E5b** (empirical-variance uninformative noise columns) reveals how `HoeffdingTree` Naive Bayes leaf likelihoods and ARF random subspaces react to missing vs. noisy service telemetry: in particular, `Masked-Zero-29` vs. `TrainMarginal-Masked-29` separates pure absence of service signal from subspace dilution caused by `4/29` noisy dimensions.
  - Jointly comparing **E2** (`d = 25`), **E5a** (`d = 29` constant masked), and **E5b** (`d = 29` train-marginal masked) separates information loss from ensemble dimensionality effects.
- **Limitations:** Synthetic feature masking modifies joint cross-feature correlations that exist naturally in Volatility output (e.g., between `svcscan.nactive` and `pslist.nproc`) and therefore probes model dependency rather than simulating a real endpoint without services.

---

### Supplementary Check S1 — Binary-Hash Sensitivity (`7` Shared Train↔Test SHA-256 Hashes)

- **Research Question:** Does removing the `70` test malware observations belonging to the `7` SHA-256 binaries also present in offline `train_indices` (`Trojan-Emotet` ↔ `Spyware-180solutions`) alter pure online prequential performance relative to `Baseline-29` and a size-matched control?
- **Hypothesis:**
  - $H_{0}$: Excluding the `70` shared-SHA256 rows produces negligible change relative to a size-matched control removing `7` random non-overlapping `Spyware-180solutions` runs (`70` rows), consistent with zero offline training by online models.
- **Independent Variable:**
  - `Baseline-29`: Full `9,955`-instance stream (`557` malware runs).
  - `S1-Excl70-SharedSHA256` (`N = 9,885`): Exclude the exact `70` test rows from `{0ac65ef5..., 0cd0fbba..., 0e39013d..., 0e849a92..., 0ed1b9d7..., 0fce3922..., 1b282f41...}` (`550` malware runs + `4,385` benign).
  - `S1-MatchedControl` (`N = 9,885`): Per seed (`42..46`), exclude `7` randomly chosen *non-overlapping* `Spyware-180solutions` runs (`70` rows) to control for stream length (`9,885`) and `Spyware-180solutions` class proportion (`1,930` rows).
- **Controlled Variables:** Same 4 learners, `Baseline-29` features (evaluated in both `std` and `raw` spaces), frozen `preprocessor.joblib` (`std`) / `None` (`raw`), `seeds 42..46`, strict predict → evaluate → train protocol.
- **Limitations:** Removing `70` malware rows **does not establish strict binary-hash independence**, because benign observations (`4,385` rows) lack binary/session identifiers and frozen `preprocessor.joblib` remains fit on full `train_indices`.

---

## 3. Summary Overview of Sensitivity Study Matrix

| Exp ID | Target Audit Risk | Primary Manipulation | Total Stream Size $N$ | Features $d$ | Benign Handling |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **E1** | `svcscan.nservices` dominance | Drop `svcscan.nservices` (`index 0`) | `9,955` | `28` vs `29` | Original `4,385` rows |
| **E2** | `svcscan.*` group dominance | Drop all 4 `svcscan.*` in 29-feat schema (`0, 1, 13, 16`) | `9,955` | `25` vs `29` | Original `4,385` rows |
| **E3** | 10× repeated malware runs | `1` dump/malware run vs `E3a-LengthMatched-10x` & `Full` | `995`–`1,000` (E3a) / `4,942` (E3b) | `29` (+ opt `25`) | E3a: `438`–`440` sampled; E3b: `4,385` full (**not execution-independent**) |
| **E4** | Shuffled vs grouped runs & ADWIN | Contiguous 10-dump malware blocks (`k=1..10`) | `9,955` | `29` (+ opt `25`) | Deterministic slot interleaving (`558` slots, `4,385` rows, **not grouped**) |
| **E5** | Dimensionality-controlled masking | Set `4` `svcscan.*` to `0.0` (`std`) / `mu_train` (`raw`) (E5a) or train-marginal draw (E5b) | `9,955` | `29` (fixed) | Original `4,385` rows (masked `svcscan.*` only; zero future test info) |
| **S1** | Cross-split `train↔test` SHA-256 overlap | Exclude `70` shared-SHA256 test rows vs `70`-row matched control | `9,885` vs `9,955` | `29` | Original `4,385` rows (does not claim strict binary independence) |

---

## 4. Scope Guardrails (What E1–E5 Cannot Establish)
Even after executing E1–E5 (once approved), this sensitivity study **cannot**:
1. Reconstruct benign VM session boundaries or distinguish real benign captures from SMOTE-generated benign rows inside `cleaned_dataset.csv`.
2. Prove whether VM configuration differences originally caused the `svcscan.nservices` gap in Carrier et al. (2022).
3. Establish authentic chronological concept drift on CIC-MalMem-2022.
4. Resolve the unexplained `+138` raw malware discrepancy or Table 2 sample-count mismatches without the raw dataset build logs.

External validation on an independent, chronologically stamped, un-oversampled volatile-memory dataset with verified benign/malware VM parity remains required to generalize beyond CIC-MalMem-2022's dataset constraints.
