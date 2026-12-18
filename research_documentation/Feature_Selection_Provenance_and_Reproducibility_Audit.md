# Feature Selection Provenance & Reproducibility Audit (`55 -> 29` Features)

**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Auditor:** Chaithanya R Hegde  
**Date:** 2026-12-18  
**Epistemic Guardrail:** Original upstream offline `.py`/`.ipynb` scripts outside this repository are **NOT fabricated or silently replaced**. Confirmed artifact metadata, empirically observed statistical signatures, and unrecovered code unknowns are separated strictly below.

---

## 1. Executive Summary

| Question | Audited Answer | Verification Tier |
|---|---|---|
| Are any `55 -> 29` selection scripts in `CIC-MalMem2022-Online-Streaming` (working tree or `git log`), `Downloads/`, or sibling repo `CIC-MalMem2022-Binary-Malware-Detection`? | **No.** The sibling repo (`CIC_MalMem2022_Advanced_Binary_Malware_CRH_FINAL_3.ipynb`, `02_data_preprocessing.py`, `03_feature_engineering_and_selection.py`) uses an **80/20 stratified split, `RobustScaler`, and `53 -> 14` features** — a completely separate earlier pipeline. | **Confirmed (`UNVERIFIED_FROM_CODE`)** |
| Who & where generated the `58,062`-row, `29`-feature (`CIC-MalMem-2022-FS-v1`) frozen handoff package? | `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/dataset_info.json:6` records `"original_path": "/Users/shivanimr/Desktop/datasets/MalMem2022.csv"`. Thus, **the frozen 16-file offline handoff was generated on Shivani’s machine** and exported without the Python selection script. | **Confirmed (Artifact Provenance)** |
| Can the `55 -> 29` subset & exact `0..28` ordering be mathematically reproduced from the frozen `train_indices (2).npy` split? | **Yes — bit-for-bit (`29 / 29` exact features AND exact `0..28` order).** Running (1) constant-feature removal (`nunique > 1` on `train_indices`, dropping `4` columns -> `51`), (2) `mutual_info_classif(..., random_state=42) > 0.0` (dropping `2` -> `49`), and (3) greedy descending-MI Pearson correlation pruning at `|r| <= 0.95` (dropping `20` -> `29`) reproduces `feature_schema (1).json` **identically**. | **Empirically Observed Forensic Signature** *(Not direct source-code proof)* |
| Does the same 3-step procedure on the **full dataset** (`58,062`) or **test split** (`9,955`) match `feature_schema (1).json`? | **No.** Full-dataset execution produces `8` feature differences (`10/29` positional matches), includes `callbacks.ngeneric`, and differs from `train_indices`. Moreover, `callbacks.nanonymous` is constant on `test_indices` yet **kept** (`index 27`), whereas `callbacks.ngeneric` is constant on `train_indices` (`=8` across all `39,312` rows, non-constant in `val`/`test`) and **dropped**. | **Confirmed Empirical Evidence Against Full-Dataset / Test Leakage** |
| Can zero data leakage in upstream feature selection be proven at source-code level right now? | **No — remains unverified at source-code level** until Shivani supplies the originating `.py`/`.ipynb` file from `/Users/shivanimr/...`. | **Unknown / Pending Partner Script** |

---

## 2. Repositories, Notebooks, Git History & Artifacts Audited

1. **`/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes`, commits `f74b6bf..8a86578`):**
   - Contains no feature-selection scripts; `10_capymoa_streaming.py`, `run_experiments.py`, `run_window_experiment.py`, `run_adwin_clock_experiment.py`, `run_nn*.py`, `run_pso_optimization.py`, and `CIC_MalMem2022_Online_Streaming_Full.ipynb` (`32` cells inspected) **consume** the pre-frozen `feature_schema (1).json` (`29` features) directly.
2. **`/Users/chaithanyahegde/CIC-MalMem2022-Binary-Malware-Detection` (`02_data_preprocessing.py`, `03_feature_engineering_and_selection.py`, commits `09f009d..093ca28`):**
   - Uses `RobustScaler` (`02_data_preprocessing.py:37`), 80/20 `train_test_split` (`L32`), and `mutual_info_classif` selecting `SELECTED_14_FEATURES` from `53` features (`03_feature_engineering_and_selection.py:9, 21–33`). Confirmed **not** the source of `CIC-MalMem-2022-FS-v1` (`StandardScaler`, `39,312 / 8,795 / 9,955` family-aware split, `29` features).
3. **`/Users/chaithanyahegde/Downloads/Final offline cicmalmem/` (`16` static handoff files):**
   - `dataset_info.json`: `MalMem2022.csv` (`58,596` rows, `58` cols) → `58,062` cleaned rows (`534` exact duplicates removed); notes `"original_path": "/Users/shivanimr/Desktop/datasets/MalMem2022.csv"`. *(Note discrepancy flagged in Phase 2 audit: `dataset_info.json:81` claims `columns: 59` with `"malware_family"`, whereas actual `cleaned_dataset.csv` has `58` columns and no `malware_family` column.)*
   - `split_audit (3).json`: Family-aware malware split (`10` train families = `18,851` mal + `20,461` ben = `39,312`; `2` val families = `4,410` mal + `4,385` ben = `8,795`; `3` test families = `5,570` mal + `4,385` ben = `9,955`; `random_seed = 42`).
   - `README.md` §5: *"Feature selection was performed using the training split only. No validation or test labels were used for feature selection."*
   - `model_config.json`: `"feature_schema_version": "CIC-MalMem-2022-FS-v1"`, `"test_used_for_selection": false`, `"random_seed": 42`.
   - `preprocessor.joblib`: Standalone `StandardScaler` already verified in `dataset_separability_audit.json` to match `cleaned_dataset.csv.iloc[train_indices][sel_29]` to **`0.00e+00`** maximum absolute difference (`mean_` and `scale_`).

---

## 3. Forensic Statistical Reconstruction on Frozen Training Split

Direct read-only analysis of `cleaned_dataset.csv` across all `55` numeric Volatility `2.6` features partitioned on `train_indices (2).npy` (`N_train = 39,312`) established the following exact structure:

### Stage A — Constant Features on Training Split (`55 -> 51`, `4` Dropped)
- Zero-variance on **`train_indices` (`39,312` rows)**: `4` features:
  1. `pslist.nprocs64bit` (`= 0` everywhere)
  2. `handles.nport` (`= 0` everywhere)
  3. `svcscan.interactive_process_services` (`= 0` everywhere)
  4. **`callbacks.ngeneric`** (`= 8` on **all `39,312` train rows**, but `= 7` on `1` validation row and `6` test rows — NOT constant on `val`, `test`, or the full `58,062`-row dataset!).
- Conversely, **`callbacks.nanonymous`** has zero variance across `test_indices` (`9,955` rows), non-zero variance in `train_indices`, and **IS RETAINED** at `schema_idx = 27`.

### Stage B — Supervised Mutual Information (`51 -> 49`, `2` Dropped with `MI = 0.0`)
Running `sklearn.feature_selection.mutual_info_classif(X_train_51, y_train, random_state=42)` on the `51` train-non-constant columns yields:
- **`49` features** with strictly positive `MI > 0.0` (min kept `MI = 0.00352` on `psxview.not_in_eprocess_pool`).
- **`2` features** with exact `MI == 0.00000`:
  - `psxview.not_in_eprocess_pool_false_avg` (`MI = 0.00000`)
  - `svcscan.fs_drivers` (`MI = 0.00000`)
- Running `mutual_info_classif(..., random_state=42)` on all `55` features *before* removing the `4` constant features shifts PRNG jitter across columns and yields `7` mismatches (`False`) vs. `feature_schema (1).json` — proving constant removal occurred **before** `mutual_info_classif`!

### Stage C — Greedy Descending-MI Pearson Correlation Pruning (`49 -> 29`, `20` Dropped at `|r| > 0.95`)
Walking the `49` `MI > 0` features strictly in descending `MI` order and retaining feature $f$ iff $\max_{k \in \text{Kept}} |r_{\text{train}}(f, k)| \le 0.95$:
- **Max `|r|` among all `29` kept features on `train_indices`:** **`0.9409`** (`dlllist.ndlls` vs. `handles.nsection`), below `0.95`.
- **Min `|r|` among the `20` dropped collinear features against earlier kept features:** **`0.9510`** (`svcscan.shared_process_services` vs. `svcscan.nservices`), ranging up to `1.0000` (`ldrmodules.not_in_load`, `ldrmodules.not_in_mem_avg`, `malfind.ninjections`).
- **Exact Schema Match Check:**
  - `Train-only reconstruction == feature_schema (1).json` (exact `29` features **AND** exact `0..28` order): **`True` (`29 / 29`)**.
  - `Full-dataset reconstruction == feature_schema (1).json`: **`False`** (`8` symmetric-difference features: `callbacks.ngeneric`, `dlllist.ndlls`, `handles.nevent`, `handles.ntimer`, `ldrmodules.not_in_load`, `ldrmodules.not_in_mem`, `psxview.not_in_eprocess_pool_false_avg`, `svcscan.fs_drivers`; only `10 / 29` positional matches).

---

## 4. Complete 55-Feature Disposition Inventory (Kept `29` vs. Dropped `26`)

| Category | Features (`Count`) | Empirical Status in Reconstructed Train-Only Pipeline |
|---|---|---|
| **Retained (`feature_schema (1).json`, indices `0..28`)** | `svcscan.nservices` (0), `svcscan.kernel_drivers` (1), `dlllist.avg_dlls_per_proc` (2), `handles.avg_handles_per_proc` (3), `handles.nmutant` (4), `handles.nsection` (5), `handles.nkey` (6), `dlllist.ndlls` (7), `handles.nsemaphore` (8), `pslist.avg_threads` (9), `ldrmodules.not_in_mem` (10), `malfind.uniqueInjections` (11), `ldrmodules.not_in_load_avg` (12), `svcscan.nactive` (13), `ldrmodules.not_in_init_avg` (14), `malfind.commitCharge` (15), `svcscan.process_services` (16), `pslist.nppid` (17), `psxview.not_in_deskthrd_false_avg` (18), `psxview.not_in_session_false_avg` (19), `callbacks.ncallbacks` (20), `malfind.protection` (21), `psxview.not_in_ethread_pool_false_avg` (22), `handles.ndesktop` (23), `pslist.nproc` (24), `psxview.not_in_deskthrd` (25), `modules.nmodules` (26), `callbacks.nanonymous` (27), `psxview.not_in_eprocess_pool` (28) **`(29)`** | Exact descending `MI(train_51, seed=42) > 0` order with all pairwise `|r_train| <= 0.9409 < 0.95`. *(Note: Stage 1B `E1` removes index `0`; `E2` removes indices `0, 1, 13, 16` → `25` non-`svcscan` features.)* |
| **Dropped — Zero Variance on `train_indices`** | `pslist.nprocs64bit`, `handles.nport`, `svcscan.interactive_process_services`, `callbacks.ngeneric` **`(4)`** | `nunique(train_indices) == 1`; `callbacks.ngeneric` varies in `val`/`test`. |
| **Dropped — `MI == 0.0` on `train_51`** | `psxview.not_in_eprocess_pool_false_avg` (`max|r|=0.8377`), `svcscan.fs_drivers` (`max|r|=0.9151`) **`(2)`** | Exact zero `mutual_info_classif(..., random_state=42)` after constant drop. |
| **Dropped — Collinear `|r_train| > 0.95`** | `svcscan.shared_process_services` (`0.9510`), `pslist.avg_handlers` (`0.9953`), `handles.nevent` (`0.9722`), `handles.nhandles` (`0.9746`), `handles.ntimer` (`0.9542`), `handles.nfile` (`0.9787`), `handles.nthread` (`0.9569`), `ldrmodules.not_in_load` (`1.0000`), `ldrmodules.not_in_mem_avg` (`1.0000`), `ldrmodules.not_in_init` (`0.9806`), `psxview.not_in_csrss_handles_false_avg` (`0.9582`), `psxview.not_in_pspcid_list_false_avg` (`0.9769`), `psxview.not_in_pslist_false_avg` (`0.9929`), `malfind.ninjections` (`1.0000`), `handles.ndirectory` (`0.9717`), `psxview.not_in_csrss_handles` (`0.9796`), `psxview.not_in_ethread_pool` (`0.9791`), `psxview.not_in_pslist` (`0.9706`), `psxview.not_in_pspcid_list` (`0.9602`), `psxview.not_in_session` (`0.9706`) **`(20)`** | Pruned in exact greedy descending-MI walk against earlier kept features (`|r_train| ∈ [0.9510, 1.0000]`). |

---

## 5. Epistemic Classification: Known vs. Forensically Inferred vs. Unknown

1. **Confirmed Direct Evidence:** Labels were used for selection (`MI` ranking tracks target separation); exact schema length is `29`; `preprocessor.joblib` matches `train_indices` (`0.00e+00`); documentation states train-only selection; original path resided on Shivani's machine (`/Users/shivanimr/...`); separate `53 -> 14` offline repo is unrelated.
2. **Empirically Demonstrated Forensic Signature (Reproducible):** The exact 3-step train-only pipeline (`nunique > 1` → `mutual_info_classif(random_state=42) > 0` → greedy `|r| <= 0.95`) reproduces `feature_schema (1).json` (`29/29` names + exact `0..28` ordering), whereas running it on the full dataset fails (`8` differences). This strongly corroborates `README.md` §5's claim that selection used `train_indices` without validation or test data.
3. **Strictly Unknown / Unrecovered (`UNVERIFIED_FROM_CODE`):** Because the original script/notebook from `/Users/shivanimr/...` is absent from the repository, direct code-line inspection of the upstream selection loop and exact library versions used when creating `feature_schema (1).json` remains **pending Shivani's source file retrieval**. Per safety rules, `feature_schema (1).json` is preserved unchanged as the frozen project schema.
