# Dataset Validity Sensitivity Study Results (E1–E5 + S1)

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Execution Date:** 2026-12-17  
**Design Specification:** [Dataset_Validity_Sensitivity_Study_Design.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Design.md)  
**Runner & Independent Verification:** [run_sensitivity_study.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/run_sensitivity_study.py), [verify_sensitivity_outputs.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/verify_sensitivity_outputs.py)  
**Scientific Audit Report:** [Stage_1B_Final_Scientific_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_Final_Scientific_Audit.md)  
**Saved Outputs (`outputs/sensitivity_study/`):**  
- [sensitivity_study_results.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/sensitivity_study_results.json) (`520` timed runs; `165.5s` suite runtime)  
- [sensitivity_study_summary.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/sensitivity_study_summary.csv) (`104` condition × learner rows)  
- [repeated_observation_metrics.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/repeated_observation_metrics.csv) (`416` 4-block rows)  
- [independent_verification_report.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/independent_verification_report.json) (expanded CSV↔JSON & live SHA-256 verification; initial pass preserved at [independent_verification_report_initial.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/independent_verification_report_initial.json))

---

## 1. Methodological Clarifications & Verification Summary

### 1.1 Preprocessing Clarification (`std` vs. `raw`)
1. **Untouched Phase 2 / Phase 2B Preservation:** Existing benchmarks (`outputs/verified_v2/`, `outputs/phase2b/fair_comparison_multiseed.json`) evaluated unscaled raw features (`preprocessor=None`). Both `std` (standardized) and `raw` (unscaled) suites were executed cleanly here without altering frozen `preprocessor.joblib` (`StandardScaler`, fit exclusively on `train_indices` = `39,312` rows) or existing outputs.
2. **Train-Only Feature-Specific Scalers for E1 & E2 (`std`):** Dedicated `StandardScaler` instances for E1 (`28` features) and E2 (`25` features) were fitted strictly on `train_indices` (`39,312` rows) and verified via assertions (`max|mean_diff| < 1e-12`, `max|scale_diff| < 1e-12` vs. slices of `preprocessor.joblib`). Zero test-stream statistics were used to fit or refit any scaler.
3. **E5 Masking Consistency Across Representations (`svcscan` indices `[0, 1, 13, 16]`):**
   - **E5a (`Masked-Zero-29` / `Masked-TrainMean`):** Sets all `4` `svcscan.*` columns to `0.0` in `std` space and `mu_train` (`frozen_scaler.mean_[mask_idx]`) in `raw` space, guaranteeing exact affine equivalence `E5a_std == (E5a_raw - mu_train) / scale_train`.
   - **E5b (`TrainMarginal-Masked-29`):** Draws row indices `r_{t,j}` **independently per column** (`rng(seed + 10000).integers(0, n_tr, size=(n_rows, 4))`) from `train_indices` (`0..39,311`) and applies the identical sampled index matrix across `std` and `raw`. Consequently, **E5b samples each of the `4` `svcscan.*` features independently from its 1D training marginal distribution rather than sampling a coherent 4-feature vector from a single training row**, breaking both label correlation and joint cross-feature correlations while guaranteeing zero future test features or labels ever influence predictions.

### 1.2 Independent Pre- & Post-Execution Verification
- **Unit Tests:** All `18/18` tests passed (`tests/test_metrics_and_evaluators.py`, `tests/test_phase2b_corrections.py`, `tests/test_sensitivity_study.py`; `15.20s`).
- **Expanded Metric, CSV, & Aggregation Verification ([independent_verification_report.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/independent_verification_report.json); initial pass preserved at [independent_verification_report_initial.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/independent_verification_report_initial.json)):**
  - `520/520` per-seed runs verified; `71,543` JSON numeric leaves and `4,344` CSV numeric cells verified (`nan_or_inf_count = 0`).
  - Full recomputation from `per_seed` yielded `max_per_seed_metric_recomputation_err = 0.0`, `max_block_recall_recomputation_err = 0.0`, and `max_summary_aggregation_err = 0.0` across all metrics, sample SDs (`ddof=1`), confusion matrices, and 4-block conservation equations.
  - Full row-by-row CSV ↔ JSON comparison across all `104` rows of `sensitivity_study_summary.csv` and `416` rows of `repeated_observation_metrics.csv` matched within formatting rounding (`max_err_6f = 4.999e-7 <= 5e-7`; `max_err_2f = 4.964e-3 <= 5e-3`).
  - **Phase 2B Bit-for-Bit Baseline Cross-Check:** `Baseline_29` (`raw`) matched `outputs/phase2b/fair_comparison_multiseed.json` across **all `20/20` runs** (`4` learners × `5` seeds) with `0` confusion-matrix differences and `max_phase2b_baseline_raw_err = 0.0`.
  - **Seed Reproducibility & Live Protected SHA-256 Verification:** Re-running `E5b_TrainMarginal` (`std`, `seed=42`, `ARF-15 1core`) matched identically, and live recomputed on-disk SHA-256 checksums of `cleaned_dataset.csv`, `preprocessor.joblib`, `feature_schema (1).json`, `.npy` splits, `outputs/verified_v2/consolidated_verified_results.json`, and `outputs/phase2b/fair_comparison_multiseed.json` matched `metadata["protected_sha256_before"]` identically.

---

## 2. Experiment-by-Experiment Results (`mean ± SD` over 5 seeds `[42..46]`)

*Evaluation convention (`metrics_utils.py`):* Forced-decision scoring where `None` abstentions are counted as incorrect (`tn_fd`, `fp_fd`, `fn_fd`, `tp_fd`). Mean confusion matrices across the 5 seeds are formatted `[TN, FP; FN, TP]`.

### 2.1 Feature & Service-Count Sensitivity: Baseline, E1, E2, and E5 (`N = 9,955`)

| Rep | Condition (`d`) | Learner | Acc (%) | Macro-F1 | Mal P/R/F1 (%) | Ben P/R/F1 (%) | Coverage (Abst %) | ADWIN | Thru (inst/s) | Mean CM `[TN,FP;FN,TP]` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `std` | `Baseline_29` (`29`) | `HT (NBA)` | `68.74 ± 3.27` | `0.6571 ± 0.0344` | `66.71/88.04/75.90` | `74.63/44.24/55.52` | `68.94%` (`31.06%`) | `4.40 ± 2.61` | `49,411` | `[1939.8, 2445.2; 666.4, 4903.6]` |
| `std` | `Baseline_29` (`29`) | `HT (MajClass)` | `94.86 ± 1.73` | `0.9471 ± 0.0181` | `91.91/99.67/95.61` | `99.52/88.77/93.80` | `99.99%` (`0.01%`) | `0.00 ± 0.00` | `54,061` | `[3892.4, 492.6; 18.6, 5551.4]` |
| `std` | `Baseline_29` (`29`) | `ARF-15 (1-core)` | `99.68 ± 0.08` | `0.9968 ± 0.0008` | `99.64/99.80/99.72` | `99.74/99.54/99.64` | `99.91%` (`0.09%`) | `0.00 ± 0.00` | `12,207` | `[4365.0, 20.0; 11.4, 5558.6]` |
| `std` | `Baseline_29` (`29`) | `OB-15 (1-core)` | `99.48 ± 0.09` | `0.9948 ± 0.0009` | `99.36/99.72/99.54` | `99.65/99.18/99.41` | `99.85%` (`0.15%`) | `0.00 ± 0.00` | `16,969` | `[4349.0, 36.0; 15.4, 5554.6]` |
| `std` | `E1_Excl_nservices` (`28`) | `HT (NBA)` | `69.37 ± 2.84` | `0.6580 ± 0.0281` | `66.59/90.78/76.80` | `79.23/42.17/54.80` | `69.59%` (`30.41%`) | `4.00 ± 3.08` | `57,168` | `[1849.2, 2535.8; 513.4, 5056.6]` |
| `std` | `E1_Excl_nservices` (`28`) | `HT (MajClass)` | `95.85 ± 2.21` | `0.9573 ± 0.0230` | `93.47/99.66/96.44` | `99.51/91.02/95.03` | `99.99%` (`0.01%`) | `0.00 ± 0.00` | `56,056` | `[3991.2, 393.8; 19.2, 5550.8]` |
| `std` | `E1_Excl_nservices` (`28`) | `ARF-15 (1-core)` | `99.66 ± 0.04` | `0.9966 ± 0.0004` | `99.64/99.76/99.70` | `99.69/99.54/99.62` | `99.93%` (`0.07%`) | `0.00 ± 0.00` | `12,781` | `[4365.0, 20.0; 13.6, 5556.4]` |
| `std` | `E1_Excl_nservices` (`28`) | `OB-15 (1-core)` | `99.49 ± 0.07` | `0.9948 ± 0.0008` | `99.36/99.73/99.54` | `99.65/99.18/99.41` | `99.87%` (`0.13%`) | `0.00 ± 0.00` | `17,674` | `[4349.0, 36.0; 15.2, 5554.8]` |
| `std` | `E2_Excl_all_svcscan` (`25`) | `HT (NBA)` | `77.22 ± 5.25` | `0.7605 ± 0.0533` | `75.17/88.54/81.21` | `82.14/62.83/70.89` | `77.55%` (`22.45%`) | `3.80 ± 2.59` | `57,991` | `[2755.0, 1630.0; 638.2, 4931.8]` |
| `std` | `E2_Excl_all_svcscan` (`25`) | `HT (MajClass)` | `96.47 ± 2.21` | `0.9638 ± 0.0230` | `95.01/99.00/96.94` | `98.65/93.25/95.82` | `99.99%` (`0.01%`) | `0.00 ± 0.00` | `51,201` | `[4089.2, 295.8; 55.8, 5514.2]` |
| `std` | `E2_Excl_all_svcscan` (`25`) | `ARF-15 (1-core)` | `99.50 ± 0.10` | `0.9950 ± 0.0010` | `99.50/99.61/99.56` | `99.51/99.37/99.44` | `99.94%` (`0.06%`) | `0.00 ± 0.00` | `13,268` | `[4357.2, 27.8; 21.6, 5548.4]` |
| `std` | `E2_Excl_all_svcscan` (`25`) | `OB-15 (1-core)` | `99.29 ± 0.06` | `0.9928 ± 0.0006` | `99.24/99.49/99.37` | `99.36/99.03/99.19` | `99.89%` (`0.11%`) | `0.00 ± 0.00` | `18,041` | `[4342.6, 42.4; 28.2, 5541.8]` |
| `std` | `E5a_Masked_Zero` (`29`) | `HT (NBA)` | `77.22 ± 5.25` | `0.7605 ± 0.0533` | `75.17/88.54/81.21` | `82.14/62.83/70.89` | `77.55%` (`22.45%`) | `3.80 ± 2.59` | `49,153` | `[2755.0, 1630.0; 638.2, 4931.8]` |
| `std` | `E5a_Masked_Zero` (`29`) | `HT (MajClass)` | `96.47 ± 2.21` | `0.9638 ± 0.0230` | `95.01/99.00/96.94` | `98.65/93.25/95.82` | `99.99%` (`0.01%`) | `0.00 ± 0.00` | `56,096` | `[4089.2, 295.8; 55.8, 5514.2]` |
| `std` | `E5a_Masked_Zero` (`29`) | `ARF-15 (1-core)` | `99.56 ± 0.05` | `0.9955 ± 0.0005` | `99.53/99.68/99.60` | `99.59/99.40/99.50` | `99.92%` (`0.08%`) | `0.00 ± 0.00` | `12,111` | `[4358.8, 26.2; 18.0, 5552.0]` |
| `std` | `E5a_Masked_Zero` (`29`) | `OB-15 (1-core)` | `99.29 ± 0.06` | `0.9928 ± 0.0006` | `99.24/99.49/99.37` | `99.36/99.03/99.19` | `99.89%` (`0.11%`) | `0.00 ± 0.00` | `17,431` | `[4342.6, 42.4; 28.2, 5541.8]` |
| `std` | `E5b_TrainMarginal` (`29`) | `HT (NBA)` | `60.71 ± 11.80` | `0.5346 ± 0.1549` | `60.41/88.39/71.73` | `57.57/25.55/35.19` | `61.05%` (`38.95%`) | `3.60 ± 2.30` | `55,919` | `[1120.4, 3264.6; 646.6, 4923.4]` |
| `std` | `E5b_TrainMarginal` (`29`) | `HT (MajClass)` | `96.47 ± 2.21` | `0.9638 ± 0.0230` | `95.01/99.00/96.94` | `98.65/93.25/95.82` | `99.99%` (`0.01%`) | `0.00 ± 0.00` | `50,784` | `[4089.2, 295.8; 55.8, 5514.2]` |
| `std` | `E5b_TrainMarginal` (`29`) | `ARF-15 (1-core)` | `99.56 ± 0.06` | `0.9955 ± 0.0006` | `99.52/99.69/99.61` | `99.61/99.39/99.50` | `99.93%` (`0.07%`) | `0.00 ± 0.00` | `11,888` | `[4358.2, 26.8; 17.2, 5552.8]` |
| `std` | `E5b_TrainMarginal` (`29`) | `OB-15 (1-core)` | `99.26 ± 0.08` | `0.9925 ± 0.0008` | `99.21/99.48/99.34` | `99.34/98.99/99.16` | `99.88%` (`0.12%`) | `0.00 ± 0.00` | `16,253` | `[4340.8, 44.2; 29.0, 5541.0]` |
| `raw` | `Baseline_29` (`29`) | `HT (NBA)` | `51.01 ± 5.22` | `0.3651 ± 0.0818` | `53.87/87.96/66.80` | `13.27/4.08/6.23` | `51.21%` (`48.79%`) | `1.00 ± 1.73` | `58,349` | `[178.8, 4206.2; 670.4, 4899.6]` |
| `raw` | `Baseline_29` (`29`) | `HT (MajClass)` | `94.87 ± 1.73` | `0.9471 ± 0.0180` | `91.91/99.67/95.62` | `99.52/88.78/93.81` | `99.99%` (`0.01%`) | `0.00 ± 0.00` | `56,509` | `[3892.8, 492.2; 18.6, 5551.4]` |
| `raw` | `Baseline_29` (`29`) | `ARF-15 (1-core)` | `99.69 ± 0.07` | `0.9968 ± 0.0007` | `99.64/99.80/99.72` | `99.74/99.54/99.64` | `99.91%` (`0.09%`) | `0.00 ± 0.00` | `12,848` | `[4365.0, 20.0; 11.2, 5558.8]` |
| `raw` | `Baseline_29` (`29`) | `OB-15 (1-core)` | `99.48 ± 0.08` | `0.9948 ± 0.0009` | `99.35/99.73/99.54` | `99.65/99.17/99.41` | `99.84%` (`0.16%`) | `0.00 ± 0.00` | `16,875` | `[4348.8, 36.2; 15.2, 5554.8]` |
| `raw` | `E1_Excl_nservices` (`28`) | `ARF-15 (1-core)` | `99.65 ± 0.05` | `0.9965 ± 0.0005` | `99.63/99.76/99.69` | `99.69/99.53/99.61` | `99.93%` (`0.07%`) | `0.00 ± 0.00` | `12,419` | `[4364.2, 20.8; 13.6, 5556.4]` |
| `raw` | `E2_Excl_all_svcscan` (`25`) | `ARF-15 (1-core)` | `99.51 ± 0.11` | `0.9950 ± 0.0011` | `99.50/99.63/99.56` | `99.52/99.37/99.45` | `99.94%` (`0.06%`) | `0.00 ± 0.00` | `13,134` | `[4357.2, 27.8; 20.8, 5549.2]` |
| `raw` | `E5a_Masked_TrainMean` (`29`) | `ARF-15 (1-core)` | `99.56 ± 0.06` | `0.9955 ± 0.0007` | `99.53/99.68/99.60` | `99.59/99.40/99.50` | `99.92%` (`0.08%`) | `0.00 ± 0.00` | `12,493` | `[4358.6, 26.4; 17.8, 5552.2]` |
| `raw` | `E5b_TrainMarginal` (`29`) | `ARF-15 (1-core)` | `99.55 ± 0.06` | `0.9954 ± 0.0006` | `99.51/99.68/99.60` | `99.59/99.38/99.49` | `99.92%` (`0.08%`) | `0.00 ± 0.00` | `11,763` | `[4357.8, 27.2; 17.8, 5552.2]` |

*(Full 4-learner rows for all `raw` E1/E2/E5 conditions appear in [sensitivity_study_summary.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/sensitivity_study_summary.csv).)*

### 2.2 Execution-Repetition & Ordering Sensitivity: E3a, E3b, and E4 (`d = 29`)

| Rep | Condition (`N`) | Learner | Acc (%) | Macro-F1 | Mal P/R/F1 (%) | Ben P/R/F1 (%) | Coverage (Abst %) | ADWIN | Thru (inst/s) | Mean CM `[TN,FP;FN,TP]` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `std` | `E3a_1Dump_Early` (`995`) | `HT (NBA)` | `16.00 ± 9.05` | `0.1429 ± 0.0737` | `5.90/3.45/4.33` | `19.63/31.96/24.25` | `16.18%` (`83.82%`) | `0.40 ± 0.55` | `58,448` | `[140.0, 298.0; 537.8, 19.2]` |
| `std` | `E3a_1Dump_Early` (`995`) | `HT (MajClass)` | `55.48 ± 0.47` | `0.3839 ± 0.0355` | `55.96/96.19/70.71` | `30.27/3.70/6.07` | `99.90%` (`0.10%`) | `0.00 ± 0.00` | `59,143` | `[16.2, 421.8; 21.2, 535.8]` |
| `std` | `E3a_1Dump_Early` (`995`) | `ARF-15 (1-core)` | `98.55 ± 0.34` | `0.9853 ± 0.0034` | `98.57/98.85/98.71` | `98.54/98.17/98.35` | `99.38%` (`0.62%`) | `0.00 ± 0.00` | `6,587` | `[430.0, 8.0; 6.4, 550.6]` |
| `std` | `E3a_1Dump_Early` (`995`) | `OB-15 (1-core)` | `98.59 ± 0.19` | `0.9857 ± 0.0019` | `98.67/98.82/98.74` | `98.49/98.31/98.40` | `99.16%` (`0.84%`) | `0.00 ± 0.00` | `15,858` | `[430.6, 7.4; 6.6, 550.4]` |
| `std` | `E3a_1Dump_Mid` (`995`) | `ARF-15 (1-core)` | `98.43 ± 0.13` | `0.9841 ± 0.0014` | `98.71/98.49/98.60` | `98.09/98.36/98.22` | `99.32%` (`0.68%`) | `0.00 ± 0.00` | `6,570` | `[430.8, 7.2; 8.4, 548.6]` |
| `std` | `E3a_1Dump_Late` (`995`) | `ARF-15 (1-core)` | `98.41 ± 0.34` | `0.9839 ± 0.0034` | `98.53/98.64/98.58` | `98.27/98.13/98.20` | `99.26%` (`0.74%`) | `0.00 ± 0.00` | `6,549` | `[429.8, 8.2; 7.6, 549.4]` |
| `std` | `E3a_1Dump_Random` (`995`) | `HT (NBA)` | `14.45 ± 8.43` | `0.1283 ± 0.0695` | `3.72/1.94/2.53` | `18.73/30.37/23.12` | `14.71%` (`85.29%`) | `0.40 ± 0.55` | `57,479` | `[133.0, 305.0; 546.2, 10.8]` |
| `std` | `E3a_1Dump_Random` (`995`) | `HT (MajClass)` | `55.04 ± 0.71` | `0.3947 ± 0.0298` | `55.83/94.11/70.05` | `37.81/5.34/8.89` | `99.90%` (`0.10%`) | `0.00 ± 0.00` | `55,530` | `[23.4, 414.6; 32.8, 524.2]` |
| `std` | `E3a_1Dump_Random` (`995`) | `ARF-15 (1-core)` | `98.09 ± 0.32` | `0.9806 ± 0.0032` | `98.14/98.46/98.30` | `98.03/97.63/97.83` | `99.52%` (`0.48%`) | `0.00 ± 0.00` | `5,711` | `[427.6, 10.4; 8.6, 548.4]` |
| `std` | `E3a_1Dump_Random` (`995`) | `OB-15 (1-core)` | `98.01 ± 0.29` | `0.9798 ± 0.0029` | `98.07/98.38/98.23` | `97.94/97.53/97.74` | `99.26%` (`0.74%`) | `0.00 ± 0.00` | `12,171` | `[427.2, 10.8; 9.0, 548.0]` |
| `std` | `E3a_LengthMatched_10x` (`1,000`) | `HT (NBA)` | `21.00 ± 6.88` | `0.1848 ± 0.0687` | `9.18/9.36/9.14` | `23.19/35.82/27.82` | `21.06%` (`78.94%`) | `0.20 ± 0.45` | `56,692` | `[157.6, 282.4; 507.6, 52.4]` |
| `std` | `E3a_LengthMatched_10x` (`1,000`) | `HT (MajClass)` | `57.54 ± 4.57` | `0.4036 ± 0.0902` | `57.06/98.79/72.31` | `34.15/5.05/8.40` | `99.90%` (`0.10%`) | `0.00 ± 0.00` | `58,504` | `[22.2, 417.8; 6.8, 553.2]` |
| `std` | `E3a_LengthMatched_10x` (`1,000`) | `ARF-15 (1-core)` | `98.50 ± 0.28` | `0.9848 ± 0.0029` | `98.64/98.68/98.66` | `98.32/98.27/98.30` | `99.36%` (`0.64%`) | `0.00 ± 0.00` | `7,407` | `[432.4, 7.6; 7.4, 552.6]` |
| `std` | `E3a_LengthMatched_10x` (`1,000`) | `OB-15 (1-core)` | `98.36 ± 0.23` | `0.9834 ± 0.0023` | `98.33/98.75/98.54` | `98.40/97.86/98.13` | `99.22%` (`0.78%`) | `0.00 ± 0.00` | `12,820` | `[430.6, 9.4; 7.0, 553.0]` |
| `std` | `E3b_1Dump_Early_FullBenign` (`4,942`) | `HT (NBA)` | `39.92 ± 2.16` | `0.3626 ± 0.0159` | `12.35/70.95/21.04` | `90.67/35.98/51.48` | `40.29%` (`59.71%`) | `2.80 ± 1.79` | `58,297` | `[1577.6, 2807.4; 161.8, 395.2]` |
| `std` | `E3b_1Dump_Early_FullBenign` (`4,942`) | `HT (MajClass)` | `96.32 ± 0.14` | `0.8960 ± 0.0048` | `95.36/70.77/81.24` | `96.41/99.56/97.96` | `99.98%` (`0.02%`) | `0.00 ± 0.00` | `61,672` | `[4365.8, 19.2; 162.8, 394.2]` |
| `std` | `E3b_1Dump_Early_FullBenign` (`4,942`) | `ARF-15 (1-core)` | `99.49 ± 0.08` | `0.9873 ± 0.0020` | `97.27/98.24/97.75` | `99.78/99.65/99.71` | `99.81%` (`0.19%`) | `0.00 ± 0.00` | `11,260` | `[4369.6, 15.4; 9.8, 547.2]` |
| `std` | `E3b_1Dump_Early_FullBenign` (`4,942`) | `OB-15 (1-core)` | `99.28 ± 0.08` | `0.9821 ± 0.0019` | `95.37/98.35/96.84` | `99.79/99.39/99.59` | `99.76%` (`0.24%`) | `0.00 ± 0.00` | `17,736` | `[4358.4, 26.6; 9.2, 547.8]` |
| `std` | `E3b_1Dump_Random_FullBenign` (`4,942`) | `HT (MajClass)` | `96.54 ± 0.33` | `0.9027 ± 0.0103` | `96.16/72.21/82.47` | `96.58/99.64/98.08` | `99.98%` (`0.02%`) | `0.00 ± 0.00` | `53,613` | `[4369.0, 16.0; 154.8, 402.2]` |
| `std` | `E3b_1Dump_Random_FullBenign` (`4,942`) | `ARF-15 (1-core)` | `99.45 ± 0.13` | `0.9862 ± 0.0034` | `97.22/97.88/97.55` | `99.73/99.64/99.69` | `99.77%` (`0.23%`) | `0.00 ± 0.00` | `11,811` | `[4369.4, 15.6; 11.8, 545.2]` |
| `std` | `E4_Contiguous_Grouped` (`9,955`) | `HT (NBA)` | `69.23 ± 4.31` | `0.6608 ± 0.0497` | `66.97/88.99/76.41` | `75.76/44.14/55.74` | `69.38%` (`30.62%`) | `4.40 ± 2.79` | `55,226` | `[1935.6, 2449.4; 613.4, 4956.6]` |
| `std` | `E4_Contiguous_Grouped` (`9,955`) | `HT (MajClass)` | `94.39 ± 1.21` | `0.9423 ± 0.0127` | `91.47/99.26/95.20` | `98.95/88.21/93.25` | `99.99%` (`0.01%`) | **`0.80 ± 0.84`** | `59,309` | `[3867.8, 517.2; 41.0, 5529.0]` |
| `std` | `E4_Contiguous_Grouped` (`9,955`) | `ARF-15 (1-core)` | `99.63 ± 0.02` | `0.9962 ± 0.0002` | `99.63/99.71/99.67` | `99.63/99.53/99.58` | `99.92%` (`0.08%`) | `0.00 ± 0.00` | `13,426` | `[4364.4, 20.6; 16.4, 5553.6]` |
| `std` | `E4_Contiguous_Grouped` (`9,955`) | `OB-15 (1-core)` | `99.40 ± 0.17` | `0.9939 ± 0.0017` | `99.47/99.47/99.47` | `99.33/99.32/99.32` | `99.80%` (`0.20%`) | **`0.40 ± 0.89`** | `17,631` | `[4355.2, 29.8; 29.6, 5540.4]` |

### 2.3 Binary-Hash Sensitivity S1 (`N = 9,885`, `d = 29`)

*Disclosure:* `S1` tests pure online sensitivity to removing the `70` test rows from `7` SHA-256 hashes shared across `train_indices` (`Trojan-Emotet`) and `test_indices` (`Spyware-180solutions`); it does **not** establish strict binary-hash independence (benign lacks binary/session IDs and `preprocessor.joblib` remains fit on full `train_indices`).

| Rep | Condition (`N`) | Learner | Acc (%) | Macro-F1 | Mal P/R/F1 (%) | Ben P/R/F1 (%) | Coverage (Abst %) | Thru (inst/s) | Mean CM `[TN,FP;FN,TP]` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `std` | `S1_Excl70_SharedSHA256` (`9,885`) | `HT (MajClass)` | `94.98 ± 2.10` | `0.9484 ± 0.0218` | `92.10/99.63/95.70` | `99.47/89.16/93.99` | `99.99%` (`0.01%`) | `51,860` | `[3909.6, 475.4; 20.4, 5479.6]` |
| `std` | `S1_Excl70_SharedSHA256` (`9,885`) | `ARF-15 (1-core)` | `99.67 ± 0.07` | `0.9966 ± 0.0007` | `99.60/99.81/99.70` | `99.76/99.49/99.63` | `99.94%` (`0.06%`) | `12,697` | `[4362.8, 22.2; 10.6, 5489.4]` |
| `std` | `S1_Excl70_SharedSHA256` (`9,885`) | `OB-15 (1-core)` | `99.47 ± 0.16` | `0.9946 ± 0.0016` | `99.26/99.79/99.52` | `99.73/99.06/99.40` | `99.90%` (`0.10%`) | `17,268` | `[4343.8, 41.2; 11.6, 5488.4]` |
| `std` | `S1_MatchedControl` (`9,885`) | `HT (MajClass)` | `94.82 ± 0.61` | `0.9469 ± 0.0064` | `92.13/99.17/95.52` | `98.86/89.36/93.86` | `99.99%` (`0.01%`) | `53,539` | `[3918.4, 466.6; 45.4, 5454.6]` |
| `std` | `S1_MatchedControl` (`9,885`) | `ARF-15 (1-core)` | `99.72 ± 0.04` | `0.9972 ± 0.0004` | `99.68/99.82/99.75` | `99.77/99.59/99.68` | `99.94%` (`0.06%`) | `12,723` | `[4367.2, 17.8; 10.0, 5490.0]` |
| `std` | `S1_MatchedControl` (`9,885`) | `OB-15 (1-core)` | `99.59 ± 0.03` | `0.9959 ± 0.0003` | `99.48/99.79/99.64` | `99.73/99.35/99.54` | `99.88%` (`0.12%`) | `16,768` | `[4356.4, 28.6; 11.6, 5488.4]` |
| `raw` | `S1_Excl70_SharedSHA256` (`9,885`) | `ARF-15 (1-core)` | `99.67 ± 0.07` | `0.9967 ± 0.0007` | `99.60/99.80/99.70` | `99.75/99.50/99.63` | `99.94%` (`0.06%`) | `12,404` | `[4363.2, 21.8; 10.8, 5489.2]` |
| `raw` | `S1_MatchedControl` (`9,885`) | `ARF-15 (1-core)` | `99.72 ± 0.03` | `0.9972 ± 0.0003` | `99.68/99.82/99.75` | `99.78/99.60/99.69` | `99.94%` (`0.06%`) | `12,582` | `[4367.6, 17.4; 9.8, 5490.2]` |

---

## 3. Stratified Repeated-Observation 4-Block Metrics (E3, E4, Baseline, E2)

### 3.1 Stream-Order Terminology Clarification (`first_malware_obs` vs. Chronological Dump 1)
In [run_sensitivity_study.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/run_sensitivity_study.py#L497-L535), `first_malware_obs` records the **first occurrence of each malware execution (`run_id`) encountered in stream order**, and `subsequent_malware_obs` records all **subsequent stream encounters (`2nd–10th`) of that `run_id`**. Their exact forensic meaning differs strictly by stream construction:
- **`Baseline_29` (and `E1`, `E2`, `E5`, `S1`):** Stream is **row-shuffled**. `first_malware_obs` is the *first-seen encounter* of each execution in shuffled order (an arbitrary dump index `1..10`, concentrated earlier in the stream), and `subsequent_malware_obs` are *later shuffled encounters* (not chronological Dumps 2–10).
- **`E3a_LengthMatched_10x` (`56` runs × `10` dumps):** Stream is **row-shuffled**. `first_malware_obs` (`n = 56`) is the *first-seen encounter* in shuffled order (concentrated heavily in early warm-up steps), and `subsequent_malware_obs` (`n = 504`) are *later shuffled encounters* (not chronological Dumps 2–10).
- **`E4_Contiguous_Grouped`:** Execution blocks preserve `-1.raw`..`-10.raw` capture order. **Only in `E4`** does `first_malware_obs` strictly equal chronological **Dump 1 (`-1.raw`)** and `subsequent_malware_obs` strictly equal chronological **Dumps 2–10 (`-2.raw`..`-10.raw`)**.
- **`E3a` / `E3b` Single-Dump Variants (`1Dump_Early/Mid/Late/Random`):** Exactly one selected dump per malware execution arrives (`subsequent_malware_obs = 0`), so there is **no repeated-observation comparison** within those conditions.

*Benign Disclosure:* In every table row below, `benign_only` has `benign_execution_ids_available = False`; all benign records share `Filename == "Benign"` so benign execution/session identities and real-vs-SMOTE provenance cannot be reconstructed.

| Rep | Condition | Learner | First-Seen Malware Obs (`Dump 1` in `E4` Only; `n`, Rec ± SD, Cov) | Subsequently Encountered Malware Obs (`Dumps 2–10` in `E4` Only; `n`, Rec ± SD, Cov) | All Malware Obs (`n`, Rec ± SD, Cov) | Benign Only (`n`, Spec ± SD, Cov) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `std` | `Baseline_29` | `HT (NBA)` | `557`: `33.57 ± 14.46%` (`33.64%`) | `5,013`: `94.09 ± 2.58%` (`94.13%`) | `5,570`: `88.04 ± 3.71%` (`88.08%`) | `4,385`: `44.24 ± 3.11%` (`44.62%`) |
| `std` | `Baseline_29` | `HT (MajClass)` | `557`: `98.42 ± 2.06%` (`99.89%`) | `5,013`: `99.80 ± 0.09%` (`100.00%`) | `5,570`: `99.67 ± 0.23%` (`99.99%`) | `4,385`: `88.77 ± 3.88%` (`99.99%`) |
| `std` | `Baseline_29` | `ARF-15 (1-core)` | `557`: `98.56 ± 0.28%` (`99.25%`) | `5,013`: `99.93 ± 0.02%` (`99.99%`) | `5,570`: `99.80 ± 0.04%` (`99.91%`) | `4,385`: `99.54 ± 0.20%` (`99.91%`) |
| `std` | `Baseline_29` | `OB-15 (1-core)` | `557`: `98.53 ± 0.45%` (`98.56%`) | `5,013`: `99.86 ± 0.11%` (`99.93%`) | `5,570`: `99.72 ± 0.12%` (`99.80%`) | `4,385`: `99.18 ± 0.08%` (`99.91%`) |
| `std` | `E2_Excl_all_svcscan` | `ARF-15 (1-core)` | `557`: `98.10 ± 0.63%` (`99.50%`) | `5,013`: `99.78 ± 0.06%` (`99.98%`) | `5,570`: `99.61 ± 0.11%` (`99.94%`) | `4,385`: `99.37 ± 0.14%` (`99.94%`) |
| `std` | `E3a_1Dump_Early` | `ARF-15 (1-core)` | `557`: `98.85 ± 0.62%` (`99.39%`) | `0`: `—` | `557`: `98.85 ± 0.62%` (`99.39%`) | `438`: `98.17 ± 0.68%` (`99.36%`) |
| `std` | `E3a_1Dump_Random` | `HT (MajClass)` | `557`: `94.11 ± 4.97%` (`99.82%`) | `0`: `—` | `557`: `94.11 ± 4.97%` (`99.82%`) | `438`: `5.34 ± 4.78%` (`100.00%`) |
| `std` | `E3a_1Dump_Random` | `ARF-15 (1-core)` | `557`: `98.46 ± 0.20%` (`99.25%`) | `0`: `—` | `557`: `98.46 ± 0.20%` (`99.25%`) | `438`: `97.63 ± 0.57%` (`99.86%`) |
| `std` | `E3a_LengthMatched_10x` | `HT (MajClass)` | `56`: `89.29 ± 10.64%` (`99.64%`) | `504`: `99.84 ± 0.17%` (`100.00%`) | `560`: `98.79 ± 1.13%` (`99.96%`) | `440`: `5.05 ± 9.67%` (`99.82%`) |
| `std` | `E3a_LengthMatched_10x` | `ARF-15 (1-core)` | `56`: `90.00 ± 1.60%` (`93.93%`) | `504`: `99.64 ± 0.35%` (`99.92%`) | `560`: `98.68 ± 0.39%` (`99.32%`) | `440`: `98.27 ± 0.50%` (`99.41%`) |
| `std` | `E3a_LengthMatched_10x` | `OB-15 (1-core)` | `56`: `92.86 ± 2.19%` (`93.57%`) | `504`: `99.40 ± 0.47%` (`99.40%`) | `560`: `98.75 ± 0.42%` (`98.82%`) | `440`: `97.86 ± 0.26%` (`99.73%`) |
| `std` | `E3b_1Dump_Random_FullBen` | `HT (MajClass)` | `557`: `72.21 ± 2.58%` (`99.96%`) | `0`: `—` | `557`: `72.21 ± 2.58%` (`99.96%`) | `4,385`: `99.64 ± 0.07%` (`99.98%`) |
| `std` | `E3b_1Dump_Random_FullBen` | `ARF-15 (1-core)` | `557`: `97.88 ± 0.73%` (`99.10%`) | `0`: `—` | `557`: `97.88 ± 0.73%` (`99.10%`) | `4,385`: `99.64 ± 0.08%` (`99.85%`) |
| `std` | `E4_Contiguous_Grouped` | `HT (NBA)` | `557`: `88.26 ± 3.56%` (`88.26%`) | `5,013`: `89.07 ± 3.11%` (`89.08%`) | `5,570`: `88.99 ± 3.14%` (`89.00%`) | `4,385`: `44.14 ± 6.23%` (`44.47%`) |
| `std` | `E4_Contiguous_Grouped` | `HT (MajClass)` | `557`: `99.10 ± 0.13%` (`100.00%`) | `5,013`: `99.28 ± 0.22%` (`100.00%`) | `5,570`: `99.26 ± 0.21%` (`100.00%`) | `4,385`: `88.21 ± 2.68%` (`99.98%`) |
| `std` | `E4_Contiguous_Grouped` | `ARF-15 (1-core)` | `557`: `99.14 ± 0.46%` (`99.78%`) | `5,013`: `99.77 ± 0.07%` (`99.96%`) | `5,570`: `99.71 ± 0.07%` (`99.95%`) | `4,385`: `99.53 ± 0.08%` (`99.88%`) |
| `std` | `E4_Contiguous_Grouped` | `OB-15 (1-core)` | `557`: `98.89 ± 0.23%` (`99.14%`) | `5,013`: `99.53 ± 0.28%` (`99.82%`) | `5,570`: `99.47 ± 0.27%` (`99.75%`) | `4,385`: `99.32 ± 0.23%` (`99.86%`) |

*(Full 416 rows across both `std` and `raw` are saved in [repeated_observation_metrics.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/repeated_observation_metrics.csv).)*

---

## 4. Failed, Anomalous, or Inconclusive Observations

No script execution failed (`520/520` timed runs exited cleanly with zero errors), but three severe model-regime failures / limitations were observed:
1. **Default `HoeffdingTree` (`NaiveBayesAdaptive`) Collapse on Short Horizons (`E3a`, `N = 995–1,000`):** Across `E3a` (`std` and `raw`), `HT (NBA)` abstains on **`61.95%`–`99.56%`** of instances, yielding `Macro-F1 = 0.1283–0.3592` (`std`) and `0.0018–0.0196` (`raw`). Under short horizons, Naive Bayes leaf likelihood sums remain below CapyMOA's `1e-2` prediction threshold.
2. **Single-Tree `HoeffdingTree (MajorityClass)` Degradation Under Class Imbalance (`E3b`, `11.27%` Malware) & `E3a` Benign Collapse:** In `E3b_1Dump_Random_FullBenign`, `HT (MajClass)` drops from `0.9471` (`Baseline_29`) to `0.9027` Macro-F1 (`72.21%` Malware recall, missing `~27.8%` of malware executions). In `E3a` (`N = 995`), `HT (MajClass)` collapses on Benign (`3.70%–5.34%` benign recall on Early/Random) due to initial majority-class lock-in over `<1,000` updates.
3. **Unquantifiable Benign Controls:** Neither E3 nor E4 can deduplicate or group benign VM sessions because `Filename == "Benign"` lacks session identifiers and real-vs-SMOTE indicators.

---

## 5. Conservative Scientific Interpretation & Non-Claims Guardrails

1. **`svcscan` Removal & Independent Marginal Masking (E1, E2, E5):** Removing `svcscan.nservices` (E1) or removing/masking all `4` `svcscan.*` features (E2, E5a, E5b) reduces ensemble Macro-F1 by only **`0.0013`–`0.0025`** (`ARF-15`: `0.9968 → 0.9950–0.9955`; `OB-15`: `0.9948 → 0.9923–0.9928`). Thus, high ensemble accuracy is **not brittle to `svcscan.*` alone**; redundant separation exists across the remaining `25` behavioral features (`dlllist`, `handles`, `ldrmodules`, `malfind`, `psxview`, etc.). **Crucially, this does NOT imply those remaining `25` features are free of VM capture-environment confounding** (`dlllist.avg_dlls_per_proc` alone has test `AUC = 0.9990`). Note also that **E5b samples each of the `4` `svcscan.*` columns independently from its 1D training marginal rather than sampling a coherent 4-feature vector from a single training row**, intentionally breaking joint cross-feature correlations among `svcscan.*` columns. Default `HT (NBA)` is highly representation-sensitive (`0.6571` `std` vs `0.3651` `raw`), improving to `0.7605` when standardized `svcscan.*` features are absent (`E2` / `E5a`), whereas independent `TrainMarginal` noise (`E5b`) degrades it to `0.5346`.
2. **Repeated Malware Observations & Stream-Order Estimands (E3, E4):** Comparing `first_malware_obs` vs. `subsequent_malware_obs` must be interpreted strictly according to stream ordering:
   - *Chronological within-execution dump progression (`E4` only):* Under `E4_Contiguous_Grouped`, where each execution arrives ordered `-1.raw` → `-10.raw`, `ARF-15` rises from **`99.14% ± 0.46%` on Dump 1** (`n = 557`) to **`99.77% ± 0.07%` on Dumps 2–10** (`n = 5,013`; `+0.63 pp`), isolating chronological within-execution online adaptation (**Estimand 3**).
   - *First-seen vs. subsequent encounters in shuffled streams (`Baseline_29`, `E3a_LengthMatched_10x`):* In shuffled streams, `first_malware_obs` is **not** guaranteed to be Dump 1 and is concentrated disproportionately earlier in the stream (`t` small) while `subsequent_malware_obs` occurs at later stream steps (`t` larger). Consequently, the observed gaps in `Baseline_29` (`98.56%` first-seen vs. `99.93%` subsequent; `+1.37 pp`) and `E3a_LengthMatched_10x` (`90.00%` first-seen [`n=56`] vs. `99.64%` subsequent [`n=504`]; `+9.64 pp`) reflect a **mixture of early-stream warm-up position and repeated encounters of already-seen executions**, not pure chronological dump progression.
   - *Single-dump execution evaluation (`E3a`/`E3b`):* Single-dump variants contain no repeated observations (`subsequent_malware_obs = 0`). Under the **constructed benign-heavy `E3b` class ratio (`11.27%` Malware = `557 / 4,942`, NOT claimed as real-world malware prevalence)** with only 1 dump per execution, ensembles remain high (`ARF-15` Macro-F1 `0.9862–0.9873`) while single-tree `HT (MajClass)` drops to `0.8960–0.9027` (`~71–72%` Malware recall).
3. **ADWIN Drift Dynamics Under Grouping (E4):** Under shuffled `Baseline_29`, `HT (MajClass)` and `OB-15` trigger `0.00` ADWIN alerts, whereas under contiguous 10-dump malware blocks (`E4`) they trigger `0.80 ± 0.84` and `0.40 ± 0.89` alerts, respectively (`ARF-15` stays `0.00`, `HT (NBA)` stays `~4.40`). This suggests contiguous run blocks can alter ADWIN error-stream dynamics for weaker learners, while ARF-15's error rate remains below ADWIN's change threshold in both regimes.
4. **Binary-Hash Sensitivity (S1):** Excluding the `70` test rows from `7` shared `train ↔ test` SHA-256 hashes alters `ARF-15` Macro-F1 by `≤ 0.0006` (`0.9966` vs `0.9968` Baseline-29 and `0.9972` MatchedControl), consistent with pure online models never training on `train_indices`.

### 5.1 Explicit Non-Claims & Scope Guardrails
Consistent with Stage 1B governance, this study does **not** claim:
1. Authentic chronological malware concept drift across `cleaned_dataset.csv` or `test_indices`.
2. Strict binary-hash independence across `train`/`validation`/`test` or for benign records.
3. Real-world enterprise malware prevalence from the **constructed** `11.27%` (`557 / 4,942`) class ratio in `E3b`.
4. That the `25` non-`svcscan` features are free of VM capture-environment confounding.
5. That `first_malware_obs` in shuffled streams (`Baseline_29`, `E3a_LengthMatched_10x`) corresponds to chronological Dump 1.
6. That `E5b` (`TrainMarginal-Masked-29`) preserves joint feature correlations among `svcscan.*` columns or with other features.
