# Stage 1 Literature Verification & Comparison Matrix

**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (Branch: `research-audit-fixes`)  
**Status:** Independent Literature Audit & Comparison Matrix (No source code or experimental outputs modified)  
**Target Milestone:** Supervisor Direction Review (18 December 2026)

---

## 1. Discovery Provenance & Verification Status Summary

### 1.1 Provenance Disclosure Regarding the "15 Papers Identified During Stage 1 Discovery"
A repository-wide, local `Downloads/`, and conversation-transcript search found **no standalone saved file or list enumerating a prior 15-paper Stage 1 discovery set**. Across local project artifacts, **8 specific primary/candidate papers** were explicitly documented:
- **1 dataset foundation paper** locally downloaded and audited line-by-line during Stage 1B ([Stage_1B_CIC_MalMem_Dataset_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_CIC_MalMem_Dataset_Audit.md)): **Carrier et al. (2022)**.
- **4 literature-review & gap-check papers** locally documented in Shivani's Phase 1 / Phase 4 PDFs (`/Users/chaithanyahegde/Downloads/research_phase1.pdf`, `/Users/chaithanyahegde/Downloads/research_phase4.pdf`): **Cassel & Ebrahimi Majd (2024)**, **Muzaffar et al. (2026)**, **Chin & Corizzo (2024)**, and **Rahman et al. (2025)**.
- **3 foundational concept-drift & temporal-evaluation papers** listed in `/Users/chaithanyahegde/Downloads/Supervisor_Instructions_and_Research_Preparation_Pack.pdf` and `/Users/chaithanyahegde/Downloads/CIC_MalMem_Complete_Research_Roadmap.pdf`: **Jordaney et al. (2017)**, **Pendlebury et al. (2019)**, and **Yang et al. (2021)**.

To complete the requested 15-paper corpus without fabricating hidden citations, **7 additional directly competing or foundational primary papers (`P9–P15`)** were selected and verified across the exact intersecting axes: memory-based detection on CIC-MalMem-2022, online active + continual learning for malware, drift-aware abstention, self-evolving online malware detection, continual learning vs. replay limits on malware, temporal PE malware benchmarking, and Adaptive Random Forests for prequential stream classification.

> [!IMPORTANT]
> If the team holds an external Stage 1 shortlist file containing different titles outside this workspace, those external entries are **UNVERIFIED** here until provided directly.

### 1.2 Legacy Bibliography Defects Identified in Prior Project Reports
Before freezing any manuscript bibliography, inspect `CIC_MalMem2022_Online_Streaming_Academic_Report_FINAL.pdf` (Section 19, p. 10), which contains **two defective references** that must NOT be carried forward:
1. **INCORRECT / MISATTRIBUTED — Ref `[6]` (`Y. He et al., "CapyMOA: High-Performance Stream Mining in Python," JMLR vol. 25, pp. 1–6, 2024`):** Primary author/arXiv verification confirms the CapyMOA paper is **Heitor Murilo Gomes, Anton Lee, Nuwan Gunasekara, Yibin Sun, Guilherme Weigert Cassales, Justin Liu, Marco Heyden, Vitor Cerqueira, Maroua Bahri, Yun Sing Koh, Bernhard Pfahringer, and Albert Bifet (2025)**, *"CapyMOA: Efficient Machine Learning for Data Streams and Online Continual Learning in Python"*, `arXiv:2502.07432` (**Preprint**; also associated with ECML PKDD). The cited `Y. He et al., JMLR 25 (2024)` entry does not match primary records.
2. **NON-EXISTENT AS CITED / MISATTRIBUTED — Ref `[7]` (`T. Mosli et al., "Automated malware detection using volatile memory analysis and machine learning," IEEE TIFS, 2022`):** Direct Crossref queries return **`0` hits** matching `Mosli` in *IEEE Transactions on Information Forensics and Security*. This reference is non-existent as cited and must NOT be used. The real prior memory-forensics work is **Rayan Mosli, Rui Li, Bo Yuan, and Yin Pan (2016)**, *"Automated malware detection using artifacts in forensic memory images"*, *2016 IEEE Symposium on Technologies for Homeland Security (HST)*, pp. 1–6, DOI `10.1109/THS.2016.7568881` (verified in Crossref).

### 1.3 Strict 5-Criteria Literature Verification Audit (15 Core Papers + 2 Supporting Citations)

To prevent misclassifying internal team summaries as primary source inspections, every paper is evaluated explicitly against five independent audit criteria (**A–E**):
- **A — Bibliographic Metadata Verified:** Exact title, authors, year, venue, pages, and DOI/URL verified against Crossref, USENIX, IEEE Xplore, Springer/BMC, or PMLR records.
- **B — Official Publisher / Proceedings Record Checked:** Landing page, DOI resolution, or proceedings index verified.
- **C — Abstract & High-Level Methodology Checked:** Abstract and summary-level problem, dataset, and model family verified.
- **D — Original Full-Text Publication Directly Inspected:** Distinguishes strictly between (i) **original publisher/proceedings PDF inspected**, (ii) **author-accepted manuscript (AAM) inspected** (`Partial`), (iii) **author preprint inspected** (`Yes` only when the preprint *is* the exact cited work, otherwise `Partial` for peer-reviewed articles), and (iv) **metadata/abstract only** (`No`; internal teammate summaries such as `research_phase1.pdf` are explicitly **excluded** from Criterion D).
- **E — Protocol, Datasets & Reported Results Checked Against Original Paper:** Numbers, splits, and claims verified line-by-line against tables/sections in the original full-text PDF (`Partial` when checked only against an author manuscript/preprint or internal summary).

Updated verification classification across the **`24`-work corpus** (`15` Core `P1–P15` + `7` Competing `C1–C7` in Section 4 + `2` Supporting `S-A, S-B`; see also [Stage_1_Original_Full_Text_Verification_Report.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1_Original_Full_Text_Verification_Report.md)):
- **FULLY VERIFIED (`A–E = Yes` — `15` of `24` works):**
  - **Original publisher PDF inspected (`13` peer-reviewed works):** `P1` Carrier et al. (2022, Stage 1B), `P4` Chin & Corizzo (2024), `P5` Rahman et al. (*MADAR*, 2025), `P6` Jordaney et al. (*Transcend*, 2017), `P7` Pendlebury et al. (*TESSERACT*, 2019), `P8` Yang et al. (*CADE*, 2021), `P9` Hossain & Islam (2024), `P10` Chen, Ding & Wagner (2023), `P12` Xu et al. (*DroidEvolver*, 2019), `P13` Rahman, Wright & Coull (2022), `P15` Gomes et al. (*ARF*, 2017), plus Competing `C2` Ba’abbad & Batarfi (2023) and `C6` Park et al. (*MalCL*, AAAI-25).
  - **Author preprint inspected — exact cited non-peer-reviewed preprint (`2` preprints):** `C7` Minnei et al. (2026, `arXiv:2603.28396`, submitted to IEEE TIFS) and `S-B` Gomes et al. (2025, `arXiv:2502.07432v2`, *CapyMOA*).
- **PARTIALLY VERIFIED (`9` of `24` works — NOT promoted to Fully Verified):**
  - **Author-accepted manuscript inspected (`1` peer-reviewed work, `A–C = Yes, D–E = Partial`):** `P11` Barbero et al. (*TRANSCENDENT*, 2022, KCL Pure AAM; final IEEE S&P publisher-version comparison pending).
  - **Author preprint / manuscript inspected (`3` peer-reviewed works, `A–C = Yes, D–E = Partial`):** `P3` Muzaffar et al. (*ActDroid*, 2026, `arXiv:2401.16982v1`; final Elsevier publisher PDF pending), `C1` Ceschin et al. (*Fast & Furious*, 2023, `arXiv:2205.12311v3`; final Elsevier ESWA publisher PDF pending), and `S-A` Bifet & Gavaldà (2007, *ADWIN*, UPC Oct 2006 manuscript `adwin06.pdf`; final SIAM SDM publisher PDF pending).
  - **Metadata/abstract only (`5` closed-access peer-reviewed works, `A–C = Yes, D = No`):** `P2` Cassel & Ebrahimi Majd (2024; closed IEEE PDF; internal summary `research_phase1.pdf` checked), `P14` Yang et al. (*BODMAS*, 2021; closed IEEE PDF; GitHub 404; Illinois TLS mismatch), `C3` Ceschin et al. (2018; closed IEEE PDF), `C4` Naeem et al. (2023; closed Elsevier PDF), and `C5` Guerra-Manzanares & Bahsi (2023; closed Springer PDF).
- **UNVERIFIED / MISATTRIBUTED LEGACY CITATIONS (`0` unverified inside the `24`-work corpus; `2` resolved legacy defects):** Ref `[6]` (`Y. He et al.`) & Ref `[7]` (`T. Mosli et al., IEEE TIFS 2022`).

**Remaining Literature Gaps Requiring Publisher Full-Text PDF Access (`9` works):** Closed-access metadata/abstract-only **`P2, P14, C3, C4, C5`** (`5`) and final publisher-version comparisons for **`P3, P11, C1, S-A`** (`4`).

| ID | Citation (Year) | Venue / Publisher | DOI / Stable URL | Pub. Status | A | B | C | D | E | Overall Status |
|---|---|---|---|---|---|---|---|---|---|---|
| **P1** | Carrier et al. (2022) | ICISSP 2022 (SCITEPRESS), pp. 177–188 | `10.5220/0010908200003120` | Peer-reviewed Conf. | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P2** | Cassel & Ebrahimi Majd (2024) | IEEE ICNC 2024 (Workshop), pp. 239–243 | `10.1109/ICNC59896.2024.10555986` | Peer-reviewed Workshop | Yes | Yes | Yes | **No** | Partial *(team summary)* | **PARTIALLY VERIFIED** *(Metadata/abstract + team summary; closed IEEE PDF)* |
| **P3** | Muzaffar et al. (2026) | *Computers & Security* (Elsevier), 160:104724 | `10.1016/j.cose.2025.104724` | Peer-reviewed Journal | Yes | Yes | Yes | **Partial** *(Author preprint)* | **Partial** *(Author preprint)* | **PARTIALLY VERIFIED** *(Author preprint `arXiv:2401.16982v1`; Elsevier PDF pending)* |
| **P4** | Chin & Corizzo (2024) | *Mach. Learn. Knowl. Extr.* (MDPI), 6(4):2829–2854 | `10.3390/make6040135` | Peer-reviewed Journal | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P5** | Rahman et al. (*MADAR*, 2025) | CAMLIS 2025, PMLR `299:1–26` (proc. `265–291`) | `https://proceedings.mlr.press/v299/rahman25a.html` | Peer-reviewed Conf. | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P6** | Jordaney et al. (*Transcend*, 2017) | 26th USENIX Security, pp. 625–642 | `https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/jordaney` | Peer-reviewed Conf. | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P7** | Pendlebury et al. (*TESSERACT*, 2019) | 28th USENIX Security, pp. 729–746 | `https://www.usenix.org/conference/usenixsecurity19/presentation/pendlebury` | Peer-reviewed Conf. | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P8** | Yang et al. (*CADE*, 2021) | 30th USENIX Security, pp. 2327–2344 | `https://www.usenix.org/conference/usenixsecurity21/presentation/yang-limin` | Peer-reviewed Conf. | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P9** | Hossain & Islam (2024) | *Cybersecurity* (Springer/BMC), 7:16 (23 pp.) | `10.1186/s42400-024-00205-z` | Peer-reviewed Journal | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P10** | Chen, Ding & Wagner (2023) | 32nd USENIX Security, pp. 1127–1144 | `https://www.usenix.org/conference/usenixsecurity23/presentation/chen-yizheng` | Peer-reviewed Conf. | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P11** | Barbero et al. (*TRANSCENDENT*, 2022) | IEEE S&P 2022, pp. 805–823 | `10.1109/SP46214.2022.9833659` | Peer-reviewed Conf. | Yes | Yes | Yes | **Partial** *(AAM)* | **Partial** *(AAM)* | **PARTIALLY VERIFIED** *(Author-accepted manuscript KCL Pure; IEEE PDF pending)* |
| **P12** | Xu et al. (*DroidEvolver*, 2019) | IEEE EuroS&P 2019, pp. 47–62 | `10.1109/EuroSP.2019.00014` | Peer-reviewed Conf. | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P13** | Rahman, Wright & Coull (2022) | CoLLAs 2022, PMLR 199, pp. 564–582 (`arXiv:2208.06568`) | `https://proceedings.mlr.press/v199/rahman22a.html` | Peer-reviewed Conf. | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |
| **P14** | Yang et al. (*BODMAS*, 2021) | IEEE S&P Workshops (DLS 2021), pp. 78–84 | `10.1109/SPW53761.2021.00020` | Peer-reviewed Workshop | Yes | Yes | Yes | No | No | **PARTIALLY VERIFIED** *(Metadata/abstract only; closed IEEE PDF pending)* |
| **P15** | Gomes et al. (*ARF*, 2017) | *Machine Learning* (Springer), 106(9–10):1469–1495 | `10.1007/s10994-017-5642-8` | Peer-reviewed Journal | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Original publisher PDF)* |

*(See **Section 4** below for Competing Studies `C1–C7` verification statuses.)*

**Supporting Methodological & Software References (`S-A`, `S-B`, completing the 24-work corpus):**
- **S-A (ADWIN):** Albert Bifet and Ricard Gavaldà (2007). *"Learning from Time-Changing Data with Adaptive Windowing"*. *Proc. 2007 SIAM International Conference on Data Mining (SDM)*, pp. 443–448. DOI: `10.1137/1.9781611972771.42` (**Peer-reviewed conference — Partially Verified** [`A–C=Yes, D–E=Partial` via author preprint/manuscript `adwin06.pdf`; final SIAM publisher PDF pending]).
- **S-B (CapyMOA):** Heitor Murilo Gomes, Anton Lee, Nuwan Gunasekara, Yibin Sun, Guilherme Weigert Cassales, Justin Liu, Marco Heyden, Vitor Cerqueira, Maroua Bahri, Yun Sing Koh, Bernhard Pfahringer, and Albert Bifet (2025). *"CapyMOA: Efficient Machine Learning for Data Streams and Online Continual Learning in Python"*. `arXiv:2502.07432v2` (**Author preprint inspected — exact cited non-peer-reviewed preprint; `A–E=Yes`**, `Table 1, p. 4`: SRP30 Hyper100k `34.14 ± 0.86 s`; replaces erroneous `Y. He et al., JMLR 2024` citation).

---

## 2. Detailed 9-Field Verification Profiles (Task 1)

> **Conventions:** Every core paper (`P1–P15`) lists all 9 audited attributes plus explicit inspection-tier qualifiers (`[Original publisher PDF inspected]`, `[Author-accepted manuscript inspected; final publisher PDF pending]`, `[Author preprint inspected; final publisher PDF pending]`, or `[Metadata/abstract only; closed publisher PDF pending]`).

### P1 — Carrier et al. (2022) [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *Detecting Obfuscated Malware using Memory Feature Engineering* — Tristan Carrier, Princy Victor, Ali Tekeoglu, and Arash Habibi Lashkari.
2. **Publication Year:** 2022.
3. **Journal / Conference / Repository:** *Proceedings of the 8th International Conference on Information Systems Security and Privacy (ICISSP 2022)*, pp. 177–188 (SCITEPRESS).
4. **DOI / Stable URL:** `https://doi.org/10.5220/0010908200003120`.
5. **Peer-Reviewed Status:** Peer-reviewed conference paper.
6. **Dataset Used:** Introduced **CIC-MalMem-2022**: `58,596` records (`29,298` Benign + `29,298` Malware across `2,916` VirusTotal binaries from Spyware, Ransomware, Trojan Horse; `10` memory dumps at `15 s` intervals per malware execution, `150 s` execution window, `+138` raw record discrepancy vs. `2,916 × 10`; `55` numeric features extracted via Volatility `2.6` — `3` `Apihooks` features documented in Table 1 absent from public CSV; benign class oversampled pre-release with SMOTE from an undocumented count of real captures).
7. **Learning Paradigm:** Static batch supervised learning (binary and family/category experiments reported in paper; stacked ensemble).
8. **Algorithms & Evaluation Protocol:** Stacked ensemble (Naive Bayes, Random Forest, Decision Tree base learners with Logistic Regression meta-learner) alongside KNN, SVM, MLP, RF, DT, NB, AdaBoost; static random train/test holdout / k-fold batch evaluation (authors explicitly propose online memory detection as future work).
9. **Limitations Relevant to Our Research:**
   - Generates **10 repeated dumps per malware execution** (`-1.raw` to `-10.raw`), creating within-execution dependence under row-shuffled splits.
   - Applies **SMOTE pre-release to benign samples** with unknown original capture count and no benign session identifiers (`Filename == "Benign"`).
   - Provides **no authentic chronological timestamps** for temporal concept-drift evaluation.
   - Lacks explicit VM baseline parity documentation; leaves `svcscan.nservices` extreme class separation unexamined by the original authors.

---

### P2 — Cassel & Ebrahimi Majd (2024) [**PARTIALLY VERIFIED — Metadata/Abstract Only + Internal Team Summary; Closed IEEE PDF Pending**]
1. **Exact Title & Authors:** *A Lightweight Obfuscated Malware Multi-class Classifier for IoT Using Machine Learning* — William Cassel and Nahid Ebrahimi Majd.
2. **Publication Year:** 2024.
3. **Journal / Conference / Repository:** *2024 International Conference on Computing, Networking and Communications (ICNC)* — CNC Workshop, pp. 239–243 (IEEE).
4. **DOI / Stable URL:** `https://doi.org/10.1109/ICNC59896.2024.10555986`.
5. **Peer-Reviewed Status:** Peer-reviewed IEEE conference/workshop paper.
6. **Dataset Used:** CIC-MalMem-2022 (`58,596` total records; `[closed IEEE PDF pending — unverified secondary details from internal team summary research_phase1.pdf report 17,579 held-out test records; 41,017 training records in split text vs. 41,018 in Table 3; 4-class task: Benign, Ransomware, Spyware, Trojan]`).
7. **Learning Paradigm:** Static batch supervised multi-class classification.
8. **Algorithms & Evaluation Protocol:** *(`[Closed IEEE PDF pending; metrics below come solely from internal team summary research_phase1.pdf]`)* 70/30 static holdout split; train-only SMOTE oversampling + Tomek Links undersampling; feature standardization; grid-searched Random Forest (`87.1%` accuracy, `0.871` F1) and Extra Trees (`86.1%` accuracy, `0.862` F1) in Table 6 (`4`-class task only).
9. **Limitations Relevant to Our Research:**
   - Fixed static batch model with no incremental updates, no prequential predict-before-train evaluation, and no active learning.
   - Random 70/30 row split does not enforce family-disjointness or execution-grouping across the 10 dumps per binary.
   - Minor internal sample-count reporting discrepancy (`41,017` vs. `41,018`).

---

### P3 — Muzaffar, Hassen, Zantout & Lones (2026) — *ActDroid* [**PARTIALLY VERIFIED — Author Preprint Inspected (`arXiv:2401.16982v1`); Final Elsevier Publisher PDF Pending**]
1. **Exact Title & Authors:** *ActDroid: An active learning framework for Android malware detection* — Ali Muzaffar, Hani Ragab Hassen, Hind Zantout, and Michael A. Lones.
2. **Publication Year:** 2026 (published online 2025; volume date January 2026).
3. **Journal / Conference / Repository:** *Computers & Security*, Vol. 160, Article 104724 (Elsevier; `32`-page author preprint `arXiv:2401.16982v1` directly inspected; final Elsevier publisher comparison pending).
4. **DOI / Stable URL:** `https://doi.org/10.1016/j.cose.2025.104724` (`https://arxiv.org/abs/2401.16982`).
5. **Peer-Reviewed Status:** Peer-reviewed journal article *(inspected via author preprint)*.
6. **Dataset Used:** Daily store snapshots of Android apps with `40`-day median VT delay (`p. 7–8`, §3.3 of author preprint): `62,000` benign + `62,000` malware static apps (`53,960` benign / `53,202` malware dynamic).
7. **Learning Paradigm:** Online streaming active learning with concept-drift-triggered retraining under delayed feedback.
8. **Algorithms & Evaluation Protocol:** *(Verified in author preprint `pp. 8–10, 16, 23`, §§3.5–3.6, `Tables 3–4`; final Elsevier publisher comparison pending)* Progressive and delayed progressive validation; online learners including **Hoeffding Tree** and **Adaptive Random Forest (ARF)**; confidence-based active querying (`0.953 ± 0.013` accuracy with `24%` training labels on dynamic API/opcodes in `Table 3, p. 16`; up to `~0.959` across supervised baselines in `Table 4, p. 23`); **ADWIN** triggers retraining from seed data.
9. **Limitations Relevant to Our Research:**
   - Targets **Android APK static/dynamic features** rather than Windows volatile memory snapshots (different feature semantics and multi-dump capture artifacts).
   - Relies on estimated VirusTotal first-seen dates for chronology; dynamic feature extraction carries heavy runtime overhead.
   - Direct numerical scores are not comparable to CIC-MalMem-2022 without matching dataset constraints.

---

### P4 — Chin & Corizzo (2024) [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *Continual Semi-Supervised Malware Detection* — Matthew Chin and Roberto Corizzo.
2. **Publication Year:** 2024 (December 2024).
3. **Journal / Conference / Repository:** *Machine Learning and Knowledge Extraction*, Vol. 6, Issue 4, pp. 2829–2854 (MDPI Gold OA PDF, `26` pp. directly inspected).
4. **DOI / Stable URL:** `https://doi.org/10.3390/make6040135`.
5. **Peer-Reviewed Status:** Peer-reviewed journal article.
6. **Dataset Used:** **CIC-MalMem-2022** (`58,596` rows: `29,298` benign, `29,298` malware; `p. 9`, §4.1), `CIC-AndMal-2017` (`10,854`), and `CIC-Evasive-PDFMal2022` (`10,025`).
7. **Learning Paradigm:** Continual semi-supervised one-class anomaly detection with experience replay.
8. **Algorithms & Evaluation Protocol:** *(Directly verified in `pp. 7–14`, §§3.2, 4.1–4.5, `Table 3`)* Constructed sequential concepts via k-means clustering (`Scenario A`: closest pairing; `Scenario C`: random pairing; no timestamps); `7` one-class detectors (`LOF, IF, OCSVM, COPOD, HBOS, ABOD, AE`) trained on benign data only and evaluated via Continual `ROC-AUC`, `BWT`, and `FWT`; `ER (Random)` and `ER (Selective)` at `15%` budget (`Table 3`, `p. 13`: LOF Scenario A improves from `0.621` Naive → `0.662` Selective [`Cumulative = 0.783`]; at least one ER variant matches/exceeds Naive in `34 of 42` settings, `p. 14`).
9. **Limitations Relevant to Our Research:**
   - **Critical Counterexample:** Directly establishes prior continual learning + experience replay on CIC-MalMem-2022, so we **cannot** claim to be the first CL/replay study on this dataset.
   - Relies on **artificial k-means task boundaries** (task-incremental batch episodes rather than per-record prequential streaming), omits supervised binary ensembles (`ARF`, `OB`), omits active learning, and does not audit CIC-MalMem-2022 repeated 10-dump execution / SMOTE / `svcscan` validity risks.

---

### P5 — Rahman, Coull, Yu & Wright (2025) — *MADAR* [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *MADAR: Efficient Continual Learning for Malware Analysis with Distribution-Aware Replay* — Mohammad Saidur Rahman, Scott Coull, Qi Yu, and Matthew Wright.
2. **Publication Year:** 2025.
3. **Journal / Conference / Repository:** *Proceedings of the 2025 Conference on Applied Machine Learning for Information Security (CAMLIS 2025)*, PMLR Vol. `299:1–26` (proceedings listing `pp. 265–291`; official PMLR `26`-page PDF directly inspected; preprint `arXiv:2502.05760`).
4. **DOI / Stable URL:** `https://proceedings.mlr.press/v299/rahman25a.html`.
5. **Peer-Reviewed Status:** Peer-reviewed conference paper.
6. **Dataset Used:** **EMBER 2018** (`12` monthly tasks Jan–Dec 2018, `2,899` families, `p. 10–11` `Table 1`) and **AndroZoo (AZ)** (`9` yearly tasks `2008–2016` Domain-IL; `20` Task-IL tasks, `p. 17, 22`).
7. **Learning Paradigm:** Episode-based continual supervised learning (Domain-IL, Class-IL, Task-IL) with distribution-aware experience replay.
8. **Algorithms & Evaluation Protocol:** *(Directly verified in `pp. 12–22`, §6–7, `Tables 3–7`)* Selects both representative and outlier/unusual samples within family budgets; in EMBER Class-IL at `20K` budget (`Table 4`, `p. 18`), `MADAR-U` achieves `85.8 ± 0.3%` and `MADARθ-U` reaches **`86.2 ± 0.2%`** (`Joint = 86.5 ± 0.4%`) vs. strongest prior method `iCaRL = 66.8 ± 1.1%` (`TAMiL = 38.8%`, `ER = 28.2%`).
9. **Limitations Relevant to Our Research:**
   - Evaluates **batch/episode-level incremental splits** on PE/Android static features rather than volatile memory snapshots or per-record predict-before-train streaming latency.
   - Family-aware replay selection assumes reliable family metadata and full labeling of arriving episodes (no label-budget constraint / active learning).

---

### P6 — Jordaney et al. (2017) — *Transcend* [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *Transcend: Detecting Concept Drift in Malware Classification Models* — Roberto Jordaney, Kumar Sharad, Santanu K. Dash, Zhi Wang, Davide Papini, Ilia Nouretdinov, and Lorenzo Cavallaro.
2. **Publication Year:** 2017.
3. **Journal / Conference / Repository:** *Proceedings of the 26th USENIX Security Symposium (USENIX Security '17)*, pp. 625–642 (USENIX Association).
4. **DOI / Stable URL:** `https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/jordaney`.
5. **Peer-Reviewed Status:** Peer-reviewed top-tier security conference paper.
6. **Dataset Used:** Binary Android (`Drebin`: `123,435` benign / `5,560` malware; fused with `Marvin`: `9,592` benign / `9,179` malware, `p. 10` `Table 1`) and Windows multiclass binaries (`p. 10`, `Table 2`).
7. **Learning Paradigm:** Statistical concept-drift detection / rejection (*in vivo* prediction quality assessment on static/pre-trained classifiers).
8. **Algorithms & Evaluation Protocol:** *(Verified in `pp. 9–11`, §4, `Tables 1–4`, Fig. 2)* Computes Non-Conformity Measures (NCM) and statistical conformal $p$-values (credibility & confidence) to reject drifting test predictions.
9. **Limitations Relevant to Our Research:**
   - High computational cost per test instance (comparing against training NCM distributions).
   - Focuses on *flagging/rejecting* drifting predictions rather than incremental online updating or active label budgeting on memory streams.

---

### P7 — Pendlebury et al. (2019) — *TESSERACT* [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *TESSERACT: Eliminating Experimental Bias in Malware Classification across Space and Time* — Feargus Pendlebury, Fabio Pierazzi, Roberto Jordaney, Johannes Kinder, and Lorenzo Cavallaro.
2. **Publication Year:** 2019.
3. **Journal / Conference / Repository:** *Proceedings of the 28th USENIX Security Symposium (USENIX Security '19)*, pp. 729–746 (USENIX Association).
4. **DOI / Stable URL:** `https://www.usenix.org/conference/usenixsecurity19/presentation/pendlebury`.
5. **Peer-Reviewed Status:** Peer-reviewed top-tier security conference paper.
6. **Dataset Used:** **`129,728` Android apps** collected from `AndroZoo` (`Jan 2014 – Dec 2016`), `~10%` realistic malware ratio (`pp. 3–4, 19`, `Table 5`).
7. **Learning Paradigm:** Evaluation methodology auditing spatial and temporal bias, plus periodic retraining, active learning, and conformal rejection comparisons (`§5`, `p. 12`, `Table 3`).
8. **Algorithms & Evaluation Protocol:** *(Verified in `pp. 5–10`, `Table 1`, §§4–5)* Introduces constraints `C1–C3` and Area Under Time `AUT(f, N)` (`Fig. 5, p. 10`).
9. **Limitations Relevant to Our Research:**
   - **Direct methodological indictment of standard CIC-MalMem-2022 usage:** Establishes that random train/test splits and artificial 50:50 class ratios inflate performance; simultaneously exposes why **CIC-MalMem-2022 lacks the authentic timestamps needed for true TESSERACT AUT temporal evaluation**, motivating our constructed benign-heavy class-imbalance sensitivity check (`E3b`, `11.27%` Malware, explicitly NOT claimed as real-world prevalence) and our refusal to claim authentic temporal drift.

---

### P8 — Yang et al. (2021) — *CADE* [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *CADE: Detecting and Explaining Concept Drift Samples for Security Applications* — Limin Yang, Wenbo Guo, Qingying Hao, Arridhana Ciptadi, Ali Ahmadzadeh, Xinyu Xing, and Gang Wang.
2. **Publication Year:** 2021.
3. **Journal / Conference / Repository:** *Proceedings of the 30th USENIX Security Symposium (USENIX Security '21)*, pp. 2327–2344 (USENIX Association).
4. **DOI / Stable URL:** `https://www.usenix.org/conference/usenixsecurity21/presentation/yang-limin`.
5. **Peer-Reviewed Status:** Peer-reviewed top-tier security conference paper.
6. **Dataset Used:** `Drebin` subset (`8` largest Android families ≥100 samples, `3,317` of `5,560` malware, `p. 8` `Table 1`) and `IDS2018` network intrusion flows (`p. 8` `Table 2`).
7. **Learning Paradigm:** Per-sample out-of-distribution drift detection and feature-distance explanation using contrastive learning.
8. **Algorithms & Evaluation Protocol:** *(Verified in `pp. 8–11`, §4, `Table 3`)* Contrastive autoencoder latent distance (`1,340 → 7` dim, `p. 11`) + MAD thresholding; `Table 3` (`p. 9`): CADE F1 `0.96 ± 0.03` (Drebin) and `0.96 ± 0.06` (IDS2018).
9. **Limitations Relevant to Our Research:**
   - Focuses on detecting and explaining individual OOD drift samples rather than tree-based prequential active learning, replay, or volatile memory artifact auditing.
   - Deep contrastive representation learning adds training complexity compared to lightweight Hoeffding/ARF stream classifiers.

---

### P9 — Hossain & Islam (2024) [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *Enhanced detection of obfuscated malware in memory dumps: a machine learning approach for advanced cybersecurity* — Md. Alamgir Hossain and Md. Saiful Islam.
2. **Publication Year:** 2024.
3. **Journal / Conference / Repository:** *Cybersecurity*, Vol. 7, Article 16 (23 pages) (Springer / BMC Gold OA PDF directly inspected).
4. **DOI / Stable URL:** `https://doi.org/10.1186/s42400-024-00205-z`.
5. **Peer-Reviewed Status:** Peer-reviewed open-access journal article (Springer Nature *Cybersecurity*).
6. **Dataset Used:** CIC-MalMem-2022 (`Obfuscated-MalMem2022`, `58,596` rows: `29,298` Benign, `29,298` Malware across `4` categories / `16` families, `p. 6` `Table 2`).
7. **Learning Paradigm:** Static batch supervised ensemble learning.
8. **Algorithms & Evaluation Protocol:** *(Directly verified in `pp. 6–8, 12–18`, `Tables 4–8`)* **Observed preprocessing order:** Label-encodes `Category` + applies `StandardScaler` (`p. 6`), then applies `SMOTE` (`4 × 29,298 = 117,192` rows, `p. 7, 12`) and `SelectKBest` (`chi2`/`mutual_info`) + `MinMaxScaler` (`p. 7`) prior to `train_test_split` (`75/25` stated on `p. 12`; contradicts `"20%"` stated on `p. 18`). Confusion matrix sums confirm `25%` post-SMOTE splitting (`7,300+7,364+7,388+7,246 = 29,298` test rows on `p. 15` vs. `14,649` binary test rows on `p. 13`). Reports `100.00%` binary GB (`Table 5`, `p. 14`) and `99.966%` (`Without SMOTE`) / `100.00%` (`With SMOTE`, noting print error `FPR=1.0000, ER=1.0000` in `Table 4`, `p. 14`) / `99.96%` (`Table 8`, `p. 18`) 4-class accuracy.
9. **Limitations Relevant to Our Research:**
   - **Methodological Implication (Preprocessing Leakage Risk):** Because `SMOTE`, scaling, and supervised feature selection (`SelectKBest`) are executed before train/test and cross-validation splitting, synthetic neighbor dependencies and global selection statistics span train and test folds. Consequently, their `100.00%` / `99.96%` 4-class SMOTE scores cannot be treated as a leakage-free multi-class benchmark directly comparable to train-only (`P2`) or family-disjoint online streaming models — though this audit finding **does not claim the entire paper is invalid** (its classifier comparison, non-SMOTE binary exploration, and feature analyses remain relevant context). Also omits repeated 10-dump execution / `svcscan` confounding audits.

---

### P10 — Chen, Ding & Wagner (2023) [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *Continuous Learning for Android Malware Detection* — Yizheng Chen, Zhoujie Ding, and David Wagner.
2. **Publication Year:** 2023.
3. **Journal / Conference / Repository:** *Proceedings of the 32nd USENIX Security Symposium (USENIX Security '23)*, pp. 1127–1144 (USENIX official PDF directly inspected).
4. **DOI / Stable URL:** `https://www.usenix.org/conference/usenixsecurity23/presentation/chen-yizheng` (Code: `github.com/wagner-group/active-learning`).
5. **Peer-Reviewed Status:** Peer-reviewed top-tier security conference paper.
6. **Dataset Used:** `APIGraph` Drebin features across `7` years (`2012–2018`, `~10%` malicious/year; e.g., `30,533`–`58,485`/yr, `p. 9` `Table 1`) + newly collected `AndroZoo` corpus (`Table 2`, `p. 9`).
7. **Learning Paradigm:** Continual active learning combining hierarchical contrastive learning, uncertainty querying, and periodic replay/retraining over chronological months.
8. **Algorithms & Evaluation Protocol:** *(Verified in `pp. 8–10`, §3.2.3 Eq. 10, `Table 3`)* Hierarchical contrastive + BCE pseudo-loss selector; at `100` monthly labels on APIGraph, reaches `90.42%` F1 (`13.69%` FNR, `0.44%` FPR) vs. Binary SVM Uncertainty `88.38%` (`Table 3`).
9. **Limitations Relevant to Our Research:**
   - **Major Counterexample for Generic Novelty:** Proves that *active learning + replay for malware continual learning* already exists in top-tier security literature.
   - Differs in modality (7-year timestamped Android API graphs vs. Windows Volatility memory dumps), model family (deep contrastive neural networks updated across monthly episodes vs. lightweight prequential Hoeffding/ARF ensembles updated per record), and abstention mechanics.

---

### P11 — Barbero, Pendlebury, Pierazzi & Cavallaro (2022) — *TRANSCENDENT* [**PARTIALLY VERIFIED — Author-Accepted Manuscript Inspected; IEEE S&P PDF Pending**]
1. **Exact Title & Authors:** *Transcending TRANSCEND: Revisiting Malware Classification in the Presence of Concept Drift* — Federico Barbero, Feargus Pendlebury, Fabio Pierazzi, and Lorenzo Cavallaro.
2. **Publication Year:** 2022.
3. **Journal / Conference / Repository:** *2022 IEEE Symposium on Security and Privacy (S&P)*, pp. 805–823 (IEEE; King's Research Portal Author Accepted Manuscript `20` pp. directly inspected).
4. **DOI / Stable URL:** `https://doi.org/10.1109/SP46214.2022.9833659`.
5. **Peer-Reviewed Status:** Peer-reviewed top-tier security conference paper.
6. **Dataset Used:** Longitudinal `5`-year Android dataset (`pp. 2, 10–11`, §VI, Fig. 7: month-by-month evaluation over `46+` months; compares natural covariate shift `KL=189.55` vs. Jordaney et al.'s `Drebin+Marvin` `KL=696.66`, `p. 10`).
7. **Learning Paradigm:** Conformal prediction with principled **classification abstention (reject option)** under concept drift.
8. **Algorithms & Evaluation Protocol:** *(Verified in KCL Pure AAM `pp. 2–3, 10–11`)* Inductive (`ICE`) and Cross-Conformal Evaluators (`CCE`) replacing full-calibration Transcend across F1/precision/recall vs. quarantine rates.
9. **Limitations Relevant to Our Research:**
   - Provides the theoretical contrast for our own **unintended abstention (`None` prediction)** finding in CapyMOA `HoeffdingTree`! Whereas Barbero et al. treat abstention as a *deliberate conformal drift-rejection safety mechanism*, default CapyMOA `HoeffdingTree` abstains catastrophically due to `NaiveBayesAdaptive` Gaussian underflow (`31.1%–48.8%` silent `None` predictions), highlighting why abstention and genuine model uncertainty must never be conflated.

---

### P12 — Xu, Li, Deng, Chen & Xu (2019) — *DroidEvolver* [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *DroidEvolver: Self-Evolving Android Malware Detection System* — Ke Xu, Yingjiu Li, Robert H. Deng, Kai Chen, and Jiayun Xu.
2. **Publication Year:** 2019.
3. **Journal / Conference / Repository:** *2019 IEEE European Symposium on Security and Privacy (EuroS&P)*, pp. 47–62 (official IEEE PDF directly inspected).
4. **DOI / Stable URL:** `https://doi.org/10.1109/EuroSP.2019.00014`.
5. **Peer-Reviewed Status:** Peer-reviewed security conference paper.
6. **Dataset Used:** `33,294` benign + `34,722` malicious Android apps (`2011–2016`, `6` years, `p. 1, 8`).
7. **Learning Paradigm:** Online self-evolving multi-model ensemble with **pseudo-labeling** (no oracle labels post-initialization).
8. **Algorithms & Evaluation Protocol:** *(Verified in `pp. 1, 8–9`, §IV, `Table II`, `Figs. 3–5`)* Pool of online linear learners (`PA`, `AROW`, etc.) with `K=500` app buffer and Juvenilization Indicator; achieves `95.27%` F-measure (`2011`, `p. 8` `Table II`) declining `1.06%/yr` over 5 years (`p. 1`).
9. **Limitations Relevant to Our Research:**
   - Demonstrates online incremental malware detection on Android, whereas later drift studies (such as `P10` Chen et al., 2023) highlighted self-poisoning / feedback-loop risks of unsupervised pseudo-labeling without oracle/active-learning queries, motivating our supervised / active-query protocol.

---

### P13 — Rahman, Wright & Coull (2022) [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *On the Limitations of Continual Learning for Malware Classification* — Mohammad Saidur Rahman, Matthew Wright, and Scott E. Coull (`p. 1` order verified).
2. **Publication Year:** 2022.
3. **Journal / Conference / Repository:** *Proceedings of The 1st Conference on Lifelong Learning Agents (CoLLAs 2022)*, PMLR Vol. 199, pp. 564–582 (official PMLR `19`-page PDF directly inspected; preprint `arXiv:2208.06568`).
4. **DOI / Stable URL:** `https://proceedings.mlr.press/v199/rahman22a.html` (`https://arxiv.org/abs/2208.06568`).
5. **Peer-Reviewed Status:** Peer-reviewed ML conference paper.
6. **Dataset Used:** **EMBER 2018** Windows PE dataset (`12` monthly tasks; Domain-IL, Class-IL, Task-IL), **Drebin** Android (`4,525` malware from top `18` families, `2,492` post-variance features, `p. 5`, §3.3), and MNIST reference.
7. **Learning Paradigm:** Episodic Continual Learning benchmarking (11 CL methods across regularization, architectural/distillation, and replay families).
8. **Algorithms & Evaluation Protocol:** *(Verified in `pp. 5, 9–10`, §§3.3, 6)* Evaluates `11` CL methods vs. `None` (`93.0%` EMBER Domain-IL) and `Joint` (`96.4%`); shows regularization methods fail in `Domain-IL` and `iCaRL` lags `Joint` by `>24%` in EMBER `Class-IL`, while `20%` Partial Joint Replay (`PJR`) achieves `95.0%` (`-1.4%` vs. Joint) with `50%` training effort reduction (`p. 9`). *(Corrects earlier search-snippet `"70 pp"` figure.)*
9. **Limitations Relevant to Our Research:**
   - Evaluates **batch task/domain episodes on EMBER static PE features** rather than per-record prequential streaming ensembles or volatile memory dumps; underscores why forgetting/retention must be measured explicitly per earlier task/group rather than inferred from stream-average accuracy alone.

---

### P14 — Yang, Ciptadi, Laziuk, Ahmadzadeh & Wang (2021) — *BODMAS* [**PARTIALLY VERIFIED — Metadata/Abstract Only; Closed IEEE SPW PDF Pending**]
1. **Exact Title & Authors:** *BODMAS: An Open Dataset for Learning based Temporal Analysis of PE Malware* — Limin Yang, Arridhana Ciptadi, Ihar Laziuk, Ali Ahmadzadeh, and Gang Wang *(author name `Ali Ahmadzadeh` confirmed via Crossref DOI record)* .
2. **Publication Year:** 2021.
3. **Journal / Conference / Repository:** *2021 IEEE Security and Privacy Workshops (SPW)* — 4th Deep Learning and Security Workshop (DLS), pp. 78–84 (IEEE).
4. **DOI / Stable URL:** `https://doi.org/10.1109/SPW53761.2021.00020`.
5. **Peer-Reviewed Status:** Peer-reviewed IEEE workshop paper.
6. **Dataset Used:** Introduces **BODMAS**: timestamped Windows PE malware/benign feature vectors and binaries *(`[Metadata/abstract & official dataset release record only; closed IEEE SPW PDF pending for detailed count audit]`)* (`57,293` malware + `77,142` benign, `2,381`-dim EMBER-style feature vectors across `Aug 2019 – Sep 2020`, `581` families).
7. **Learning Paradigm:** Dataset paper enabling authentic chronological temporal drift analysis on Windows PE malware.
8. **Algorithms & Evaluation Protocol:** *(`[Metadata/abstract only; closed IEEE SPW PDF pending]`)* Monthly chronological baseline evaluations (e.g., GBDT / LightGBM / MLP) showing model degradation under real temporal concept drift.
9. **Limitations Relevant to Our Research:**
   - Contains **static PE file features rather than volatile memory dumps**.
   - **Critical strategic role for supervisor discussion:** Whereas CIC-MalMem-2022 lacks real timestamps, BODMAS provides *true monthly timestamps* — making BODMAS the ideal **separate/optional external dataset** if the supervisor requires proof under authentic chronological Windows malware drift rather than constructed regime shifts alone.

---

### P15 — Gomes et al. (2017) — *Adaptive Random Forests* [**FULLY VERIFIED — Original Publisher PDF Inspected**]
1. **Exact Title & Authors:** *Adaptive random forests for evolving data stream classification* — Heitor M. Gomes, Fabrício Enembreck, Talel Abdessalem, Albert Bifet, Jesse Read, Jean Paul Barddal, Bernhard Pfahringer, and Geoff Holmes *(exact Springer `p. 1` order verified)*.
2. **Publication Year:** 2017.
3. **Journal / Conference / Repository:** *Machine Learning*, Vol. 106, Issues 9–10, pp. 1469–1495 (official Springer Bronze OA `27`-page PDF directly inspected).
4. **DOI / Stable URL:** `https://doi.org/10.1007/s10994-017-5642-8`.
5. **Peer-Reviewed Status:** Peer-reviewed flagship machine learning journal article.
6. **Dataset Used:** `10` synthetic (`LED`, `SEA`, `AGR`, `RTG`, `RBF`, `HYPER`) + `5` real non-security streams (`AIRL`, `ELEC`, `COVT`, `GMSC`, `KDD99`) (`p. 17`, `Table 5`).
7. **Learning Paradigm:** Supervised online data stream ensemble classification with embedded drift detection and background tree replacement.
8. **Algorithms & Evaluation Protocol:** *(Verified in `pp. 3, 16–18`, §§3, 6, `Tables 4–6`)* `100` HNBTs (`GP=50`) with per-tree ADWIN warning/drift + background tree replacement; `Table 5` (`p. 17`): overall immediate-setting avg accuracy `85.19%` (`88.13%` real avg vs. `LevBag 87.70%`, `OzaBag 84.99%`).
9. **Limitations Relevant to Our Research:**
   - Domain-agnostic stream mining algorithm: assumes immediate oracle labels for every instance (`100%` labeling), does not include active query budgeting or reservoir experience replay, and was not evaluated on volatile memory forensics or 10-dump repeated malware executions.

---

## 3. Literature Comparison Matrix Across All 9 Dimensions (Task 2)

**Legend:** `Yes` = Explicitly studied/present | `Constructed` = Simulated/non-chronological (artificial task or regime shift, NOT authentic timestamps) | `Unintended` = Implicit learner abstention, not conformal rejection | `Static/Episode` = Episodic/batch updates, not per-record prequential | `Partial` = Monitored/logged without full forgetting evaluation | `No` = Absent.

| ID | Paper (Year) | Memory Malware? | CIC-MalMem-2022? | Online / Streaming? | Continual Learning? | Prequential Eval? | Active Learning? | Experience Replay? | Concept Drift? | Repeated Executions? |
|---|---|---|---|---|---|---|---|---|---|---|
| **P1** | Carrier et al. (2022) | **Yes** | **Yes (Origin)** | No (Future work) | No | No (Static CV/holdout) | No | No | No | **Generated (10 dumps/run)** |
| **P2** | Cassel & Ebrahimi Majd (2024) *(Metadata + summary)* | **Yes** | **Yes (4-class)** | No (70/30 batch) | No | No | No | No | No | Unaddressed |
| **P3** | Muzaffar et al. (*ActDroid*, 2026) *(Author preprint)* | No (Android) | No | **Yes** | Yes (Retrain) | **Yes (+Delayed)** | **Yes (Confidence)** | Seed retrain | **Yes (VT Dates + ADWIN)** | No |
| **P4** | Chin & Corizzo (2024) | **Yes** | **Yes** | Static/Episode | **Yes (1-Class CL)** | No (Task-level ROC) | No | **Yes (Random/Sel.)** | Constructed (k-means) | Unaddressed |
| **P5** | Rahman et al. (*MADAR*, 2025) | No (PE/Android) | No | Static/Episode | **Yes (D/C/T-IL)** | No (Episode-level) | No | **Yes (Dist.-Aware)** | Yes (PE/Android) | No |
| **P6** | Jordaney et al. (*Transcend*, 2017) | No (PE/Android) | No | Sequential eval | No | Partial (Monitored) | No | No | **Yes (Conformal)** | No |
| **P7** | Pendlebury et al. (*TESSERACT*, 2019) | No (Android) | No | Periodic retrain | Periodic | Time-windowed | **Yes (Comparison)** | Cumulative window | **Yes (AUT/Time)** | No |
| **P8** | Yang et al. (*CADE*, 2021) | No (Android/IDS) | No | Streaming OOD | No | Sequential OOD | No | No | **Yes (OOD + Explain)** | No |
| **P9** | Hossain & Islam (2024) | **Yes** | **Yes (Bin/Multi)** | No (Batch CV) | No | No | No | No | No | Unaddressed |
| **P10** | Chen, Ding & Wagner (2023) | No (Android) | No | Episode stream | **Yes (Contrastive)** | Time-windowed | **Yes (HCL+Uncert.)** | **Yes (Cold-start/Rehearsal)** | **Yes (7-yr Chron.)** | No |
| **P11** | Barbero et al. (*TRANSCENDENT*, 2022) *(AAM)* | No (PE/Android) | No | Sequential eval | No | Sequential reject | Rejection option | No | **Yes (Conformal Reject)** | No |
| **P12** | Xu et al. (*DroidEvolver*, 2019) | No (Android) | No | **Yes (Self-evolve)** | Yes (Online pool) | Sequential | No (Pseudo-label) | No | **Yes (Aging JI)** | No |
| **P13** | Rahman, Wright & Coull (2022) | No (PE/EMBER) | No | Static/Episode | **Yes (11 CL)** | No (Episode-level) | No | **Yes (20% PJR)** | Yes (12-mo EMBER) | No |
| **P14** | Yang et al. (*BODMAS*, 2021) *(Metadata only)* | No (Static PE) | No | Periodic/Batch | No | Time-windowed | No | No | **Yes (14-mo Chron.)** | No |
| **P15** | Gomes et al. (*ARF*, 2017) | No (General) | No | **Yes** | Adaptive trees | **Yes** | No | No | **Yes (Per-tree ADWIN)** | No |
| **C1** | Ceschin et al. (2023) *(Author preprint)* | No (Android) | No | **Yes** | Tree replacement | **Yes** | No | No | **Yes (VT + ADWIN)** | No |
| **C2** | Ba’abbad & Batarfi (2023) | No (Win. Ransomware) | No | **Yes (MOA EFDT)** | Incremental trees | **Yes (Delayed blk)** | No | No | Partial (Stream order) | No |
| **C3** | Ceschin et al. (2018) *(Metadata only)* | No (Win. PE) | No | Periodic/Stream | Periodic retrain | Time-windowed | No | No | **Yes (Temporal PE)** | No |
| **C4** | Naeem et al. (2023) *(Metadata only)* | **Yes** | **Yes** | No (Static stack) | No | No | No | No | No | Unaddressed |
| **C5** | Guerra-Manzanares & Bahsi (2023) *(Metadata only)* | No (Android) | No | Stream/Batch *(PDF pending)* | Periodic/Update | Temporal | **Yes (AL)** | No | **Yes** | No |
| **C6** | Park et al. (*MalCL*, 2025) | No (PE/Android) | No | Static/Episode | **Yes (Class-IL)** | No (Episode-level) | No | **Yes (GAN Replay)** | Yes (EMBER/AZ) | No |
| **C7** | Minnei et al. (2026) *(Non-peer-reviewed preprint)* | No (PE/Android) | No | Periodic stream | Periodic retrain | Time-windowed | **Yes (BADGE+SSL)** | **Yes** | **Yes (Chron.)** | No |
| **S-A** | Bifet & Gavaldà (2007) *(Author preprint)* | No (General) | No | **Yes (Method)** | Window resize | **Yes** | No | No | **Yes (ADWIN2)** | No |
| **S-B** | Gomes et al. (*CapyMOA*, 2025) *(Non-peer-reviewed preprint)* | No (Library) | No | **Yes (Platform)** | **Yes (OCL API)** | **Yes** | Framework | Framework | Framework | No |
| **★** | **Our Verified Study (2026)** | **Yes** | **Yes** | **Yes (Per-record)** | Partial (Online + Replay*) | **Yes (Strict)** | **Partial / Preliminary** *(1-seed unc. vs 5-seed rand on Baseline_29; cross-regime pending)* | **Partial (Reservoir 500; retention untested)** | **Constructed only** (E4 + RegimeShift A/B; no true time) | **Explicitly Audited & Isolated (E3a/E3b/E4/S1)** |

*\*Note on Our Study:* Unverified legacy `run_nn*.py` and `run_pso_optimization.py` components are excluded from verified claims pending audit/scope approval.

---

## 4. Additional Directly Competing Studies Identified (Targeted 6-Axis Search)

A supplemental targeted primary-source search across online learning with memory-forensic features, streaming Windows memory snapshots, active learning in digital forensics, prequential malware detection outside Android, incremental Volatility-feature learning, and continual learning with repeated memory observations surfaced **7 additional competing studies (`C1–C7`)**: **2 original publisher PDFs inspected** (`C2`, `C6`, peer-reviewed `FULLY VERIFIED`), **1 author preprint inspected — exact cited non-peer-reviewed preprint** (`C7`, `arXiv:2603.28396`, `FULLY VERIFIED (Preprint)`), **1 author preprint inspected with final publisher PDF pending** (`C1`, `arXiv:2205.12311v3`, `PARTIALLY VERIFIED`), and **3 metadata/abstract-only closed-access works** (`C3, C4, C5`, `PARTIALLY VERIFIED`, `A–C=Yes, D–E=No`). See [Stage_1_Original_Full_Text_Verification_Report.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1_Original_Full_Text_Verification_Report.md) for page-level evidence.

| ID | Citation (Year) | Venue / Repository & DOI / URL | Pub. & Inspection Status | Dataset Used | Methodology & Relevance to Our Work |
|---|---|---|---|---|---|
| **C1** | Ceschin, Botacin, Gomes, Pinagé, Oliveira & Grégio (2023 [online 2022]) — *Fast & Furious: On the modelling of malware detection as an evolving data stream* | *Expert Systems with Applications* (Elsevier), Vol. 212, Art. 118590. DOI `10.1016/j.eswa.2022.118590` (`arXiv:2205.12311v3`) | Peer-reviewed Journal *(Author Preprint Inspected; Elsevier PDF pending)* | DREBIN (`~130K` apps) & AndroZoo (`~285K` apps) with VT timestamps (`pp. 16–17`, `Table 3` `89.6%` ARF+ADWIN) | Direct prequential data-stream & concept-drift precedent modeling malware as evolving streams (co-authored with CapyMOA/ARF lead H. M. Gomes); targets Android static features rather than volatile memory dumps. |
| **C2** | Ba’abbad & Batarfi (2023) — *Proactive Ransomware Detection Using Extremely Fast Decision Tree (EFDT) Algorithm: A Case Study* | *Computers* (MDPI), 12(6), Art. 121. DOI `10.3390/computers12060121` | Peer-reviewed Journal *(Original Publisher PDF Inspected)* | RISS Windows Ransomware Dataset (`942` goodware, `582` ransomware, `11` families, `16,830` features) | **Direct non-Android prequential MOA precedent:** Applies MOA `EvaluatePrequentialDelayed` to Windows ransomware (`Table 2`, p. 10: `99.41%` for both `EFDT` and `VFDT`, `66 ms` vs `68 ms` avg latency); static/API ransomware features rather than volatile memory dumps or active-learning budget comparisons. |
| **C3** | Ceschin, Pinagé, Castilho, Menotti, Oliveira & Grégio (2018) — *The Need for Speed: An Analysis of Brazilian Malware Classifiers* | *IEEE Security & Privacy*, 16(6):31–41. DOI `10.1109/MSEC.2018.2875369` | Peer-reviewed Magazine/Journal *(Metadata/Abstract Only; closed IEEE PDF pending)* | Temporal Brazilian Windows PE malware corpus *(`[closed IEEE PDF pending for exact counts]`)* | Early landmark showing real-world temporal concept drift degrades Windows PE malware detectors over time; motivates online/periodic adaptation outside Android without covering volatile memory or AL. |
| **C4** | Naeem, Dong, Falana & Ullah (2023) — *Development of a deep stacked ensemble with process based volatile memory forensics for platform independent malware detection and classification* | *Expert Systems with Applications* (Elsevier), Vol. 223, Art. 119952. DOI `10.1016/j.eswa.2023.119952` | Peer-reviewed Journal *(Metadata/Abstract Only; closed Elsevier PDF pending)* | Dumpware10, **CIC-MalMem-2022**, Android *(`[counts reported in abstract/index; closed Elsevier PDF pending]`)* | Direct **CIC-MalMem-2022** volatile-memory competitor using a deep stacked ensemble; purely offline/static batch pipeline without prequential streaming, active learning, or repeated 10-dump sensitivity checks. |
| **C5** | Guerra-Manzanares & Bahsi (2023) — *On the Application of Active Learning to Handle Data Evolution in Android Malware Detection* | *Digital Forensics and Cyber Crime (EAI ICDF2C 2022)*, Springer LNICST Vol. 508, pp. 256–273. DOI `10.1007/978-3-031-36574-4_15` | Peer-reviewed Conf. Chapter *(Metadata/Abstract Only; closed Springer PDF pending)* | Longitudinal Android malware *(`[closed Springer PDF pending for exact counts & protocol]`)* | Active learning for concept drift published specifically in a **digital forensics** venue; focuses on Android evolution rather than Windows volatile memory snapshots. |
| **C6** | Park, Ji, Park, Rahman & Oh (2025) — *MalCL: Leveraging GAN-Based Generative Replay to Combat Catastrophic Forgetting in Malware Classification* | *Proc. AAAI Conf. on Artif. Intell. (AAAI-25)*; OJS `32047` (`arXiv:2501.01110`) | Peer-reviewed Conf. *(Original AAAI OJS Publisher PDF Inspected)* | EMBER 2018 (`337,035` Windows PE, `100` families) & AZ-Class (`285,582` Android) | GAN-based generative replay for continual Windows PE and Android malware classification (`Table 1`, p. 6: `54.5%` EMBER mean acc, rounded to `55%` in abstract); episodic neural CL without per-record stream ensembles, memory forensics, or active label budgeting. |
| **C7** | Minnei, Manca, Piras, Sotgiu, Pintor, Ghiani, Maiorca, Giacinto & Biggio (2026) — *Label-efficient Training Updates for Malware Detection over Time* | `arXiv:2603.28396`, DOI `10.48550/arXiv.2603.28396` (submitted to IEEE TIFS) | **PREPRINT (Non-peer-reviewed; Author Preprint Inspected)** | Temporal Windows PE (`EMBER`) & Android (`ELSA`) datasets | **Critical competing Windows AL study (preprint):** Combines model-agnostic Active Learning (`BADGE`) + Semi-Supervised Learning to cut annotation costs up to `90%` under temporal drift (`1%–2%` AL + `20%` pseudo-labels, p. 7); operates on static Windows PE/Android features with periodic updates rather than volatile memory snapshots or CapyMOA prequential streams. |

---

## 5. Synthesis: What Is Already Studied vs. Insufficiently Investigated

### 5.1 What Has Already Been Studied (Must Not Be Claimed as Novel)
1. **High-accuracy static classification on CIC-MalMem-2022:** `P1` Carrier et al. (2022), `P2` Cassel & Ebrahimi Majd (2024; *team summary / closed IEEE PDF*), `P9` Hossain & Islam (2024), and `C4` Naeem et al. (2023; *metadata/abstract only*) already established `87.1%` (4-class) to `>99%` (binary) performance using static batch ensembles, deep stacking, feature selection, and resampling *(note: full-text audit of `P9` observed `StandardScaler`, `SMOTE` to `117,192` rows, and `SelectKBest` executed prior to `train_test_split`, meaning its `100.00%` / `99.96%` 4-class SMOTE scores cannot serve as a leakage-free multi-class benchmark comparable to train-only splits, without implying the entire paper is invalid)*.
2. **Continual learning and experience replay on CIC-MalMem-2022:** `P4` Chin & Corizzo (2024) already evaluated random and selective experience replay across k-means-constructed task boundaries on CIC-MalMem-2022 (in a *one-class semi-supervised* setup, not per-record supervised online streaming).
3. **Online active learning, prequential MOA trees, and ADWIN for Windows & Android malware:** `C2` Ba’abbad & Batarfi (2023) evaluated MOA EFDT/Hoeffding Trees on Windows ransomware; `C1` Ceschin et al. (2023) evaluated evolving stream learners on Android; `P3` Muzaffar et al. (*ActDroid*, 2026), `P10` Chen et al. (2023), `C5` Guerra-Manzanares & Bahsi (2023), and preprint `C7` Minnei et al. (2026) already demonstrated uncertainty-based active learning under concept drift on Windows PE and Android corpora.
4. **Conformal abstention, temporal evaluation rigor, and continual-replay limits:** `P6` Jordaney et al. (2017), `P7` Pendlebury et al. (2019), `C3` Ceschin et al. (2018), `P11` Barbero et al. (2022), `P13`/`P5` Rahman et al. (2022, 2025), and `C6` Park et al. (2025) formalized spatial/temporal evaluation biases, AUT, reject-option abstention, and experience/generative replay on PE/Android corpora (`P14` *BODMAS*, `P15` *ARF*, `S-A` *ADWIN*, `S-B` *CapyMOA*).

### 5.2 What Remains Insufficiently Investigated (Verified Literature & Methodological Gaps)
1. **Central Contribution — Among the studies identified and reviewed, none systematically audits CIC-MalMem-2022's structural dataset hazards under a strict per-record prequential streaming protocol:** Specifically, prior work does not isolate how `10` repeated dumps per malware execution (`-1.raw`..`-10.raw`) under short-horizon single-dump subsampling (`E3a`, `N=995` vs. length-matched `10×` control `E3a_LengthMatched_10x`, `N=1,000`), one-dump-per-execution with the full benign pool (`E3b`, `N=4,942`, constructed `11.27%` ratio), contiguous 10-dump execution blocks (`E4`, `N=9,955` with 558-slot benign interleaving — malware-only execution grouping), `svcscan` dominance/redundancy (`E1/E2/E5`), and `7` cross-split shared binary hashes (`S1`) alter incremental learners (`HT`, `ARF`, `OB`, `LB`).
2. **Complementary Contribution (Preliminary Evidence) — Among the studies identified and reviewed on CIC-MalMem-2022, none evaluates abstention-decoupled per-record Active Learning against matched-budget random baselines:** Existing CIC-MalMem-2022 literature runs either static batch training or offline 20%-budget `modAL` experiments, leaving unexamined the CapyMOA `HoeffdingTree` (`NBA`) silent-abstention failure (`31.1%–48.8%` `None` predictions) that conflates Gaussian underflow with predictive uncertainty. However, our current AL evidence remains preliminary: uncertainty AL is single-seed (`stream_seed=42`) on `Baseline_29` (`raw`) only (`ARF-15`: `200`/`335` actual queries, `20` skipped abstentions; `OB-15`: `62` actual queries, `66` skipped abstentions; `HT NBA`: `9,905` skipped abstentions) compared against 5-seed random AL and warm-up-only (`50`) baselines, with cross-regime AL (`E2`, `E3a/b`, `E4`) and 5-seed uncertainty AL not yet completed. **Current results do not establish statistically reliable superiority of uncertainty AL over random AL.**
3. **Earlier-group retention in *supervised binary per-record memory streams* remains unquantified:** `P4` Chin & Corizzo (2024) tested *one-class unsupervised anomaly detectors* across batch k-means tasks, while our own verified replay runs measure runtime overhead (**`10.0%–17.6%` median throughput reduction**, **`+11.1%` to `+21.3%` median latency increase**) and aggregate accuracy without yet measuring per-category backward transfer / forgetting separately.
4. **Authentic chronological drift on volatile memory dumps remains unanswerable with CIC-MalMem-2022:** Because CIC-MalMem-2022 lacks real collection timestamps (unlike static Windows PE benchmarks such as `P14` *BODMAS*), stream evaluations on CIC-MalMem-2022 can only validly measure *constructed regime shifts*, *within-execution dump progression (`E4`)*, and *single-dump unseen-execution generalization (`E3a/E3b`)* — never real-world chronological malware evolution.
