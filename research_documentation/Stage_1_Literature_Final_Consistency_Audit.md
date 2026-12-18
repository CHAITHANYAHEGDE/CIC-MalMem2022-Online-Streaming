# Stage 1 Literature Final Consistency Audit

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Audit Date:** 2026-12-18  
**Scope:** Focused scientific consistency audit and post-full-text reconciliation across all four Stage 1 literature documents (`Stage_1_Literature_Verification_and_Matrix.md`, `Supervisor_Research_Direction_Package.md`, `Stage_1_Original_Full_Text_Verification_Report.md`, and this audit) — **zero** modifications to source code, datasets, or experimental outputs, and Phase 3 not started.

---

## 1. Files Inspected and Modified

### Audited Read-Only (Zero Modifications)
- **Sensitivity Implementation & Audits:** [run_sensitivity_study.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/run_sensitivity_study.py), [Dataset_Validity_Sensitivity_Study_Design.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Design.md), [Dataset_Validity_Sensitivity_Study_Results.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Results.md), [Stage_1B_Final_Scientific_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_Final_Scientific_Audit.md)
- **Experimental Outputs (`outputs/phase2b/` & `outputs/sensitivity_study/`):** [fair_comparison_multiseed.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/phase2b/fair_comparison_multiseed.csv), [active_learning_comparison.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/phase2b/active_learning_comparison.csv), [active_learning_comparison.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/phase2b/active_learning_comparison.json), [performance_benchmark.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/phase2b/performance_benchmark.csv), [constructed_regime_shift_drift.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/phase2b/constructed_regime_shift_drift.csv), [sensitivity_study_summary.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/sensitivity_study_summary.csv), [repeated_observation_metrics.csv](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/sensitivity_study/repeated_observation_metrics.csv)
- **Internal Team Summary Checked:** `/Users/chaithanyahegde/Downloads/research_phase1.pdf`

### Documentation Updated / Created in This Reconciliation
1. **Updated:** [Stage_1_Literature_Verification_and_Matrix.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1_Literature_Verification_and_Matrix.md)
2. **Updated:** [Supervisor_Research_Direction_Package.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Supervisor_Research_Direction_Package.md)
3. **Updated (Created in Original Full-Text Audit):** [Stage_1_Original_Full_Text_Verification_Report.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1_Original_Full_Text_Verification_Report.md)
4. **Updated (Created in Consistency Audit):** [Stage_1_Literature_Final_Consistency_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1_Literature_Final_Consistency_Audit.md) (this document)

---

## 2. E3 & E4 Terminology Corrections

Inspecting `build_e3_positions` (`L261–L305`) and `build_e4_positions` (`L307–L345`) in [run_sensitivity_study.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/run_sensitivity_study.py) established exact stream definitions and exposed five inconsistencies in the initial drafts:

1. **Exact Code-Verified Definitions:**
   - **`E3a` (Short-horizon 1-dump/execution, prior-matched):** `557` malware (`1` dump per unique `run_id`: `Early=-1.raw`, `Mid=-5.raw`, `Late=-10.raw`, or `Random`) + `438` randomly sampled benign = **`N = 995`** (`55.98%` Malware), row-shuffled; `subsequent_malware_obs = 0`.
   - **`E3a_LengthMatched_10x` (Length-matched `10×` repeated-observation control for `E3a`):** `56` complete malware `run_id`s × all `10` dumps (`560`) + `440` sampled benign = **`N = 1,000`** (`56.00%` Malware), row-shuffled; `first_malware_obs` (`56`) is shuffled *first-seen encounter* (NOT chronological Dump 1).
   - **`E3b` (One-dump-per-execution with full benign pool):** `557` malware (`1` dump/run: `Early` or `Random`) + all `4,385` benign = **`N = 4,942`** (**constructed `11.27%` Malware ratio**), row-shuffled; `subsequent_malware_obs = 0`.
   - **`E4_Contiguous_Grouped` (Contiguous execution grouping):** All `557` malware `run_id`s arranged as intact 10-dump blocks strictly ordered `-1.raw`..`-10.raw` (`5,570` malware), interleaved with `4,385` ungrouped benign rows across `558` inter-block slots (`479×8 + 79×7`, `N = 9,955`). **Only in `E4`** does `first_malware_obs` equal chronological Dump 1 (`-1.raw`).

2. **Specific Inconsistencies Corrected:**
   - *`P7` (TESSERACT) lim. note:* Changed *"motivating our `E3b` prevalence check"* → *"motivating our constructed benign-heavy class-imbalance sensitivity check (`E3b`, `11.27%` Malware, explicitly NOT claimed as real-world prevalence)"*.
   - *Misattributed `raw E3a HT (NBA)` range:* Initial Gap A placed `0.0018–0.0196` `raw` under *"E3a 1-dump subsampling"*; corrected so `0.0018 ± 0.0013` is attributed specifically to `raw E3a_1Dump_Random` (`N=995`) and `0.0196 ± 0.0438` is separated cleanly as `raw E3a_LengthMatched_10x` (`N=1,000`, `10×` repeated control).
   - *Misplaced `E3a_LengthMatched_10x` parenthetical:* Moved `E3a_10x` (`0.9848 ± 0.0029` `std`, `0.9846 ± 0.0025` `raw`) out of the `E3b` bullet into its proper paired `E3a` comparison bullet.
   - *`E4` representation parity:* Added `raw` `E4` Dump 1 → Dumps 2–10 recall (`99.17% ± 0.43%` → `99.78% ± 0.06%`, `+0.60 pp`) alongside `std` (`99.14% ± 0.46%` → `99.77% ± 0.07%`, `+0.63 pp`) and explicit `HT_MajClass`/`OB-15` ADWIN SDs (`0.80 ± 0.84` and `0.40 ± 0.89`).
   - *Stage 1 matrix §5.2 phrasing:* Explicitly defined `E3a`, `E3a_LengthMatched_10x`, `E3b`, and `E4` with malware-only deduplication/grouping disclosures.

---

## 3. Literature Verification Status (5-Criterion A–E Audit — Reconciled Post-Full-Text Inspection)

*Historical Audit Trail Note:* Prior to direct open-access PDF downloads, this consistency audit corrected the initial drafts by removing `"FULLY VERIFIED"` from `P2–P5` where only Shivani's internal summary (`research_phase1.pdf`) had been checked, leaving only `P1` at `D–E = Yes`. Following the subsequent original full-text audit documented in [Stage_1_Original_Full_Text_Verification_Report.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1_Original_Full_Text_Verification_Report.md) (`18` additional PDFs inspected, `19/24` total directly read), the reconciled **A–E rubric** counts across all **`24` corpus works (`P1–P15`, `C1–C7`, `S-A`, `S-B`)** are identically aligned across all four Stage 1 documents:

- **FULLY VERIFIED (`A–E = Yes` — `15` of `24` works):**
  - **Original publisher PDF inspected (`13` peer-reviewed works):** `P1, P4, P5, P6, P7, P8, P9, P10, P12, P13, P15, C2, C6`.
  - **Author preprint inspected — exact cited non-peer-reviewed preprint (`2` preprints):** `C7` Minnei et al. (2026, `arXiv:2603.28396`, submitted to IEEE TIFS) and `S-B` Gomes et al. (2025, `arXiv:2502.07432v2`, *CapyMOA*; replaces erroneous `Y. He et al., JMLR 2024`).
- **PARTIALLY VERIFIED (`9` of `24` works — none promoted to Fully Verified):**
  - **Author-accepted manuscript inspected (`1` peer-reviewed work, `A–C=Yes, D–E=Partial`):** `P11` (*TRANSCENDENT*, KCL Pure AAM; final IEEE S&P publisher-version comparison pending).
  - **Author preprint / manuscript inspected (`3` peer-reviewed works, `A–C=Yes, D–E=Partial`):** `P3` (*ActDroid*, `arXiv:2401.16982v1`; final Elsevier publisher PDF pending), `C1` (*Fast & Furious*, `arXiv:2205.12311v3`; final Elsevier ESWA publisher PDF pending), and `S-A` (*ADWIN*, UPC `adwin06.pdf` manuscript; final SIAM SDM publisher PDF pending).
  - **Metadata/abstract only (`5` closed-access peer-reviewed works, `A–C=Yes, D=No`):** `P2` (closed IEEE; internal summary `research_phase1.pdf` checked), `P14` (*BODMAS*; closed IEEE; GitHub 404; Illinois TLS mismatch), `C3` (closed IEEE), `C4` (closed Elsevier), and `C5` (closed Springer).
- **UNVERIFIED / MISATTRIBUTED LEGACY CITATIONS (`0` unverified inside the `24`-work corpus; `2` resolved legacy defects):** Ref `[6]` (`Y. He et al., JMLR 2024`) and Ref `[7]` (`T. Mosli et al., IEEE TIFS 2022` — `0` Crossref hits in IEEE TIFS; real work is Rayan Mosli et al. 2016, *IEEE HST*, DOI `10.1109/THS.2016.7568881`).

---

## 4. Additional Competing Studies Found (`C1–C7`)

Targeted search across the 6 requested axes surfaced **7 additional competing/related studies (`C1–C7`)**, reconciled in `Stage_1_Literature_Verification_and_Matrix.md` §§3–4 and integrated into Gap validation:

| ID | Paper & Year | Venue / DOI | Pub. & Inspection Status | Dataset & Relevance |
|---|---|---|---|---|
| **C1** | Ceschin et al. (2023 [2022]) — *Fast & Furious: Malware as an Evolving Data Stream* | *Expert Systems with Applications* 212:118590 (`10.1016/j.eswa.2022.118590`, `arXiv:2205.12311v3`) | Peer-reviewed Journal *(Author Preprint Inspected; Elsevier PDF pending)* | DREBIN (`~130K`) & AndroZoo (`~285K`, `89.6%` ARF+ADWIN `Table 3`); evolving-stream malware precedent (co-authored by H. M. Gomes). |
| **C2** | Ba’abbad & Batarfi (2023) — *Proactive Ransomware Detection Using EFDT* | *Computers* 12(6):121 (`10.3390/computers12060121`) | Peer-reviewed Journal *(Original Publisher PDF Inspected)* | RISS Windows ransomware (`942` good / `582` mal, `16,830` feat); **non-Android MOA EFDT/VFDT streaming precedent** (`99.41%`, `66 ms` `Table 2`). |
| **C3** | Ceschin et al. (2018) — *The Need for Speed: Brazilian Malware Classifiers* | *IEEE Security & Privacy* 16(6):31–41 (`10.1109/MSEC.2018.2875369`) | Peer-reviewed Journal/Mag *(Metadata/Abstract Only; closed IEEE PDF pending)* | Brazilian Windows PE malware stream under temporal concept drift. |
| **C4** | Naeem et al. (2023) — *Deep Stacked Ensemble with Volatile Memory Forensics* | *Expert Systems with Applications* 223:119952 (`10.1016/j.eswa.2023.119952`) | Peer-reviewed Journal *(Metadata/Abstract Only; closed Elsevier PDF pending)* | Dumpware10, **CIC-MalMem-2022**, Android; static deep ensemble on volatile memory (non-streaming). |
| **C5** | Guerra-Manzanares & Bahsi (2023) — *Active Learning for Android Malware Evolution* | *ICDF2C 2022 / Springer LNICST 508*, pp. 256–273 (`10.1007/978-3-031-36574-4_15`) | Peer-reviewed Conf. *(Metadata/Abstract Only; closed Springer PDF pending)* | Android malware active learning published in a **digital forensics** venue. |
| **C6** | Park et al. (2025) — *MalCL: GAN-Based Generative Replay* | *AAAI-25* OJS `32047` (`arXiv:2501.01110`) | Peer-reviewed Conf. *(Original AAAI OJS Publisher PDF Inspected)* | EMBER 2018 (`337,035` Windows PE) & AZ-Class (`285,582` Android); GAN generative replay CL (`54.5%` EMBER mean `Table 1`, `p. 6`). |
| **C7** | Minnei et al. (2026) — *Label-efficient Training Updates for Malware Detection over Time* | `arXiv:2603.28396` (`10.48550/arXiv.2603.28396`, submitted to IEEE TIFS) | **PREPRINT (Non-peer-reviewed; Author Preprint Inspected)** | Temporal Windows PE & Android; AL+SSL cutting annotation cost up to `90%` (`1%–2%` AL + `20%` pseudo-labels, static features). |

---

## 5. Novelty Assessment and Confidence

- **Qualified Phrasing Enforced:** Removed all exhaustive-absence claims (*"No prior study..."*, *"First systematic..."*) and replaced them with *"Among the studies identified and reviewed…"* across all four Stage 1 documents, with zero priority claims for generic malware streaming, continual learning, experience replay, or active learning.
- **Confidence by Component (Central vs. Complementary Framing):**
  - **Gap A — Central Contribution (`P1–P15, C1–C7, S-A, S-B` reviewed; CIC-MalMem-2022 Dataset-Validity Sensitivity under Prequential Streaming):** **High confidence.** No identified paper audits CIC-MalMem-2022's 10-dump repeated executions (`E3a/E3b/E4`), `svcscan` redundancy (`E1/E2/E5`), and cross-split SHA-256 overlap (`S1`) under strict per-record `S-B` *CapyMOA* streaming and `HT (NBA)` abstention accounting.
  - **Gap B — Complementary Contribution (Abstention-Decoupled Per-Record AL on Memory Features):** **Preliminary / Moderate confidence (contingent on Phase 3 runs).** `C2` Ba’abbad (2023) shows MOA trees on static ransomware, and `P3` *ActDroid* (2026) / `P10` Chen (2023) / `C5` Guerra-Manzanares (2023) / preprint `C7` Minnei (2026) show AL on Android/PE. Our AL experiments isolate syntactic abstentions from low margin on `Baseline_29` (`raw`), but uncertainty AL is single-seed (`stream_seed=42`), cross-regime AL (`E2`, `E3a`, `E3b`, `E4`) is not yet completed, and **current results do not establish statistically reliable superiority of uncertainty AL over random AL**.
  - **Gap C (Bounded Experience Replay) & Gap D (ADWIN Drift):** **Low standalone novelty / Supervisor-gated (`RQ4`).** `P4` Chin & Corizzo (2024) already tested replay on CIC-MalMem-2022, `P5` *MADAR* / `C6` *MalCL* advance malware replay on EMBER/Android, and authentic drift benchmarks (`P14` *BODMAS*, `C1` Ceschin, `P3` *ActDroid*) use real timestamps unavailable in CIC-MalMem-2022.
- **Epistemic Separation Added:** `Supervisor_Research_Direction_Package.md` §1 separates *Established Prior Art*, *Observed Experimental Findings*, *Proposed Contributions*, and *Unproven Hypotheses*.

---

## 6. Numerical Attribution Corrections

Zero source result files were changed; the following attribution defects in the narrative markdown documents were corrected and verified:

| Item | Original Inconsistency / Ambiguity | Corrected Attribution (Verified on Disk) |
|---|---|---|
| **`P2` (Cassel 2024) vs. `P9` (Hossain & Islam 2024)** | Grouped in one table cell where `87.1%` vs `>99%` and `binary` vs `4-class` tasks were blurred. | Explicitly separated: `P9` (`pp. 6–8, 12–18`) has observed preprocessing order (`StandardScaler`, SMOTE to `117,192` rows, and `SelectKBest` executed before `train_test_split`, with `29,298` 4-class test rows = `25%` of `117,192`), implying its `100.00%` / `99.96%` 4-class SMOTE figures cannot serve as a leakage-free multi-class benchmark (without claiming the entire paper is invalid); train-only `P2` reports `87.1%` RF / `86.1%` ET solely on a `4`-class task (`[internal summary research_phase1.pdf; closed IEEE PDF pending]`). |
| **Replay throughput & latency overhead** | Initial Stage 1 doc cited `~13%–21% median throughput reduction`, conflating throughput drop with latency increase. | Corrected to exact `performance_benchmark.csv` values across all 6 models: **`10.0%–17.6%` median throughput reduction** (`-10.02%` OB-15 to `-17.56%` ARF-15 1-core) and **`+11.1%` to `+21.3%` median latency increase** (`+11.14%` to `+21.30%`). |
| **`raw E3a HT (NBA)` collapse range** | Combined `0.0018–0.0196` as `E3a` 1-dump subsampling. | Split accurately: `0.0018 ± 0.0013` is `raw E3a_1Dump_Random` (`N=995`), while `0.0196 ± 0.0438` is `raw E3a_LengthMatched_10x` (`N=1,000` 10× control). |
| **`E3a_LengthMatched_10x` placement** | `0.9848` was tucked inside the `E3b` (`N=4,942`) bullet. | Moved into the `E3a` (`N=995` vs `N=1,000`) bullet alongside `raw` `0.9846 ± 0.0025`. |
| **Active Learning budgets, seeds & abstentions (`raw` `Baseline_29`)** | Omitted warmup-only baseline (`OB-15` `0.9852`), actual vs nominal query counts, and abstention-skipped counts, or risked overstating AL. | Explicitly reconciled from `active_learning_comparison.csv`: single-seed (`stream_seed=42`) uncertainty AL vs. 5-seed matched random & warmup-only (`50`); `ARF-15` nominal `200` (`200` actual, `20` skipped abstentions: `0.9914` vs `0.9729 ± 0.0080`) & nominal `500` (`335` actual, `20` skipped: `0.9933` vs `0.9746 ± 0.0109`); `OB-15` nominal `200`/`500` (`62` actual, `66` skipped: `0.9846` vs random `0.9786 ± 0.0016`, trailing `warmup_only 0.9852`); `HT NBA` (`9,905` skipped abstentions); cross-regime AL not yet completed; **current results do not establish statistically reliable superiority of uncertainty AL over random AL**. |
| **`RegimeShift A` prose wording** | Said *"HT_MajClass drops from 0.9189 overall..."* (backward phrasing). | Clarified: overall Macro-F1 is `0.9189` due to pre-`pre_shift_1` warm-up errors, whereas steady-state slices (`pre_shift_1`, `post_shift_1`, `post_shift_2`) reach `0.9910`, `0.9960`, `0.9960`; added `ARF-15+Replay` (`0.9958`). |
| **Phase 2B vs Stage 1B space attribution** | Phase 2B tables did not always highlight `raw` vs `std` scope. | Phase 2B 5-seed, AL, timing, and drift sections explicitly labeled **`raw` (unscaled) 29-feature stream**, paired cleanly with Stage 1B `std` (`Baseline_29`) numbers. |

---

## 7. RQ Feasibility Assessment

| RQ | Status Classification | Evidence & Explicit Gaps |
|---|---|---|
| **RQ1** | **Partially answered** | 5-seed matched baselines (`raw` & `std`) and 5-repeat timing complete; paired statistical significance tests remaining. Longitudinal unseen-year generalization is **Not answerable with CIC-MalMem-2022**. |
| **RQ2** | **Already answered** | `520` verified runs (`E1–E5 + S1`) complete across 5 seeds; benign execution independence and VM parity across the `25` non-`svcscan` features are **Not answerable with CIC-MalMem-2022**. |
| **RQ3** | **Not yet answered / Requires additional experiments** | `Baseline_29` (`raw`) single-seed uncertainty vs. 5-seed random & warmup-only complete as preliminary evidence only (**does NOT establish statistically reliable superiority**); **missing 5-seed uncertainty AL replication** and **cross-regime AL (`E2`, `E3a`, `E3b`, `E4`)** explicitly flagged. |
| **RQ4** | **Partially answered / Requires additional experiments (Supervisor-Gated)** | ADWIN delay (`RegimeShift B`) and replay latency (`performance_benchmark.csv`) measured on constructed shifts; **earlier-category backward-transfer retention NOT measured**; authentic chronological drift is **Not answerable with CIC-MalMem-2022**. |

---

## 8. BODMAS Scope Recommendation

- **CIC-MalMem-2022 (`P1`)** contains Windows Volatility `2.6` volatile-memory features (`29` selected) with repeated 10-dump captures, pre-release benign SMOTE, and **no authentic timestamps**.
- **BODMAS (`P14` — *metadata/abstract only; closed IEEE SPW PDF pending*)** contains static Windows PE executable features (`2,381`-dim EMBER-style `[closed PDF pending]`) with **authentic 14-month timestamps (`Aug 2019 – Sep 2020`)**.
- **Recommendation:** Never merge feature spaces or claim BODMAS resolves CIC-MalMem-2022's missing timestamps. Use BODMAS **strictly as an optional separate temporal-drift validation track** (validating `ARF`/AL algorithms under real PE evolution, not memory-forensic features) only if the supervisor chooses a two-dataset manuscript over a focused CIC-MalMem-2022 streaming & validity paper.

---

## 9. Remaining Work Before Phase 3

1. Obtain **supervisor decisions** (18 Dec 2026 call) on: (i) `RQ1–RQ3` focus vs. adding `RQ4` backward-transfer retention, (ii) CIC-MalMem-2022-only vs. separate `P14` BODMAS track, and (iii) dropping legacy NN/PSO modules.
2. Retrieve/inspect remaining **`9` Partially Verified works** prior to camera-ready submission: **`5` closed-access metadata/abstract-only works (`P2`, `P14`, `C3`, `C4`, `C5`)** plus **final publisher-version comparisons for `P11` (AAM inspected) and `P3`, `C1`, `S-A` (author preprints/manuscripts inspected)** — Ref `[6]` (`Y. He et al.`) & Ref `[7]` (`T. Mosli et al., IEEE TIFS 2022`) are already resolved and purged.
3. Design the Phase 3 experimental protocol (once approved) to fill the verified **RQ3** gap: **5-seed uncertainty AL**, **cross-regime AL under `E2`/`E3a`/`E3b`/`E4`**, and formal statistical significance tests (plus `RQ4` backward transfer only if supervisor-approved).

---

## 10. Explicit Decision

**Decision:** **`CONDITIONAL GO`**

All paper IDs (`P1–P15`, `C1–C7`, `S-A`, `S-B`), 4-tier inspection categories (`13` original publisher PDFs + `2` exact-cited `arXiv` preprints = `15` Fully Verified; `1` AAM + `3` author preprints + `5` metadata/abstract only = `9` Partially Verified), E3/E4 terminology, numerical attributions, active-learning statistical limitations, `P9` framing, and BODMAS boundary rules are now reconciled identically across all four Stage 1 documents without altering any code or experimental outputs. Advancement to Phase 3 remains **conditionally gated** on supervisor sign-off (`RQ4`/BODMAS/NN-PSO) and retrieving closed-access full texts (`P2, P14, C3, C4, C5` plus publisher versions of `P3, P11, C1, S-A`) before submission.
