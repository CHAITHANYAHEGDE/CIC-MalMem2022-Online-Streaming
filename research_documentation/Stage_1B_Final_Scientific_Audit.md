# Stage 1B Final Scientific Audit — Dataset Validity Sensitivity Study

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Audit Date:** 2026-12-17  
**Scope:** Focused scientific audit and documentation correction of the completed Stage 1B Dataset Validity Sensitivity Study (**E1–E5 + S1**) without re-running the 520-run suite or starting Phase 3.

---

## 1. Files Inspected and Modified

### Audited & Preserved Untouched (Zero Modifications)
- Experimental runner: [run_sensitivity_study.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/run_sensitivity_study.py)
- Sensitivity experimental outputs (`outputs/sensitivity_study/`): [sensitivity_study_results.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/sensitivity_study_results.json), [sensitivity_study_summary.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/sensitivity_study_summary.csv), [repeated_observation_metrics.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/repeated_observation_metrics.csv)
- Phase 2, Phase 2B, and frozen dataset artifacts: `10_capymoa_streaming.py`, `metrics_utils.py`, `outputs/verified_v2/consolidated_verified_results.json`, `outputs/phase2b/fair_comparison_multiseed.json`, `cleaned_dataset.csv`, `feature_schema (1).json`, `preprocessor.joblib`, `train_indices (2).npy`, `validation_indices (2).npy`, `test_indices (2).npy`
- Preserved initial verification output: [independent_verification_report_initial.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/independent_verification_report_initial.json) (byte-identical copy of pre-audit verifier output)

### Modified / Created During This Audit
1. **Updated Verifier:** [verify_sensitivity_outputs.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/verify_sensitivity_outputs.py) — extended to verify all CSV cells vs. JSON, exhaustive NaN/Inf scanning, full summary mean & sample-SD recomputation, full 4-block conservation, Phase 2B `Baseline_29` cross-check, and live on-disk protected SHA-256 verification.
2. **Regenerated Expanded Verification Report:** [independent_verification_report.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/independent_verification_report.json)
3. **Updated Results Documentation:** [Dataset_Validity_Sensitivity_Study_Results.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Results.md) — added explicit repeated-observation terminology qualification (`first_malware_obs` vs. Dump 1), E5b independent-marginal clarification, expanded verification numbers, and Section 5.1 Non-Claims & Scope Guardrails.
4. **Updated Design Documentation:** [Dataset_Validity_Sensitivity_Study_Design.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Design.md) — clarified E5b independent 1D marginal sampling, qualified E3b `11.27%` as a constructed class ratio (not real-world prevalence), and aligned E3/E4 stream-order block terminology.
5. **Created Final Audit Report:** [Stage_1B_Final_Scientific_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_Final_Scientific_Audit.md) (this document).

---

## 2. Whether Any Numerical Result Changed

**No (`0` numerical values changed).** Neither `diagnostics/run_sensitivity_study.py` nor any experimental result file (`sensitivity_study_results.json`, `sensitivity_study_summary.csv`, `repeated_observation_metrics.csv`, Phase 2, Phase 2B) was re-run or modified. All `520` experimental runs, `104` summary rows, and `416` repeated-observation block rows retain their exact original measurements; only terminology labels, E5b marginal-sampling description, conclusion guardrails, and independent verification checks were updated.

---

## 3. Tests Executed and Results

- **Pytest Suite:** Executed across `tests/test_metrics_and_evaluators.py`, `tests/test_phase2b_corrections.py`, and `tests/test_sensitivity_study.py`: **`18 / 18` passed (`exit code 0`)**.
- **Expanded Verifier Script:** Executed `/opt/homebrew/bin/python3.11 diagnostics/verify_sensitivity_outputs.py`: **`exit code 0` (`"verification_passed": true`)**.

---

## 4. Independent Verification Results

From [independent_verification_report.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/independent_verification_report.json):

| Verification Check | Verified Scope | Observed Result | Pass / Tolerance |
| :--- | :--- | :--- | :--- |
| **Per-seed metric recomputation** | `520 / 520` runs (accuracy, P/R/F1, macro metrics, coverage, abstention) | `max_per_seed_metric_recomputation_err = 0.0` | **PASS** (`< 1e-9`) |
| **Summary mean & sample SD (`ddof=1`)** | `104` summary rows across 13 metrics, CM means, seed-42 CM, 4 blocks | `max_summary_aggregation_err = 0.0` | **PASS** (`< 1e-9`) |
| **`sensitivity_study_summary.csv` ↔ JSON** | `104 / 104` rows, all numeric columns | `max_6f = 4.999e-7`, `max_2f = 4.964e-3` | **PASS** (within rounding) |
| **`repeated_observation_metrics.csv` ↔ JSON** | `416 / 416` rows, all numeric & `None` cells, benign disclosure | `max_6f = 4.998e-7`, `max_2f = 0.0` | **PASS** (within rounding) |
| **Exhaustive NaN / Inf scan** | `71,543` JSON numeric leaves + `4,344` CSV numeric cells | `nan_or_inf_count = 0` | **PASS** |
| **4-block repeated-observation conservation** | `first + subsequent == all_malware`, `+ benign == N`, `correct + wrong == predicted` | `max_block_recall_recomputation_err = 0.0` | **PASS** (`< 1e-9`) |
| **Phase 2B Baseline cross-check** | `Baseline_29` (`raw`) vs `fair_comparison_multiseed.json` (`20/20` runs) | `0` CM diffs, `max_phase2b_baseline_raw_err = 0.0` | **PASS** (`< 1e-9`) |
| **Protected artifact live SHA-256** | Dataset CSV, schema, scaler, `.npy` splits, Phase 2 & 2B JSONs (`8` files) | All `8/8` live hashes == `protected_sha256_before` | **PASS** |

---

## 5. Repeated-Observation Terminology, E5b, and Conclusion Corrections

### 5.1 Repeated-Observation Block Terminology (`first_malware_obs` vs. Dump 1)
In `run_sensitivity_study.py` (`L497–L535`), `first_malware_obs` tracks the **first encounter of each `run_id` in stream arrival order**. Interpreting this metric strictly by stream construction prevents overclaiming:

| Condition | Stream Order | Meaning of `first_malware_obs` | Meaning of `subsequent_malware_obs` | Supports Chronological Dump-1 → 2–10 Adaptation? |
| :--- | :--- | :--- | :--- | :--- |
| **`Baseline_29`** (+ E1, E2, E5, S1) | Shuffled | First-seen encounter in shuffled order (`n = 557`; arbitrary dump index `1..10`, concentrated earlier in stream) | Later shuffled encounters of seen runs (`n = 5,013`) | **No** — confounds early-stream warm-up position with repeated execution encounters |
| **`E3a_LengthMatched_10x`** | Shuffled | First-seen encounter in shuffled order (`n = 56`; concentrated during early warm-up) | Later shuffled encounters (`n = 504`) | **No** — strongly confounded by `t`-position warm-up in a `1,000`-row stream |
| **`E4_Contiguous_Grouped`** | Ordered blocks (`-1.raw`..`-10.raw`) | **Strictly Dump 1 (`-1.raw`, `n = 557`)** | **Strictly Dumps 2–10 (`-2.raw`..`-10.raw`, `n = 5,013`)** | **Yes** — guarantees chronological intra-execution order (`ARF-15`: `99.14% → 99.77%`, `+0.63 pp`) |
| **`E3a`/`E3b` Single-Dump Variants** | Shuffled (`1` dump/run) | Selected single dump (`n = 557`) | None (`count = 0`) | **N/A** — no repeated-observation comparison exists |

### 5.2 Clarification of E5b Marginal Sampling & Task 4 Non-Claims
- **E5b Independent Marginal Sampling:** Documented explicitly that `E5b` (`TrainMarginal-Masked-29`) samples each of the `4` `svcscan.*` columns **independently** from its 1D `train_indices` marginal (`rng.integers(0, n_tr, size=(n_rows, 4))`), **not** as a joint 4-feature row vector, intentionally breaking both label and cross-feature correlations.
- **Task 4 Non-Claims Audited (`Dataset_Validity_Sensitivity_Study_Results.md` Sec. 5.1):** Explicitly verified the results document does **not** claim authentic chronological drift, strict binary-hash independence, real-world malware prevalence from `E3b` (`11.27%`), absence of VM confounding in the `25` non-`svcscan` features, Dump-1 equivalence for shuffled `first_malware_obs`, or preservation of joint correlations in `E5b`.

---

## 6. Remaining Limitations

1. **Missing Benign Session Identities & Unknown SMOTE Proportion:** `Filename == "Benign"` prevents benign execution deduplication or grouping in `E3`/`E4`, and leaves the real-vs-synthetic proportion unknown.
2. **Unverified VM Capture-Environment Parity in Remaining `25` Features:** High ensemble accuracy in `E2`/`E5` shows redundancy beyond `svcscan.*`, not immunity from capture-environment differences across `dlllist`, `handles`, or other plugins (`dlllist.avg_dlls_per_proc` alone achieves `AUC = 0.9990`).
3. **Cross-Split Shared Binary Hashes:** `7` SHA-256 hashes appear in both offline `train_indices` (`Trojan-Emotet`, `67` rows) and `test_indices` (`Spyware-180solutions`, `70` rows), handled via `S1` (`ΔMacro-F1 ≤ 0.0006`) and disclosure rather than claiming strict binary-hash independence.
4. **Constructed Stream Order & Class Ratios:** No authentic inter-run wall-clock timestamps exist in CIC-MalMem-2022, and `E3b` (`11.27%` Malware) is a constructed evaluation ratio rather than empirical enterprise malware prevalence.
5. **Single-Tree Collapse Regimes:** Default `HoeffdingTree` (`NBA`) abstains heavily on short `N ≈ 1,000` streams (`E3a`), and `HT (MajorityClass)` drops malware recall to `~71–72%` under `E3b` class imbalance.

---

## 7. Formal Recommendation

**Recommendation:** **`CONDITIONAL GO`**

All numerical, conservation, CSV↔JSON, baseline-reproduction, and artifact-integrity checks pass with zero discrepancies, and all scientific overstatements regarding repeated-observation terminology, E5b independent sampling, and non-claims have been corrected without altering experimental measurements. Advancement to subsequent phases is **conditionally approved**, provided that any manuscript text or Phase 3 analysis preserves every Task 4 non-claim guardrail and dataset limitation documented above.
