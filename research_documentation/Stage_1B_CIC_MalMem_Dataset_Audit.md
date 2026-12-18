# Stage 1B — Direct Audit of Carrier et al. (2022) and CIC-MalMem-2022 Dataset Construction

**Audit Target:** Original dataset paper by Carrier et al. (2022) and its structural implications for `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Primary Source Verified:** Carrier, T., Victor, P., Tekeoglu, A., & Habibi Lashkari, A. (2022). *Detecting Obfuscated Malware using Memory Feature Engineering*. In *Proceedings of the 8th International Conference on Information Systems Security and Privacy (ICISSP 2022)*, pp. 177–188. SCITEPRESS — Science and Technology Publications, Lda. DOI: `10.5220/0010908200003120`. ISBN: `978-989-758-553-1`. ISSN: `2184-4356`.  
**Publisher PDF Source:** `https://www.scitepress.org/Papers/2022/109082/109082.pdf` (12-page PDF verified locally at `/Users/chaithanyahegde/.gemini/antigravity/brain/b0de2826-e7f2-4f87-ba5a-a71d480b5acd/scratch/carrier_2022_109082.pdf`, where PDF pp. 1–12 correspond to Proceedings pp. 177–188).  
**Related Stage 1B Documents:**  
- [Dataset_Validity_Sensitivity_Study_Design.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Design.md)  
- [Stage_1B_Approval_Checklist.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_Approval_Checklist.md)  
**Supporting Local Cross-Check Files (Read-Only):**  
- [cleaned_dataset.csv](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/cleaned_dataset.csv)  
- [dataset_info.json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/dataset_info.json)  
- [split_audit (3).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/split_audit%20(3).json)  
- [feature_schema (1).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/feature_schema%20(1).json)  
- [dataset_separability_audit.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/phase2b/dataset_separability_audit.json)  
- [train_indices (2).npy](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/train_indices%20(2).npy), [validation_indices (2).npy](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/validation_indices%20(2).npy), [test_indices (2).npy](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/test_indices%20(2).npy)

---

## Citation & Editorial Erratum Note

In Section 1 (Proceedings p. 178 / PDF p. 2), the authors outline a 6-section structure in which Section 5 presents the experimental analysis and Section 6 concludes the paper. However, in the published proceedings PDF on Proceedings p. 184 (PDF p. 8, right column), a LaTeX typo renders `sectionEXPERIMENTS` inline as plain text. As a result, all subsequent printed section numbers are shifted down by one: the experimental setup and evaluation appear as printed Sections `4.3`, `4.4`, and `4.5`, and Conclusions appear as printed Section `5` (`5.1 Future Work`). Throughout this audit, every citation gives the **printed** section number alongside both the **Proceedings page** (`p. 177`–`p. 188`) and **PDF page** (`PDF p. 1`–`p. 12`).

---

## Executive Summary

Direct inspection of all 12 pages of Carrier et al. (2022), cross-checked read-only against our local copy of CIC-MalMem-2022 (`cleaned_dataset.csv`), split metadata (`dataset_info.json`, `split_audit (3).json`), and Phase 2B separability diagnostics (`dataset_separability_audit.json`), establishes three core structural findings alongside strict limits on what can and cannot be inferred:

1. **10× Repeated Observations per Malware Execution (`confirmed`):** Each of the `2,916` executed malware binaries produced **10 consecutive memory dumps separated by a 15-second gap** from the same VM run (p. 184 / PDF p. 8, Sec. 4.2), yielding `29,298` reported malicious records (with an unexplained `+138` excess relative to `2,916 × 10 = 29,160`). In our frozen streaming test split (`test_indices`, `9,955` rows), all `5,570` malware observations originate from `557` distinct malware executions (`10` dumps each). Properly interpreted, repeated observations mix three distinct evaluation estimands (repeated-observation monitoring of known executions, unseen-execution generalization, and online adaptation across snapshots of an ongoing execution).
2. **Pre-Release SMOTE Application and Unverifiable Benign Provenance (`confirmed` for SMOTE application; original capture count & synthetic proportion `not documented`):** Carrier et al. (2022) confirm that normal-user-behavior benign dumps were captured and that **SMOTE was applied prior to dataset release** to balance the benign class to `29,298` records (p. 184 / PDF p. 8, Sec. 4.2). However, the paper does **not** establish that every released benign record is synthetic, nor does it disclose the original number of real benign captures, the synthetic-to-real proportion, or how many benign VM sessions were used. In `cleaned_dataset.csv`, every benign record (`29,231` rows) carries `Filename == "Benign"`, so benign session identities and real-vs-synthetic indicators **cannot be reconstructed** from the released CSV. This creates an **unknown degree of synthetic-neighbor dependence across partitions** and precludes verifying benign execution independence.
3. **High `svcscan.nservices` Predictive Power, Undocumented `svcscan` Acquisition Parity, and Missing `Apihooks` Features (`confirmed` / `not documented`):** Carrier et al. (2022) extracted features using **Volatility 2.6** (not Volatility 3) via `VolMemLyzer-V2`, listing `58` claimed features including `3` `Apihooks` features (`nhooks`, `nhookInLine`, `nhooksInUsermode`; Table 1, p. 183 / PDF p. 7) that are **completely absent** from the released 55-feature CSV. Furthermore, `svcscan` and `svcscan.nservices` are never mentioned anywhere in pp. 177–188, and base VM/service parity between benign and malware captures is undocumented. While Phase 2B empirically establishes `svcscan.nservices`'s extreme univariate predictive power (`99.62%` on `58,062` rows; `99.76%` optimal 1-split accuracy on `test_indices`), **VM baseline confounding remains a plausible hypothesis rather than a proven causal explanation**.

---

## Summary Matrix of Findings

| Finding ID | Audit Area | Core Question / Claim | Paper Location | Status |
| :--- | :--- | :--- | :--- | :--- |
| **F1.1** | 1. Acquisition & Execution | Malware executed in isolated 64-bit Windows 10 VM inside Oracle VirtualBox; dumps captured externally via VirtualBox | p. 184–185 (PDF p. 8–9), Sec. 4.2, Sec. 4.3 | `confirmed` |
| **F1.2** | 1. Acquisition & Execution | VM had 2 GB RAM (2 GB per dump); dumps transferred offline to Kali Linux for Volatility 2.6 + VolMemLyzer-V2 extraction | p. 184–185 (PDF p. 8–9), Sec. 4.1, 4.2, 4.4 | `confirmed` |
| **F1.3** | 1. Acquisition & Execution | VM snapshot rollback procedure, pre-dump delay after launch, and infection liveness verification | Absent from pp. 177–188 (Sec. 4.1–4.3) | `not documented` |
| **F2.1** | 2. Same-Run Multiplicity | Multiple malicious samples originate from same execution (`10` dumps per malware execution) | p. 184 (PDF p. 8), Sec. 4.2 | `confirmed` |
| **F2.2** | 2. Same-Run Multiplicity | Discrepancy between `2,916 × 10 = 29,160` and reported `29,298` malicious dumps (`+138`) | p. 183–184 (PDF p. 7–8), Sec. 4.1, Table 2, Sec. 4.2 | `uncertain` / `not documented` |
| **F2.3** | 2. Same-Run Multiplicity | SMOTE applied to benign captures before release; original real capture count, synthetic proportion, and benign session IDs absent | p. 184 (PDF p. 8), Sec. 4.2 + local CSV | `confirmed` (SMOTE applied) / `not documented` (base count, ratio, IDs) |
| **F3.1** | 3. Capture Intervals | Malware capture interval fixed at `10` dumps with a `15`-second gap per execution | p. 184 (PDF p. 8), Sec. 4.2 | `confirmed` |
| **F3.2** | 3. Capture Intervals | Malware start delay before dump 1, start-to-start vs end-to-start timing, and 2 GB dump write duration | Absent from pp. 177–188 (Sec. 4.1–4.3) | `not documented` |
| **F3.3** | 3. Capture Intervals | Benign capture interval, session duration, and repeated snapshot procedure prior to SMOTE | Absent from pp. 177–188 (Sec. 4.1–4.3) | `not documented` |
| **F4.1** | 4. Environment Configs | 64-bit Windows 10 VM (2 GB RAM) inside Oracle VirtualBox; Python + bash automation scripts | p. 184–185 (PDF p. 8–9), Sec. 4.1–4.3 | `confirmed` |
| **F4.2** | 4. Environment Configs | Benign applications opened during malware runs; exact app lists, Windows build, Defender/AV, network state, and VM parity | p. 184 (PDF p. 8), Sec. 4.1–4.2 (apps principle); details absent | `confirmed` (principle) / `not documented` (parity details) |
| **F5.1** | 5. Feature Extraction | Extracted via Volatility `2.6` + `VolMemLyzer-V2`; paper claims `58` total features (`26` new + `32` prior) | p. 182–183 (PDF p. 6–7), Sec. 3.2, Table 1 | `confirmed` |
| **F5.2** | 5. Feature Extraction | Table 1 lists `3` `Apihooks` features (`58` total), whereas released CSV has `55` numeric features (`Apihooks` missing) | p. 183 (PDF p. 7), Table 1 vs local CSV | `confirmed` (paper claims 58) / `not documented` (why 3 absent) |
| **F5.3** | 5. Feature Extraction | `svcscan.nservices` extreme univariate separation vs. undocumented VM/service acquisition parity; causal mechanism unverified | Absent from pp. 177–188 + empirical audit | `confirmed` (empirical distribution/AUC) / `not documented` (in paper) |
| **F6.1** | 6. Dataset Construction | `58,596` total records (`29,298` benign, `29,298` malicious); `2,916` VirusTotal samples across 15 families / 3 categories | p. 183–184 (PDF p. 7–8), Sec. 4.1, Table 2 | `confirmed` |
| **F6.2** | 6. Dataset Construction | Prose states `100–200` samples per family, contradicting Table 2 (`Transponder = 241`, `Shade = 220`) | p. 184 (PDF p. 8), Sec. 4.2 vs Table 2 | `confirmed` (internal contradiction) |
| **F6.3** | 6. Dataset Construction | Authors' own train/test split protocol, CV, and run-grouping; prose vs Table 5 runtime unit erratum (`0.008 ms` vs `0.008 s`) | p. 185–186 (PDF p. 9–10), Sec. 4.4, Table 5 | `not documented` (split) / `confirmed` (unit erratum) |
| **F6.4** | 6. Dataset Construction | Documented sample dependencies (10× within-run dumps, pre-release SMOTE) vs. unverified baseline parity & SHA-256 reuse | p. 184 (PDF p. 8), Sec. 4.2 + Section 7 | `confirmed` (dependencies) / `uncertain` (causal & provenance gaps) |
| **F7.1** | 7. Numerical Audit | Reconciliation of `58,596`, `58,062`, `29,231`, `28,831`, `2,916`, `29,298`, `+138`, `48`×20 runs, `557`/`5,570` test counts | Sec. 4.1–4.2, Table 2 + local files | `confirmed` (local arithmetic) / `uncertain` (`+138` & Table 2 mismatches) |
| **F8.1** | 8. Split & Streaming | Implications for split design, estimand separation, benign provenance, and non-chronological streaming | Synthesis of Sec. 1–7 | `confirmed` |

---

## 1. Memory Acquisition and Malware Execution Methodology

### Finding F1.1 — External Hypervisor Acquisition via Oracle VirtualBox
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.2 (*Creating Dataset*, bullet 2); Proceedings pp. 184–185 (PDF pp. 8–9), Section 4.3 (*Experimental Setup*). (General acquisition tools such as MAGNET RAM, ManTech Memory DD, FTK, and VM managers are listed only as framework examples in Section 3.1, p. 181 / PDF p. 5.)
- **Supporting Evidence / Direct Quotation:**
  - *"The memory dump can be activated outside the virtual machine, where the memory snapshot is captured from using the VirtualBox virtual machine management system. This ensures that the memory dump is not contaminated with a process usually not on the typical system."* (p. 184, Sec. 4.2)
  - *"A python code and a bash script are used to execute the malware samples on a 64-bit Windows 10 isolated virtual machine inside Oracle Virtual Box and captured the local machine’s memory dumps."* (pp. 184–185, Sec. 4.3)
- **Audit Interpretation (Separated from Authors' Statements):** Capturing physical RAM snapshots from the VirtualBox hypervisor layer outside the guest VM avoids introducing an in-guest acquisition binary (such as FTK Imager or Memoryze) into the captured memory image.
- **Verification Status:** `confirmed`

### Finding F1.2 — 2 GB Memory Images and Offline Feature Extraction on Kali Linux
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.1 (*Overview*) & Section 4.2 (*Creating Dataset*, bullets 3–4); Proceedings p. 185 (PDF p. 9), Section 4.4 (*Finalizing The Proposed Model*).
- **Supporting Evidence / Direct Quotation:**
  - *"...are executed in a VM with 2 GigaBytes of memory."* (p. 184, Sec. 4.1)
  - *"The third step consists of transferring the resulting memory dump files to a Kali Linux machine to perform the feature extraction using the VolMemLyzer with the 26 new features added to target malware obfuscation."* (p. 184, Sec. 4.2)
  - *"After the memory dumps were acquired, the VolMemLyzer feature extractor ran on all the memory dumped files in the folder and generated the resulting CSV file to be used in the ensemble learning system."* (p. 184, Sec. 4.2)
  - *"Furthermore, since the memory dump used for feature extraction is taken from a Windows10 system, the size of each memory dump is 2GB which is quite large. However, the resulting CSV files’ size is around 2KB, allowing for scalability in the proposed model."* (p. 185, Sec. 4.4)
- **Audit Interpretation (Separated from Authors' Statements):** Dataset generation was an offline batch workflow: 2 GB `.raw` dumps from VirtualBox were transferred to Kali Linux where `VolMemLyzer-V2` processed the directory of memory dumps into tabular CSV records. Live streaming extraction was not performed during dataset construction.
- **Verification Status:** `confirmed`

### Finding F1.3 — Omission of Snapshot Rollback, Pre-Dump Warm-Up Delay, and Execution Liveness Verification
- **Paper Location:** Absent across all 12 pages (Proceedings pp. 177–188); specifically omitted from Sections 4.1–4.3 (pp. 183–185).
- **Supporting Evidence / Direct Quotation:** No quotation documents VM clean-snapshot restoration between malware runs, post-launch wait time before dump `#1`, or verification that each sample successfully executed or persisted in memory. Sections 4.2–4.3 state only that *"this process was automated where 2,916 malware samples ... were executed in the VM"* (p. 184) using *"a python code and a bash script"* on *"an isolated virtual machine"* (pp. 184–185).
- **Audit Interpretation (Separated from Authors' Statements):** Without documented rollback and liveness checks, it cannot be verified from the paper whether any malware binaries failed to execute, exited prematurely, or remained inert without network connectivity yet still generated 10 `Malware`-labeled dumps, nor whether every execution started from an identical VM snapshot.
- **Verification Status:** `not documented`

---

## 2. Multiple Memory Samples Originating from the Same Execution, VM Session, or Malware Run

### Finding F2.1 — Ten Malicious Dumps Captured per Malware Execution
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.2 (*Creating Dataset*, bullet 2).
- **Supporting Evidence / Direct Quotation:**
  - *"To expand the dataset, this process was automated where 2,916 malware samples from three malware categories including Trojan Horse, Ransomware, and Spyware were executed in the VM. ... For each sample execution, 10 memory dumps, each with a 15 seconds gap, were captured to ensure no malware behaviour is left out, and extracted 29,298 malicious memory dumps."* (p. 184, Sec. 4.2)
  - *Independent Empirical Cross-Check ([cleaned_dataset.csv](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/cleaned_dataset.csv) & [test_indices (2).npy](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/test_indices%20(2).npy)):* Malicious `Filename` strings follow `<Category>-<Family>-<64-char SHA-256>-<dump_idx>.raw` (e.g., `Ransomware-Ako-00a14062c268b951b940b11b724f84f05547cd024a2ee24a2d0518cddd53e59d-1.raw` through `-10.raw`). In `cleaned_dataset.csv` (`28,831` malware rows), `2,709` `<Category>-<Family>-<SHA256>` identifiers (`run_id`) have `10` rows, `48` have `20` rows, `2` have `13` rows, and `147` have `1–9` rows (detailed in Section 7). Within the `9,955`-row test split (`test_indices`), all `5,570` malware rows derive from `557` distinct `run_id`s with `10` dumps each (`1.raw`..`10.raw`).
- **Audit Interpretation (Separated from Authors' Statements):** The `29,298` malicious records are not `29,298` independent malware binaries; they represent repeated temporal snapshots collected across `~2,916` executions (and `5,570` snapshots across `557` executions in `test_indices`). Consequently, row-level sample counts overstate the number of independent malware executions by approximately an order of magnitude, and evaluation protocols must explicitly distinguish the target estimand (Section 8.1).
- **Verification Status:** `confirmed`

### Finding F2.2 — Unexplained `+138` Discrepancy Between `2,916 × 10 = 29,160` and `29,298` Malicious Dumps
- **Paper Location:** Proceedings pp. 183–184 (PDF pp. 7–8), Section 4.1, Table 2, and Section 4.2.
- **Supporting Evidence / Direct Quotation:**
  - Table 2 (p. 184) sample counts sum to `948 + 982 + 986 = 2,916`, matching *"2,916 malware samples"* in Sec. 4.1 (p. 183) and Sec. 4.2 (p. 184).
  - Sec. 4.2 (p. 184) reports *"10 memory dumps"* per sample execution and *"extracted 29,298 malicious memory dumps."* Since `2,916 × 10 = 29,160`, there is an unexplained `+138` discrepancy (`29,298 - 29,160`).
- **Audit Interpretation (Separated from Authors' Statements):** As quantified in Section 7, `cleaned_dataset.csv` reveals `48` `run_id`s with `20` rows and `2` with `13` rows (containing `486` duplicated `Filename` strings with non-identical feature vectors), alongside `147` `run_id`s with fewer than `10` rows and `19` SHA-256 hashes shared across two categories. While these anomalies plausibly reflect multiple runs or filename collisions in raw acquisition, the `+138` excess in the raw `29,298` count cannot be reconciled conclusively without the original pre-deduplication capture logs and raw CSV.
- **Verification Status:** `uncertain` / `not documented`

### Finding F2.3 — Pre-Release SMOTE Application and Unverifiable Benign Session Identities
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.2 (*Creating Dataset*, bullet 2).
- **Supporting Evidence / Direct Quotation:**
  - *"For benign dumps, normal user behaviour is captured by using different applications in the machine and performed oversampling using SMOTE algorithm to make the dataset balanced. Unlike other oversampling methods, SMOTE does not generate duplicates instead produces synthetic values that are negligibly distinct from the actual values."* (p. 184, Sec. 4.2)
  - *Independent Empirical Cross-Check ([cleaned_dataset.csv](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/cleaned_dataset.csv)):* All `29,231` cleaned benign rows share the identical placeholder `Filename == "Benign"`. No capture timestamp, VM session ID, or real-vs-synthetic indicator exists in the released CSV. Both benign and malware subsets have non-integer values on the same `15` rate/average columns and integer values on the same `40` count columns.
- **Audit Interpretation (Separated from Authors' Statements):** The paper confirms that SMOTE was applied to the benign captures prior to dataset release to reach `29,298` benign records. However, the paper does **not** establish that every released benign record is synthetic, nor does it state the original number of real benign captures, the synthetic-to-real proportion, or how many benign VM sessions were captured. Because `Filename == "Benign"` carries no metadata, **benign session/execution identities and real-vs-synthetic status cannot be reconstructed from the released CSV**. Any train/validation/test partition of the benign rows therefore carries an **unknown degree of synthetic-neighbor dependence** (if SMOTE neighbors fall across partitions) as well as unquantifiable benign provenance—rather than a proven or precisely quantified leakage fraction.
- **Verification Status:** `confirmed` (SMOTE applied prior to release) / `not documented` (original benign capture count, synthetic proportion, and session IDs)

---

## 3. Capture Intervals and Repeated Memory Acquisition Procedures

### Finding F3.1 — Malicious Snapshot Cadence of 15 Seconds Across 10 Dumps
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.2 (*Creating Dataset*, bullet 2).
- **Supporting Evidence / Direct Quotation:**
  - *"For each sample execution, 10 memory dumps, each with a 15 seconds gap, were captured to ensure no malware behaviour is left out..."* (p. 184, Sec. 4.2)
- **Audit Interpretation (Separated from Authors' Statements):** Excluding dump serialization latency, 10 snapshots separated by 15 seconds span `9 × 15 = 135` seconds per execution. Because system-level counters change gradually over 15-second steps, dumps `-1.raw`..`-10.raw` from one run exhibit longitudinal dependence (for instance, in our `557` test malware runs, `504 / 557` or `90.5%` maintain a constant `svcscan.nservices` value across all 10 dumps).
- **Verification Status:** `confirmed`

### Finding F3.2 — Unspecified Pre-Capture Delay, Interval Reference Point, and Dump Write Duration
- **Paper Location:** Absent across all 12 pages (Proceedings pp. 177–188); omitted from Sections 4.1–4.3 (pp. 183–185).
- **Supporting Evidence / Direct Quotation:** No passage states the delay between binary launch and dump `#1`, whether `"each with a 15 seconds gap"` is measured start-to-start or end-to-start, or how long VirtualBox took to write each 2 GB dump.
- **Audit Interpretation (Separated from Authors' Statements):** True elapsed runtime per binary and exact intra-run sampling timing remain uncertain.
- **Verification Status:** `not documented`

### Finding F3.3 — Omitted Benign Capture Cadence and Repeated-Capture Protocol
- **Paper Location:** Absent across all 12 pages (Proceedings pp. 177–188); omitted from Sections 4.1–4.3 (pp. 183–185).
- **Supporting Evidence / Direct Quotation:** Sections 4.1 and 4.2 state only that *"for the creation of benign memory dumps, normal user behaviour is captured by using various applications in the machine"* (p. 184, Sec. 4.1) and *"using different applications in the machine and performed oversampling using SMOTE algorithm"* (p. 184, Sec. 4.2).
- **Audit Interpretation (Separated from Authors' Statements):** Whether the real benign captures were collected repeatedly at fixed intervals from a single VM session or across independent sessions prior to SMOTE cannot be verified.
- **Verification Status:** `not documented`

---

## 4. Benign and Malware Environment Configurations

### Finding F4.1 — Single Standardized 64-bit Windows 10 VirtualBox Environment (2 GB RAM)
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.1, Section 4.2 (bullet 2), and Section 4.3 (*Experimental Setup*).
- **Supporting Evidence / Direct Quotation:**
  - *"...are executed in a VM with 2 GigaBytes of memory."* (p. 184, Sec. 4.1)
  - *"The memory dump is captured from a Windows10 system rather than a windows XP or older system that is not used as much."* (p. 184, Sec. 4.2)
  - *"A python code and a bash script are used to execute the malware samples on a 64-bit Windows 10 isolated virtual machine inside Oracle Virtual Box and captured the local machine’s memory dumps."* (pp. 184–185, Sec. 4.3)
- **Audit Interpretation (Separated from Authors' Statements):** All documented captures originated from a single standardized Windows 10 (64-bit, 2 GB RAM) VirtualBox guest configuration, providing no OS-version, hardware, or RAM-size diversity.
- **Verification Status:** `confirmed`

### Finding F4.2 — Background Benign Applications Opened During Malware Execution, But Base-VM Parity Undocumented
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.1 & Section 4.2 (bullet 2).
- **Supporting Evidence / Direct Quotation:**
  - *"As it is important to have some benign processes executed during the malicious memory dump creation, different applications in Windows VM were opened along with executing the malware samples. This is done to make sure that the classifier is not able to determine the difference just based on the benign processes alone."* (p. 184, Sec. 4.2)
  - *"Similarly, for the creation of benign memory dumps, normal user behaviour is captured by using various applications in the machine."* (p. 184, Sec. 4.1)
  - **Undocumented environment details (absent from pp. 177–188):** Exact Windows 10 build/patch level, Volatility profile string, exact application lists opened in benign vs. malware runs, Windows Defender/antivirus/Firewall state, network/INetSim configuration, and **whether the exact same base VM image/snapshot and Windows service baseline were used for benign and malware captures**.
- **Audit Interpretation (Separated from Authors' Statements):** While the authors explicitly aimed to prevent classifiers from trivially detecting whether user applications were open, omission of base-VM image parity, patch build, and Windows service configuration leaves open whether subtle OS-level baseline differences existed between benign and malware capture sessions.
- **Verification Status:** `confirmed` (co-execution of benign applications intended) / `not documented` (app identity, OS build, AV/network state, and VM baseline parity)

---

## 5. Feature Extraction Methodology, Volatility Features, and `svcscan.nservices`

### Finding F5.1 — Extraction via Volatility 2.6 + `VolMemLyzer-V2` (Correcting Prior Note)
- **Paper Location:** Proceedings p. 178 (PDF p. 2), Sec. 1; p. 181 (PDF p. 5), Sec. 3.1; p. 182 (PDF p. 6), Sec. 3.2 (*Proposed Features*); pp. 184–185 (PDF pp. 8–9), Sec. 4.2 & Sec. 4.3.
- **Supporting Evidence / Direct Quotation:**
  - *"The first step in this model is to obtain the memory dump, which is compatible with the current Volatility version 2.6 (Vol, 2016) used for the framework with the VolMemLyzer (Lashkari et al., 2020). The memory dumps are then passed to the VolMemLyzer feature extractor, which uses Volatility to extract 58 features. Among these 58 features, the newly added 26 features specifically focus on targeting obfuscated and hidden malware, as explained in this section."* (p. 182, Sec. 3.2)
- **Audit Interpretation (Separated from Authors' Statements):** `VolMemLyzer-V2` relied on **Volatility 2.6** (`Vol, 2016`), not Volatility 3.  
  - **Explicit Erratum to Phase 2B Diagnostic File:** Line 321 of [dataset_separability_audit.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/phase2b/dataset_separability_audit.json#L321) informally referred to `"Volatility 3 service-count telemetry"`. Direct reading of Carrier et al. (2022) confirms **Volatility 2.6** was used (documented here without modifying historical Phase 2B outputs).
- **Verification Status:** `confirmed`

### Finding F5.2 — The 26 Newly Added Features (Table 1) vs. 55 Features in the Released Dataset (`Apihooks` Absent)
- **Paper Location:** Proceedings p. 182 (PDF p. 6), Section 3.2 (*Proposed Features*); Proceedings p. 183 (PDF p. 7), Table 1 (*Extended Feature List*).
- **Supporting Evidence / Direct Quotation:**
  - Section 3.2 (p. 182) names five categories—`Malfind`, `Ldrmodule`, `Handle`, `Process View`, and `API-hook`—and Table 1 (p. 183) lists **26 newly added features**: `Malfind` (3: `commitCharge`, `protection`, `uniqueInjections`), `Ldrmodule` (3: `avgMissingFromLoad`, `avgMissingFromInit`, `avgMissingFromMem`), `Handles` (11), `Process View` (6), and `Apihooks` (3: `nhooks`, `nhookInLine`, `nhooksInUsermode`).
  - *Independent Empirical Cross-Check ([cleaned_dataset.csv](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/cleaned_dataset.csv)):* The released CSV has `58` columns (`3` metadata/label columns: `Class`, `Category`, `Filename`; `55` numeric features across `pslist` [5], `dlllist` [2], `handles` [13], `ldrmodules` [6], `malfind` [4], `psxview` [14], `modules` [1], `svcscan` [7], `callbacks` [3]). All `3` `Apihooks` columns are absent (`58 - 3 = 55`).
- **Audit Interpretation (Separated from Authors' Statements):** The released CSV contains 55 predictive features rather than the 58 reported in Section 3.2 because the 3 `Apihooks` features are omitted, without explanation in the paper.
- **Verification Status:** `confirmed` (paper claims 58 features / Table 1 lists `Apihooks`) / `not documented` (reason `Apihooks` columns are absent from released CSV)

### Finding F5.3 — `svcscan.nservices`: Observed Distributions, Predictive Performance, Methodology Gaps, and Hypotheses
To maintain strict separation between established measurements and causal hypotheses, this finding divides evidence into four distinct layers:

1. **Observed Feature Distributions (Empirical Audit of `cleaned_dataset.csv` & `test_indices`):**
   - **Location:** Verified in [dataset_separability_audit.json](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/phase2b/dataset_separability_audit.json) and direct read-only inspection of [cleaned_dataset.csv](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/cleaned_dataset.csv).
   - **Malware (`28,831` cleaned rows across 15 families):** `93.02%` (`26,820 / 28,831`) report exact `svcscan.nservices = 389`; median = `389.0` across all 15 families (`94.0` to `395.0`; `1,403` at `385`, `362` at `378`, `71` at `392`). Within our `557` test malware runs (`5,570` rows), `504 / 557` (`90.5%`) exhibit zero variation in `svcscan.nservices` across all 10 dumps.
   - **Benign (`29,231` cleaned rows):** `99.51%` (`29,087 / 29,231`) report `svcscan.nservices >= 392`, distributed as: `395` (`21,455` rows), `392` (`7,238`), `393` (`224`), `394` (`170`), `388` (`85`), `389` (`25`), `391` (`21`), and `390` (`13`).
2. **Measured Predictive Performance (Empirical Audit):**
   - A single-feature threshold `svcscan.nservices <= 391` achieves **`99.62%` accuracy** (`57,843 / 58,062`: Benign recall `99.51%`, Malware recall `99.74%`) on the full cleaned dataset, and **`99.68%` accuracy** (`99.76%` at optimal threshold, `ROC-AUC = 0.996899`) on the `9,955`-row family-disjoint test split.
   - A second `svcscan` feature, `svcscan.kernel_drivers`, independently achieves `99.67%` 1-split test accuracy (`ROC-AUC = 0.994932`).
   - Note: Our frozen 29-feature schema ([feature_schema (1).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/feature_schema%20(1).json)) contains `4` `svcscan.*` features: `svcscan.nservices`, `svcscan.kernel_drivers`, `svcscan.nactive`, and `svcscan.process_services`.
3. **Authors' Documented Acquisition Methodology (Carrier et al., 2022):**
   - **Paper Location:** Absent from all 12 pages (Proceedings pp. 177–188). Neither `svcscan`, `nservices`, `kernel_drivers`, nor any Windows service-count feature is named, defined, or evaluated anywhere in the paper.
   - Section 3.2 (p. 182) and Table 1 (p. 183) describe only the `26` newly added features and cite `(Lashkari et al., 2020)` for the prior `32` `VolMemLyzer` features. Section 4.1–4.3 (pp. 183–185) documents external VirtualBox capture on Windows 10 (2 GB RAM), opening benign applications during malware runs, and separate benign capture followed by pre-release SMOTE, **without documenting base VM snapshot parity or Windows service configurations**.
4. **Hypotheses About the Cause (Unproven — Not Established by Evidence):**
   - **Plausible Hypothesis A (VM Baseline / Capture-Environment Confounding):** Benign and malware captures may have originated from slightly different VM base snapshots, Windows 10 configurations, or service states (e.g., `3`–`6` baseline services enabled or registered in benign sessions vs. `389` in malware runs), yielding a persistent `svcscan.nservices` offset unrelated to malware obfuscation.
   - **Alternative Hypothesis B (Automation / Execution-State Effect or Narrow Benign Pool):** Malware execution automation or service-stopping behavior under the malware test harness could alter registered SCM records or Volatility `svcscan` visibility, or the undisclosed benign capture pool could reflect only two underlying service profiles (`392` and `395`).
   - **Causal Restraint:** Because original raw memory dumps, VM configurations, and pre-SMOTE benign records are unavailable, **VM baseline confounding is a plausible hypothesis rather than a proven causal explanation**, and **no claim is made that SMOTE caused or amplified `svcscan` class separation**.
- **Verification Status:** `confirmed` (observed feature distributions & high empirical predictive power) / `not documented` (feature description & VM parity in Carrier et al., 2022) / `uncertain` (underlying causal mechanism)

---

## 6. Dataset Construction, Class Distribution, and Potential Sample Correlations

### Finding F6.1 — Dataset Size, 50/50 Class Balance, and 15-Family Breakdown
- **Paper Location:** Proceedings p. 177 (PDF p. 1), Abstract; pp. 183–184 (PDF pp. 7–8), Section 4.1 (*Overview*) & Table 2 (*Malware sample count*); p. 186 (PDF p. 10), Section 5 (*Conclusions*).
- **Supporting Evidence / Direct Quotation:**
  - *"In this research, a dataset (MalMemAnalysis-2022) of 58,596 records with 29,298 benign and 29,298 malicious records is created by capturing malicious as well as benign dumps. For capturing malicious memory dumps, 2,916 malware samples collected from VirusTotal that have different malware categories including Ransomware, Spyware, and Trojan Horse as listed in the Table 2..."* (pp. 183–184, Sec. 4.1)
  - Reported URL: `"https://www.unb.ca/cic/datasets/MalMem-2022.html"` (p. 184, Sec. 4.1).
  - Exact **Table 2** counts (p. 184): **Trojan Horse (`948`):** Zeus (`195`), Emotet (`196`), Refroso (`200`), scar (`200`), Reconyc (`157`); **Spyware (`982`):** 180Solutions (`200`), Coolwebsearch (`200`), Gator (`200`), Transponder (`241`), TIBS (`141`); **Ransomware (`986`):** Conti (`200`), MAZE (`195`), Pysa (`171`), Ako (`200`), Shade (`220`). Sum = `2,916`.
- **Audit Interpretation (Separated from Authors' Statements):** The paper documents a balanced `58,596`-row raw release (`29,298` Benign + `29,298` Malware).
- **Verification Status:** `confirmed`

### Finding F6.2 — Internal Contradiction Between Per-Family Cap Prose (`100–200`) and Table 2 (`241`, `220`)
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.2 (*Creating Dataset*, bullet 1) vs. Table 2.
- **Supporting Evidence / Direct Quotation:**
  - *"Based on the research, we have collected a minimum of 100 and a maximum of 200 malware samples from five different families in three malware categories: Trojan Horse, Ransomware, and Spyware."* (p. 184, Sec. 4.2)
  - Table 2 on the same page reports `Transponder = 241` and `Shade = 220`, exceeding the stated `200`-sample maximum.
- **Audit Interpretation (Separated from Authors' Statements):** The manuscript text and Table 2 are internally inconsistent on the maximum per-family sample count.
- **Verification Status:** `confirmed`

### Finding F6.3 — Authors' Evaluation Split Protocol Undocumented; Runtime Unit Erratum
- **Paper Location:** Proceedings p. 182 (PDF p. 6), Sec. 3.3; p. 185 (PDF p. 9), Sec. 4.4 (Tables 3–4, Figure 3); p. 186 (PDF p. 10), Table 5.
- **Supporting Evidence / Direct Quotation:**
  - Sec. 4.4 reports `99.00%` Accuracy / `99.02%` F1-Score (Abstract p. 177; Table 4 p. 185 reports `0.99` across Pre/Rec/F1/Acc for `NB, RF, DT -> LR`), without stating train/test split ratio, cross-validation strategy, random seed, or whether the 10 dumps per execution were grouped.
  - Sec. 4.4 (p. 185) reports *"0.008 milliseconds per sample"*, whereas Table 5 (p. 186: `50 samples = 0.4 Sec`, ..., `300 samples = 2.4 Sec`) gives `0.008 seconds` (`8 milliseconds`) per sample—a `1,000×` unit typo.
- **Audit Interpretation (Separated from Authors' Statements):** Carrier et al. (2022)'s reported accuracy cannot be audited for run-level grouping or SMOTE neighbor dependence across splits because their split methodology is undocumented.
- **Verification Status:** `not documented` (split protocol) / `confirmed` (runtime unit erratum)

### Finding F6.4 — Documented Structural Dependencies vs. Unverified Provenance & Causal Gaps
- **Paper Location:** Proceedings p. 184 (PDF p. 8), Section 4.2 + Sections 5 & 7 of this audit.
- **Supporting Evidence / Direct Quotation:**
  1. *Documented longitudinal malware structure:* `10` dumps separated by `15s` per malware execution (p. 184, Sec. 4.2).
  2. *Documented pre-release SMOTE step:* SMOTE applied to benign captures prior to dataset release (p. 184, Sec. 4.2), with unknown base count and unpreserved benign session IDs.
  3. *Undocumented / uncertain provenance details:* Undocumented VM baseline parity, `svcscan` feature dominance, `+138` raw dump discrepancy, `48` runs with 20 rows, and `19` cross-family SHA-256 hashes (Section 7).
- **Audit Interpretation (Separated from Authors' Statements):** Rows in CIC-MalMem-2022 cannot be assumed to be i.i.d. observations; however, empirical consequences must be separated into what is documented vs. what requires controlled sensitivity experiments.
- **Verification Status:** `confirmed` (items 1–2) / `uncertain` (causal role & undocumented provenance in item 3)

---

## 7. Numerical Consistency Verification and Dataset Reconciliation

### 7.1 Global Dataset & Frozen Split Reconciliation (`Conclusively Reconciled`)

Cross-checking Carrier et al. (2022) against [dataset_info.json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/dataset_info.json), [split_audit (3).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/split_audit%20(3).json), [cleaned_dataset.csv](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/cleaned_dataset.csv), and the `.npy` index arrays confirms exact internal arithmetic consistency from the offline handoff onward:

| Stage / Artifact | Total Rows | Benign Rows | Malware Rows | Verification Notes | Status |
| :--- | ---: | ---: | ---: | :--- | :--- |
| **Paper & Original Raw CSV (`MalMem2022.csv`)** | `58,596` | `29,298` | `29,298` | Matches Carrier et al. (2022, p. 183) & SHA-256 `cc7a637a...` in `dataset_info.json` | `confirmed` |
| **Exact-Duplicate Removal (`dataset_info.json`)** | `-534` | `-67` | `-467` | Exact equality across all columns (`534 = 67 + 467`); raw CSV absent locally | `confirmed` (logged) |
| **Cleaned Dataset (`cleaned_dataset.csv`)** | **`58,062`** | **`29,231`** | **`28,831`** | `29,298 - 67 = 29,231`; `29,298 - 467 = 28,831`; `29,231 + 28,831 = 58,062` | `confirmed` |
| **Train Split (`train_indices (2).npy`)** | `39,312` | `20,461` | `18,851` | 10 malware families; `0` row overlap with val/test | `confirmed` |
| **Validation Split (`validation_indices (2).npy`)** | `8,795` | `4,385` | `4,410` | 2 malware families (`Spyware-Transponder`, `Trojan-Scar`) | `confirmed` |
| **Test Split (`test_indices (2).npy`)** | **`9,955`** | **`4,385`** | **`5,570`** | 3 malware families (`Ransomware-Ako`, `Spyware-180solutions`, `Trojan-Reconyc`) | `confirmed` |
| **Split Sum Check (`Train + Val + Test`)** | **`58,062`** | **`29,231`** | **`28,831`** | Exact `100%` partition across all `0..58,061` indices (`union_complete = true`) | `confirmed` |
| **Test Malware Execution Check** | `5,570` mal | — | **`557` runs** | `557` unique `run_id`s × exactly `10` dumps (`557` each of `1.raw`..`10.raw`), `0` dup filenames | `confirmed` |

### 7.2 Cleaned Malware Run-Level & Per-Family Reconciliation (`cleaned_dataset.csv`)

Grouping `cleaned_dataset.csv` malware rows (`28,831` rows) by `run_id = <Category>-<Family>-<SHA256>` yields `2,906` unique `run_id`s (`28,345` unique `Filename` strings and `2,887` unique raw SHA-256 hashes), partitioned exactly as:
- `2,709` `run_id`s with `10` rows each = `27,090` rows
- **`48`** `run_id`s with **`20`** rows each = `960` rows (`46` in `Spyware-Transponder`, `2` in `Trojan-Zeus`; `480` filenames appear twice = `960` rows with distinct feature values)
- `2` `run_id`s with `13` rows each = `26` rows (both in `Ransomware-Shade`, containing `6` duplicated filenames = `12` rows; total duplicated-filename malware rows = `960 + 12 = 972` across `486` filenames)
- `147` `run_id`s with `1–9` rows = `755` rows (`13×1`, `13×2`, `17×3`, `15×4`, `20×5`, `23×6`, `16×7`, `15×8`, `15×9`)
- Exact sum checks: `2,709 + 48 + 2 + 147 = 2,906` `run_id`s; `27,090 + 960 + 26 + 755 = 28,831` rows.

Per-family comparison between Paper Table 2 (`2,916` binaries) and `cleaned_dataset.csv` (`28,831` rows):

| Category (Paper Table 2 Name) | Table 2 Binaries (`T2`) | `T2 × 10` Expected | Cleaned Unique `run_id` | Cleaned Rows | Diff (`Rows - T2×10`) | Dup-Filename Rows (`486` FNs) | `run_id`s with 20 Rows |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Ransomware-Ako` (Test) | `200` | `2,000` | `200` | `2,000` | `0` | `0` | `0` |
| `Ransomware-Conti` (Train) | `200` | `2,000` | `200` | `1,988` | `-12` | `0` | `0` |
| `Ransomware-Maze` (Train) | `195` | `1,950` | `176` | `1,754` | `-196` | `0` | `0` |
| `Ransomware-Pysa` (Train) | `171` | `1,710` | `192` | `1,659` | `-51` | `0` | `0` |
| `Ransomware-Shade` (Train) | `220` | `2,200` | `229` | `2,128` | `-72` | `12` | `0` (`2` at 13) |
| `Spyware-180solutions` (Test) | `200` | `2,000` | `200` | `2,000` | `0` | `0` | `0` |
| `Spyware-CWS` (Train) | `200` | `2,000` | `200` | `2,000` | `0` | `0` | `0` |
| `Spyware-Gator` (Train) | `200` | `2,000` | `216` | `1,995` | `-5` | `0` | `0` |
| `Spyware-TIBS` (Train) | `141` | `1,410` | `141` | `1,410` | `0` | `0` | `0` |
| `Spyware-Transponder` (Val) | `241` | `2,410` | `195` | `2,410` | `0` | `920` | **`46`** |
| `Trojan-Emotet` (Train) | `196` | `1,960` | `200` | `1,967` | `+7` | `0` | `0` |
| `Trojan-Reconyc` (Test) | `157` | `1,570` | `157` | `1,570` | `0` | `0` | `0` |
| `Trojan-Refroso` (Train) | `200` | `2,000` | `200` | `2,000` | `0` | `0` | `0` |
| `Trojan-Scar` (Val) | `200` | `2,000` | `200` | `2,000` | `0` | `0` | `0` |
| `Trojan-Zeus` (Train) | `195` | `1,950` | `200` | `1,950` | `0` | `40` | **`2`** |
| **TOTAL** | **`2,916`** | **`29,160`** | **`2,906`** | **`28,831`** | **`-329`** | **`972`** | **`48`** |

**Additional Cross-Category SHA-256 Finding:** `19` raw SHA-256 hashes appear under two distinct family labels (`2,906 - 2,887 = 19`): **`9` cross split boundaries** (`7` shared across `train` [`Trojan-Emotet`] and `test` [`Spyware-180solutions`, `70` test rows]; `2` shared across `train` [`Trojan-Emotet`] and `val` [`Spyware-Transponder`, `20` val rows]; `0` across `val` and `test`), and **`10` appear under two categories strictly within `train`** (`3` with `Ransomware-Pysa`, `3` with `Spyware-CWS`, `3` with `Ransomware-Conti`, `1` with `Ransomware-Shade`). Consequently, the family-disjoint split does **not** strictly guarantee binary-hash independence across `train`/`val`/`test`. Because pure online streaming learners do **not** train on `train_indices` (and all `557` test malware runs have `557` distinct SHA-256 hashes), this cross-category hash reuse does not enter online model updates directly, though it does affect `train_indices` (`preprocessor.joblib` fitting and offline training). Full hash-level verification is documented in [Stage_1B_Final_PreExecution_Check.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_Final_PreExecution_Check.md).

### 7.3 Items Flagged as CANNOT Be Reconciled Conclusively

The following items **cannot be reconciled conclusively** from Carrier et al. (2022) and our locally available files:

1. **Unexplained `+138` Raw Malware Dump Discrepancy (`29,298` reported vs. `2,916 × 10 = 29,160`):** Unresolvable because the raw uncleaned `MalMem2022.csv` (`58,596` rows, `/Users/shivanimr/Desktop/datasets/MalMem2022.csv`) and the authors' execution logs are not present locally; thus, we cannot inspect the `467` removed duplicate malware rows or raw per-family row counts before deduplication.
2. **Mismatches Between Table 2 Binaries (`2,916`) and Cleaned Unique `run_id`s (`2,906`) / Unique SHA-256s (`2,887`):** Several families contain *more* unique `run_id`s in `cleaned_dataset.csv` than reported in Table 2 (`Pysa`: `192` vs `171`; `Gator`: `216` vs `200`; `Shade`: `229` vs `220`; `Emotet`: `200` vs `196`; `Zeus`: `200` vs `195`), while `Maze` has fewer (`176` vs `195`) and `Transponder` (`195` unique hashes + `46` doubled runs = `241`) matches Table 2 only if doubled runs were counted as separate executions. Meanwhile `Trojan-Emotet` has `1,967` cleaned rows vs `1,960` expected from Table 2 (`+7`). Without original dataset build logs, exact root causes cannot be confirmed.
3. **Origin of Benign Counts (`29,298` raw / `29,231` cleaned):** Impossible to determine how many rows were original real benign captures versus SMOTE-generated synthetic rows.

---

## 8. Implications for Shuffled Splits, Evaluation Estimands, and Online Streaming

### 8.1 Distinguishing the Three Evaluation Estimands on Repeated Malware Observations
Because `cleaned_dataset.csv` contains 10 repeated snapshots per malware execution (`557 × 10 = 5,570` in `test_indices`), streaming evaluation must explicitly distinguish three distinct estimands rather than treating every repeated-observation effect automatically as `"leakage"`:

- **Estimand 1 — Classification of Repeated Observations from Known Executions:** *Given prior observations of a running binary or host infection, how accurately does the model classify subsequent snapshots of that same execution?* In real-world continuous memory monitoring where a host is sampled periodically, repeated snapshots of active malware runs are a legitimate deployment scenario.
- **Estimand 2 — Generalization to Unseen Malware Executions:** *How accurately does the model classify the first observed snapshot of a previously unseen malware execution (or unseen family) prior to training on any snapshot from that execution?*
- **Estimand 3 — Online Adaptation During Repeated Observations:** *How rapidly do prequential recall and calibration improve from dump `#1` to dump `#10` when an incremental learner receives feedback during an ongoing execution?*

Under the current shuffled `9,955`-row stream (`seed=42`), all 10 dumps per execution are interleaved across the stream, so cumulative metrics average across **a mixture of Estimands 1, 2, and 3**. This becomes scientifically misleading **only** if high cumulative accuracy (`>99.5%`) is claimed as a pure measure of Estimand 2 (unseen-execution generalization). Sensitivity Experiments **E3** and **E4** in [Dataset_Validity_Sensitivity_Study_Design.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Design.md) are designed to disentangle these estimands cleanly.

### 8.2 Split Integrity, Benign Provenance Limitations, and `StandardScaler` Exposure
- **Malware Run & Family Separation (`confirmed` in [split_audit (3).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/split_audit%20(3).json)):** Unlike naive row-level random 80/20 splits on CIC-MalMem-2022, our external handoff indices keep `0` malware `run_id` overlap across `train`, `validation`, and `test`, and hold out 3 distinct test families (`Ransomware-Ako`, `Spyware-180solutions`, `Trojan-Reconyc`). (Seven raw SHA-256 hashes appear under both `Trojan-Emotet` [train] and `Spyware-180solutions` [test], which is noted for transparency, though online streaming models never train on `train_indices`.)
- **Benign Provenance & Synthetic-Neighbor Dependence (`uncertain`):** Because Carrier et al. (2022) applied SMOTE before release and all benign rows have `Filename == "Benign"`, real vs. synthetic benign observations cannot be separated, benign execution/session independence cannot be enforced or verified, and partitions of benign rows may share synthetic nearest-neighbor proximity. Because our online learners do not train on offline `train_indices` (`39,312` rows), offline-train SMOTE overlap is avoided during streaming prediction; only `preprocessor.joblib` (`StandardScaler`) was fit on `train_indices`, and synthetic-neighbor structure may still exist within the `4,385` benign stream rows themselves.

### 8.3 ADWIN Drift Monitoring & Active Learning Query Dynamics
- While repeated observations (up to 10 snapshots per run) and strong feature separability *may* smooth error rates and reduce query uncertainty, **no causal claim is made here that repeated observations or SMOTE caused `0` ADWIN alerts on ARF/OB or determined the active-learning query counts**. Testing whether execution repetition alters ADWIN alert rates or error trajectories requires a controlled comparison between shuffled multi-dump, execution-grouped, and 1-dump-per-execution streams (Section 8.1 and E3/E4).

### 8.4 Absence of Authentic Chronological Order & Drift Framing
- Neither malware executions nor benign rows preserve authentic inter-run wall-clock capture timestamps in CIC-MalMem-2022. Consequently, shuffled or reordered slices of `test_indices` cannot establish real-world temporal concept drift; any drift evaluations on this dataset must be explicitly framed as **constructed regime-shift or family-introduction experiments** (consistent with Phase 2B Priority 5).

---

## 9. Dataset Validity Risk Matrix

| Risk Item | Risk Description | Supporting Evidence | Confidence Level | Potential Effect on Existing Results | Quantifiable with Available Data? | Recommended Sensitivity Experiment |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Repeated malware observations** | Each test malware execution contributes `10` snapshots (`557 × 10 = 5,570`); shuffled stream mixes Estimands 1, 2, and 3 | Carrier et al. (2022), p. 184, Sec. 4.2 (*"10 memory dumps, each with a 15 seconds gap"*); `test_indices` (`557` runs × `10` dumps) | **High** | May raise apparent prequential accuracy/recall relative to single-snapshot unseen-execution evaluation and alter error dynamics | **Yes (for Malware)** — via `run_id` grouping (`Filename`); benign ungrouped | **E3** (1 dump per malware run) & **E4** (contiguous execution blocks + dump #1 vs #2–10) |
| **2. Pre-release benign SMOTE** | Benign class (`29,298` raw / `29,231` cleaned) reflects SMOTE applied before release from an undisclosed real capture count; synthetic proportion unknown | Carrier et al. (2022), p. 184, Sec. 4.2 (*"performed oversampling using SMOTE algorithm"*) | **High** (SMOTE used) / **Low** (exact impact) | Unknown synthetic-neighbor dependence across partitions and lower intra-class benign diversity inside the stream | **No** — real vs. synthetic benign labels were stripped before release | Explicit limitation disclosure; external/unresampled dataset validation in future work |
| **3. Missing benign session identities** | All `29,231` benign rows share `Filename == "Benign"` with no VM session ID, timestamp, or capture group | `cleaned_dataset.csv`: `Filename.nunique() == 1` for Benign (`29,231` rows) | **High** | Prevents execution-independent deduplication or block grouping for benign class; creates class-asymmetric execution controls in sensitivity tests | **No** — benign session IDs cannot be reconstructed from CSV | Document asymmetric limitation in **E3** / **E4** protocols (no false claims of benign independence) |
| **4. `svcscan` feature dominance** | `svcscan.nservices <= 391` alone yields `99.68%` (`99.76%` optimal) test accuracy (`AUC = 0.9969`); `svcscan.kernel_drivers` yields `99.67%` (`AUC = 0.9949`) | `dataset_separability_audit.json`; `93.02%` malware = `389`, `99.51%` benign >= `392` (`58,062` rows) | **High** (empirical dominance) | High classifier accuracy may rest primarily on service-count differences (`4` features) rather than deeper obfuscation artifacts (`malfind`, `ldrmodules`, etc.) | **Yes** — by ablation and controlled feature masking on the 29-feature schema | **E1** (drop `svcscan.nservices`), **E2** (drop all 4 `svcscan.*`), **E5** (29-dim service masking) |
| **5. Undocumented VM baseline parity** | Paper omits OS build, base snapshot parity, service configuration, AV/Defender, and network simulation parity between benign and malware VMs | Carrier et al. (2022), pp. 177–188, Sec. 4.1–4.3 (none documented; `svcscan` absent) | **Medium** (gap confirmed; causality uncertain) | If benign and malware VMs differed systematically in base Windows services, cross-environment generalization would drop outside this sandbox | **No** — original `.raw` dumps and VirtualBox snapshots unavailable | Indirect probe via **E1**, **E2**, **E5** + explicit methodological limitation disclosure |
| **6. Missing `Apihooks` features** | Paper claims `58` features including `3` `Apihooks` features (`Table 1`, p. 183); released CSV has `55` numeric features (`Apihooks` absent) | Carrier et al. (2022), p. 182–183 vs. `cleaned_dataset.csv` (`55` numeric columns) | **High** | No impact on our 29-feature runs (which never used `Apihooks`), but contradicts any literature claim that CIC-MalMem-2022 includes API-hook features | **N/A** (missing from source CSV) | Terminology/documentation correction only |
| **7. Missing authentic chronological timestamps** | Dataset provides no inter-run wall-clock timestamps and benign SMOTE rows lack temporal origin | Carrier et al. (2022), pp. 177–188 + `cleaned_dataset.csv` schema | **High** | Standard shuffled stream cannot test authentic temporal concept drift or chronological deployment ordering | **No** (authentic time absent); regime shifts can be constructed | Preserve Phase 2B constructed regime-shift framing; never claim real temporal drift |
| **8. Malware count & hash discrepancies** | `+138` raw dump mismatch (`29,298` vs `29,160`); `48` runs with `20` rows (`486` dup filenames); Table 2 vs cleaned run counts; `19` cross-family SHA-256s (`7` train/test) | Section 7.2–7.3 reconciliation of Table 2 vs `cleaned_dataset.csv` | **High** (counts) / **Low** (root cause) | Minor ambiguity in per-family sample provenance; `7` shared SHA-256s between train (`Trojan-Emotet`) and test (`Spyware-180solutions`) do not enter pure online learners | **Partially** — deduplicated filename/hash sensitivity possible on cleaned CSV; raw `+138` unresolvable | Document in Section 7; optional deduplication check excluding cross-category SHA-256s if needed |
