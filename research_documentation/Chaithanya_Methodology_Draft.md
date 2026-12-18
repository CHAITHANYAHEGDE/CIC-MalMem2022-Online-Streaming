# Chaithanya R Hegde — Manuscript-Quality Methodology Draft

**Author:** Chaithanya R Hegde (Drafting §9.1–§9.4 Lead Modules per Roadmap; Shared Pipeline Review with Shivani)  
**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Repository:** `CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Date:** 2026-12-18  
**Governance Note:** Every implementation statement below traces directly to verified repository source code, frozen manifests, or Stage 1B audit records. **Phase 3 multi-seed and cross-regime active-learning execution remains `NO-GO / LOCKED` awaiting supervisor approval.**

---

## 1. Dataset Description and Provenance

We evaluate online binary malware detection (`0 = Benign`, `1 = Malware`) on **CIC-MalMem-2022** (*Obfuscated-MalMem2022*, Carrier et al., 2022; DOI `10.5220/0010908200003120`). In the original dataset construction (`§4.1–§4.3`), `2,916` malware binaries across three broad categories (`Spyware`, `Ransomware`, `Trojan Horse`) and `15` malware families were executed inside isolated 64-bit Windows 10 Oracle VirtualBox virtual machines (`2 GB` RAM). For each malware execution, `10` memory dumps (`-1.raw` through `-10.raw`) were acquired externally at `15`-second intervals over a `150`-second window and converted offline on Kali Linux into numeric memory-forensic descriptors via **Volatility 2.6** and `VolMemLyzer-V2`. Although Carrier et al. report `58` features (including three `Apihooks` descriptors in Table 1), the publicly released tabular CSV contains **`55` numeric features** alongside three metadata columns (`Class`, `Category`, `Filename`), with the three `Apihooks` columns absent (`58,596` raw records: `29,298` Benign and `29,298` Malware, including an undocumented `+138`-row excess over $2,916 \times 10 = 29,160$).

Crucially for downstream provenance, Carrier et al. confirm that **SMOTE oversampling was applied to benign memory captures prior to public release** to balance the benign class to `29,298` records, without disclosing the original real benign capture count, synthetic-to-real ratio, or benign VM session count (`Filename == "Benign"` across all benign records). In addition, `CIC-MalMem-2022` does **not** carry inter-execution wall-clock collection timestamps.

---

## 2. Dataset Cleaning and Duplicate Handling

The offline artifact `cleaned_dataset.csv` (`SHA-256: 313d8df17eee75da8a4426a7d4a730a5659baa8002d7e7d01c8612c7b040221f`) retains **`58,062` cleaned records** (`29,231` Benign, `28,831` Malware) after deduplicating `534` exact duplicate rows (`67` Benign, `467` Malware) from the `58,596`-row raw release ([dataset_info.json](../../Downloads/Final%20offline%20cicmalmem/dataset_info.json); [Stage_1B_CIC_MalMem_Dataset_Audit.md](Stage_1B_CIC_MalMem_Dataset_Audit.md)). No supervised imputation, resampling, or class-balancing step is performed on top of `cleaned_dataset.csv` within the streaming repository (`58,062` row count enforced at startup by `load_and_verify_context()`, [run_sensitivity_study.py](../diagnostics/run_sensitivity_study.py#L153)).

Within the held-out `9,955`-row test split on the `29` selected features, `26` rows collapse into `12` unique profiles yielding `14` extra repeated `29`-feature observations (`0.14%` of the test stream: `11` in `Trojan-Reconyc`, `10` in `Spyware-180solutions`, `5` in `Benign`; `3` remain exact duplicates across all `55` CSV features). All `14` rows are preserved unmodified in the canonical benchmark to keep `N = 9,955` intact while being audited separately in `dataset_separability_audit.json`.

---

## 3. Feature Selection and Preprocessing

### 3.1 Selected Feature Schema (`d = 29` and Sensitivity Ablations `E1/E2`)
All primary online streaming baselines consume the frozen **`29`-feature schema** defined in `feature_schema (1).json` (`CIC-MalMem-2022-FS-v1`, `SHA-256: 555ccd911c38687a0e4bd5b7b5453b4a04debbe2ba8d25fd5ccebad0b0fe6c71`), comprising:
- **Service scanning (`4`):** `svcscan.nservices`, `svcscan.kernel_drivers`, `svcscan.nactive`, `svcscan.process_services` *(excluding `fs_drivers`, `shared_process_services`, and `interactive_process_services` from the `55`-feature CSV)*.
- **DLL & handles (`7`):** `dlllist.avg_dlls_per_proc`, `dlllist.ndlls`, `handles.avg_handles_per_proc`, `handles.nmutant`, `handles.nsection`, `handles.nkey`, `handles.nsemaphore`, `handles.ndesktop` *(8 total across DLL/handles)*.
- **Process, hidden modules & memory injection (`14`):** `pslist.avg_threads`, `pslist.nppid`, `pslist.nproc`, `ldrmodules.not_in_mem`, `ldrmodules.not_in_load_avg`, `ldrmodules.not_in_init_avg`, `malfind.uniqueInjections`, `malfind.commitCharge`, `malfind.protection`, `psxview.not_in_deskthrd_false_avg`, `psxview.not_in_session_false_avg`, `psxview.not_in_ethread_pool_false_avg`, `psxview.not_in_deskthrd`, `psxview.not_in_eprocess_pool`.
- **Kernel modules & callbacks (`3`):** `modules.nmodules`, `callbacks.ncallbacks`, `callbacks.nanonymous`.

**Provenance Disclosure:** While `feature_schema (1).json` and `preprocessor.joblib` (`n_features_in_ = 29`) are frozen and cryptographically hashed, the offline script that originally selected these `29` features from the `55` numeric columns is not present in either the online or inspected sibling offline repository (`status: UNVERIFIED_FROM_CODE` in `dataset_separability_audit.json`). To verify that streaming ensemble accuracy does not depend solely on service-count artifacts, Stage 1B evaluates feature-ablation conditions **`E1` (`d = 28`, dropping `svcscan.nservices`)** and **`E2` (`d = 25`, dropping all four `svcscan.*` columns)**.

### 3.2 Feature Representation (`raw` vs. Train-Only `std`)
Two strictly leakage-controlled representations are evaluated across experiments:
1. **`raw` (Unscaled Native Scale — Primary Phase 2 / Phase 2B Representation):** Exact original `float` values extracted by `OnlineStreamAdapter(..., preprocessor=None)` (`10_capymoa_streaming.py`, `L74`) with strict metadata exclusion (`Class`, `Category`, `Filename` rejected by assertion at `L58–L60`).
2. **`std` (Train-Only Z-Score Standardization — Stage 1B Representation):** Transformed using `preprocessor.joblib` (`StandardScaler` fitted strictly on the `39,312` rows of `train_indices`). Independent verification confirms `max_mean_diff = 0.0` and `max_std_diff = 0.0` against `StandardScaler().fit(df_tr[feats29])`, versus `50.33` against full-dataset statistics. For `E1` and `E2`, sub-scalers are sliced deterministically from `frozen_scaler` (`keep_e1`, `keep_e2`) without ever touching `test_indices` statistics (`run_sensitivity_study.py`, `L207–L240`).

---

## 4. Frozen Data Partitions

Partitioning is locked via three disjoint NumPy index arrays over `cleaned_dataset.csv`:
- **Train (`train_indices (2).npy`):** `39,312` rows (`20,461` Benign; `18,851` Malware across `1,944` unique SHA-256 hashes) — used strictly offline for `StandardScaler` estimation; **online streaming classifiers never observe or train on `train_indices` or `validation_indices`**.
- **Validation (`validation_indices (2).npy`):** `8,795` rows (`4,385` Benign; `4,410` Malware across `395` unique SHA-256 hashes).
- **Test Stream (`test_indices (2).npy`):** **`9,955` rows** (`4,385` Benign [`44.05%`]; `5,570` Malware [`55.95%`] spanning **`557` distinct `run_id` / SHA-256 binaries × `10` dumps each**).

**Split-Independence Boundary:** `load_and_verify_context()` asserts `0` row-index overlap and `0` malware `Category`-string family overlap across `train`, `validation`, and `test`. However, because Carrier et al. assigned `19` distinct SHA-256 binaries to more than one `Category` prefix, **`7` SHA-256 hashes overlap offline `train_indices` (`Trojan-Emotet`, `67` rows) and `test_indices` (`Spyware-180solutions`, `70` rows = `1.26%` of test malware)**, with `0` shared SHA-256 hashes *within* `test_indices`. Stage 1B condition **`S1` (`S1_Excl70_SharedSHA256`, `N = 9,885`)** removes those `70` rows alongside a length-matched control (`S1_MatchedControl`) solely as a sensitivity check.

---

## 5. Stream Construction

Because `CIC-MalMem-2022` contains no collection timestamps, streams are explicitly documented as **constructed sequences** materialized via `capymoa.stream.NumpyStream`:
- **Canonical Baseline Order (`Baseline_29`, `seed = 42`):** Preserves the exact row ordering stored in `test_indices (2).npy` (`N = 9,955`), matching Phase 2 and Phase 2B (`_baseline_perm_indices(9955, 42)` returns identity `0..9954`). Multi-seed runs (`s ∈ {43, 44, 45, 46}`) permute `test_indices` via `np.random.default_rng(s).permutation(9955)`.
- **Single-Dump Subsampling (`E3a` & `E3a_LengthMatched_10x`):** `build_e3_positions(..., seed, "1dump_random")` selects `1` random dump per malware `run_id` (`557` Malware) plus `438` sampled Benign rows (`N = 995`, `55.98%` Malware), eliminating `10×` intra-execution repetition. To isolate repetition removal from stream-length contraction (`9,955 → 995`), `E3a_LengthMatched_10x` draws `56` complete malware `run_id`s × `10` dumps (`560` Malware) plus `440` Benign rows (`N = 1,000`, `56.00%` Malware). **`E3b` (`1dump_random_full_benign`, `N = 4,942`)** retains all `4,385` Benign rows (`11.27%` constructed Malware ratio).
- **Contiguous Execution Grouping (`E4_Contiguous_Grouped`, `N = 9,955`):** `build_e4_positions` shuffles the `557` malware `run_id`s per seed, keeps each run’s `10` dumps ordered chronologically (`_dump_num` `1..10`), and deterministically distributes all `4,385` Benign rows across `558` inter-block slots (`479` × `8` + `79` × `7` slots), enabling exact separation of **Dump 1 (`557` rows)** vs. **Dumps 2–10 (`5,013` rows)** for malware while keeping Benign ungrouped (`benign_execution_ids_available = False`).
- **Feature Perturbation / Masking (`E1`, `E2`, `E5a`, `E5b`):** `E1` drops `svcscan.nservices` (`d = 28`); `E2` drops all `4` `svcscan.*` columns (`d = 25`); `E5a` masks those `4` indices to zero (in `std` space) or training mean (in `raw` space); `E5b` (`TrainMarginal-Masked-29`) samples each masked `svcscan.*` feature independently from its `train_indices` 1D empirical marginal, guaranteeing zero future test-feature exposure while intentionally breaking cross-feature joint correlations.

---

## 6. Randomization and Seed Control

- **Canonical Baseline (`Phase 2`, `outputs/verified_v2/`):** `SEED = 42` for ensemble constructors (`ARF-10`, `ARF-15 (4-core)`, `OB-15`, `LB-15`) over the frozen `s = 42` stream; `HoeffdingTree` leaves Java RNG fixed (`random_seed = 0` / default).
- **Multi-Seed Comparability (`Phase 2B` & `Stage 1B`):** Five matched seeds `SEEDS = [42, 43, 44, 45, 46]` jointly seed both stream ordering (`_baseline_perm_indices` / `build_e3_positions` / `build_e4_positions` / `E5` sampler) and CapyMOA ensemble constructors (`random_seed = s`).
- **Execution Lock Note:** Extending matched-seed testing to `n = 10` (`[42..51]`) and `RQ1`/`RQ3` inferential hypothesis tests (`Protocol 3C`) is specified in [Phase_3_Experimental_Execution_Plan.md](Phase_3_Experimental_Execution_Plan.md) and remains **`NO-GO / LOCKED`** pending supervisor approval.

---

## 7. Strict Prequential Evaluation Protocol

Every online evaluation executes a strict single-pass interleaved **predict → evaluate → train** loop (`PrequentialEvaluator.evaluate`, `10_capymoa_streaming.py`, `L179–L251`; `evaluate_sensitivity_stream`, `run_sensitivity_study.py`, `L456–L561`):
1. Fetch instance $(\mathbf{x}_t, y_t)$ via `stream.next_instance()`.
2. Compute raw prediction $\hat{y}_t = \text{learner.predict}(\mathbf{x}_t) \in \{0, 1, \text{None}\}$ **before any gradient/tree/statistic update on $(\mathbf{x}_t, y_t)$**.
3. Record `(y_t, raw_pred_t)` without coercing `None` into a valid class prediction; accumulate `W = 1,000`-instance non-overlapping windowed forced accuracy (`correct / window_size`).
4. Update optional drift detector (`ADWIN(delta=0.002)`) with binary error $e_t = 0$ if $\hat{y}_t = y_t$ else $1$ (`None` treated as $e_t = 1$).
5. Expose true label $y_t$ and update the model via `learner.train(instance)`.
6. Release any MOA Java worker pool inside `try ... finally: shutdown_moa_executor(learner)`.

The protocol assumes **100% immediate oracle label availability** after step 2 unless explicitly gated by the abstention-decoupled Active Learning evaluator (`RQ3`, Shivani-led component audited separately).

---

## 8. Online Model Configurations (Chaithanya’s Lead Baselines)

All tree and ensemble classifiers run via **CapyMOA `0.13.0`** over **OpenJDK `21.0.11` LTS**:

| Model Identifier | CapyMOA Class | Exact Constructor Parameters | Architectural Role |
|---|---|---|---|
| **`HoeffdingTree` (`HT_NBA`)** | `HoeffdingTree` | Default CapyMOA `leaf_prediction = "NaiveBayesAdaptive"`, `random_seed = 0` (`null` logged in `run_experiments.py`) | Default CapyMOA single tree; diagnoses Gaussian likelihood underflow abstentions (`31.06% std` / `48.79% raw`). |
| **`HoeffdingTree_MajorityClass`** | `HoeffdingTree` | `leaf_prediction = "MajorityClass"`, `random_seed = 0` | Single-tree control isolating majority-class leaf prediction (`0.01%` abstentions). |
| **`AdaptiveRandomForest` (`ARF-10` / `ARF-15`)** | `AdaptiveRandomForestClassifier` | Phase 2 baseline: `ensemble_size=10, number_of_jobs=1, random_seed=42`; Phase 2B / Stage 1B: `ensemble_size=15, number_of_jobs=1, random_seed=s` (plus `number_of_jobs=4` parity control) | Adaptive bagging + random feature subspaces + per-tree ADWIN background replacement (`P15`). |
| **`OnlineBagging` (`OB-15`)** | `OnlineBagging` | `ensemble_size=15, number_of_jobs=1, random_seed=s` | OzaBagging online Poisson($\lambda = 1$) bootstrap ensemble without drift tree replacement. |
| **`LeveragingBagging` (`LB-15`)** | `LeveragingBagging` | `ensemble_size=15, number_of_jobs=1, random_seed=s` | Phase 2 / 2B `RQ1` comparator using higher Poisson resampling weight ($\lambda = 6$) and ADWIN. |

---

## 9. Metrics and Abstention Accounting

Centralized in `compute_classification_metrics` ([metrics_utils.py](../metrics_utils.py#L108)) using one validated raw prediction sequence $\hat{y}_t \in \{0, 1, \text{None}\}$:
1. **Six-Cell Outcome Tally ($2 \times 3$):**
   - Benign ($y_t=0$): `tn_raw` ($\hat{y}_t=0$), `fp_raw` ($\hat{y}_t=1$), `abst_benign` ($\hat{y}_t=\text{None}$).
   - Malware ($y_t=1$): `fn_raw` ($\hat{y}_t=0$), `tp_raw` ($\hat{y}_t=1$), `abst_malware` ($\hat{y}_t=\text{None}$).
2. **Coverage & Abstention Rate:**
   $$\text{Coverage} = \frac{\text{predicted\_instances}}{N}, \qquad \text{Abstention Rate} = \frac{\text{abst\_benign} + \text{abst\_malware}}{N} = 1 - \text{Coverage}.$$
3. **Forced-Decision Convention (`abstention_policy = "incorrect"`, Primary):** Every abstention counts strictly as a wrong prediction (`fp_fd = fp_raw + abst_benign`, `fn_fd = fn_raw + abst_malware`, `tp_fd = tp_raw`, `tn_fd = tn_raw`), satisfying exact conservation assertions:
   $$\text{tp\_fd} + \text{fn\_fd} = N_{\text{Malware}}, \qquad \text{tn\_fd} + \text{fp\_fd} = N_{\text{Benign}}, \qquad \text{tn\_fd} + \text{fp\_fd} + \text{fn\_fd} + \text{tp\_fd} = N.$$
4. **Reported Metrics:** Forced Accuracy, Malware Precision/Recall/$F_1$, Benign Precision/Recall/$F_1$, **Macro-$F_1$ $= \tfrac{1}{2}(F_{1,\text{Malware}} + F_{1,\text{Benign}})$**, alongside `covered_*` metrics computed strictly over predicted instances (`predicted_instances`). In Stage 1B, forced recall and coverage are also decomposed across `first_malware_obs`, `subsequent_malware_obs`, `all_malware_obs`, and `benign_only`.

---

## 10. Computational-Cost Measurement

Computational performance is measured using high-resolution monotonic `time.perf_counter()` timers inside `phase2b_performance_benchmark.py` (`N = 9,955` on macOS Apple Silicon `arm64`, OpenJDK `21.0.11`, single-core unless noted):
- **JVM Warm-Up Protocol:** One discarded `500`-instance warm-up stream pass precedes timed measurements to prevent JIT cold-start distortion (`phase2b_performance_benchmark.py`, `L97–L104`).
- **Measured Timing Boundaries:** Per-stream wall-clock `elapsed_time_sec` captures `next_instance() + predict() + evaluate() + window_track + train()` (and replay updates in replay mode), excluding disk CSV loading, `StandardScaler` initialization, learner instantiation, and JSON I/O. Separate inner accumulators capture `predict_time_sec` and `train_time_sec`.
- **Repeated-Run Statistics:** `5` independent repeats report **median and Interquartile Range (IQR)** alongside mean/SD (`throughput = N / elapsed_time_sec`; `latency_µs = (elapsed_time_sec / N) × 10^6`). Heap/RSS memory was not directly instrumented.

---

## 11. Reproducibility and Leakage Safeguards

1. **Cryptographic File Locks:** Pre- and post-run SHA-256 verification across all `6` external `$HANDOFF_DIR` artifacts plus reference scripts (`run_sensitivity_study.py`, `verify_sensitivity_outputs.py`).
2. **Legacy Output Protection:** `run_experiments.py::resolve_output_dir()` blocks overwriting historical `outputs/` files; Phase 2 outputs reside in `outputs/verified_v2/`, Phase 2B in `outputs/phase2b/`, and Stage 1B in `outputs/sensitivity_study/`.
3. **Automated Test & Independent Verifier Suite:** `18/18` pytest tests validate predict-before-train order, zero `None` coercion, conservation identities, train-only scaler fit parity, zero future-test exposure in `E5b`, and executor shutdown; `verify_sensitivity_outputs.py` independently recomputes `100%` of Stage 1B summary means/SDs (`max_err = 0.0`, `0` NaN/Inf).

---

## 12. Threats to Validity

1. **Internal Validity:** Upstream script provenance selecting the `29` features from `55` CSV columns is unverified (`UNVERIFIED_FROM_CODE`); pre-release benign SMOTE proportion and benign VM session counts are absent from Carrier et al. (2022); `7` cross-category SHA-256 binaries span offline train and test (`70` test rows).
2. **Construct Validity:** `CIC-MalMem-2022` contains zero wall-clock timestamps, precluding `TESSERACT`-style authentic chronological evaluation; `E4` measures intra-execution dump-order progression (`-1..-10`) for malware only; `E3b` (`11.27%`) is a constructed ratio rather than field prevalence; `E5b` breaks joint feature correlations; single-threshold accuracy (`99.76%` on `svcscan.nservices`) flags plausible VM baseline confounding.
3. **Statistical Conclusion Validity:** Multi-seed baseline comparisons (`n = 5`) quantify ordering/model-seed stability across one frozen `9,955`-row split (`p_min = 0.0625` under exact two-sided permutation), and formal confirmatory hypothesis tests (`RQ1`, `RQ3`) remain locked until Phase 3 supervisor approval.
4. **External Validity:** High accuracy (`>99.5%`) in a closed sandbox benchmark does not generalize directly to unseen enterprise host telemetry or real-world longitudinal Windows memory streams; authentic temporal validation (e.g., `BODMAS` static PE streams) remains a separate future workstream.
