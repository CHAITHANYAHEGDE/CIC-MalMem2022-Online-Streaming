# Stage 1B Approval Checklist — Carrier et al. (2022) & CIC-MalMem-2022 Audit

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Review Date:** 2026-12-17  
**Reviewed Artifacts:**  
- [Stage_1B_CIC_MalMem_Dataset_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_CIC_MalMem_Dataset_Audit.md)  
- [Dataset_Validity_Sensitivity_Study_Design.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Design.md)

---

## Checklist Verification

### A. Direct Primary-Source Inspection (Carrier et al., 2022)
- [x] **Original published PDF inspected directly** (`ICISSP 2022`, pp. 177–188 / PDF pp. 1–12, DOI `10.5220/0010908200003120`, verified Publisher PDF without relying on secondary summaries).
- [x] **Editorial section-numbering erratum documented** (LaTeX typo `sectionEXPERIMENTS` on p. 184 shifts printed Sections 4.3–4.5 and 5 relative to the outline in Sec. 1, p. 178).
- [x] **All 7 requested topic areas covered with exact citations** (Proceedings page, PDF page, printed section, short verbatim quotation, separated audit interpretation, and explicit `confirmed` / `uncertain` / `not documented` status across Findings F1.1–F8.1).
- [x] **Volatility version erratum corrected** (`VolMemLyzer-V2` used Volatility **2.6**, p. 182, correcting an earlier informal `"Volatility 3"` reference in `dataset_separability_audit.json#L321` without modifying Phase 2B JSON files).

### B. Task 1 — Scientific Overstatement Corrections
- [x] **SMOTE properly qualified** ([Stage_1B_CIC_MalMem_Dataset_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_CIC_MalMem_Dataset_Audit.md), F2.3, F6.4, Sec. 8.2): Explicitly states that SMOTE was applied prior to release, while neither original real capture count, synthetic proportion, nor synthetic status of individual benign rows is established; categorical `"leakage"` and speculative integer-rounding claims removed.
- [x] **`svcscan.nservices` strictly separated into 4 layers** (F5.3): Observed distributions, measured predictive performance, authors' documented methodology, and unproven causal hypotheses (including VM baseline confounding as a *plausible hypothesis*, with zero claim that SMOTE caused or amplified `svcscan` separation).
- [x] **Repeated malware observations framed via evaluation estimands** (F2.1, Sec. 8.1): Distinguishes Estimand 1 (repeated observations of known executions), Estimand 2 (unseen-execution generalization), and Estimand 3 (online within-execution adaptation) instead of blanket `"leakage"` / `"inflated"` labels.
- [x] **ADWIN claims appropriately restrained** (Sec. 8.3): Explicitly states that repeated observations may affect error-rate dynamics, without claiming they caused suppressed ADWIN alerts prior to a controlled experiment.
- [x] **Benign execution non-reconstructability explicitly stated** (F2.3, Sec. 8.2): Confirms `Filename == "Benign"` prevents reconstructing benign session identities or enforcing benign execution independence.

### C. Task 2 — Numerical Consistency & Reconciliation
- [x] **All 9 target figures cross-checked and reconciled** (Sec. 7.1–7.2): `58,596` raw, `58,062` cleaned, `29,231` cleaned Benign, `28,831` cleaned Malware, `2,916` Table 2 malware binaries, `29,298` reported malware dumps, `+138` excess, `48` `run_id`s with `20` rows (`46` Transponder, `2` Zeus, plus `2` Shade runs with `13` rows = `972` rows across `486` duplicated filenames), and `557` test executions × `10` = `5,570` test malware observations.
- [x] **Unreconcilable items explicitly flagged** (Sec. 7.3): `+138` raw dump mismatch (raw `MalMem2022.csv` absent locally), Table 2 vs. cleaned unique `run_id` mismatches (`2,916` vs `2,906`), `19` cross-family SHA-256 hashes (`7` shared across train/test categories), and real-vs-SMOTE benign split.

### D. Task 3 — Dataset Validity Risk Matrix
- [x] **All 8 risks evaluated with all 6 required fields** (Sec. 9): Repeated malware observations, pre-release benign SMOTE, missing benign session identities, `svcscan` dominance, undocumented VM baseline parity, missing `Apihooks` features, missing authentic chronological timestamps, and malware count/hash discrepancies.

### E. Task 4 — Sensitivity Study Design (`Dataset_Validity_Sensitivity_Study_Design.md`)
- [x] **Experiments E1–E5 completely specified** (all 7 required sections: Research Question, Hypothesis, Independent Variable, Controlled Variables, Evaluation Metrics, Expected Interpretation, Limitations).
- [x] **Multi-seed (`42..46`) and original-benchmark preservation specified** (Sec. 1.2–1.3).
- [x] **Benign handling & non-execution-independence disclosures included for E3 and E4** (Sec. 2, E3 & E4 explicitly prohibit describing E3/E4 as fully execution-independent).
- [x] **Sensitivity study NOT executed** (design document only).

### F. Task 5 — Repository Integrity & Scope Discipline
- [x] **Zero modifications to Python source code, datasets, tests, historical outputs, Phase 2 outputs (`outputs/verified_v2/`), or Phase 2B outputs (`outputs/phase2b/`).**
- [x] **No new experiments executed; Phase 3 not started.**

### G. Final Pre-Execution Verification ([Stage_1B_Final_PreExecution_Check.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_Final_PreExecution_Check.md))
- [x] **Binary Hash Independence Audited:** All `19` multi-category SHA-256 hashes enumerated (`7` `train ↔ test` [`70` test rows, `0` exact 29-feature duplicates], `2` `train ↔ val`, `10` within-`train`, `0` `val ↔ test`; `557` distinct SHA-256s in `test_indices`); explicitly confirmed that family-disjoint splitting does **not** guarantee binary-hash independence across `train`/`val`/`test`, while pure online learners never train on `train_indices`.
- [x] **`svcscan` Feature Scope Unambiguous:** All `7` CSV `svcscan.*` columns reconciled with the `4` in `feature_schema (1).json` (`svcscan.nservices` [idx `0`], `svcscan.kernel_drivers` [idx `1`], `svcscan.nactive` [idx `13`], `svcscan.process_services` [idx `16`]); E1 removes `['svcscan.nservices']` (`28` kept), E2 removes all `4` (`25` kept), E5 masks all `4` (`29` kept), using frozen `preprocessor.joblib` without refitting.
- [x] **E3 / E4 / E5 Fairness & Zero Future-Information Leakage Verified:** `E3a` (`995`) paired against `E3a-LengthMatched-10x` (`1,000` with `56×10` malware runs) separately from `E3b` (`4,942`); `E4a` uses deterministic `558`-slot benign interleaving; `E5b` updated to `TrainMarginal-Masked-29` so no future test features or labels influence predictions; E3/E4 explicitly prohibit claiming benign execution independence.
- [x] **Execution Readiness Gate:** **`GO`** for executing E1–E5 (into `outputs/sensitivity_study/` when authorized), while Stage 1B overall dataset audit approval remains **`APPROVED WITH LIMITATIONS`**.

---

## Remaining Unresolved Issues

### Upstream Dataset-Irreducible Unknowns (Cannot Be Resolved From Public Files)
1. Original real benign capture count, synthetic-to-real SMOTE proportion, capture interval, and session boundaries (`Filename == "Benign"`).
2. Raw `+138` malware dump discrepancy (`29,298` vs `29,160`) and Table 2 vs. `cleaned_dataset.csv` family run-count mismatches (`2,916` vs `2,906` `run_id`s; `2,887` unique SHA-256 hashes; `19` cross-category SHA-256s).
3. Base VM snapshot parity, Windows 10 build, Defender/AV configuration, exact co-executed application list, VM rollback verification, and why the `3` `Apihooks` features in Table 1 were omitted from the released 55-feature CSV.
4. Authors' exact split ratio, cross-validation setup, and run-grouping in Carrier et al. (2022, Sec. 4.4).

### Pending Empirical Verification (Awaiting User Approval of Sensitivity Study)
1. **E1–E5 execution** (5-seed sensitivity runs on `HoeffdingTree` default, `HoeffdingTree MajorityClass`, `ARF-15 1-core`, `OB-15`, plus ADWIN behavior under E2/E3/E4/E5) has **not** yet been authorized or run.

---

## Formal Approval Recommendation

**Recommendation:** **`APPROVED WITH LIMITATIONS`**

- **Rationale:** Stage 1B documentation now satisfies strict scientific conservatism, complete numerical reconciliation, and transparent risk/estimand framing without fabricating certainty or modifying any code/outputs. Approval is **with limitations** solely because (a) upstream CIC-MalMem-2022 provenance gaps (benign SMOTE ratio, benign session IDs, VM parity, raw `+138` discrepancy) are irreducibly absent from Carrier et al. (2022) and the public dataset, and (b) the designed sensitivity experiments (**E1–E5**) must still be authorized and executed before quantifying their empirical impact on `Baseline-29` streaming metrics.
