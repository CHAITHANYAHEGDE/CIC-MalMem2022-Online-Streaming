# Stage 1B Final Pre-Execution Verification — Dataset Validity Sensitivity Study

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Verification Date:** 2026-12-17  
**Verification Scope:** Read-only verification of (1) Binary Hash Independence, (2) `svcscan` Feature Scope, and (3) E3/E4 Fairness & Zero Future-Information Leakage prior to any execution of Experiments E1–E5.  
**Reference Artifacts Verified:**  
- [cleaned_dataset.csv](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/cleaned_dataset.csv)  
- [feature_schema (1).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/feature_schema%20(1).json)  
- [split_audit (3).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/split_audit%20(3).json), [leakage_audit (2).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/leakage_audit%20(2).json)  
- [train_indices (2).npy](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/train_indices%20(2).npy), [validation_indices (2).npy](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/validation_indices%20(2).npy), [test_indices (2).npy](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/test_indices%20(2).npy)  
- [preprocessor.joblib](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/preprocessor.joblib)  
- [10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py)  
- [Dataset_Validity_Sensitivity_Study_Design.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Design.md)  
- [Stage_1B_CIC_MalMem_Dataset_Audit.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Stage_1B_CIC_MalMem_Dataset_Audit.md)

---

## 1. Binary Hash Independence Verification

### 1.1 Summary of Exact Verification Findings
Inspection of all `28,831` cleaned malware rows in `cleaned_dataset.csv` across `train_indices` (`18,851` malware rows; `1,944` unique SHA-256 hashes), `validation_indices` (`4,410` malware rows; `395` unique SHA-256 hashes), and `test_indices` (`5,570` malware rows; `557` unique SHA-256 hashes) establishes:

- **Total SHA-256 hashes appearing under `>1` `Category`:** **`19`** (every case pairs `Trojan-Emotet` in `train` with another malware family).
- **Total SHA-256 hashes appearing across `>1` split (`train` / `validation` / `test`):** **`9`**:
  - **`7` SHA-256 hashes shared between `train` and `test`** (`67` train rows in `Trojan-Emotet` vs. `70` test rows in `Spyware-180solutions`, representing `70 / 5,570 = 1.26%` of test malware and `70 / 9,955 = 0.70%` of the test stream).
  - **`2` SHA-256 hashes shared between `train` and `validation`** (`20` train rows in `Trojan-Emotet` vs. `20` validation rows in `Spyware-Transponder`).
  - **`0` SHA-256 hashes shared between `validation` and `test`.**
- **Total multi-category SHA-256 hashes confined strictly within `train`:** **`10`** (`3` shared with `Ransomware-Pysa`, `3` with `Spyware-CWS`, `3` with `Ransomware-Conti`, `1` with `Ransomware-Shade`).
- **Exact Feature-Row Overlap Among the `7` Train↔Test Shared Hashes:** **`0`** exact 29-feature matches exist between those `67` train rows and `70` test rows (`uniq29 == total rows` for every single one of the `19` multi-category hashes), indicating distinct VM executions rather than duplicated feature vectors across splits.
- **Within-Test SHA-256 Uniqueness:** Inside `test_indices` (`5,570` malware rows), all `557` malware `run_id`s correspond to **`557` strictly distinct SHA-256 hashes** (`10` dumps each; `0` shared hashes across test families).

### 1.2 Complete Register of the 19 Multi-Category SHA-256 Hashes

#### A. Cross-Split Overlapping SHA-256 Hashes (`9` Hashes)

| # | Exact SHA-256 Hash | Split Locations | Associated Family/Category Labels (Row Counts) | Total Rows | Unique 29-Feat Vectors |
| :---: | :--- | :--- | :--- | :---: | :---: |
| **1** | `0ac65ef522fce501a7328c5461e241105f07b24b281107cf88e04d5b8ceae8b2` | `train`, `test` | `Trojan-Emotet` (`10`), `Spyware-180solutions` (`10`) | `20` | `20` |
| **2** | `0cd0fbba001b8627976e5aeee0c982e446c85869a09f7bfa9a38d4100427e724` | `train`, `test` | `Trojan-Emotet` (`7`), `Spyware-180solutions` (`10`) | `17` | `17` |
| **3** | `0e39013d7ad8d9747b0cee02ff8ec471edd1dfe2648c0dd9aece1e3ceda55087` | `train`, `test` | `Trojan-Emotet` (`10`), `Spyware-180solutions` (`10`) | `20` | `20` |
| **4** | `0e849a92eeec9329959842a0cd52565b4bafd2d9b37f72c1e48461ea8c6fe875` | `train`, `test` | `Trojan-Emotet` (`10`), `Spyware-180solutions` (`10`) | `20` | `20` |
| **5** | `0ed1b9d72a061afb7b9ba53a204b71fc5f49f3ebe64e25aadbbe11bebbd9217e` | `train`, `test` | `Trojan-Emotet` (`10`), `Spyware-180solutions` (`10`) | `20` | `20` |
| **6** | `0fce3922da54c3485156c7275d797468dafd73599bd813ab02b103ba3f1cb2c6` | `train`, `test` | `Trojan-Emotet` (`10`), `Spyware-180solutions` (`10`) | `20` | `20` |
| **7** | `1b282f412e5c5c8509d12cb4976213dcbcfc38771253ab6def1cc94ef20669b4` | `train`, `test` | `Trojan-Emotet` (`10`), `Spyware-180solutions` (`10`) | `20` | `20` |
| **8** | `0a036719de83787e5124f1ff9fa01cbd6456d36b5c6cc4f679b3d153509d5383` | `train`, `validation` | `Trojan-Emotet` (`10`), `Spyware-Transponder` (`10`) | `20` | `20` |
| **9** | `1bb5b6e08b5a0e42b9f831b78d5da393b16f96c8806d21a761af8eef43add193` | `train`, `validation` | `Trojan-Emotet` (`10`), `Spyware-Transponder` (`10`) | `20` | `20` |

#### B. Within-Train-Only Multi-Category SHA-256 Hashes (`10` Hashes)

| # | Exact SHA-256 Hash | Split Locations | Associated Family/Category Labels (Row Counts) | Total Rows | Unique 29-Feat Vectors |
| :---: | :--- | :--- | :--- | :---: | :---: |
| **10** | `0a80c1f76fcc54ad05f1c864423caf63f18a1d77fe3deb7e8aafbe6b3cf294bd` | `train` only | `Trojan-Emotet` (`10`), `Ransomware-Pysa` (`10`) | `20` | `20` |
| **11** | `0aefebdf6946c36df5dbd9f419a4ad2d4480d6016fa8493256ff0979807ba23c` | `train` only | `Trojan-Emotet` (`10`), `Ransomware-Pysa` (`10`) | `20` | `20` |
| **12** | `0ed8e0d9f83bb9c6085493aa03dd450f8e621e14d8d9b6e364cd5d8abf07822c` | `train` only | `Trojan-Emotet` (`10`), `Ransomware-Pysa` (`10`) | `20` | `20` |
| **13** | `0aa3626ec507e707ea2286a416822cd02d5c36e17342a16ed07ea3752ed8814a` | `train` only | `Trojan-Emotet` (`10`), `Spyware-CWS` (`10`) | `20` | `20` |
| **14** | `0c6925fbf3c19542bdb8e7a09567154e72489207c36afe25ca1538dacd09a7dd` | `train` only | `Trojan-Emotet` (`9`), `Spyware-CWS` (`10`) | `19` | `19` |
| **15** | `0d10b19f0ce96a0f35bf7d128481222df2fc0c7a4a6cbe0d6df5500bda9432fd` | `train` only | `Trojan-Emotet` (`10`), `Spyware-CWS` (`10`) | `20` | `20` |
| **16** | `0e18a2ccb59638abd40543c9b23e9abb3edec718aff4386f60255a45a7a1838e` | `train` only | `Trojan-Emotet` (`8`), `Ransomware-Conti` (`10`) | `18` | `18` |
| **17** | `0eabd24d82b8cd6ca9fb556531c07030ad451ff532aab42a47e26e5ef8223ffe` | `train` only | `Trojan-Emotet` (`10`), `Ransomware-Conti` (`10`) | `20` | `20` |
| **18** | `1a4197366ff827cea2cd97df2a0cd3d93d8625872423a50bd2503280919fbeaa` | `train` only | `Trojan-Emotet` (`10`), `Ransomware-Conti` (`10`) | `20` | `20` |
| **19** | `0c8aa900028e70d4bdfd7ddeb0ead1112f76fb2e006706e9083c81842ba604d8` | `train` only | `Trojan-Emotet` (`10`), `Ransomware-Shade` (`2`) | `12` | `12` |

### 1.3 Does the Family-Disjoint Split Guarantee Binary-Hash Independence?
**No.** As confirmed in [split_audit (3).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/split_audit%20(3).json) and [leakage_audit (2).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/leakage_audit%20(2).json), the frozen split guarantees **zero `Category`-string overlap** (`family_overlap = 0`) and **zero cleaned-row-index overlap** (`exact_row_overlap = 0`). It does **not** guarantee raw binary SHA-256 independence across splits because Carrier et al. (2022) assigned `19` identical SHA-256 binaries to two different `Category` prefixes, `9` of which cross split boundaries (`7` `train ↔ test`, `2` `train ↔ validation`).

### 1.4 Implications for Existing Results
1. **Offline Handoff Models (`final_model.joblib`, `offline_metrics.json`):** `70 / 5,570` (`1.26%`) of test malware observations come from `7` SHA-256 binaries whose earlier executions appear in `train_indices` under `Trojan-Emotet`. Although exact 29-feature row overlap between those train and test rows is `0`, offline unseen-binary generalization claims must explicitly disclose this `1.26%` cross-split hash overlap.
2. **Online Streaming Experiments ([10_capymoa_streaming.py](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/10_capymoa_streaming.py), `outputs/verified_v2/`, `outputs/phase2b/`):** Online learners initialize from scratch and train **exclusively** on `test_indices` (`9,955` instances) in strict predict-before-train order; they never observe labels or training updates from `train_indices` or `validation_indices`, and inside `test_indices` all `557` malware runs have `557` distinct SHA-256 hashes. The only upstream contact with `train_indices` is the unsupervised `StandardScaler` (`preprocessor.joblib`), where those `67` training rows account for `67 / 39,312 = 0.17%` of fitted feature means/variances (plus the external offline feature-selection step whose script provenance remains unverified). Therefore, this finding does **not** invalidate online streaming comparisons or block E1–E5, provided papers state "family-disjoint split with 7 shared cross-category SHA-256 hashes between offline train and test (`0` within-test duplicates)" rather than claiming strict cross-split binary-hash independence.

---

## 2. `svcscan` Feature Scope Reconciliation

Read-only verification of `cleaned_dataset.csv`, [feature_schema (1).json](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/feature_schema%20(1).json), and [preprocessor.joblib](file:///Users/chaithanyahegde/Downloads/Final%20offline%20cicmalmem/preprocessor.joblib) (`StandardScaler`, `n_features_in_ = 29`, `feature_names_in_ == schema["features"]` verified `True`) yields a 100% unambiguous feature reconciliation:

| # | Dataset Column Name | In 55-Feature CSV? | In 29-Feature Schema (`index`)? | Baseline (`29`) | **E1** (`28`) | **E2** (`25`) | **E5** (`29` masked) |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `svcscan.nservices` | Yes | **Yes (`index 0`)** | Included | **REMOVED** | **REMOVED** | **MASKED** |
| 2 | `svcscan.kernel_drivers` | Yes | **Yes (`index 1`)** | Included | Retained | **REMOVED** | **MASKED** |
| 3 | `svcscan.nactive` | Yes | **Yes (`index 13`)** | Included | Retained | **REMOVED** | **MASKED** |
| 4 | `svcscan.process_services` | Yes | **Yes (`index 16`)** | Included | Retained | **REMOVED** | **MASKED** |
| 5 | `svcscan.fs_drivers` | Yes | No (excluded upstream) | — | — | — | — |
| 6 | `svcscan.shared_process_services` | Yes | No (excluded upstream) | — | — | — | — |
| 7 | `svcscan.interactive_process_services` | Yes | No (excluded upstream) | — | — | — | — |

- **E1 Explicit Removal (`1` feature removed → `28` retained):** `['svcscan.nservices']` (`index 0` in `feature_schema (1).json`).
- **E2 Explicit Removal (`4` features removed → `25` retained):** `['svcscan.nservices', 'svcscan.kernel_drivers', 'svcscan.nactive', 'svcscan.process_services']` (`indices 0, 1, 13, 16` in `feature_schema (1).json`).
- **Preprocessing Invariance Rule:** Every experiment transforms `df[feats29]` once using the frozen `train_indices`-fit `preprocessor.joblib` (`X_29 = preprocessor.transform(df[feats29])`), and then selects retained column indices (`[i for i in range(29) if i not in removed_idx]`) for E1/E2 or applies masking on `indices [0, 1, 13, 16]` for E5. No scaler is ever refitted on `test_indices`.

---

## 3. E3 / E4 / E5 Fairness and Zero-Future-Information Verification

Audit of [Dataset_Validity_Sensitivity_Study_Design.md](file:///Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/research_documentation/Dataset_Validity_Sensitivity_Study_Design.md) against all four fairness criteria identified two subtle methodological tightenings, both applied directly to the design document prior to execution:

1. **Malware execution independence NOT generalized to benign records:** **PASS.** Both E3 and E4 explicitly restrict execution deduplication/block grouping to the malware class (`557` `run_id`s) and prohibit describing E3 or E4 as "fully execution-independent," because all `4,385` test benign records carry `Filename == "Benign"` with no session identifiers or real-vs-SMOTE flags.
2. **Matched-count and full-benign analyses reported separately:** **PASS (Tightened via `E3a-LengthMatched-10x`).** E3 separates `E3a` (`557` deduplicated malware + `438` benign = `995`, matching the `55.95%` test-stream malware prior) from `E3b` (`557` deduplicated malware + `4,385` full benign = `4,942`, `11.27%` malware).
   - *Tightening Applied:* A naive random subsample of `557` repeated malware rows draws on average only `~1.58` dumps per represented run (`557` out of `557` runs), failing to preserve the `10×` intra-execution repetition structure of the full stream. `E3a` therefore pairs the `557`-run deduplicated arms against **`E3a-LengthMatched-10x`**: sample **`56` complete malware `run_id`s × `10` dumps = `560` malware rows + `440` benign rows = `1,000` instances per seed** (`56.0%` Malware, exact `10×` repetition preserved at matched horizon `N ≈ 1,000`).
3. **Model initialization, preprocessing, seeds, and predict-then-train controlled:** **PASS.** Every `(experiment, arm, model, seed)` instantiates a fresh CapyMOA learner, fixes seeds `42..46` for both stream construction and learners, uses `OnlineStreamAdapter` with frozen `preprocessor.joblib` (`train_indices`-fit only), uses deterministic block-boundary benign slot interleaving in `E4a` (`558` inter-block slots around `557` malware blocks: `479` slots × `8` benign + `79` slots × `7` benign = `4,385` benign rows), and enforces `PrequentialEvaluator` predict → evaluate → train ordering (`metrics_utils.py`).
4. **No future labels or future test information influence preprocessing or predictions:** **PASS (Tightened via `E5b`).**
   - *Tightening Applied:* In the initial draft of `E5b`, permuting the `4` `svcscan.*` columns across all `9,955` rows of `test_indices` would assign instance $t$ feature values drawn from future test indices $t' > t$ (even without using test labels). `E5b` has been updated to **`TrainMarginal-Masked-29`**: each masked `svcscan.*` column at index $t$ is drawn independently (per seed `42..46`) from the empirical marginal distribution of that standardized column in **`train_indices` (`39,312` rows)**, guaranteeing zero exposure to future test features or future test labels.

---

## 4. Final GO / NO-GO Recommendation

### Recommendation: **`GO` (Conditional on Strict Benchmark Preservation & Limitations Disclosure)**

All three pre-execution checks are verified and unambiguous:
1. Binary-hash overlap (`19` multi-category hashes; `9` cross-split, of which `7` cross `train ↔ test` with `0` within-test duplicates) is completely inventoried and confirmed not to enter pure online prequential training.
2. `svcscan` feature scope (`7` CSV / `4` in 29-feature schema / `1` dropped in E1 / `4` dropped in E2 / `4` masked in E5) and frozen `StandardScaler` slicing are 100% deterministic.
3. E3/E4 asymmetric benign disclosures, matched vs. full-benign separation (`E3a` / `E3b`), `E3a-LengthMatched-10x`, deterministic `E4a` benign slot interleaving, and zero-future-test-info `E5b` (`TrainMarginal-Masked-29`) satisfy strict prequential fairness.

**Mandatory Execution Conditions When Authorized:**
- Write new outputs strictly under `outputs/sensitivity_study/` without modifying existing code benchmarks or files in `outputs/`, `outputs/verified_v2/`, or `outputs/phase2b/`.
- Disclose in all resulting Stage 1B / sensitivity reports that: (a) the split is family-disjoint but shares `7` cross-category SHA-256 hashes between offline `train` and `test`; and (b) `E3`/`E4` enforce execution deduplication/grouping only for malware, not benign observations.
