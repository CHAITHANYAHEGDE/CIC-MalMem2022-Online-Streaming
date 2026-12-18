# Chaithanya R Hegde — Individual Research Contribution Report

**Author:** Chaithanya R Hegde  
**Teammate:** Shivani  
**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Repository:** `CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Report Date:** 2026-12-18 (Individual Work Closure & Supervisor Pre-Phase-3 Milestone)  
**Governing Plan:** [CIC_MalMem_Complete_Research_Roadmap.pdf](../../Downloads/CIC_MalMem_Complete_Research_Roadmap.pdf)

> **Scientific Honesty Statement:** Completion scores below reflect only evidence directly verified in source code, outputs, test logs, profiling runs, and audited PDFs as of `2026-12-18`. Locked Phase 3 experiments, unresolved partner confirmations from Shivani, missing upstream scripts (`55 -> 29` selector, `nn_pso_corrected`), and inaccessible closed-access publisher PDFs are explicitly deducted from completion totals rather than inflating progress to `100%`.

---

## 1. Project Overview

Conventional memory-forensic malware classifiers evaluate static datasets offline via holdout or $k$-fold cross-validation (`P1`, `P2`, `P9`), ignoring strict arrival-time ordering (`predict-before-train`), model abstentions, structural capture hazards (`10` dumps per malware binary, unknown pre-release benign SMOTE proportion), and constrained labeling budgets. This research evaluates strict per-record prequential streaming ensembles (`HoeffdingTree`, `AdaptiveRandomForest`, `OnlineBagging`, `LeveragingBagging`) and abstention-decoupled Active Learning on **CIC-MalMem-2022** under explicit dataset-validity sensitivity controls (`E1–E5 + S1`).

---

## 2. Assigned Responsibilities from the Professor’s Roadmap

Per `CIC_MalMem_Complete_Research_Roadmap.pdf` (`§4 Equal 50–50 Work Allocation`, `§6 Technical Audit A`, `§7 Results`, `§9 Methodology`, `§11 BODMAS`), Chaithanya R Hegde’s lead responsibilities are:
1. **Literature Review (Lead Group 1):** Analyze `2–3` primary papers on malware streaming and concept drift (`Transcend`, `TESSERACT`, `CADE` + streaming/MOA anchors `ARF`, `Fast & Furious`, `Ba’abbad & Batarfi`) with original publisher abstracts/DOIs, search traceability, and corpus-level verification closure.
2. **Technical Audit A (Lead):** Dataset (`CIC-MalMem-2022`), preprocessing provenance (`55 -> 29`), stream construction, strict prequential protocol, `Hoeffding Tree`, `Adaptive Random Forest`, `Online Bagging`, and metrics/memory/throughput measurement.
3. **Experimental Results Lead:** Baseline model metrics, confusion matrices, abstention/coverage resolution, multi-seed fairness (`15`-member ensembles, `1` vs `4` cores), JVM-warmed throughput + isolated Python/JVM RAM profiling, and Stage 1B sensitivity evidence.
4. **Methodology Draft (Lead §9.1–§9.4):** Formal academic prose for dataset, cleaning/duplicates, preprocessing, partitions, stream ordering, baseline models, metrics, reproducibility, and threats to validity.
5. **Research Gap & Framing (Shared / Group 1):** Define unresolved questions from concept-drift and bias-audit papers (`P6`, `P7`, `P8`, `P15`, `C1`, `C2`), co-authoring the qualified contribution statement and `BODMAS` separation boundary.
6. **Cross-Review B & Legacy Register (Reviewer):** Audit Shivani’s leads (`Online NN`, `Welford`, `ADWIN`, `mintClock`, `PSO`, `Experience Replay`, `Active Learning`, resource cost) and classify all legacy/standalone experiments (`RETAIN / ARCHIVE / CORRECT / EXCLUDE`).

---

## 3. Literature Contributions & Closure ([Chaithanya_Literature_Contribution.md](Chaithanya_Literature_Contribution.md), [Literature_Verification_Closure_Report.md](Literature_Verification_Closure_Report.md))

- Selected and extracted `9`-field records with **verbatim original abstracts** cleanly separated from analysis for three `FULLY VERIFIED` core drift/bias works (**`P6` *Transcend* 2017**, **`P7` *TESSERACT* 2019**, **`P8` *CADE* 2021**) plus three streaming/MOA anchors inside the verified 24-work corpus (**`P15` *ARF* 2017**, **`C1` *Fast & Furious* 2023 [`PARTIALLY VERIFIED` `arXiv` preprint]**, **`C2` *Ba’abbad & Batarfi* 2023**).
- Logged `8` explicit database/publisher searches (`2026-12-18`) in [Literature_Search_Traceability.md](Literature_Search_Traceability.md).
- Completed primary-registry closure verification across all **`9` partially verified corpus works** (`P3, P11, C1, S-A, P2, P14, C3, C4, C5`) via Crossref + OpenAlex REST APIs and strict-TLS HTTPS checks ([Literature_Verification_Closure_Report.md](Literature_Verification_Closure_Report.md)):
  - Retained honest `24`-work totals: **`15/24` `FULLY VERIFIED`** (`13` publisher PDFs + `2` exact `arXiv` preprints) and **`9/24` `PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** (`4` Tier-A AAM/preprints inspected + `5` Tier-B metadata/abstract only).
  - Corrected `P14` author spelling (`Ali Ahmadzadeh` in `Stage_1_Literature_Verification_and_Matrix.md`), confirmed `P3` CC BY 4.0 `vor` WAF/429 block, documented `P14` strict-TLS hostname mismatch on Illinois host & GitHub `404`, mapped `C3` UFPR companion thesis & `C5` verbatim title/2024 *JCVHT* follow-up, and preserved legacy bibliography fixes (`T. Mosli`, `Y. He`).

---

## 4. Dataset, Feature-Selection Provenance, and Preprocessing Audit ([Feature_Selection_Provenance_and_Reproducibility_Audit.md](Feature_Selection_Provenance_and_Reproducibility_Audit.md))

- Verified `58,596 → 58,062` deduplication (`29,231` Benign, `28,831` Malware), `39,312 / 8,795 / 9,955` disjoint row and family splits, and `feature_schema (1).json` (`29` numeric Volatility 2.6 features).
- Quantified **`7` train–test overlapping SHA-256 hashes** (`70` test malware observations = `1.26%` of test malware, `0` within-test shared SHA-256 hashes), `28` cross-split `29`-feature collisions, `14` extra within-test duplicate `29`-feature rows, and `svcscan.nservices` single-split separation (`99.76%` test accuracy; `ROC-AUC = 0.9969`) via `phase2b_dataset_separability_audit.py`.
- Cryptographically proved `preprocessor.joblib` (`StandardScaler`) matches `train_indices` (`39,312` rows) to `0.00e+00` tolerance (`dataset_separability_audit.json`).
- **Newly Closed `55 -> 29` Forensic Provenance (`Task 2`):**
  - Proved the sibling offline repo (`CIC-MalMem2022-Binary-Malware-Detection`: `80/20`, `RobustScaler`, `53 -> 14`) is unrelated; identified from `dataset_info.json:6` (`/Users/shivanimr/Desktop/datasets/MalMem2022.csv`) that the frozen `16`-file handoff came from Shivani's machine without its source script.
  - Empirically reproduced `feature_schema (1).json` **bit-for-bit (`29/29` exact names AND exact `0..28` order)** strictly on `train_indices` via: (1) drop train-constant columns (`4` columns including `callbacks.ngeneric`, leaving `51`), (2) `mutual_info_classif(..., random_state=42) > 0.0` (dropping `2`, leaving `49`), and (3) greedy descending-MI Pearson correlation pruning `|r| <= 0.95` (dropping `20`, leaving `29`). Running the same procedure on the full dataset fails (`8` symmetric feature differences), while `callbacks.nanonymous` (constant on `test`, non-constant on `train`) is kept (`idx=27`) — strongly corroborating train-only selection while strictly retaining `UNVERIFIED_FROM_CODE` status until Shivani supplies the originating script.

---

## 5. Streaming, Baselines, Sensitivity & Newly Completed RAM/JVM Profiling

- Audited strict `predict → evaluate → train` sequencing in `OnlineStreamAdapter`, `PrequentialEvaluator` (`10_capymoa_streaming.py`), and `evaluate_sensitivity_stream` (`run_sensitivity_study.py`).
- Resolved `HoeffdingTree` (`NBA`) Gaussian underflow abstentions (`5,202 / 9,955` in `raw` seed `42`), added `HoeffdingTree_MajorityClass` (`0.9471` `raw` 5-seed Macro-F1), verified `5`-seed (`[42..46]`) `15`-member ensemble parity (`ARF-15 1-core` & `4-core` bit-identical `0.9968 ± 0.0007`), `5`-repeat JVM-warmed throughput (`14.89–102.15 µs`), and Stage 1B `E1–E5 + S1` (`520` runs, `independent_verification_report.json`: `max_err = 0.0`).
- **Newly Closed RAM, JVM Heap & CPU Profiling (`Task 5`, [Computational_Resource_and_Memory_Profiling_Report.md](Computational_Resource_and_Memory_Profiling_Report.md)):**
  - Executed `diagnostics/profile_computational_resources.py` across all `7` Phase 2/2B baselines × `3` fresh isolated subprocesses (`21` runs, saving cleanly to `outputs/resource_profiling/`):
    - Pre-JVM Python baseline: `~215.7–216.5 MiB` RSS (`115.6 MiB` `tracemalloc` peak).
    - Embedded OpenJDK `21.0.11` startup delta: `+317.8` to `+332.9 MiB` fixed RSS.
    - Learner run deltas & JVM Heap Pool peaks: single trees add only `+9.42` to `+11.95 MiB` (`28.90–40.75 MiB` JVM heap peak; Peak RSS `553.95–565.02 MiB`); `10–15`-tree ensembles add `+60.61` to `+75.98 MiB` (`78.48–90.46 MiB` JVM heap peak; Peak RSS `596.91–609.00 MiB`).
    - `ARF-15 1-core` vs. `4-core` shows nearly identical median Peak RSS (`602.19` vs. `603.28 MiB`) while process CPU jumps from `187.1%` to `230.7%` without speedup (`5,744.8` vs `5,681.2 inst/s` cold-JVM), corroborating thread-sync overhead.

---

## 6. Research-Gap, Methodology & Technical Cross-Review Closure

- **Research Gap & Methodology:** Co-framed central (`CIC-MalMem-2022` `E1–E5 + S1` structural hazards + `NBA` abstention audit) and complementary (`Phase 3` abstention-decoupled AL) contributions with `BODMAS` kept strictly separate; authored 12-section [Chaithanya_Methodology_Draft.md](Chaithanya_Methodology_Draft.md).
- **Technical Cross-Review Closure & Legacy Disposition ([Chaithanya_Shivani_Cross_Review_Closure.md](Chaithanya_Shivani_Cross_Review_Closure.md), [Legacy_Experiment_Disposition_Register.md](Legacy_Experiment_Disposition_Register.md)):**
  - Conducted fresh read-only `OB-15` AL margin diagnostic proving `Q=62` early stopping (`50` warmup + `12` margin, `66` skipped abstentions) is **valid expected behavior** (`98.81%` of `9,837` post-warmup predictions hit `margin == 1.0` against `min_threshold = 0.005`) — **`RETAIN` `OB-15` in Phase 3/manuscript**.
  - Verified read-only `ADWIN mintClock = 1, 8, 32` reproducibility (`[121], [127], [127]` 0-based), confirmed `mintClock=16` was never in `CLOCK_VALUES`, confirmed `run_window_experiment.py`/`run_adwin_clock_experiment.py` code migration was never re-run over stale `Sep 15` CSVs, confirmed `run_pso_optimization.py` defects (`"drifts": 0`, `train+val` pooling, missing `_corrected` script), and classified all `11` legacy/active components (`RETAIN / ARCHIVE / CORRECT / EXCLUDE`). Partner sign-off from Shivani remains **`PENDING SHIVANI`**.

---

## 7. Updated Responsibility Checklist & Completion Score

| # | Roadmap Work Package | Weight | Prior Score | Updated Score | Evidence Closed in This Audit | Remaining Genuine Gaps (Deducted) |
|---|---|---|---|---|---|---|
| **1** | **Literature Contribution, Search & Closure** (`§4, §5`) | `12%` | `10.0%` | **`10.5%`** | `P6/P7/P8/P15/C1/C2` deep extractions; `8` search logs; Crossref/OpenAlex/TLS audit across all `9` partial papers; `P14` author fix. | `-1.5%`: Institutional publisher PDFs still inaccessible for `9/24` works (`P2, P14, C3, C4, C5` closed; `P3, P11, C1, S-A` VoR comparison). |
| **2** | **Dataset & Preprocessing Provenance** (`§6`) | `15%` | `13.0%` | **`14.0%`** | Deduplication, splits, `0.00e+00` scaler check, `svcscan`/collision/SHA-256 audit, Stage 1B `E1–E5, S1`, & exact `29/29` train-only forensic reconstruction. | `-1.0%`: Original `/Users/shivanimr/...` feature-selection script absent (`UNVERIFIED_FROM_CODE`); raw benign SMOTE count unrecoverable. |
| **3** | **Stream Construction & Prequential Protocol** (`§6, §9`) | `15%` | `15.0%` | **`15.0%`** | `OnlineStreamAdapter`, `_baseline_perm_indices`, `E3/E4/E5/S1`, strict `predict -> evaluate -> train`, `18/18` pytest pass. | None (`0%` deducted). |
| **4** | **`HT`, `ARF`, `OB` Baseline Experiments** (`§6, §7`) | `15%` | `13.0%` | **`13.0%`** | `HT (NBA)` diagnosis, `HT_MajClass` control, `5`-seed `15`-tree + `1/4`-core parity, Stage 1B `520` runs verified. | `-2.0%`: Phase 3 `RQ1` paired statistical hypothesis tests (`Family 1`) locked until supervisor sign-off. |
| **5** | **Metrics, Timing & RAM/JVM Profiling** (`§6, §7, §9`) | `13%` | `12.0%` | **`13.0%`** | Centralized `metrics_utils.py`, `5`-repeat JVM-warmed timing, plus **`7×3` isolated Python RSS / JVM `MemoryPoolMXBean` / CPU profiling** (`outputs/resource_profiling/`). | None (`0%` deducted — Task 5 fully closed). |
| **6** | **Methodology Draft & Reproducibility** (`§9, §13`) | `10%` | `10.0%` | **`10.0%`** | `Chaithanya_Methodology_Draft.md` + `Chaithanya_Baseline_Results_and_Reproducibility_Report.md` + SHA-256 ledger. | None (`0%` deducted). |
| **7** | **Shivani Cross-Review & Legacy Disposition** (`§4, §6`) | `10%` | `8.0%` | **`9.0%`** | `Chaithanya_Shivani_Cross_Review_Closure.md` (`OB-15` diagnostic, ADWIN read-only check, PSO/NN audit) & `Legacy_Experiment_Disposition_Register.md` (`11` items). | `-1.0%`: Explicit partner confirmation from Shivani still pending (`_corrected` PSO script, `Scope 3/4` agreement). |
| **8** | **Phase 3 Prep, `BODMAS` Separation & Supervisor Pack** (`§3, §11`) | `10%` | `6.0%` | **`6.5%`** | Locked Phase 3 plan & decision brief, `7` PDFs + ZIP, `6` Chaithanya PDFs, `CIC_MALMEM_SUPERVISOR_MEETING/` (`13` files, `12/12` SHA-256 parity), closure report. | `-3.5%`: Supervisor decisions (`D1–D6`) & Phase 3 execution remain **`NO-GO / LOCKED`**. |
| **Σ** | **Chaithanya Individual Total** | **`100%`** | `87.0%` | **`91.0%`** | All technical closure tasks feasible prior to supervisor/partner/institutional gates completed & verified. | **`9.0%`** open: Supervisor/Phase 3 (`-5.5%`), Partner upstream code/sign-off (`-2.0%`), Paywalled publisher PDFs (`-1.5%`). |

---

## 8. Evidence References & Gate Status

- **New Closure Reports Added:** [Literature_Verification_Closure_Report.md](Literature_Verification_Closure_Report.md), [Feature_Selection_Provenance_and_Reproducibility_Audit.md](Feature_Selection_Provenance_and_Reproducibility_Audit.md), [Chaithanya_Shivani_Cross_Review_Closure.md](Chaithanya_Shivani_Cross_Review_Closure.md), [Legacy_Experiment_Disposition_Register.md](Legacy_Experiment_Disposition_Register.md), [Computational_Resource_and_Memory_Profiling_Report.md](Computational_Resource_and_Memory_Profiling_Report.md), [Chaithanya_Individual_Work_Closure_Report.md](Chaithanya_Individual_Work_Closure_Report.md).
- **New Script & Profiling Outputs:** [profile_computational_resources.py](../diagnostics/profile_computational_resources.py), [resource_profiling_summary.csv](../outputs/resource_profiling/resource_profiling_summary.csv), [resource_profiling_results.json](../outputs/resource_profiling/resource_profiling_results.json).
- **Verification Gate:** `18/18` `pytest` pass (`15.12 s`); CSV-vs-JSON profiling parity `PASS` (`0` NaN/Inf); protected SHA-256 artifacts untouched; **`PHASE 3 = NO-GO / EXECUTION LOCKED — AWAITING SUPERVISOR APPROVAL ON D1–D6`**.

---

## 9. Documentation & Provenance Reconciliation Addendum (2026-12-18)

- Incorporated and independently verified Shivani’s historical `dae7a907f34fac422137298a6d997d76bd5b7103` (`outputs_metrics/` `99.36%` / `99.73%` coverage / `99.63%` covered-only / `0` ADWIN alerts without `delta`) reconciliation in [Repository_Provenance_and_Experiment_Recovery_Audit.md](Repository_Provenance_and_Experiment_Recovery_Audit.md) (`§6.1.1`) and [Legacy_Experiment_Disposition_Register.md](Legacy_Experiment_Disposition_Register.md) (`L12`), classifying it strictly as **documentation/provenance reconciliation (not new experimental completion)** and leaving the **`91.0%`** score and **Phase 3 lock** unchanged.
