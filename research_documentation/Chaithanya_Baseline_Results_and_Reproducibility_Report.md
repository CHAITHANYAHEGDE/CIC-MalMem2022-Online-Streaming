# Chaithanya R Hegde — Baseline Results and Reproducibility Report

**Author:** Chaithanya R Hegde (reconciled with shared Phase 2/2B/Stage 1B audit artifacts)  
**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Repository:** `CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch, commit `8a86578d8bc993d60cb1225834673912f73649c3`)  
**Date:** 2026-12-18  
**Roadmap Scope:** [CIC_MalMem_Complete_Research_Roadmap.pdf](../../Downloads/CIC_MalMem_Complete_Research_Roadmap.pdf) (§7 *Experimental Results Verification*: Baseline metrics, confusion matrices, throughput, model-to-model comparison, reproducibility)

> **Evidence Classification Key Used Throughout This Report:**  
> - **`[SINGLE-RUN]`** Single deterministic run (`stream_seed = 42`) reproduced under repaired evaluators (`outputs/verified_v2/`).  
> - **`[MULTI-SEED / REPEATED]`** `5`-seed (`[42..46]`) mean ± SD or `5`-repeat median + IQR timing (`outputs/phase2b/` & `outputs/sensitivity_study/`).  
> - **`[IND-RECOMPUTED]`** Independently recomputed (`max_err = 0.0`, `0` `NaN`/`Inf`) via `verify_sensitivity_outputs.py` (`outputs/sensitivity_study/independent_verification_report.json`) or `18/18` pytest suite.  
> - **`[LEGACY / UNVERIFIED]`** Pre-fix numbers cited from `CIC_MalMem2022_Online_Streaming_Academic_Report_FINAL.pdf` / Roadmap p. 7 (never copied without audit qualification).

---

## 1. Dataset Dimensions, Class Distribution, and Frozen Partitions

Evidence verified directly from [dataset_separability_audit.json](../outputs/phase2b/dataset_separability_audit.json), [Stage_1B_Final_PreExecution_Check.md](Stage_1B_Final_PreExecution_Check.md), and [reproducibility_manifest.json](../outputs/verified_v2/reproducibility_manifest.json) (`[IND-RECOMPUTED]` via `run_sensitivity_study.py` startup assertions):

| Dataset / Partition | Row Count | Benign Rows (`0`) | Malware Rows (`1`) | Unique Malware Executions (`run_id`) | Split Overlap / Provenance Properties |
|---|---|---|---|---|---|
| **Raw CIC-MalMem-2022** (`P1` paper) | `58,596` | `29,298` | `29,298` | `2,916` VirusTotal binaries × `10` dumps (`+138` excess) | Pre-release SMOTE applied to Benign (original count & ratio unknown); `3` `Apihooks` features absent from public `55`-feat CSV. |
| **Cleaned Dataset** (`cleaned_dataset.csv`) | `58,062` | `29,231` | `28,831` | `534` duplicate rows removed (`58,596 − 534`) | Exact `SHA-256 = 313d8df17eee75da8a4426a7d4a730a5659baa8002d7e7d01c8612c7b040221f`. |
| **Train Split** (`train_indices (2).npy`) | `39,312` | `20,461` | `18,851` | `1,944` unique SHA-256 hashes | Used strictly offline to fit `preprocessor.joblib` (`StandardScaler`); online stream learners NEVER train on these rows. |
| **Validation Split** (`validation_indices (2).npy`) | `8,795` | `4,385` | `4,410` | `395` unique SHA-256 hashes | Disjoint `Category` families & row indices from Train and Test (`2` `train ↔ val` shared SHA-256 hashes). |
| **Frozen Test Stream** (`test_indices (2).npy`) | **`9,955`** | **`4,385` (`44.05%`)** | **`5,570` (`55.95%`)** | **`557` distinct `run_id` / SHA-256** (`10` dumps each = `5,570`) | `0` shared SHA-256 hashes within Test; **`7` SHA-256 hashes (`70` test rows = `1.26%` test malware) overlap offline `train_indices`**; `28` unique `29`-feat cross-split collisions (`31` test rows); `14` extra within-test duplicate `29`-feat rows (`26` rows involved). |

- **Feature Schema (`feature_schema (1).json`, `SHA-256: 555ccd911c38687a0e4bd5b7b5453b4a04debbe2ba8d25fd5ccebad0b0fe6c71`):** `29` selected numeric Volatility 2.6 features (`svcscan.nservices`, `svcscan.kernel_drivers`, `svcscan.nactive`, `svcscan.process_services`, `dlllist.*`, `handles.*`, `pslist.*`, `ldrmodules.*`, `malfind.*`, `psxview.*`, `callbacks.*`, `modules.nmodules`).
- **Dataset Separability Evidence (`dataset_separability_audit.json`):** `svcscan.nservices` alone achieves `0.996228` full-dataset (`<= 391.0`) and `0.996786` test threshold accuracy (`0.997589` optimal 1-split test accuracy; `ROC-AUC = 0.996899`), with `93.02%` (`26,820/28,831`) of Malware having `svcscan.nservices = 389` vs. `99.51%` (`29,087/29,231`) of Benign `>= 392`. VM baseline homogeneity is a plausible hypothesis, not an established causal proof; all features were preserved while `E1/E2/E5` test feature removal/masking directly.

---

## 2. Roadmap p. 7 Reconciliation & Single-Run Verified Baseline Results (`Phase 2`)

Every single-seed baseline run in [consolidated_verified_results.json](../outputs/verified_v2/consolidated_verified_results.json) (`[SINGLE-RUN]`, `stream_seed = 42`, unscaled `raw` `29` features, `N = 9,955`) reconciles the provisional values on p. 7 of the Complete Research Roadmap:

| Model / Suite | Hyperparameters (`random_seed`) | Roadmap p. 7 Provisional Acc | Verified Forced Acc (`outputs/verified_v2/`) | Macro-F1 (Forced) | Malware Recall / F1 | Benign Recall / F1 | Coverage / Abstentions (`raw` ben, mal) | Confusion Matrix (`[tn, fp; fn, tp]` Forced) | Throughput (inst/s) / Latency (µs) | Reconciliation Finding |
|---|---|---|---|---|---|---|---|---|---|---|
| **`HoeffdingTree` (`NBA`)** *(baseline)* | CapyMOA default `NaiveBayesAdaptive`, `seed=null/0` | `47.47%` | **`47.47%`** (`0.474736`) | **`0.3224`** | `84.79%` / `0.6437` | `0.07%` / `0.0011` | `47.74%` / `5,202` (`4,355` ben, `847` mal) | `[[3, 4382], [847, 4723]]` (`raw`: `tn=3, fp=27, fn=0, tp=4723`) | `29,412` / `34.00 µs` | **`[SINGLE-RUN]` CONFIRMED:** Legacy `47.47%` came from `5,202` silent `None` abstentions counted wrong while covered accuracy was `99.43%` (`Benign` precision broken under `None -> 0` legacy report metrics). |
| **`HoeffdingTree_MajorityClass`** *(baseline)* | `leaf_prediction="MajorityClass"`, `seed=null/0` | *Not in legacy* | **`93.75%`** (`0.937519`) | **`0.9354`** | `99.87%` / `0.9471` | `85.97%` / `0.9238` | **`99.99%`** / `1` (`0` ben, `1` mal) | `[[3770, 615], [7, 5563]]` | `55,146` / `18.13 µs` | **`[SINGLE-RUN]` VERIFIED ADDITION:** Separately identified leaf-predictor control resolving Gaussian underflow abstentions (`+46.28 pp` forced acc vs. `HT NBA`). |
| **`AdaptiveRandomForest` (`10` trees)** *(baseline)* | `ensemble_size=10, jobs=1, seed=42` | `99.61%` | **`99.61%`** (`0.996082`) | **`0.9960`** | `99.80%` / `0.9965` | `99.36%` / `0.9955` | `99.94%` / `6` (`2` ben, `4` mal) | `[[4357, 28], [11, 5559]]` (`raw`: `fn=7, fp=26`) | `12,197` / `81.98 µs` | **`[SINGLE-RUN]` CONFIRMED:** Exact `0.996082` matches legacy `99.61%` (`N=9,955` denominator); `Macro-F1 = 0.996024`. |
| **`OnlineBagging` (`15` trees)** *(baseline)* | `ensemble_size=15, jobs=1, seed=42` | `99.53%` | **`99.53%`** (`0.995279`) | **`0.9952`** | `99.75%` / `0.9958` | `99.25%` / `0.9946` | `99.88%` / `12` (`4` ben, `8` mal) | `[[4352, 33], [14, 5556]]` (`raw`: `fn=6, fp=29`) | `16,151` / `61.92 µs` | **`[SINGLE-RUN]` CONFIRMED:** Exact `0.995279` matches legacy `99.53%`; `Macro-F1 = 0.995209`. |
| **`LeveragingBagging` (`15` trees)** *(parallel_ensembles)* | `ensemble_size=15, jobs=1, seed=42` | `99.60%` | **`99.60%`** (`0.995982`) | **`0.9959`** | `99.77%` / `0.9964` | `99.38%` / `0.9954` | `99.88%` / `12` (`4` ben, `8` mal) | `[[4358, 27], [13, 5557]]` | `13,073` / `76.50 µs` | **`[SINGLE-RUN]` CONFIRMED:** Exact `0.995982` matches legacy `99.60%`. |
| **`ARF (15 trees, 4 cores)`** *(parallel_ensembles)* | `ensemble_size=15, jobs=4, seed=42` | `99.61%` | **`99.61%`** (`0.996082`) | **`0.9960`** | `99.84%` / `0.9965` | `99.32%` / `0.9955` | `99.91%` / `9` (`5` ben, `4` mal) | `[[4355, 30], [9, 5561]]` | `10,455` / `95.65 µs` | **`[SINGLE-RUN]` CONFIRMED:** `ARF-15 (4-core)` matched vs. `1-core` in Phase 2B below. |

*(Legacy Replay `HT 49.59%`, `ARF 99.72%`, and Active Learning `ARF 99.03% (108)`, `OB 98.98% (119)`, `HT 85.85% (1400)` in Roadmap p. 7 were Shivani-led suites; their Phase 2/2B audits appear in [Chaithanya_Shivani_Cross_Review.md](Chaithanya_Shivani_Cross_Review.md) — noting `HT 85.85% (1400)` relied on `None` triggering queries and `ARF/OB` AL comparison was single-seed.)*

---

## 3. Five-Seed Fair Comparison & Repeated Timing Benchmarks (`Phase 2B`)

### 3.1 Matched `15`-Tree Fair Comparison Across `5` Seeds (`[42..46]`, `raw` Features, `N = 9,955`) `[MULTI-SEED]`

Source: [fair_comparison_multiseed.csv](../outputs/phase2b/fair_comparison_multiseed.csv) (`N = 5` stream permutations = learner seeds `[42..46]`):

| Learner Configuration | Accuracy (Mean ± SD) | Malware Recall (Mean ± SD) | Macro-F1 (Mean ± SD) | Macro-F1 [Min, Max] | Coverage (Mean) | Abstention Rate (Mean) |
|---|---|---|---|---|---|---|
| `HoeffdingTree` (`NBA`, `seed=0`) | `0.5101 ± 0.0522` | `0.8796 ± 0.0368` | **`0.3651 ± 0.0818`** | `[0.3224, 0.5107]` | `51.21%` | `48.79%` |
| `HoeffdingTree_MajorityClass` (`seed=0`) | `0.9487 ± 0.0173` | `0.9967 ± 0.0023` | **`0.9471 ± 0.0180`** | `[0.9339, 0.9728]` | `99.99%` | `0.01%` |
| **`AdaptiveRandomForest_15_1core`** | **`0.9969 ± 0.0007`** | **`0.9980 ± 0.0004`** | **`0.9968 ± 0.0007`** | `[0.9960, 0.9980]` | `99.91%` | `0.09%` |
| `AdaptiveRandomForest_15_4core` | `0.9969 ± 0.0007` | `0.9980 ± 0.0004` | **`0.9968 ± 0.0007`** | `[0.9960, 0.9980]` | `99.91%` | `0.09%` |
| `OnlineBagging_15_1core` | `0.9948 ± 0.0008` | `0.9973 ± 0.0012` | **`0.9948 ± 0.0009`** | `[0.9935, 0.9955]` | `99.84%` | `0.16%` |
| `LeveragingBagging_15_1core` | `0.9959 ± 0.0008` | `0.9975 ± 0.0006` | **`0.9959 ± 0.0008`** | `[0.9947, 0.9966]` | `99.86%` | `0.14%` |

- **Key Observations:** (1) Under matched `15`-member sizes, `ARF-15 (1-core)` and `ARF-15 (4-core)` yield bit-identical classification performance (`0.996820` Macro-F1); (2) `HT (NBA)` abstention persists across all `5` random stream orders (`48.79%` mean on `raw`, `31.06%` mean on `std` in Stage 1B).

### 3.2 JVM-Warmed Timing & Latency Decomposition (`5` Repeats, `N = 9,955`) `[MULTI-SEED / REPEATED]`

Source: [performance_benchmark.csv](../outputs/phase2b/performance_benchmark.csv) (preceded by a discarded `500`-instance JVM warm-up pass; `perf_counter()` per-stream loop; macOS Apple Silicon arm64 + OpenJDK 21):

| Learner | Baseline Median Throughput (inst/s) [IQR] | Baseline Median Total Lat (µs) | Baseline Predict Lat (µs) | Baseline Train Lat (µs) | Replay Median Throughput (inst/s) | Throughput Change (Replay vs. Baseline) |
|---|---|---|---|---|---|---|
| `HoeffdingTree` (`NBA`) | `67,155.8` `[13,608.3]` | `14.89 µs` | `10.24 µs` | `2.64 µs` | `56,874.2` | `-15.31%` |
| `HoeffdingTree_MajorityClass` | `66,908.2` `[12,777.4]` | `14.95 µs` | `10.70 µs` | `2.22 µs` | `59,982.8` | `-10.35%` |
| `AdaptiveRandomForest_15_1core` | `11,376.9` `[778.8]` | `87.90 µs` | `19.09 µs` | `64.37 µs` | `9,379.2` | **`-17.56%`** |
| `AdaptiveRandomForest_15_4core` | `9,790.0` `[29.5]` | `102.15 µs` | `27.40 µs` | `71.55 µs` | `8,409.3` | `-14.10%` |
| `OnlineBagging_15_1core` | `16,142.9` `[609.3]` | `61.95 µs` | `21.80 µs` | `37.72 µs` | `14,524.9` | `-10.02%` |
| `LeveragingBagging_15_1core` | `12,937.8` `[393.3]` | `77.29 µs` | `15.57 µs` | `58.45 µs` | `10,854.9` | `-16.10%` |

*(Reproducibility finding: Single-run Phase 2 replay anomaly where `HT/ARF/OB` appeared faster under replay than baseline was shown to be a cold-JVM warm-up artifact; after JVM warmup, Replay consistently reduces median throughput by `-10.0%` to `-17.6%` across all six models.)*

---

## 4. Stage 1B Dataset-Validity Sensitivity Results (`E1–E5 + S1`, `520` Runs) `[MULTI-SEED] [IND-RECOMPUTED]`

All `104` `(rep × condition × learner)` cells × `5` seeds = `520` runs (`165.50 s`) were independently verified by [independent_verification_report.json](../outputs/sensitivity_study/independent_verification_report.json) (`max_per_seed_metric_recomputation_err = 0.0`, `max_summary_aggregation_err = 0.0`, `71,543` JSON leaves finite, `0` NaN/Inf). Excerpted key conditions for `ARF-15 (1-core)`, `OB-15 (1-core)`, and `HT (NBA)` from [sensitivity_study_summary.csv](../outputs/sensitivity_study/sensitivity_study_summary.csv):

| Rep / Condition ID (`d`, `N`) | `ARF-15` Macro-F1 (Mean ± SD) | `OB-15` Macro-F1 (Mean ± SD) | `HT_MajClass` Macro-F1 | `HT (NBA)` Macro-F1 (Abstention %) | Methodological Meaning |
|---|---|---|---|---|---|
| `std` `Baseline_29` (`29`, `9,955`) | `0.9968 ± 0.0008` | `0.9948 ± 0.0009` | `0.9471 ± 0.0181` | `0.6571` (`31.06%`) | Standardizing lifts `HT (NBA)` coverage (`68.94%` vs `51.21%` `raw`). |
| `std` `E1_Excl_nservices` (`28`, `9,955`) | `0.9966 ± 0.0004` | `0.9948 ± 0.0008` | `0.9573 ± 0.0230` | `0.6580` (`30.41%`) | Dropping `svcscan.nservices` alone causes minimal drop (`-0.0002` ARF); remaining features compensate. |
| `std` `E2_Excl_all_svcscan` (`25`, `9,955`) | `0.9950 ± 0.0010` | `0.9928 ± 0.0006` | `0.9638 ± 0.0230` | `0.7605` (`22.45%`) | Dropping all `4` `svcscan.*` columns leaves `ARF-15` `≥ 0.995`; `raw` matches closely (`0.9950` ARF, `0.9927` OB). |
| `std` `E3a_1Dump_Random` (`29`, `995`) | `0.9806 ± 0.0032` | `0.9798 ± 0.0029` | `0.3947 ± 0.0298` | `0.1283` (`85.29%`) | Removing 10× repetition shrinks horizon (`N=995`): `ARF-15` stays `> 0.980`; `HT_MajClass` & `HT (NBA)` collapse (`0.0018` `raw`). |
| `std` `E3a_LengthMatched_10x` (`29`, `1,000`) | `0.9848 ± 0.0029` | `0.9834 ± 0.0023` | `0.4036 ± 0.0902` | `0.1848` (`78.94%`) | Length-matched `56×10` control separates horizon contraction (`-0.012`) from 1-dump removal (`-0.0042` ARF vs `10x`). |
| `std` `E3b_1Dump_Random_FullBenign` (`29`, `4,942`) | `0.9862 ± 0.0034` | `0.9771 ± 0.0030` | `0.9027 ± 0.0103` | `0.3976` (`55.04%`) | Constructed `11.27%` ratio (`557 / 4,942`): lowers `ARF-15` `Malware F1` (`0.9755`) & exposes precision/imbalance sensitivity. |
| `std` `E4_Contiguous_Grouped` (`29`, `9,955`) | `0.9962 ± 0.0002` | `0.9939 ± 0.0017` | `0.9423 ± 0.0127` | `0.6608` (`30.62%`) | Contiguous 10-dump blocks (`raw` `ARF`: `0.9963`); isolates Dump 1 vs Dumps 2–10 recall (`std`: **`99.14% → 99.77%`**, `raw`: **`99.17% → 99.78%`**). |
| `std` `E5b_TrainMarginal` (`29`, `9,955`) | `0.9955 ± 0.0006` | `0.9925 ± 0.0008` | `0.9638 ± 0.0230` | `0.5346` (`38.95%`) | Independent 1D marginal `svcscan` sampling (intentionally breaks joint feature correlations); `ARF-15` holds `0.9955`. |
| `std` `S1_Excl70_SharedSHA256` (`29`, `9,885`) | `0.9966 ± 0.0007` | `0.9946 ± 0.0016` | `0.9484 ± 0.0218` | `0.6774` (`29.44%`) | Excluding `70` train-shared hash rows shifts `ARF-15` by `≤ 0.0006` vs `S1_MatchedControl` (`0.9972`); does NOT establish strict hash independence. |

---

## 5. Independent Verification & Reproducibility Ledger

- **Execution Environment (`reproducibility_manifest.json`):** Python `3.11.15` (`/opt/homebrew/opt/python@3.11/bin/python3.11`), CapyMOA `0.13.0`, NumPy `2.4.6`, Pandas `2.3.3`, scikit-learn `1.9.0`, OpenJDK `21.0.11` LTS, `macOS-26.6.2-arm64`.
- **Unit & Integration Test Gate (`2026-12-18` re-run):** `pytest` collected **`18/18` passing tests in `17.37 s`** (`0` failures, `0` skips) across `metrics_utils.py`, evaluators, Phase 2B AL/executor fixes, and Stage 1B E1–E5+S1 stream builders.
- **Stage 1B Independent Verifier (`[IND-RECOMPUTED]`):** `diagnostics/verify_sensitivity_outputs.py` passed `100%` of metric, block-conservation, rounding, and protected-artifact hash checks across all `520` runs.
- **Protected Hashes (`outputs/verified_v2/reproducibility_manifest.json`):**
  - `cleaned_dataset.csv`: `313d8df17eee75da8a4426a7d4a730a5659baa8002d7e7d01c8612c7b040221f` (`19,703,367` bytes)
  - `feature_schema (1).json`: `555ccd911c38687a0e4bd5b7b5453b4a04debbe2ba8d25fd5ccebad0b0fe6c71` (`1,053` bytes)
  - `test_indices (2).npy`: `14f3be1d54641e8bdf63384772676fe72877f24bede10e01ef29aaa5a2c81ee7` (`79,768` bytes)
  - `consolidated_verified_results.json`: `635c7695c2e7b4430a66c31e6a6e67b9e1099f857a25db2b0da800e2228499c7` (`29,101` bytes)

---

## 6. Mandatory Scientific Limitations (Preserved Verbatim)

1. **`CIC-MalMem-2022` lacks authentic wall-clock timestamps:** Stream ordering is synthetic/constructed; high baseline accuracy does not prove real-world temporal adaptation.
2. **Binary-hash cross-split overlap (`7` hashes / `70` test rows):** `S1` evaluates sensitivity to removing those `70` observations (`ΔMacro-F1 ≤ 0.0006`) and **does not establish strict binary-hash independence** across splits.
3. **Unverifiable benign provenance:** Benign records (`Filename == "Benign"`) lack execution session IDs (`benign_execution_ids_available = False`) and carry an unknown pre-release SMOTE synthetic proportion.
4. **`E4` interpretation:** `E4_Contiguous_Grouped` measures **within-execution dump-order progression** (`-1.raw`..`-10.raw`) for malware only, **not** authentic chronological drift (`first_malware_obs` equals Dump 1 only in `E4`, never in shuffled streams).
5. **`E5b` joint-correlation limitation:** Sampling each `svcscan.*` column independently from its training 1D marginal intentionally breaks cross-feature joint correlations.
6. **External generalization & pending statistics:** All `5`-seed runs permute/subsample one frozen split; formal inferential tests (`RQ1` & `RQ3`) remain locked pending Phase 3 supervisor sign-off.
