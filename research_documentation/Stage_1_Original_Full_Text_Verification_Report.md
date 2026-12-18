# Stage 1 Original Full-Text Literature Verification Report

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Verification Date:** 2026-12-18  
**Scope:** Independent verification of original full-text publications against publisher/proceedings/author PDFs for Core Papers `P2–P15` (`14` papers; alongside Stage 1B-audited `P1`), Competing Studies `C1–C7` (`7` papers), Supporting References `S-A` & `S-B` (`2` papers), and investigation of legacy citation `T. Mosli et al., IEEE TIFS 2022`.  
**Constraint Compliance:** No source code, datasets, or experimental outputs (`outputs/verified_v2/`, `outputs/phase2b/`, `outputs/sensitivity_study/`) were modified; no experiments were executed; Phase 3 has not started; no paywalls or TLS/certificate checks were bypassed.

---

## 1. Executive Summary

Using publicly open-access publisher/proceedings links (MDPI Gold OA, PMLR, USENIX Security, SpringerOpen/SpringerLink, IEEE EuroS&P Bronze OA, AAAI OJS), institutional repositories (King's Research Portal, UPC), and `arXiv`, **18 additional full-text PDFs** were downloaded to scratch (`scratch/papers/`) and converted to page-numbered text for direct inspection—bringing total directly inspected original documents (including `P1` from Stage 1B) to **`19` of `24` corpus items** (`13` original publisher PDFs + `2` exact-cited non-peer-reviewed `arXiv` preprints + `1` author-accepted manuscript + `3` author preprints/manuscripts for peer-reviewed works). Crossref and OpenAlex registries were queried for all DOIs and for `T. Mosli et al.`.

### Verification Totals (`24` Corpus Works + `2` Legacy Citation Audits)
- **FULLY VERIFIED (`A–E = Yes`): `15` of `24`** (`11` Core [`P1, P4, P5, P6, P7, P8, P9, P10, P12, P13, P15`] + `2` Competing [`C2, C6`] + `2` exact-cited `arXiv` preprints [`C7, S-B`]).
  - **Original publisher PDF inspected (`13` peer-reviewed works):** `P1, P4, P5, P6, P7, P8, P9, P10, P12, P13, P15, C2, C6`.
  - **Author preprint inspected — exact cited non-peer-reviewed preprint (`2` preprints):** `C7` Minnei et al. (2026, `arXiv:2603.28396`, submitted to IEEE TIFS) and `S-B` Gomes et al. (2025, `arXiv:2502.07432v2`, *CapyMOA*).
- **PARTIALLY VERIFIED: `9` of `24`** *(none promoted to Fully Verified without official publisher full-text PDFs)*:
  - **Author-accepted manuscript inspected (`1` peer-reviewed work, `A–C=Yes, D–E=Partial`):** `P11` *TRANSCENDENT* (KCL Pure AAM; final IEEE S&P publisher-version comparison pending).
  - **Author preprint / manuscript inspected (`3` peer-reviewed works, `A–C=Yes, D–E=Partial`):** `P3` *ActDroid* (`arXiv:2401.16982v1`; final Elsevier publisher PDF pending), `C1` *Fast & Furious* (`arXiv:2205.12311v3`; final Elsevier ESWA publisher PDF pending), and `S-A` *ADWIN* (`adwin06.pdf`; final SIAM SDM publisher PDF pending).
  - **Metadata/abstract only (`5` closed-access peer-reviewed works, `A–C=Yes, D=No`):** `P2` Cassel & Ebrahimi Majd (2024; closed IEEE PDF; internal team summary `research_phase1.pdf` checked), `P14` *BODMAS* (2021; closed IEEE PDF; GitHub 404; Illinois TLS mismatch), `C3` Ceschin et al. (2018; closed IEEE PDF), `C4` Naeem et al. (2023; closed Elsevier PDF), and `C5` Guerra-Manzanares & Bahsi (2023; closed Springer PDF).
- **UNVERIFIED / MISATTRIBUTED LEGACY CITATIONS (`0` unverified inside the `24`-work corpus; `2` resolved legacy bibliography defects):**
  - `T. Mosli et al., IEEE TIFS 2022` (legacy Ref `[7]`) returns **`0` matching records in IEEE TIFS**; real prior paper is **Rayan Mosli, Rui Li, Bo Yuan & Yin Pan (2016)**, *IEEE HST*, DOI `10.1109/THS.2016.7568881`.
  - `Y. He et al., JMLR 25 (2024)` (legacy Ref `[6]`) was already flagged as misattributed; verified primary CapyMOA preprint is `Gomes et al. (2025)`, `arXiv:2502.07432v2`.

### Headline Findings Directly Impacting Our Paper
1. **Observed Preprocessing Order & Leakage Risk in Hossain & Islam (2024, `P9`):** Direct inspection of the Springer *Cybersecurity* PDF (`pp. 6–8, 12–18`) establishes the **observed preprocessing order**: `StandardScaler`, `SMOTE` (`4 × 29,298 = 117,192` rows → `29,298` test rows at `25%`, `p. 15`), and `SelectKBest` feature selection were executed prior to `train_test_split`, alongside an internal `75/25` (`p. 12`) vs. `"20%"` (`p. 18`) split contradiction and an impossible `FPR = 1.0000` print error next to `ACC = 1.0000` (`Table 4`, `p. 14`). **Methodological implication:** synthetic SMOTE neighbors and global selection statistics span train and test folds, so their `100.00%` / `99.96%` 4-class SMOTE figures cannot serve as a leakage-free multi-class benchmark directly comparable to train-only `P2` (`Cassel 2024`) or family-disjoint streaming — without claiming the entire `P9` paper is invalid.
2. **Author List & Page Corrections in `P13`, `P15`, `P5`:** CoLLAs 2022 PDF (`P13`) confirms **all 3 authors** (`Mohammad Saidur Rahman, Matthew Wright, Scott E. Coull`); Springer *Machine Learning* PDF (`P15`) corrects the author ordering to `Gomes, Enembreck, Abdessalem, Bifet, Read, Barddal, Pfahringer, Holmes`; *MADAR* (`P5`) shows PMLR PDF self-pagination `299:1–26` (vs. proceedings metadata `265–291`) and `MADARθ-U` reaches **`86.2 ± 0.2%`** (`Table 4`, `p. 18`), slightly higher than the previously cited `85.8%` (`MADAR-U`).
3. **Research Gap Reinforced by Direct Inspection:** `Chin & Corizzo (2024, P4)` (`pp. 7–13, Table 3`) strictly perform **task-incremental episodic one-class anomaly detection** (`7` detectors, k-means concepts `A/C`, Continual ROC-AUC / BWT / FWT) with **no** supervised binary prequential prediction, active learning, or execution-repetition / `svcscan` sensitivity checks. Our core gap remains valid under qualified phrasing (*"Among the studies identified and reviewed…"*).

---

## 2. Complete A–E Verification Table

**Rubric Key:** **A:** Bibliographic metadata verified (Crossref/OpenAlex/publisher); **B:** Official publisher/proceedings record checked; **C:** Abstract & methodology checked; **D:** Original full-text publication directly inspected (`Partial` = author preprint/accepted manuscript inspected instead of closed publisher PDF); **E:** Relevant experimental protocol & numerical claims checked against inspected PDF (`Partial` = checked against author manuscript or internal summary only).

| ID | Short Citation (Year) | Pub. Type & Peer Review | A | B | C | D | E | Final Verification Status |
|---|---|---|---|---|---|---|---|---|
| **P1** | Carrier et al. (2022) | Peer-reviewed Conf. (ICISSP) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** *(Stage 1B PDF)* |
| **P2** | Cassel & Ebrahimi Majd (2024) | Peer-reviewed Conf. (IEEE ICNC) | Yes | Yes | Yes | **No** | Partial *(team summary)* | **PARTIALLY VERIFIED** *(Closed IEEE PDF)* |
| **P3** | Muzaffar et al. (*ActDroid*, 2026) | Peer-reviewed Journal (*Comp. & Sec.*) | Yes | Yes | Yes | **Partial** *(arXiv preprint)* | **Partial** *(arXiv preprint)* | **PARTIALLY VERIFIED** *(Elsevier PDF paywalled)* |
| **P4** | Chin & Corizzo (2024) | Peer-reviewed Journal (*MDPI MAKE*) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P5** | Rahman et al. (*MADAR*, 2025) | Peer-reviewed Conf. (CAMLIS / PMLR) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P6** | Jordaney et al. (*Transcend*, 2017) | Peer-reviewed Conf. (USENIX Sec '17) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P7** | Pendlebury et al. (*TESSERACT*, 2019) | Peer-reviewed Conf. (USENIX Sec '19) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P8** | Yang et al. (*CADE*, 2021) | Peer-reviewed Conf. (USENIX Sec '21) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P9** | Hossain & Islam (2024) | Peer-reviewed Journal (*Cybersecurity*) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P10** | Chen, Ding & Wagner (2023) | Peer-reviewed Conf. (USENIX Sec '23) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P11** | Barbero et al. (*TRANSCENDENT*, 2022) | Peer-reviewed Conf. (IEEE S&P '22) | Yes | Yes | Yes | **Partial** *(KCL AAM)* | **Partial** *(KCL AAM)* | **PARTIALLY VERIFIED** *(IEEE PDF closed)* |
| **P12** | Xu et al. (*DroidEvolver*, 2019) | Peer-reviewed Conf. (IEEE EuroS&P) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P13** | Rahman, Wright & Coull (2022) | Peer-reviewed Conf. (CoLLAs / PMLR) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **P14** | Yang et al. (*BODMAS*, 2021) | Peer-reviewed Workshop (IEEE SPW) | Yes | Yes | Yes | **No** | **No** | **PARTIALLY VERIFIED** *(IEEE closed; TLS fail)* |
| **P15** | Gomes et al. (*ARF*, 2017) | Peer-reviewed Journal (*Mach. Learn.*) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **C1** | Ceschin et al. (*Fast & Furious*, 2023) | Peer-reviewed Journal (*ESWA*) | Yes | Yes | Yes | **Partial** *(arXiv v3)* | **Partial** *(arXiv v3)* | **PARTIALLY VERIFIED** *(Elsevier PDF closed)* |
| **C2** | Ba’abbad & Batarfi (2023) | Peer-reviewed Journal (*MDPI Computers*) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **C3** | Ceschin et al. (2018) | Peer-reviewed Mag./J. (*IEEE S&P*) | Yes | Yes | Yes | **No** | **No** | **PARTIALLY VERIFIED** *(Closed IEEE PDF)* |
| **C4** | Naeem et al. (2023) | Peer-reviewed Journal (*ESWA*) | Yes | Yes | Yes | **No** | **No** | **PARTIALLY VERIFIED** *(Closed Elsevier PDF)* |
| **C5** | Guerra-Manzanares & Bahsi (2023) | Peer-reviewed Conf. (EAI ICDF2C) | Yes | Yes | Yes | **No** | **No** | **PARTIALLY VERIFIED** *(Closed Springer PDF)* |
| **C6** | Park et al. (*MalCL*, 2025) | Peer-reviewed Conf. (AAAI-25) | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED** |
| **C7** | Minnei et al. (2026) | **PREPRINT (`arXiv:2603.28396`)** | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED (Preprint)** |
| **S-A** | Bifet & Gavaldà (2007) | Peer-reviewed Conf. (SIAM SDM) | Yes | Yes | Yes | **Partial** *(author ms.)* | **Partial** *(author ms.)* | **PARTIALLY VERIFIED** *(SIAM PDF closed)* |
| **S-B** | Gomes et al. (2025) — *CapyMOA* | **PREPRINT (`arXiv:2502.07432v2`)** | Yes | Yes | Yes | **Yes** | **Yes** | **FULLY VERIFIED (Preprint)** |
| **Leg.** | *"T. Mosli et al., IEEE TIFS 2022"* | Misattributed citation in legacy PDF | N/A | Checked | N/A | N/A | N/A | **UNVERIFIED / NON-EXISTENT AS CITED** |

---

## 3. Original Publication Links and DOI/arXiv Identifiers

| ID | Exact Official DOI / Identifier | Official Publication URL | Downloaded Full-Text Source URL |
|---|---|---|---|
| **P1** | `10.5220/0010908200003120` | `https://doi.org/10.5220/0010908200003120` | SCITEPRESS PDF (audited in Stage 1B) |
| **P2** | `10.1109/ICNC59896.2024.10555986` | `https://doi.org/10.1109/ICNC59896.2024.10555986` | Closed (OpenAlex `is_oa: false`) |
| **P3** | `10.1016/j.cose.2025.104724` / `arXiv:2401.16982v1` | `https://doi.org/10.1016/j.cose.2025.104724` | `https://arxiv.org/pdf/2401.16982` |
| **P4** | `10.3390/make6040135` | `https://www.mdpi.com/2504-4990/6/4/135` | `https://mdpi-res.com/d_attachment/make/make-06-00135/article_deploy/make-06-00135.pdf` |
| **P5** | `PMLR Vol. 299` / `arXiv:2502.05760` | `https://proceedings.mlr.press/v299/rahman25a.html` | `https://raw.githubusercontent.com/mlresearch/v299/main/assets/rahman25a/rahman25a.pdf` |
| **P6** | `ISBN 978-1-931971-40-9` (USENIX '17) | `https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/jordaney` | `https://www.usenix.org/system/files/conference/usenixsecurity17/sec17-jordaney.pdf` |
| **P7** | USENIX Security '19 (`pp. 729–746`) | `https://www.usenix.org/conference/usenixsecurity19/presentation/pendlebury` | `https://files.usenix.org/s3fs-public/cdn/sec19-pendlebury.pdf` |
| **P8** | `ISBN 978-1-939133-24-3` (USENIX '21) | `https://www.usenix.org/conference/usenixsecurity21/presentation/yang-limin` | `https://www.usenix.org/system/files/sec21-yang-limin.pdf` |
| **P9** | `10.1186/s42400-024-00205-z` | `https://cybersecurity.springeropen.com/articles/10.1186/s42400-024-00205-z` | `https://link.springer.com/content/pdf/10.1186/s42400-024-00205-z.pdf` |
| **P10** | `ISBN 978-1-939133-37-3` (USENIX '23) | `https://www.usenix.org/conference/usenixsecurity23/presentation/chen-yizheng` | `https://www.usenix.org/system/files/usenixsecurity23-chen-yizheng.pdf` |
| **P11** | `10.1109/SP46214.2022.9833659` | `https://doi.org/10.1109/SP46214.2022.9833659` | `https://kclpure.kcl.ac.uk/ws/files/391218412/transcend_ext.pdf` (Author Accepted Ms.) |
| **P12** | `10.1109/EuroSP.2019.00014` | `https://doi.org/10.1109/EuroSP.2019.00014` | `https://ieeexplore.ieee.org/ielx7/8790377/8806708/08806731.pdf` |
| **P13** | `PMLR Vol. 199` / `arXiv:2208.06568` | `https://proceedings.mlr.press/v199/rahman22a.html` | `https://proceedings.mlr.press/v199/rahman22a/rahman22a.pdf` |
| **P14** | `10.1109/SPW53761.2021.00020` | `https://doi.org/10.1109/SPW53761.2021.00020` | Closed (`whyisyoung.github.io` 404; Illinois TLS mismatch) |
| **P15** | `10.1007/s10994-017-5642-8` | `https://doi.org/10.1007/s10994-017-5642-8` | `https://link.springer.com/content/pdf/10.1007/s10994-017-5642-8.pdf` |
| **C1** | `10.1016/j.eswa.2022.118590` / `arXiv:2205.12311v3` | `https://doi.org/10.1016/j.eswa.2022.118590` | `https://arxiv.org/pdf/2205.12311` |
| **C2** | `10.3390/computers12060121` | `https://www.mdpi.com/2073-431X/12/6/121` | `https://mdpi-res.com/d_attachment/computers/computers-12-00121/article_deploy/computers-12-00121.pdf` |
| **C3** | `10.1109/MSEC.2018.2875369` | `https://doi.org/10.1109/MSEC.2018.2875369` | Closed (OpenAlex `is_oa: false`) |
| **C4** | `10.1016/j.eswa.2023.119952` | `https://doi.org/10.1016/j.eswa.2023.119952` | Closed (OpenAlex `is_oa: false`) |
| **C5** | `10.1007/978-3-031-36574-4_15` | `https://doi.org/10.1007/978-3-031-36574-4_15` | Closed (OpenAlex `is_oa: false`) |
| **C6** | `ojs.aaai.org/index.php/AAAI/article/view/32047` (`10.48550/arXiv.2501.01110`) | `https://ojs.aaai.org/index.php/AAAI/article/view/32047` | `https://ojs.aaai.org/index.php/AAAI/article/download/32047/34202` |
| **C7** | `10.48550/arXiv.2603.28396` | `https://arxiv.org/abs/2603.28396` | `https://arxiv.org/pdf/2603.28396` |
| **S-A** | `10.1137/1.9781611972771.42` | `https://doi.org/10.1137/1.9781611972771.42` | `https://www.cs.upc.edu/~gavalda/papers/adwin06.pdf` (Author Ms.) |
| **S-B** | `arXiv:2502.07432v2` | `https://arxiv.org/abs/2502.07432` | `https://arxiv.org/pdf/2502.07432` |

---

## 4. Full-Text Availability Status Summary

- **Original Publisher PDF Inspected (`13` peer-reviewed):** `P1` (`12` pp.), `P4` (`26` pp.), `P5` (`26` pp.), `P6` (`20` pp.), `P7` (`19` pp.), `P8` (`19` pp.), `P9` (`23` pp.), `P10` (`19` pp.), `P12` (`16` pp.), `P13` (`19` pp.), `P15` (`27` pp.), `C2` (`16` pp.), `C6` (`9` pp.).
- **Author Preprint Inspected — Exact Cited Non-Peer-Reviewed Preprint (`2`):** `C7` (`10` pp., `arXiv:2603.28396`), `S-B` (`6` pp., `arXiv:2502.07432v2`).
- **Author-Accepted Manuscript Inspected (`1`, final publisher version pending):** `P11` (`20` pp. KCL Pure AAM).
- **Author Preprint / Manuscript Inspected (`3`, final publisher version pending):** `P3` (`32` pp. `arXiv:2401.16982v1`), `C1` (`36` pp. `arXiv:2205.12311v3`), `S-A` (`17` pp. UPC Oct 2006 manuscript `adwin06.pdf`).
- **Metadata/Abstract Only (`5`, closed-access):** `P2` *(internal team summary only)*, `P14`, `C3`, `C4`, `C5`.

---

## 5. Page, Section, and Table References for Verified Claims

Every page number below (`p. k`) cites the actual PDF page index of the locally inspected file in `scratch/papers/extracted/` (alongside printed journal pagination where different).

- **P4 — Chin & Corizzo (2024, MDPI *MAKE*, `26` pp., printed `pp. 2829–2854`):**
  - *Authors & Venue (`p. 1`):* Matthew Chin, Roberto Corizzo (American Univ.), *Mach. Learn. Knowl. Extr.* 2024, 6.
  - *Tasks & Replay Protocol (`pp. 7–8`, §3.2, Fig. 1, Alg. 1):* Benign-only training concepts paired via k-means (`Scenario A`: closest pairing; `Scenario C`: random pairing) — **constructed tasks, no timestamps**.
  - *Datasets (`p. 9`, §4.1):* `CIC-MalMem-2022` (`58,596` rows: `29,298` benign, `29,298` malware), `CIC-Evasive-PDFMal2022` (`10,025`), `CIC-AndMal-2017` (`10,854`).
  - *Models & Metrics (`pp. 9–12`, §§4.2–4.4, Eqs. 4–6):* `7` one-class detectors (`LOF, IF, OCSVM, COPOD, HBOS, ABOD, AE`), Continual `ROC-AUC`, `BWT`, `FWT` comparing `Naive`, `Cumulative`, `ER (Random)`, `ER (Selective)` at `0.15` (`15%`) replay budget.
  - *Key Results (`pp. 13–14`, §4.5, `Table 3`):* On `CIC-MalMem-2022` Scenario A (`Table 3`), `LOF` rises from `0.621` (`Naive`) → `0.659` (`ER Random`) / `0.662` (`ER Selective`; `Cumulative = 0.783`); Scenario C `0.586` → `0.648` / `0.654`; `IF` Scenario A remains `0.511` (`ER Random`) vs. `0.511` (`Naive`). At least one ER variant matches/exceeds Naive in `34 of 42` settings across all `3` datasets (`p. 14`).

- **P5 — Rahman, Coull, Yu & Wright (2025, *MADAR*, CAMLIS PMLR `299:1–26` [proceedings `265–291`]):**
  - *Authors (`p. 1`):* Mohammad Saidur Rahman, Scott Coull, Qi Yu, Matthew Wright.
  - *Datasets (`p. 10–11`, §5, `Table 1`, `p. 17` §7.1):* `EMBER 2018` (`12` monthly tasks Jan–Dec 2018; `2,899` families identified; goodware/malware monthly breakdown in `Table 1`) and `AndroZoo (AZ)` (`9` yearly tasks `2008–2016` for Domain-IL, `20` tasks for Task-IL).
  - *Key Results (`p. 18`, `Table 4` EMBER Class-IL; `p. 17`, `Table 3` AZ Domain-IL; `p. 22`, `Table 7` AZ Task-IL):* At `20K` replay budget on EMBER Class-IL (`Table 4`, `p. 18`), `MADARθ-U` reaches **`86.2 ± 0.2%`** and `MADAR-U` **`85.8 ± 0.3%`**, vs. `Joint = 86.5 ± 0.4%`, `None = 26.5 ± 0.2%`, and strongest prior baseline `iCaRL = 66.8 ± 1.1%` (`TAMiL = 38.8 ± 0.2%`, `ER = 28.2 ± 0.1%`, `MalCL = 54.5 ± 0.3%` at `10K` budget in Table 4).

- **P6 — Jordaney et al. (2017, *Transcend*, USENIX Security '17, `20` pp.):**
  - *Authors & Venue (`p. 1`):* R. Jordaney, K. Sharad, S. K. Dash, Z. Wang, D. Papini, I. Nouretdinov, L. Cavallaro.
  - *Datasets (`p. 9–10`, §4, `Tables 1–2`):* Binary Android (`Drebin`: `123,435` benign / `5,560` malware; fused with `Marvin`: `9,592` benign / `9,179` malware for drift test) + Windows binary multiclass case study (`Table 2`).
  - *Method & Metrics (`pp. 9–11`, §4.1, Fig. 2, Tables 3–4):* Conformal Evaluator (`p`-values for credibility & confidence) thresholding low-credibility predictions for drift rejection.

- **P7 — Pendlebury et al. (2019, *TESSERACT*, USENIX Security '19, `19` pp.):**
  - *Dataset (`p. 3–4, 19`, `Table 5`):* `129,728` Android apps from `AndroZoo` (`Jan 2014 – Dec 2016`), `~10%` malware realistic prevalence.
  - *Bias & Constraints (`pp. 5–8`, `Table 1`, §§4.1–4.2):* Spatial & temporal bias constraints `C1–C3` + Area Under Time `AUT(f, N)` (`p. 8`; `p. 10`, Fig. 5: `AUT(F1, 24m)` = `0.58`, `0.32`, `0.64`), plus active learning / periodic retraining comparisons (`§5`, `p. 12`, `Table 3`).

- **P8 — Yang et al. (2021, *CADE*, USENIX Security '21, `19` pp.):**
  - *Datasets (`p. 8`, §4.1, `Tables 1–2`):* `Drebin` subset (`8` largest Android families ≥100 samples, total `3,317` samples from `5,560` Drebin malware) + `IDS2018` network intrusion flows (`Table 2`).
  - *Method & Results (`pp. 9, 11`, §4, `Table 3`):* Contrastive autoencoder latent distance (`1,340 → 7` dim, `p. 11`) + MAD thresholding; `Table 3` (`p. 9`): CADE F1 `0.96 ± 0.03` (Drebin) and `0.96 ± 0.06` (IDS2018) vs. `Transcend` `0.80 ± 0.12` / `0.65 ± 0.46`.

- **P9 — Hossain & Islam (2024, *Cybersecurity* `7:16`, `23` pp.):**
  - *Dataset (`p. 6`, `Table 2`):* `Obfuscated-MalMem2022` (`58,596` rows: `29,298` Benign, `29,298` Malware across `4` categories / `16` classes).
  - *Observed Preprocessing Order (`pp. 6–8, 12`, Fig. 1):* Clean inf/NaN → LabelEncode `Category` + `StandardScaler` (`p. 6`) → `SMOTE` (`4 × 29,298 = 117,192` rows, `p. 7, 12`) → `SelectKBest` (`chi2`/`mutual_info`) + `MinMaxScaler` (`p. 7`) → `train_test_split` (`75% / 25%` stated on `p. 12`; contradicts `"test data (20%)"` stated on `p. 18`).
  - *Empirical Evidence & Methodological Implication (`p. 13, 15`):* Binary confusion matrix test sum = `7,279 + 7,370 = 14,649` (`25%` of `58,596`), while 4-class SMOTE confusion matrix test sum (`p. 15`) = `7,300 + 7,364 + 7,388 + 7,246 = 29,298` (`25%` of `117,192`). Methodologically, this implies synthetic SMOTE neighbors and global selection statistics span train/test folds, preventing use of the 4-class SMOTE scores as a leakage-free multi-class benchmark (without implying the entire paper is invalid).
  - *Results (`p. 14`, `Tables 4–5`; `p. 15`, `Table 6`; `p. 17`, `Table 7`; `p. 18`, `Table 8`):* Binary GB `100.00%` (`Table 5`, `Table 8`); 4-class GB `99.966%` without SMOTE / `100.00%` with SMOTE (`Table 4`; note `Table 4` prints `FPR=1.0000, ER=1.0000` under SMOTE GB as an internal table error) vs. `99.96%` in `Table 8`; 5-fold CV `0.9997` without SMOTE / `1.0000` with SMOTE (`Table 7`).

- **P10 — Chen, Ding & Wagner (2023, USENIX Security '23, `19` pp.):**
  - *Datasets (`p. 9`, `Tables 1–2`):* `APIGraph` Drebin features spanning `7` years (`2012–2018`, `~10%` malicious apps/year, e.g., `30,533` to `58,485` apps/yr) + newly collected `AndroZoo` dataset (`Table 2`).
  - *Method & Results (`p. 8`, §3.2.3, Eq. 10; `p. 10`, `Table 3`):* Hierarchical contrastive + BCE pseudo-loss uncertainty querying; at `100` monthly labels on APIGraph, reaches `90.42%` F1 (`13.69%` FNR, `0.44%` FPR) vs. Binary SVM Uncertainty `88.38%` (`Table 3`).

- **P11 — Barbero et al. (2022, *TRANSCENDENT*, KCL Pure AAM, `20` pp.):**
  - *Protocol & Critique (`pp. 2, 10–11`, §VI, Fig. 6):* Inductive (`ICE`) and Cross-Conformal Evaluators (`CCE`) with rejection option over `48`+ testing months (`p. 11`, Fig. 7); audits Jordaney et al.'s Drebin+Marvin covariate shift (`KL = 696.66`) vs. natural longitudinal Android shift (`KL = 189.55`, `p. 10`). *(Final IEEE S&P `pp. 805–823` PDF pending.)*

- **P12 — Xu et al. (2019, *DroidEvolver*, IEEE EuroS&P '19, `16` pp.):**
  - *Dataset & Method (`p. 1, 8–9`, §IV, `Table II`, `Figs. 3–5`):* `33,294` benign + `34,722` malicious Android apps (`2011–2016`, `K=500` app buffer); online linear pool (`PA`, `AROW`, etc.) updated via weighted pseudo-labels and Juvenilization Indicator; achieves `95.27%` F-measure on `2011` (`Table II`, `p. 8`) vs. `MaMaDroid` `76.43%`.

- **P13 — Rahman, Wright & Coull (2022, CoLLAs PMLR `199`, `19` pp.):**
  - *Authors (`p. 1`):* **All 3 verified:** Mohammad Saidur Rahman, Matthew Wright (RIT) & Scott E. Coull (Mandiant).
  - *Datasets & Key Findings (`p. 5`, §3.3; `pp. 9–10`, §6):* `Drebin` (`4,525` malware across top `18` families, `2,492` post-variance features) + `EMBER 2018` (`Domain-IL`, `Class-IL`, `Task-IL`) + `MNIST`; tests `11` CL methods; shows `20%` Partial Joint Replay (`PJR`) achieves `95.0%` vs. `96.4%` Joint (`-1.4%`) on EMBER Domain-IL while cutting training effort by `50%` (`p. 9`), whereas standard CL regularization fails in `Domain-IL` and leaves `>24%` gap for iCaRL in EMBER `Class-IL` (`p. 9`). *(Corrects prior secondary claim of "70 pp drop" to the verified original wording: standard CL methods fail in Domain-IL and iCaRL leaves ">24% gap" on EMBER Class-IL.)*

- **P15 — Gomes et al. (2017, *Machine Learning* `106:1469–1495`, `27` pp.):**
  - *Authors (`p. 1`):* **Exact order:** Heitor M. Gomes, Fabrício Enembreck, Talel Abdessalem, Albert Bifet, Jesse Read, Jean Paul Barddal, Bernhard Pfahringer, Geoff Holmes.
  - *Protocol & Results (`pp. 3, 16–18`, §§3, 6, `Tables 4–6`):* Per-tree ADWIN warning/drift + background tree replacement (`100` HNBTs, `GP=50`); `Table 5` (`p. 17`): overall avg `85.19%` accuracy across `10` synthetic + `5` real non-security streams (real avg `88.13%` vs. `LevBag 87.70%`, `OzaBag 84.99%`).

- **P3 — Muzaffar et al. (2026, *ActDroid*, `arXiv:2401.16982v1`, `32` pp.):**
  - *Datasets (`p. 7`, §3.3):* `62,000` benign + `62,000` malware static apps (`53,960` benign / `53,202` malware dynamic); daily store snapshots (`40`-day median VT delay, `p. 8`).
  - *Protocol & Results (`pp. 8–10, 16, 23`, §§3.5–3.6, `Tables 3–4`):* Progressive & delayed progressive validation with Hoeffding Tree & ARF + confidence AL + ADWIN seed-retraining; dynamic API+opcodes achieves `0.953 ± 0.013` accuracy with `24%` labels (`Table 3, p. 16`; `Table 4, p. 23`, max `~0.959` across supervised baselines). *(Final Elsevier *Computers & Security* PDF pending.)*

- **C1 — Ceschin et al. (2023, *Fast & Furious*, `arXiv:2205.12311v3`, `36` pp.):**
  - *Datasets & Results (`pp. 16–17, 22`, `Tables 1–3`):* Timestamped `DREBIN` & `AndroZoo` (9-year span `2009–2018`, `p. 3`); tests `ARF` + `DDM/EDDM/ADWIN/KSWIN`; on AndroZoo, `ARF+ADWIN(R)` reaches `89.6%` acc / `75.05%` F1 vs. `DroidEvolver 87.09% / 66.28%` (`Table 3`, `p. 22`). *(Final Elsevier ESWA PDF pending.)*

- **C2 — Ba’abbad & Batarfi (2023, MDPI *Computers* `12(6):121`, `16` pp.):**
  - *Dataset & Protocol (`p. 4, 8, 10`, §5.1, `Table 2`):* `RISS` Windows ransomware dataset (`942` goodware, `582` ransomware, `11` families); evaluated in `MOA` (`EvaluatePrequentialDelayed` block mode, `p. 9`); `Table 2` (`p. 10`): `EFDT` & `VFDT` achieve `99.4%` (`99.41%` in T1–T10, `0` SD) at `66 ms` (`EFDT`) vs `68 ms` (`VFDT`) avg latency.

- **C6 — Park et al. (2025, *MalCL*, AAAI-25 OJS, `9` pp.):**
  - *Method & Results (`pp. 1, 5–6`, `Table 1`):* GAN generative replay + feature-matching loss + hidden-representation selection on `EMBER` (`11` tasks, Class-IL) & `AZ-Class`; `Table 1` (`p. 6`): `MalCL` (`L1 to CMean Logits FML`) achieves `54.5%` mean accuracy (`21.8%` min) vs. `GR 26.8%`, `BI-R 27.0%`, `None 27.5%`, `Joint 88.7%` (Abstract states `"55%"` rounded, `p. 1`).

- **C7 — Minnei et al. (2026, `arXiv:2603.28396`, `10` pp. — PREPRINT):**
  - *Datasets & Results (`pp. 1, 4–7`, §§IV–V, `Figs. 2–3`):* Temporal Windows `EMBER` (`2,381` PE features, monthly RF `80` trees) & Android `ELSA` (AndroZoo `Drebin` features, quarterly); `BADGE` + SSL reduces labeling cost up to `90%` (`1%` ELSA / `2%` EMBER AL budget + `20%` pseudo-labels, `p. 7`).

- **S-A — Bifet & Gavaldà (2007, *ADWIN*, author manuscript `adwin06.pdf`, `17` pp.):**
  - *Verified (`pp. 5–7`, §3–4, `Theorem 3.2`, `Table 1`):* Exponential-histogram `ADWIN2` window-cut statistical guarantee and false-positive empirical check. *(Published 6-page SIAM SDM `pp. 443–448` PDF pending.)*

- **S-B — Gomes et al. (2025, *CapyMOA*, `arXiv:2502.07432v2`, `6` pp. — PREPRINT):**
  - *Verified (`pp. 1–4`, `Table 1`):* Schema-strict `Instance` API, PyTorch/MOA interop, `ocl_train_eval` loop; `SRP30` on `Hyper100k` takes `34.14 ± 0.86 s` in CapyMOA vs. `35.81 ± 0.70 s` MOA, `1,396 s` River, `4,524 s` Scikit-multiflow (`Table 1`, `p. 4`).

---

## 6. Numerical & Bibliographic Attribution Corrections

| Paper / Topic | Prior Statement (Earlier Docs / Team Summary) | Direct Original-PDF Evidence | Action Taken |
|---|---|---|---|
| **P13 (`Rahman et al. 2022`) Author List & Findings** | Initial PDF scan missed Scott Coull on p. 1; narrative cited *"often >70 pp drops"* from secondary search summary. | Full `p. 1` read confirms **all 3 authors** (`Rahman, Wright, Coull`); `p. 9` shows standard CL fails on `Domain-IL`, `iCaRL` lags `Joint` by `>24%` on EMBER `Class-IL`, and `20%` PJR reaches `95.0%` vs `96.4%` Joint. | Corrected in Matrix/Package (`70 pp` search-snippet claim removed). |
| **P15 (`Gomes et al. 2017`) Author Order** | Crossref/search order placed Enembreck/Abdessalem later. | Official Springer PDF `p. 1`: `Heitor M. Gomes, Fabrício Enembreck, Talel Abdessalem, Albert Bifet, Jesse Read, Jean Paul Barddal, Bernhard Pfahringer, Geoff Holmes`. | Corrected in Matrix. |
| **P5 (`MADAR 2025`) Best EMBER Class-IL Figure & Pages** | Cited `85.8%` (`research_phase1.pdf`) and PMLR metadata `pp. 265–291`. | Official PMLR PDF (`p. 1` prints `299:1–26`; `Table 4`, `p. 18`): `MADAR-U` = `85.8 ± 0.3%` and best **`MADARθ-U` = `86.2 ± 0.2%`** (vs `iCaRL = 66.8 ± 1.1%`). | Updated Matrix to cite both exact numbers and page conventions. |
| **P9 (`Hossain & Islam 2024`) Methodology & Metrics** | Treated as a clean `>99%` binary & multi-class Springer baseline. | PDF `pp. 6–8, 12–18` establishes the observed order: pre-split SMOTE (`29,298` 4-class test instances = `25%` of `117,192`), pre-split scaling & `SelectKBest`, `75/25` vs `20%` split contradiction, and `FPR=1.0000` print error (`Table 4`). | Added explicit leakage-risk disclosure separating observed order from implications (without claiming the entire paper is invalid). |
| **C6 (`MalCL 2025`) Accuracy Metric** | Abstract mentions `55%`; exact table uninspected. | AAAI-25 PDF `Table 1` (`p. 6`): exact EMBER mean is `54.5%` (`21.8%` min) with `L1 to CMean Logits FML`. | Recorded exact table figure. |
| **P7 (`TESSERACT`) Dataset Scale** | Bracketed `[N=129k+ counts pending]`. | USENIX PDF `p. 4, 19` (`Table 5`): exact **`129,728` AndroZoo apps** (`Jan 2014–Dec 2016`), `~10%` malware. | Updated Matrix. |
| **Ref `[6]` & Ref `[7]` in Legacy PDF** | Cited `Y. He et al., JMLR 25 (2024)` and `T. Mosli et al., IEEE TIFS (2022)`. | `Y. He et al.` misattributed (real: `Gomes et al. 2025, arXiv:2502.07432v2`); `Mosli IEEE TIFS 2022` does not exist in Crossref (`0` hits). | Documented permanently in §9 & Matrix. |

---

## 7. Methodology and Dataset Distinctions

Across all `19` directly inspected works plus `5` closed-access works (`24` total: `P1–P15`, `C1–C7`, `S-A`, `S-B`):
- **Volatile Memory Feature Modality (`P1, P2, P4, P9, C4`):** Only `5` reviewed works operate on memory-dump features (with `P1` originating CIC-MalMem-2022). Among them:
  - `P1, P2, P9, C4` are **100% offline/static batch classifiers**.
  - `P4` (*Chin & Corizzo 2024*) is **task-based continual semi-supervised one-class anomaly detection** (`k`-means clustering concepts, no timestamps, no active learning, no repeated-execution audit).
- **Non-Memory Malware Streaming / AL / CL (`P3, P5, P6–P8, P10–P14, C1–C3, C5–C7`):** `C2` (*Ba’abbad & Batarfi 2023*) uses MOA `EvaluatePrequentialDelayed` on static Windows ransomware features (`1,524` instances, no AL/replay); `P3` (*ActDroid*), `C1` (*Ceschin 2023*), `P10` (*Chen 2023*), `P12` (*DroidEvolver*), `P5` (*MADAR*), `C6` (*MalCL*), and `C7` (*Minnei 2026*, preprint) operate on timestamped **Android APKs or static Windows PE (`EMBER`/`P14 BODMAS`)** alongside drift foundations (`P6–P8, P11, P13, P15, C3, C5, S-A, S-B`). *Among the studies identified and reviewed*, without claiming priority for generic malware streaming, continual learning, experience replay, or active learning, our **central contribution** focuses on CIC-MalMem-2022 dataset-validity sensitivity (`E1–E5 + S1`) under per-record prequential ensembles, with abstention-decoupled AL as a **complementary contribution** (currently preliminary: single-seed uncertainty vs. 5-seed random & warmup-only on `Baseline_29`, cross-regime AL not yet completed, **not establishing statistically reliable superiority of uncertainty AL over random AL**).

---

## 8. Incorrect, Unsupported, or Overstated Claims Identified

1. **`P9` Hossain & Islam (2024) near-perfect `100%` / `99.96%` 4-class CIC-MalMem-2022 benchmark framing:** Observed preprocessing order across `pp. 6–7, 12–15` (pre-split scaling, SMOTE to `117,192` rows, and `SelectKBest`) implies train/test synthetic-neighbor and selection leakage, meaning these SMOTE multi-class scores cannot be compared as a leakage-free baseline against train-only splits (`P2`) or family-disjoint streaming — without claiming the entire `P9` paper is invalid.
2. **`P13` secondary search summary claim (`"more than 70 pp drop"`):** Removed because the actual CoLLAs 2022 PDF (`p. 9`) quantifies Domain-IL regularization failure and a `>24%` gap for iCaRL on EMBER Class-IL, not a `"70 pp"` slogan.
3. **Legacy PDF Ref `[6]` (`Y. He et al., JMLR 2024`) & Ref `[7]` (`T. Mosli et al., IEEE TIFS 2022`):** Proven incorrect/non-existent.
4. **C6 wrong initial OJS download (`40815/44776` HyperGLLM):** Caught during PDF Page-1 audit and replaced with official AAAI-25 `MalCL` (`32047/34202`).

---

## 9. Unresolved References, Including the Mosli Citation

Direct Crossref API queries against `https://api.crossref.org/works` establish:
1. **`T. Mosli et al., "Automated malware detection using volatile memory analysis and machine learning," IEEE TIFS, 2022`** (legacy report Ref `[7]`) yields **`0` hits** matching `author=Mosli` inside `IEEE Transactions on Information Forensics and Security`. **This citation does NOT exist as written and MUST NOT appear in any paper or supervisor brief.**
2. The legitimate, verified prior memory-forensics paper by **Rayan Mosli** is:
   - **Rayan Mosli, Rui Li, Bo Yuan, and Yin Pan (2016)**, *"Automated malware detection using artifacts in forensic memory images"*, *2016 IEEE Symposium on Technologies for Homeland Security (HST)*, pp. 1–6, DOI `10.1109/THS.2016.7568881` (Crossref verified; plus follow-up IFIP 2017 conference work mentioned in search).

---

## 10. Updated List of Papers Still Requiring Official Publisher Full-Text Inspection (`9` Works)

### Tier A — Author-Accepted Manuscript / Preprint Inspected; Final Publisher-Version Comparison Pending (`4`)
1. **P11** *(Author-accepted manuscript inspected)* — Barbero et al. (2022), *TRANSCENDENT*, *IEEE S&P 2022* — KCL Pure AAM (`20` pp.) verified; final IEEE publisher-version comparison pending.
2. **P3** *(Author preprint inspected)* — Muzaffar et al. (2026), *ActDroid*, *Computers & Security* `160:104724` (Elsevier) — `arXiv:2401.16982v1` (`32` pp.) verified; final Elsevier publisher-version comparison pending.
3. **C1** *(Author preprint inspected)* — Ceschin et al. (2023), *Fast & Furious*, *ESWA* `212:118590` — `arXiv:2205.12311v3` (`36` pp.) verified; final Elsevier publisher-version comparison pending.
4. **S-A** *(Author preprint / manuscript inspected)* — Bifet & Gavaldà (2007), *ADWIN*, *SIAM SDM 2007*, pp. 443–448 — UPC author manuscript (`adwin06.pdf`, `17` pp.) verified; final SIAM publisher-version comparison pending.

### Tier B — Metadata/Abstract Only (Closed-Access; No Open Full-Text PDF Available) (`5`)
5. **P2** — Cassel & Ebrahimi Majd (2024), *IEEE ICNC Workshop*, pp. 239–243, DOI `10.1109/ICNC59896.2024.10555986` (closed IEEE; internal team summary `research_phase1.pdf` checked, final verification pending).
6. **P14** — Yang et al. (2021), *BODMAS*, *IEEE SPW/DLS*, pp. 78–84, DOI `10.1109/SPW53761.2021.00020` (closed IEEE; GitHub link 404; Illinois host TLS mismatch).
7. **C3** — Ceschin et al. (2018), *The Need for Speed*, *IEEE S&P* `16(6):31–41`, DOI `10.1109/MSEC.2018.2875369` (closed IEEE).
8. **C4** — Naeem et al. (2023), *Deep stacked ensemble with volatile memory forensics*, *ESWA* `223:119952`, DOI `10.1016/j.eswa.2023.119952` (closed Elsevier).
9. **C5** — Guerra-Manzanares & Bahsi (2023), *Active Learning for Android Malware*, *Springer LNICST 508*, pp. 256–273, DOI `10.1007/978-3-031-36574-4_15` (closed Springer).

---

## 11. Final Literature-Verification Decision

**Decision:** **`CONDITIONAL GO`** *(Literature foundation verified to publication-audit standards)*

All open-access original full-text publications (`13` original publisher PDFs + `2` exact-cited `arXiv` preprints = `15` Fully Verified, alongside `1` author-accepted manuscript [`P11`] and `3` author preprints/manuscripts [`P3, C1, S-A`] = `19/24` PDFs directly inspected) and Crossref registries (`Mosli` + paywalled DOIs) have now been audited independently without altering code, datasets, or experimental outputs. Advancement to **Phase 3 planning** (upon supervisor review) is approved, subject to: (1) retaining full-text/AAM/preprint/metadata-only distinctions accurately when citing the `9` Partially Verified works (`P2, P14, C3, C4, C5` closed-access; `P3, P11, C1, S-A` publisher comparison pending), (2) describing `P9`'s observed preprocessing order and leakage implications accurately without claiming the entire paper is invalid, (3) preserving preliminary caveats on `RQ3` (no statistically reliable AL superiority yet claimed; cross-regime AL pending), and (4) never citing `Ref [6]` (`Y. He et al.`) or `Ref [7]` (`T. Mosli et al., IEEE TIFS 2022`).
