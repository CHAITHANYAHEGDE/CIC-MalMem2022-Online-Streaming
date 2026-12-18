# Literature Verification Closure Report (`9` Partially Verified Corpus Works)

**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Auditor:** Chaithanya R Hegde  
**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Audit Date:** 2026-12-18  
**Governance:** Builds on [Stage_1_Original_Full_Text_Verification_Report.md](Stage_1_Original_Full_Text_Verification_Report.md) and [Stage_1_Literature_Verification_and_Matrix.md](Stage_1_Literature_Verification_and_Matrix.md); zero publisher access fabricated and zero paywalled papers falsely promoted.

---

## 1. Executive Summary & Updated Verification Totals

An independent closure investigation was executed across all **`9` partially verified works** in the `24`-work corpus (`P3, P11, C1, S-A, P2, P14, C3, C4, C5`) using live Crossref REST API queries (`api.crossref.org/works/<doi>`), OpenAlex REST API queries (`api.openalex.org`), strict-TLS HTTPS verification checks, and targeted institutional repository / web searches (`researchportal.hw.ac.uk`, `kclpure.kcl.ac.uk`, `acervodigital.ufpr.br`, `digikogu.taltech.ee`, `github.com/whyisyoung/BODMAS`).

### Outcome Across the 24-Work Corpus
- **Total Corpus Works:** **`24`** (`P1–P15` Core + `C1–C7` Competing + `S-A, S-B` Supporting).
- **FULLY VERIFIED (`A–E = Yes`):** **`15 / 24`** *(unchanged — `13` official publisher PDFs [`P1, P4, P5, P6, P7, P8, P9, P10, P12, P13, P15, C2, C6`] + `2` exact-cited `arXiv` preprints [`C7, S-B`])*.
- **PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE:** **`9 / 24`** *(unchanged count, now with primary Crossref/OpenAlex registry parity and concrete publisher/TLS access diagnostics for all `9`)*:
  - **Tier A — Author-Accepted Manuscript / Author Preprint Full Text Directly Inspected; Publisher PDF Inaccessible (`4`):** `P3` (*ActDroid*), `P11` (*TRANSCENDENT*), `C1` (*Fast & Furious*), `S-A` (*ADWIN*). Note: Crossref confirms `P3` carries a CC BY 4.0 `"vor"` license on ScienceDirect, yet unauthenticated HTTP requests to Elsevier/ScienceDirect return `HTTP 403 Forbidden` and unauthenticated Elsevier XML API requests return `HTTP 429 Too Many Requests`.
  - **Tier B — Metadata / Abstract Only; Closed-Access Publisher PDF Inaccessible (`5`):** `P2` (Cassel & Ebrahimi Majd, 2024), `P14` (*BODMAS*, 2021), `C3` (Ceschin et al., 2018), `C4` (Naeem et al., 2023), `C5` (Guerra-Manzanares & Bahsi, 2023).
- **Discrepancies Corrected Without Upgrading Grade:**
  1. **`P14` Author Spelling Fixed in Matrix:** Crossref confirms **`Ali Ahmadzadeh`** (updated in `Stage_1_Literature_Verification_and_Matrix.md` from `Aliakbar Ahmadzadeh`).
  2. **`C5` Verbatim Title & Follow-Up Clarified:** Crossref confirms verbatim title *"On the Application of Active Learning to Handle Data Evolution in Android Malware Detection"* (Springer LNICST `508`, pp. `256–273`, `2023`) alongside the authors' subsequent 2024 journal extension (*Journal of Computer Virology and Hacking Techniques*, `20:901–918`).
  3. **`C3` Companion Dissertation Located:** Open-access UFPR Master's thesis by Ceschin (2018) located in `acervodigital.ufpr.br`, while the published 6-author *IEEE Security & Privacy* magazine article remains paywalled (`is_oa: false`).
  4. **`P14` Mirror Status & TLS Diagnostic:** GitHub mirror (`raw.githubusercontent.com/whyisyoung/BODMAS/main/README.md`) returns `HTTP 404`; author-hosted `https://liminyang.web.illinois.edu/data/DLS21_BODMAS.pdf` fails strict TLS verification (`[SSL: CERTIFICATE_VERIFY_FAILED] Hostname mismatch`), so strict-TLS policy refuses unverified download.

---

## 2. Consolidated Status Table for the 9 Investigated Works

| ID | Short Citation | Official DOI | Crossref Metadata Verified? | OpenAlex OA Status (`oa_url`) | Full-Text Document Inspected | Publisher PDF Status | Final Classification |
|---|---|---|---|---|---|---|---|
| **P3** | Muzaffar et al. (`2026`, *ActDroid*) | `10.1016/j.cose.2025.104724` | **Yes** (`Vol. 160, Art. 104724`, CC BY 4.0 `vor`) | `is_oa=True` (`arXiv:2401.16982`; no Elsevier `pdf_url` in OpenAlex) | `arXiv:2401.16982v1` (`32` pp. PDF/text `P3.txt`) | Elsevier `403` / API `429` (no key / WAF) | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(AAM/Preprint Inspected)* |
| **P11** | Barbero et al. (`2022`, *TRANSCENDENT*) | `10.1109/SP46214.2022.9833659` | **Yes** (`pp. 805–823`, May `2022`) | `is_oa=True` (`kclpure.kcl.ac.uk` AAM + `arXiv:2010.03856`) | KCL Pure Peer-Reviewed AAM (`20` pp. `P11.txt`) | IEEE Xplore closed paywall | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(AAM Inspected)* |
| **C1** | Ceschin et al. (`2023`, *Fast & Furious*) | `10.1016/j.eswa.2022.118590` | **Yes** (`Vol. 212, Art. 118590`, Feb `2023`) | `is_oa=True` (`arXiv:2205.12311v3` submitted version only) | `arXiv:2205.12311v3` (`36` pp. `C1.txt`) | Elsevier ESWA closed paywall | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Preprint Inspected)* |
| **S-A** | Bifet & Gavaldà (`2007`, *ADWIN*) | `10.1137/1.9781611972771.42` | **Yes** (`pp. 443–448`, Apr `2007`) | `is_oa=False` (`oa_locs=[]`) | UPC Author Ms. `adwin06.pdf` (`17` pp. `SA.txt`) | SIAM SDM closed paywall | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Author Ms. Inspected)* |
| **P2** | Cassel & Ebrahimi Majd (`2024`) | `10.1109/ICNC59896.2024.10555986` | **Yes** (`pp. 239–243`, Feb `2024`) | `is_oa=False` (`oa_locs=[]`) | None (metadata + internal team summary `research_phase1.pdf` only) | IEEE Xplore closed paywall | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Metadata/Abstract Only)* |
| **P14** | Yang et al. (`2021`, *BODMAS*) | `10.1109/SPW53761.2021.00020` | **Yes** (`pp. 78–84`, May `2021`) | `is_oa=False` (`oa_locs=[]`) | None (GitHub `404`; Illinois host fails strict TLS cert check) | IEEE Xplore closed; Illinois TLS mismatch | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Metadata/Abstract Only)* |
| **C3** | Ceschin et al. (`2018`, *Need for Speed*) | `10.1109/MSEC.2018.2875369` | **Yes** (`Vol. 16, pp. 31–41`, Nov `2018`) | `is_oa=False` (`oa_locs=[]`) | None (published IEEE PDF absent; companion UFPR thesis indexed) | IEEE Xplore closed paywall | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Metadata/Abstract Only)* |
| **C4** | Naeem et al. (`2023`, *Deep Stacked*) | `10.1016/j.eswa.2023.119952` | **Yes** (`Vol. 223, Art. 119952`, Aug `2023`) | `is_oa=False` (`oa_locs=[]`) | None (Elsevier/ResearchGate request-only) | Elsevier ESWA closed paywall | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Metadata/Abstract Only)* |
| **C5** | Guerra-Manzanares & Bahsi (`2023`) | `10.1007/978-3-031-36574-4_15` | **Yes** (`pp. 256–273`, `2023`) | `is_oa=False` (`oa_locs=[]`) | None (Springer LNICST closed; companion `2024` *JCVHT* abstract checked) | Springer LNICST closed paywall | **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Metadata/Abstract Only)* |

---

## 3. Detailed Per-Paper Audit Records

### 1. `P3` — Muzaffar, Hassen, Zantout & Lones (2026) — *ActDroid*
- **Verified Metadata (Crossref):** Title *"ActDroid: An active learning framework for android malware detection"* (note lowercase `"android"` in Crossref vs `"Android"` on `arXiv:2401.16982v1`); Authors: `Ali Muzaffar, Hani Ragab Hassen, Hind Zantout, Michael A. Lones`; Venue: *Computers & Security*, Vol. `160`, Art. `104724`, published `2026-01` (VoR license `creativecommons.org/licenses/by/4.0/`, created `2025-10-24`); DOI `10.1016/j.cose.2025.104724`.
- **Access Check:** `sciencedirect.com/science/article/pii/S0167404825004134` and `/pdfft` return `HTTP 403 Forbidden`; `api.elsevier.com/content/article/PII:S0167404825004134` returns `HTTP 429 Too Many Requests` without an API key; Heriot-Watt Research Portal points to `arXiv:2401.16982`. No Cloudflare/anti-bot bypass was attempted.
- **Full-Text Evidence Inspected (`P3.txt`, `arXiv:2401.16982v1`, `32` pp.):**
  - *Dataset (`p. 6–8`, §3.3, `Fig. 1`):* Daily Android snapshots (`62,000` benign / `62,000` malware static; `53,960` benign / `53,202` malware dynamic; `40`-day median VT delay).
  - *Protocol & Results (`pp. 9–23`, `Fig. 2`, `Tables 1–4`):* Progressive (`Table 1`, `p. 11`, `Figs. 3–5`) and delayed progressive validation (`Table 2`, `p. 15`, `Figs. 6–8`), confidence-based AL framework (`Fig. 2`, `p. 9`; `Table 3`, `p. 16`: dynamic features achieve `0.953 ± 0.013` accuracy using `24%` training labels; up to `~0.959` supervised baselines in `Table 4`, `p. 23`) + ADWIN retraining from seed.
- **Discrepancies / Final Grade:** Minor title-casing variation (`android` vs `Android`). Official Elsevier VoR comparison remains pending browser/authenticated retrieval: **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`**.

### 2. `P11` — Barbero, Pendlebury, Pierazzi & Cavallaro (2022) — *TRANSCENDENT*
- **Verified Metadata (Crossref):** Title *"Transcending TRANSCEND: Revisiting Malware Classification in the Presence of Concept Drift"*; Authors: `Federico Barbero, Feargus Pendlebury, Fabio Pierazzi, Lorenzo Cavallaro`; Venue: *IEEE Symposium on Security and Privacy (SP)*, May `2022`, pp. `805–823`; DOI `10.1109/SP46214.2022.9833659`.
- **Full-Text Evidence Inspected (`P11.txt`, KCL Pure Peer-Reviewed AAM `transcend_ext.pdf`, `20` pp.):**
  - Cover sheet (`p. 1`) explicitly confirms *"Peer reviewed version"* (AAM matching IEEE `10.1109/SP46214.2022.9833659`).
  - *Method & Calibration Figures (`pp. 4–8`, `Figs. 1–5`):* Formalizes Non-Conformity Measures (`Fig. 1`), Inductive (`ICE`), Approximate (`TCE`), and Cross-Conformal Evaluators (`CCE`, `Fig. 3`, `p. 7`), with thresholding (`Fig. 4–5`, `p. 8`).
  - *Empirical Results (`pp. 10–14, 17`, `Figs. 6–11`):* Compares longitudinal covariate shift (`KL = 189.55`) vs. Jordaney et al.'s `Drebin+Marvin` shift (`KL = 696.66`, `Fig. 6`, `p. 10`), `46+`-month Android F1 vs. quarantine (`Fig. 7`, `p. 11–12`), `EMBER` PE GBDT (`Fig. 9`, `p. 14`), `Hidost` PDF RBF SVM (`Fig. 10`, `p. 14`), and `CP-Reject` (`Fig. 11`, `p. 17`).
- **Final Grade:** IEEE Xplore VoR PDF paywalled (`is_oa: false` at IEEE); KCL AAM fully inspected: **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(AAM inspected)*.

### 3. `C1` — Ceschin, Botacin, Gomes, Pinagé, Oliveira & Grégio (2023) — *Fast & Furious*
- **Verified Metadata (Crossref):** Title *"Fast & Furious: On the modelling of malware detection as an evolving data stream"*; `6` authors (`Fabrício Ceschin, Marcus Botacin, Heitor Murilo Gomes, Felipe Pinagé, Luiz S. Oliveira, André Grégio`); Venue: *Expert Systems with Applications*, Vol. `212`, Art. `118590`, Feb `2023`; DOI `10.1016/j.eswa.2022.118590`.
- **Full-Text Evidence Inspected (`C1.txt`, `arXiv:2205.12311v3`, `36` pp.):**
  - *Datasets (`pp. 11–13`, `Figs. 2–3`):* `DREBIN` (`~130K`) & `AndroZoo` (`~285K`, `2009–2018`) sorted by VirusTotal submission timestamps (`Fig. 1` pipeline, `p. 10`).
  - *Results (`pp. 16–23`, `Tables 1–3`, `Figs. 4–5`):* Contrasts cross-validation (`Table 1`, `p. 16`) vs. temporal split (`Table 2`, `p. 17`), incremental retraining (`Fig. 4`, `p. 19`), and `Table 3` (`pp. 21–22`) where `ARF+ADWIN(R)` reaches `89.6%` accuracy / `75.05%` F1 vs. `DroidEvolver 87.09% / 66.28%`, with error/drift curve in `Fig. 5` (`p. 23`).
- **Final Grade:** OpenAlex lists only `submittedVersion` (`arXiv:2205.12311`); Elsevier ESWA PDF closed: **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Preprint inspected)*.

### 4. `S-A` — Bifet & Gavaldà (2007) — *ADWIN*
- **Verified Metadata (Crossref):** Title *"Learning from Time-Changing Data with Adaptive Windowing"*; `Albert Bifet, Ricard Gavaldà`; *SIAM SDM 2007*, Apr `2007`, pp. `443–448`; DOI `10.1137/1.9781611972771.42`.
- **Full-Text Evidence Inspected (`SA.txt`, UPC manuscript `adwin06.pdf`, dated `17 October 2006`, `17` pp.):**
  - *Algorithm & Theory (`pp. 3–6`, §3, `Figs. 2–5`, Theorem 3.2):* Formalizes `ADWIN` / `ADWIN2` exponential-histogram window maintenance with Hoeffding bounds on FP/FN cuts.
  - *Empirical Benchmarks (`pp. 7–10`, `Tables 1–6`, §5):* False-positive rates (`Table 1`, `p. 7`), estimator comparisons (`Tables 2–6`, `pp. 8–10`), and Naïve Bayes error-rate integration (§5.1).
- **Final Grade:** SIAM SDM `6`-page published version (`is_oa: false`) paywalled; UPC `17`-page extended manuscript inspected: **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Author manuscript inspected)*.

### 5. `P2` — Cassel & Ebrahimi Majd (2024)
- **Verified Metadata (Crossref):** Title *"A Lightweight Obfuscated Malware Multi-class Classifier for IoT Using Machine Learning"*; `William Cassel, Nahid Ebrahimi Majd`; *IEEE ICNC 2024* (Workshop), `2024-02-19`, pp. `239–243`; DOI `10.1109/ICNC59896.2024.10555986`.
- **Access & Registry Status:** OpenAlex `is_oa: false`, `oa_locs: []`. Web search surfaced related ResearchGate/author profiles, but no verified full-text PDF URL without institutional IEEE Xplore login. Internal team notes (`research_phase1.pdf`) remain excluded from Criterion D.
- **Final Grade:** **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`** *(Metadata/abstract + secondary team summary only; requires IEEE Xplore PDF download)*.

### 6. `P14` — Yang, Ciptadi, Laziuk, Ahmadzadeh & Wang (2021) — *BODMAS*
- **Verified Metadata (Crossref):** Title *"BODMAS: An Open Dataset for Learning based Temporal Analysis of PE Malware"*; `Limin Yang, Arridhana Ciptadi, Ihar Laziuk, Ali Ahmadzadeh, Gang Wang`; *IEEE SPW/DLS 2021*, May `2021`, pp. `78–84`; DOI `10.1109/SPW53761.2021.00020`.
- **Discrepancy Corrected:** Fixed author name spelling in `Stage_1_Literature_Verification_and_Matrix.md` line `274` from `Aliakbar Ahmadzadeh` to **`Ali Ahmadzadeh`** per Crossref.
- **Access & Technical Block:** IEEE Xplore closed (`is_oa: false`); `raw.githubusercontent.com/whyisyoung/BODMAS/main/README.md` returns `HTTP 404`; author-hosted `https://liminyang.web.illinois.edu/data/DLS21_BODMAS.pdf` fails strict TLS verification (`[SSL: CERTIFICATE_VERIFY_FAILED] Hostname mismatch`). Official dataset website counts (`57,293` malware, `77,142` benign, `Aug 2019–Sep 2020`, `581` families) cannot be table-audited in the IEEE paper PDF until accessed cleanly.
- **Final Grade:** **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`**.

### 7. `C3` — Ceschin, Pinagé, Castilho, Menotti, Oliveira & Grégio (2018) — *The Need for Speed*
- **Verified Metadata (Crossref):** Title *"The Need for Speed: An Analysis of Brazilian Malware Classifiers"*; `Fabricio Ceschin, Felipe Pinage, Marcos Castilho, David Menotti, Luiz S. Oliveira, Andre Gregio`; *IEEE Security & Privacy*, Vol. `16`, No. `6`, Nov `2018`, pp. `31–41`; DOI `10.1109/MSEC.2018.2875369`.
- **Access & Companion Record:** OpenAlex `is_oa: false`; official IEEE PDF paywalled. UFPR digital repository (`acervodigital.ufpr.br`) indexes Ceschin's `2018` companion Master's thesis (*Need for Speed: analysis of brazilian malware classifiers' expiration date*), which cannot substitute for Criterion D/E inspection of the published *IEEE S&P* magazine article.
- **Final Grade:** **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`**.

### 8. `C4` — Naeem, Dong, Falana & Ullah (2023) — *Deep Stacked Ensemble*
- **Verified Metadata (Crossref):** Title *"Development of a deep stacked ensemble with process based volatile memory forensics for platform independent malware detection and classification"*; `Hamad Naeem, Shi Dong, Olorunjube James Falana, Farhan Ullah`; *Expert Systems with Applications*, Vol. `223`, Art. `119952`, Aug `2023`; DOI `10.1016/j.eswa.2023.119952`.
- **Access Check:** OpenAlex `is_oa: false`, `oa_locs: []`; Elsevier ESWA paywalled (`ResearchGate` shows author request only).
- **Final Grade:** **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`**.

### 9. `C5` — Guerra-Manzanares & Bahsi (2023) — *Active Learning in Android Malware (LNICST 508)*
- **Verified Metadata (Crossref):** Title *"On the Application of Active Learning to Handle Data Evolution in Android Malware Detection"*; `Alejandro Guerra-Manzanares, Hayretdin Bahsi`; *EAI ICDF2C 2022 / Springer LNICST Vol. 508*, `2023`, pp. `256–273`; DOI `10.1007/978-3-031-36574-4_15`. *(Crossref links list Springer PDF `content-version: vor` for similarity-checking/paywalled chapter.)*
- **Access & Companion Record:** OpenAlex `is_oa: false`, `oa_locs: []`. Institutional TalTech portal (`digikogu.taltech.ee` / `etis.ee`) holds Guerra-Manzanares's Sept `2022` PhD dissertation and metadata for their extended journal follow-up (*"Experts still needed: boosting long-term android malware detection with active learning"*, *J. Comput. Virol. Hacking Tech.*, Vol. `20`, pp. `901–918`, `2024`), neither of which grants open full text for Springer LNICST `508`.
- **Final Grade:** **`PARTIALLY VERIFIED — PUBLISHER FULL TEXT INACCESSIBLE`**.

---

## 4. Action Required for Full `24 / 24` Publisher Closure

To move from `15 / 24` (`+4` AAM/preprints inspected) to `24 / 24` official publisher VoR PDFs before camera-ready submission:
1. Download via university institutional credentials (IEEE Xplore, Elsevier ScienceDirect, SpringerLink, SIAM Digital Library): `P2`, `P11`, `P14`, `C1`, `C3`, `C4`, `C5`, `S-A`, plus ScienceDirect browser download of CC-BY `P3` (`10.1016/j.cose.2025.104724`).
2. Store retrieved PDFs locally and verify page/table parity against the Tier-A claims already checked in `P3.txt`, `P11.txt`, `C1.txt`, and `SA.txt`.
