# Chaithanya R Hegde — Individual Work Closure Report

**Author:** Chaithanya R Hegde  
**Teammate:** Shivani  
**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Date:** 2026-12-18  
**Phase 3 Execution Status:** **`NO-GO / EXECUTION LOCKED — AWAITING SUPERVISOR APPROVAL ON D1–D6`**

---

## 1. Overall Status

All technical investigations, forensic audits, read-only diagnostics, legacy experiment classifications, and reproducible RAM/JVM heap/CPU profiling feasible **before** supervisor sign-off (`D1–D6`), Shivani’s confirmation, and institutional paywall access have been **implemented, executed where permitted, and independently verified**. Zero frozen datasets, splits, source scripts, historical results, or Phase 3 plans were modified or overwritten, and zero Phase 3 experiments were run.

**Verified Headline Metrics:**
- **Chaithanya Individual Completion:** **`91%`** (`91.0 / 100` weighted roadmap points, up honestly from `87%`; remaining `9%` strictly reflects external paywalls, unrecovered partner code / confirmation, and supervisor-locked Phase 3).
- **Automated Test Suite (`pytest`):** **`18 / 18` passing** (`0` failed, `0` skipped, `15.12 s`).
- **Profiling Suite (`diagnostics/profile_computational_resources.py`):** **`7` learners × `3` isolated subprocesses = `21` runs**, **`0` NaN/Inf**, CSV↔JSON parity **`PASS`**, exact Accuracy/Macro-F1 parity with Phase 2/2B.

---

## 2. Task-by-Task Completion Table

| Task | Scope | Operational State | Verification Classification | Primary Deliverable |
|---|---|---|---|---|
| **Task 1** | Audit all `9` partially verified papers (`P3, P11, C1, S-A, P2, P14, C3, C4, C5`) | Executed Crossref, OpenAlex, strict-TLS fetch & text checks; updated `P14` author spelling (`Ali Ahmadzadeh`) | **Executed & Independently Verified** (`15/24` Fully Verified; `9/24` **`Pending External Access`** — `PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`) | [Literature_Verification_Closure_Report.md](Literature_Verification_Closure_Report.md) |
| **Task 2** | Recover/audit `55 -> 29` feature-selection provenance | Audited both repos, git log, notebooks, and all `16` handoff artifacts; reproduced `29/29` exact features & order strictly on `train_indices` (`False` on full data) | **Independently Verified** *(Forensic signature)* / **`Pending Partner Code`** (`UNVERIFIED_FROM_CODE` literal upstream script from `/Users/shivanimr/...`) | [Feature_Selection_Provenance_and_Reproducibility_Audit.md](Feature_Selection_Provenance_and_Reproducibility_Audit.md) |
| **Task 3** | Close technical cross-review (`A` PSO, `B` NN, `C` ADWIN/Window, `D` OB-15, `E` Replay) | Inspected every source/output file; executed read-only `OB-15` AL margin diagnostic & `mintClock = 1,8,32` reproducibility check | **Independently Verified** *(Code/output findings)* / **`Pending Partner Confirmation`** (Shivani sign-off not yet given) | [Chaithanya_Shivani_Cross_Review_Closure.md](Chaithanya_Shivani_Cross_Review_Closure.md) |
| **Task 4** | Classify all legacy NN/PSO/window/drift experiments | Classified `11` components (`L1–L11`) across `RETAIN / ARCHIVE / CORRECT / EXCLUDE`; preserved all files | **Independently Verified** (every file, defect, output, & `Scope 3/4` rule traced) | [Legacy_Experiment_Disposition_Register.md](Legacy_Experiment_Disposition_Register.md) |
| **Task 5** | Reproducible RAM, JVM heap & CPU profiling | Implemented & executed `profile_computational_resources.py` (`7×3 = 21` isolated subprocesses) under `outputs/resource_profiling/` | **Implemented, Executed & Independently Verified** | [Computational_Resource_and_Memory_Profiling_Report.md](Computational_Resource_and_Memory_Profiling_Report.md) |
| **Task 6** | Independent verification across reports, hashes, tests, git & Phase 3 lock | Reopened all reports; checked CSV↔JSON, protected SHA-256 artifacts, `18/18` pytest, `git status/diff`, & `0` Phase 3 scripts | **Executed & Independently Verified** | Section 3 below + pytest/verification logs |
| **Task 7** | Update individual contribution report & create closure report | Updated `Chaithanya_Individual_Research_Contribution_Report.md` (`91%`) & produced this closure report | **Executed & Independently Verified** | [Chaithanya_Individual_Research_Contribution_Report.md](Chaithanya_Individual_Research_Contribution_Report.md) & this file |

---

## 3. Evidence References

- **Newly Created / Updated Markdown Closure Reports (`research_documentation/`):**
  - [Literature_Verification_Closure_Report.md](Literature_Verification_Closure_Report.md)
  - [Stage_1_Literature_Verification_and_Matrix.md](Stage_1_Literature_Verification_and_Matrix.md) *(surgical crossref author update on `P14`: `Ali Ahmadzadeh`)*
  - [Feature_Selection_Provenance_and_Reproducibility_Audit.md](Feature_Selection_Provenance_and_Reproducibility_Audit.md)
  - [Chaithanya_Shivani_Cross_Review_Closure.md](Chaithanya_Shivani_Cross_Review_Closure.md)
  - [Legacy_Experiment_Disposition_Register.md](Legacy_Experiment_Disposition_Register.md)
  - [Computational_Resource_and_Memory_Profiling_Report.md](Computational_Resource_and_Memory_Profiling_Report.md)
  - [Chaithanya_Individual_Research_Contribution_Report.md](Chaithanya_Individual_Research_Contribution_Report.md)
  - [Chaithanya_Individual_Work_Closure_Report.md](Chaithanya_Individual_Work_Closure_Report.md)
- **New Read-Only Profiling Script & Outputs:**
  - [profile_computational_resources.py](../diagnostics/profile_computational_resources.py)
  - [resource_profiling_summary.csv](../outputs/resource_profiling/resource_profiling_summary.csv)
  - [resource_profiling_results.json](../outputs/resource_profiling/resource_profiling_results.json)
- **Supervisor Meeting Bundle Preserved Intact (`CIC_MALMEM_SUPERVISOR_MEETING/`):** `5` subdirectories, `13` files (`12` exact SHA-256 copies + `05_README_AND_MEETING_CHECKLIST/README.md`).

---

## 4. Remaining Technical Gaps

1. **Upstream Offline Selection & Missing `_corrected` Script (`Pending Partner Retrieval`):** The literal `.py`/`.ipynb` file on `/Users/shivanimr/...` that exported the frozen `29`-feature schema and the source script for `outputs/online_streaming_nn_pso_corrected_*` are absent from the repository (`UNVERIFIED_FROM_CODE`).
2. **Closed-Access Publisher Full-Text PDFs (`Pending External Institutional Access`):** `9 / 24` works require institutional publisher download (`P2, P14, C3, C4, C5` closed; `P3, P11, C1, S-A` publisher VoR comparisons pending; `P14` author host fails strict TLS cert check).
3. **Shivani Technical Sign-Off (`Pending Partner Confirmation`):** Formal partner concurrence on Scope `3/4` exclusions, legacy `Sep 15` stale CSV archival, `11_concept_drift_detection.py` deprecation, and `OB-15` AL expectations.
4. **Locked Confirmatory Phase 3 (`Pending Supervisor Approval`):** Multi-seed AL (`Protocols 3A/3B`) and paired statistical testing (`Protocol 3C`, including `RQ1` Family 1 & `RQ3` Holm-adjusted tests) await decisions `D1–D6`.

---

## 5. Literature Verification Status Summary

- **Total Corpus:** `24` works (`P1–P15`, `C1–C7`, `S-A`, `S-B`).
- **FULLY VERIFIED (`A–E = Yes`):** **`15 / 24`** (`13` official publisher PDFs [`P1, P4, P5, P6, P7, P8, P9, P10, P12, P13, P15, C2, C6`] + `2` exact-cited `arXiv` preprints [`C7, S-B`]).
- **PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE:** **`9 / 24`**:
  - *Tier A (AAM/Preprint inspected, publisher VoR blocked/paywalled):* **`P3`** (`arXiv:2401.16982v1`; ScienceDirect `403` / API `429` despite CC-BY VoR), **`P11`** (KCL Pure AAM; IEEE closed), **`C1`** (`arXiv:2205.12311v3`; Elsevier closed), **`S-A`** (UPC `adwin06.pdf`; SIAM closed).
  - *Tier B (Metadata/abstract only, OpenAlex `is_oa: false`):* **`P2`**, **`P14`** (also GitHub `404` & Illinois strict-TLS mismatch), **`C3`** (companion UFPR thesis indexed), **`C4`**, **`C5`** (verbatim title & `2024` *JCVHT* follow-up mapped).

---

## 6. Computational Profiling Results (`outputs/resource_profiling/`)

Hardware/Software: `Apple M3` (`8` logical cores, `16.0 GiB` RAM), `macOS-26.6.2-arm64`, `Python 3.11.15`, `CapyMOA 0.13.0`, `OpenJDK 21.0.11` (`3` fresh isolated subprocesses per learner, `N = 9,955` raw `29` features):

| Learner | Median Peak RSS (`MiB`) `[Min, Max]` | Learner Run RSS Delta (`MiB`) | JVM Heap Peak Pools (`MiB`) | Python `tracemalloc` Peak (`MiB`) | Cold-Subprocess Thru (`inst/s`) | Process CPU Util (`%`) |
|---|---|---|---|---|---|---|
| `HoeffdingTree` (`NBA`) | **`565.02`** `[549.52, 573.66]` | `+11.95` | `40.75` | `115.67` | `24,257.3` | `176.7%` |
| `HoeffdingTree_MajorityClass` | **`553.95`** `[550.55, 564.05]` | `+9.42` | `28.90` | `115.67` | `20,099.4` | `172.5%` |
| `AdaptiveRandomForest_10_1core` | **`596.91`** `[594.58, 609.72]` | `+75.98` | `90.46` | `115.63` | `7,368.5` | `184.0%` |
| `AdaptiveRandomForest_15_1core` | **`602.19`** `[601.44, 602.22]` | `+60.61` | `78.71` | `115.63` | `5,744.8` | `187.1%` |
| `AdaptiveRandomForest_15_4core` | **`603.28`** `[596.09, 662.30]` | `+62.31` | `78.93` | `115.63` | `5,681.2` | **`230.7%`** |
| `OnlineBagging_15_1core` | **`609.00`** `[603.44, 648.45]` | `+62.73` | `78.48` | `115.63` | `8,092.9` | `189.9%` |
| `LeveragingBagging_15_1core` | **`602.06`** `[601.95, 614.72]` | `+61.52` | `78.80` | `115.63` | `6,890.8` | `181.1%` |

- Fixed pre-JVM Python (`~216 MiB`) + JVM init (`+318–333 MiB`) dominates footprint (~`90%`), while learner runtime overhead adds only `~9–76 MiB` (`< 0.67 GiB` worst-case Peak RSS overall). Steady-state JIT-warmed throughput remains `9,790–67,156 inst/s` (`outputs/phase2b/performance_benchmark.csv`).

---

## 7. Cross-Review Closure Highlights ([Chaithanya_Shivani_Cross_Review_Closure.md](Chaithanya_Shivani_Cross_Review_Closure.md))

- **Confirmed Defects (`NN/PSO`):** `run_pso_optimization.py` hardcodes `"drifts": 0` (`L334`), pools `train+val` (`L147–152`), omits CSV `elapsed_time`, and lacks any generating script for `online_streaming_nn_pso_corrected_*`. Both `run_nn_experiment.py` (`L180`) and `run_nn_pytorch_experiment.py` (`L248`) coerce comparator `None -> 0` (`HT` `acc=47.47%` vs binary `F1=0.9153`), and `predict()` caches `instance.y_index`.
- **Resolved in Code / Stale Legacy Outputs (`Window` / `ADWIN mintClock`):** Migrated scripts (`run_window_experiment.py`, `run_adwin_clock_experiment.py`) use `metrics_utils.py` & `0`-based `[127]`, verified read-only (`clock = 1, 8, 32` → `[121], [127], [127]`); `mintClock=16` was never in `CLOCK_VALUES`; `Sep 15` top-level CSVs predate migration and were preserved untouched.
- **Valid Behavior (`OB-15` AL & `ExperienceReplay`):** `OB-15` stops at `Q = 62` (`50` warmup + `12` margin, `66` skipped abstentions) because `98.81%` (`9,720 / 9,837`) of post-warmup bagging votes hit `margin == 1.0` while `adaptive_threshold` decays to `0.005` — **retained** in Phase 3. Replay throughput overhead (`-10.02%` to `-17.56%`) is verified; forgetting prevention remains **unmeasured/excluded** (`RQ4` deferred).

---

## 8. Legacy Experiment Disposition Summary ([Legacy_Experiment_Disposition_Register.md](Legacy_Experiment_Disposition_Register.md))

- **`RETAIN` (`Core / Secondary`):** Phase 2/2B/Stage 1B + resource profiling suites (**`L11`** Core Manuscript); verified Replay & Phase 2B constructed-shift ADWIN (**`L10`** Secondary Diagnostics Only, `Scope 3`).
- **`CORRECT` (`Fixable / Out of Scope`):** `run_nn_pytorch_experiment.py` (**`L2`**, comparator/cache fixable if ever revived, `Scope 4 Excluded`) and `run_adwin_clock_experiment.py` (**`L5`**, code already migrated, optional `verified_v2` re-run outside core).
- **`ARCHIVE` (`Historical / Superseded`):** `run_window_experiment.py` (**`L6`**), `11_concept_drift_detection.py` (**`L7`**), `patch_file.py` (**`L8`**), superseded `Sep 7/15` outputs/notebook/PDFs (**`L9`**).
- **`EXCLUDE` (`Invalid / Unreproducible`):** `run_nn_experiment.py` `sklearn MLP` (**`L1`**, `56.04%`), `run_pso_optimization.py` (**`L3`**), and missing-source `online_streaming_nn_pso_corrected_*` (**`L4`**).

---

## 9. Updated Individual Completion Percentage

- **Updated Chaithanya Individual Completion:** **`91%`** (`91.0 / 100` weighted roadmap points; previously `87%`).
  - *Closed gains:* `Task 5` RAM/JVM/CPU profiling (`+1.0%`), `Task 2` train-only `29/29` forensic provenance (`+1.0%`), `Task 3/4` `OB-15`/ADWIN diagnostics & legacy disposition (`+1.0%`), `Task 1` Crossref/OpenAlex closure & `P14` author fix (`+0.5%`), supervisor package assembly (`+0.5%`).
  - *Honest open deductions (`9%`):* Locked Phase 3 (`RQ1` stats + `3A/3B/3C` execution `-5.5%`), institutional closed publisher PDFs (`-1.5%`), and Shivani’s upstream code retrieval / partner sign-off (`-2.0%`).

---

## 10. Exact Work Remaining Before Phase 3 Starts

1. Obtain **explicit written supervisor decisions on `D1–D6`** ([Phase_3_Supervisor_Decision_Brief.md](Phase_3_Supervisor_Decision_Brief.md)).
2. Obtain **Shivani’s confirmation** on legacy `NN/PSO` exclusion (`Scope 4`), Secondary-only Replay/ADWIN (`Scope 3`), stale CSV archival, and upstream `55 -> 29` script location (if retrievable).
3. Download the remaining `9` paywalled publisher PDFs during manuscript preparation via university institutional credentials.

---

## 11. Explicit Confirmation of Phase 3 Lock

**CONFIRMED:** Zero Phase 3 scripts exist (`diagnostics/*phase3*`, `tests/*phase3*`, `outputs/phase3/` verified empty/absent), zero Phase 3 runs were executed, and [Phase_3_Experimental_Execution_Plan.md](Phase_3_Experimental_Execution_Plan.md) remains **`NO-GO / EXECUTION LOCKED — AWAITING SUPERVISOR APPROVAL`**.

---

## 12. Documentation & Provenance Reconciliation Addendum (2026-12-18)

- Reconciled Shivani’s remote historical `outputs_metrics/` evidence (`origin/main@dae7a907f34fac422137298a6d997d76bd5b7103`) in [Repository_Provenance_and_Experiment_Recovery_Audit.md](Repository_Provenance_and_Experiment_Recovery_Audit.md) (`§6.1.1`) and [Legacy_Experiment_Disposition_Register.md](Legacy_Experiment_Disposition_Register.md) (`L12`), plus read-only verifier `diagnostics/verify_ht_historical_reconciliation.py`.
- Confirmed `99.36%` (`9,891 / 9,955` forced), `99.73%` coverage (`27` abstentions), `99.63%` covered-only accuracy, `0` ADWIN alerts without recorded `delta`, and identical baseline/ADWIN prediction arrays, while retaining the canonical Phase 1/2 `HoeffdingTree` (`NaiveBayesAdaptive` + `GaussianNumericAttributeClassObserver`) baseline at **`47.47%` forced accuracy / `47.74%` coverage** (`5,202` abstentions).
- **Progress Classification:** This update is strictly **documentation and provenance reconciliation (not new experimental completion)**. Chaithanya’s verified individual completion remains unchanged at **`91%`**, and Phase 3 remains **`NO-GO / EXECUTION LOCKED`**.
