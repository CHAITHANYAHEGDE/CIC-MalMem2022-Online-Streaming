# Shivani Reproducibility & Verification Handoff

**Repository:** `CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming`  
**Verified Branch:** `research-audit-fixes`  
**Baseline Recovery Commit:** `04c769b6a97f1e59fb6de70c14a83c57d2fd3307`  
**Clean-Clone Hardening Commit:** `747967f11b8c906c1d99954d2575e4f152e3efa3`  
**Pull Request:** `https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming/pull/1` (`research-audit-fixes` → `main`, `OPEN`)  
**Handoff Date:** 2026-12-18  
**Governance Note:** Phase 3 remains **execution-locked** pending supervisor approval. Do **not** execute Phase 3 or modify frozen datasets.

---

## 1. Post-Push Remote, PR, and Accessibility Verification

All remote checks below were executed live on 2026-12-18 (prior to adding the follow-up clean-clone hardening commit `747967f` and this handoff update onto `research-audit-fixes`):

| Check | Command Run | Verified Result |
|---|---|---|
| **Remote branch & baseline commit** | `git ls-remote origin refs/heads/research-audit-fixes` | `04c769b6a97f1e59fb6de70c14a83c57d2fd3307	refs/heads/research-audit-fixes` *(followed by clean-clone hardening commit `747967f11b8c906c1d99954d2575e4f152e3efa3` and this doc commit)* |
| **Pull Request #1** | `gh pr view 1 --repo CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming --json number,state,url,title,baseRefName,headRefName,headRefOid,isDraft,mergeable` | `number: 1`, `state: OPEN`, `baseRefName: main`, `headRefName: research-audit-fixes`, `isDraft: false`, `mergeable: MERGEABLE` |
| **Repository visibility** | `gh repo view CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming --json visibility,isPrivate` | `"visibility": "PUBLIC"`, `"isPrivate": false` |
| **Unauthenticated HTTP check** | `curl -sI https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming/tree/research-audit-fixes` | **`HTTP/2 200`** |

### Exact GitHub URLs
- **Repository:** `https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming`
- **Branch (`research-audit-fixes`):** `https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming/tree/research-audit-fixes`
- **Baseline Recovery Commit:** `https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming/commit/04c769b6a97f1e59fb6de70c14a83c57d2fd3307`
- **Clean-Clone Hardening Commit:** `https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming/commit/747967f11b8c906c1d99954d2575e4f152e3efa3`
- **Pull Request #1:** `https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming/pull/1`

**Accessibility Conclusion:** The repository and `research-audit-fixes` branch are **publicly accessible (`PUBLIC`, `HTTP/2 200`)**—you can clone, inspect, and run verification without collaborator permissions. Collaborator permissions on `CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming` are only needed if you push commits or merge PR #1.

---

## 2. Exact macOS Setup Instructions

### 2.1 Clone & Checkout Branch
```bash
git clone --branch research-audit-fixes https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming.git
cd CIC-MalMem2022-Online-Streaming
git log --oneline -3
# Should include 747967f (clean-clone hardening) atop 04c769b
```
*(Always keep your working directory at the repository root `CIC-MalMem2022-Online-Streaming` when running commands below.)*

### 2.2 Verified Runtime Stack
- **OS / Architecture:** macOS Apple Silicon (`arm64`; verified on `macOS-26.6.2-arm64`)
- **Python:** `3.11.15` (Homebrew `/opt/homebrew/opt/python@3.11/bin/python3.11`)
- **Java / JDK:** OpenJDK `21` LTS (verified with Eclipse Temurin `21.0.11+10` LTS; CapyMOA/MOA also works with Homebrew `openjdk@21` via JPype)

### 2.3 Virtual Environment & Exact Dependencies
`requirements.txt` (updated in commit `747967f11b8c906c1d99954d2575e4f152e3efa3`) includes all runtime, test, and profiling dependencies (`capymoa==0.13.0`, `numpy==2.4.6`, `pandas==2.3.3`, `matplotlib`, `scikit-learn==1.9.0`, `pytest==9.1.1`, `psutil==7.2.2`). Create a fresh environment and install directly from `requirements.txt`:

```bash
/opt/homebrew/opt/python@3.11/bin/python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Verified Clean-Clone Package Versions (installed solely from `requirements.txt` in `/tmp/cic_malmem_clean_clone/.venv`):**

| Package | Clean-Clone Installed Version | Purpose |
|---|---|---|
| `capymoa` | `0.13.0` | MOA/Java online streaming learners (`HT`, `ARF`, `OB`, `LB`, `ADWIN`) |
| `numpy` | `2.4.6` | Stream arrays, permutations, numerical checks |
| `pandas` | `2.3.3` | Dataset loading and tabular CSV summaries |
| `scikit-learn` | `1.9.0` | `StandardScaler` (`preprocessor.joblib` loads cleanly under `-W error`) and sanity checks |
| `joblib` | `1.6.0` | Loading frozen `preprocessor.joblib` |
| `jpype1` | `1.8.1` | Python-to-JVM bridge (installed with `capymoa`) |
| `matplotlib` | `3.11.2` | Plotting dependency |
| `pytest` | `9.1.1` | Running `tests/` suite |
| `psutil` | `7.2.2` | Required by `diagnostics/profile_computational_resources.py` |

### 2.4 Environment Variables
Set both `JAVA_HOME` and `HANDOFF_DIR` in your shell before executing any script:

```bash
# 1. Java 21 (required by CapyMOA/JPype; config.py defaults to /opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home)
export JAVA_HOME="$(/usr/libexec/java_home -v 21)"
# Or if using Homebrew OpenJDK 21 on Apple Silicon:
# export JAVA_HOME="/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"

# 2. Directory containing the 6 frozen offline artifacts (Section 3)
export HANDOFF_DIR="/path/to/your/Final_offline_cicmalmem"
```

---

## 3. Six Frozen External Input Artifacts & Secure Retrieval

Because dataset and binary model artifacts are intentionally excluded from Git, you must place the **6 frozen offline artifacts** in your local `$HANDOFF_DIR` using the **exact filenames below** (note the spaces and `(1)` / `(2)` suffixes):

| # | Exact Required Filename | Chaithanya's Local Path *(inaccessible remotely)* | Exact Size (Bytes) | Exact SHA-256 Checksum |
|---|---|---|---|---|
| 1 | `cleaned_dataset.csv` | `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/cleaned_dataset.csv` | `19,703,367` | `313d8df17eee75da8a4426a7d4a730a5659baa8002d7e7d01c8612c7b040221f` |
| 2 | `feature_schema (1).json` | `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/feature_schema (1).json` | `1,053` | `555ccd911c38687a0e4bd5b7b5453b4a04debbe2ba8d25fd5ccebad0b0fe6c71` |
| 3 | `preprocessor.joblib` | `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/preprocessor.joblib` | `2,207` | `789e965e11c4f4e64b8448a29c7f96275584ce58dba09dfb978d706115f22d30` |
| 4 | `train_indices (2).npy` | `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/train_indices (2).npy` | `314,624` | `fa8674df190a4cf65feec0c69726a2276dc0378acd14324b1deaa7df6cfeb30f` |
| 5 | `validation_indices (2).npy` | `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/validation_indices (2).npy` | `70,488` | `4aae32a0b5e2c39b8d737dcf1ecfb23050d651d3c6e0909b662f43d93669e660` |
| 6 | `test_indices (2).npy` | `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/test_indices (2).npy` | `79,768` | `14f3be1d54641e8bdf63384772676fe72877f24bede10e01ef29aaa5a2c81ee7` |

### How to Obtain & Verify Them Securely
You do **not** have access to `/Users/chaithanyahegde/Downloads/`. Use one of these two paths:
1. **Use your original offline handoff export (`dataset_info.json:6` originated on `/Users/shivanimr/...`):** Copy or symlink those exact 6 files into a dedicated directory (ensuring exact filenames such as `feature_schema (1).json` and `test_indices (2).npy`) and verify every SHA-256 checksum below.
2. **Secure out-of-band transfer from Chaithanya:** Request a compressed archive (`.zip` / `.tar.gz`) containing the 6 files plus a `SHA256SUMS.txt` manifest via institutional cloud storage (restricted OneDrive/Google Drive link) or encrypted SFTP—never via GitHub. Extract locally into `$HANDOFF_DIR` and verify:

```bash
cd "$HANDOFF_DIR" && shasum -a 256 \
  cleaned_dataset.csv \
  "feature_schema (1).json" \
  preprocessor.joblib \
  "train_indices (2).npy" \
  "validation_indices (2).npy" \
  "test_indices (2).npy"
```
Every hash must match the table above byte-for-byte before proceeding.

---

## 4. Exact Commands: Verification vs. Experiment Reproduction

> **Critical Distinction:**  
> - **Section 4.1 (Verification-Only)** checks saved results, invariants, checksums, and unit tests **without re-running streaming models**.  
> - **Section 4.2 (Reproduction)** re-executes streaming learners and **writes new JSON/CSV files** (run reproduction on a separate branch or pass `--output-dir` where supported so committed outputs stay intact for diffing).

### 4.1 Verification-Only Commands (Do Not Alter Saved Research Results)

1. **Stage 1B pre-flight dataset, split, and scaler verification (read-only):**
   ```bash
   python diagnostics/run_sensitivity_study.py --dry-verify-only
   ```
   *Expected output:* `Dry verification passed.`

2. **Independent Stage 1B sensitivity-output verifier (checks all 520 saved runs, 71,543 JSON leaves, 4,344 CSV cells, 20/20 Phase 2B CM matches, and live artifact SHA-256 hashes):**
   ```bash
   python diagnostics/verify_sensitivity_outputs.py
   ```
   *Expected verified output fields (also written to `outputs/sensitivity_study/independent_verification_report.json`):*
   - `"verification_passed": true`
   - `"summary_conditions_verified": 104`
   - `"per_seed_runs_verified": 520`
   - `"nan_or_inf_count": 0`
   - `"max_per_seed_metric_recomputation_err": 0.0`
   - `"max_summary_aggregation_err": 0.0`
   - `"phase2b_baseline_exact_cm_match_20_of_20": true`
   - `"protected_artifacts_live_sha256_verified": true`

3. **Unit & integration tests (`tests/` — all 18 tests):**
   ```bash
   python -m pytest tests/ -v -p no:cacheprovider
   ```
   - **Original Workspace Evidence** *(Chaithanya’s working tree at `747967f`, which still contains untracked Tier 3 files locally)*: **`18 passed, 10 warnings in 2.64s`** (0 failed, 0 skipped).
   - **Clean-Clone Evidence** *(`/tmp/cic_malmem_clean_clone` at `747967f11b8c906c1d99954d2575e4f152e3efa3` with **0 excluded Tier 3 files** and fresh `.venv` built solely from `requirements.txt`)*: **`18 passed, 10 warnings in 37.74s`** (0 failed, 0 skipped), plus `Dry verification passed.` and `ALL IMPORTS + JOBLIB LOAD OK: StandardScaler n_features_in_= 29` under `-W error`.

---

### 4.2 Experiment-Reproduction Commands (Re-executes Models & Writes Outputs)

1. **Phase 1 HT abstention diagnostic & evaluator smoke test** *(writes to `outputs/verified_v2/phase1_{ht_diagnostic,evaluator_smoke_test}.json`)*:
   ```bash
   python diagnostics/phase1_diagnostic_and_smoke.py
   ```

2. **Phase 2 baseline streaming experiments (all 5 suites: `baseline`, `replay`, `drift`, `active_learning`, `parallel_ensembles`):**
   - *Non-destructive reproduction to a separate folder:*
     ```bash
     python run_experiments.py --experiment all --output-dir outputs/repro_verified_v2
     ```
   - *Canonical `outputs/verified_v2/` target:*
     ```bash
     python run_experiments.py --experiment all --output-dir outputs/verified_v2
     ```
   - *Optional consolidated summary/manifest regeneration:*
     ```bash
     python diagnostics/generate_phase2_verified_report.py
     ```
     *(Note: `run_experiments.py` blocks writing into top-level legacy `outputs/` unless `--allow-overwrite-legacy` is explicitly passed.)*

3. **Phase 2B reproduction (5 scripts; writes to `outputs/phase2b/`):**
   ```bash
   python diagnostics/phase2b_dataset_separability_audit.py
   python diagnostics/phase2b_fair_comparison_multiseed.py
   python diagnostics/phase2b_performance_benchmark.py
   python diagnostics/phase2b_active_learning_experiment.py
   python diagnostics/phase2b_constructed_drift_experiment.py
   ```

4. **Complete Stage 1B sensitivity study (520 runs; writes to `outputs/sensitivity_study/`):**
   ```bash
   python diagnostics/run_sensitivity_study.py
   ```
   Follow immediately with the independent verifier to confirm `0.0` recomputation error:
   ```bash
   python diagnostics/verify_sensitivity_outputs.py
   ```

5. **Computational resource & memory profiling (optional; 3 repeats × 7 models, requires `psutil`, writes to `outputs/resource_profiling/`):**
   ```bash
   python diagnostics/profile_computational_resources.py
   ```

---

## 5. Portability Audit of Committed Python Scripts (`747967f`)

All **18** committed `.py` files in `747967f11b8c906c1d99954d2575e4f152e3efa3` were inspected in the clean clone (`/tmp/cic_malmem_clean_clone`) for hardcoded local paths, missing dependencies, and references to excluded Tier 3 scripts:

| File | Hardcoded Local Paths / Uncommitted Dependencies | Impact on Shivani's Machine |
|---|---|---|
| `tests/test_metrics_and_evaluators.py` | **None** *(decoupled from Tier 3 scripts in `747967f`)* | **Fully portable** (`18/18` clean-clone pass; tests `run_experiments.py`, `10_capymoa_streaming.py`, `phase1_diagnostic_and_smoke.py`, `run_sensitivity_study.py`) |
| `tests/test_phase2b_corrections.py` | **None** *(decoupled from Tier 3 scripts in `747967f`)* | **Fully portable** (tests 0-based indexing via isolated synthetic boundary fixture + committed `outputs/verified_v2/online_streaming_drift_results.json`) |
| `tests/test_sensitivity_study.py` (`L38–41`) | Fallback `HANDOFF_DIR = "/Users/chaithanyahegde/Downloads/Final offline cicmalmem"` | Non-blocking when `HANDOFF_DIR` is exported; skips cleanly if unset |
| `config.py` (`L16–19`) | Fallback `JAVA_HOME = "/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"` | Non-blocking when `JAVA_HOME` is exported |
| `diagnostics/phase2b_dataset_separability_audit.py` (`L24, L147`) | Hardcoded `SIBLING_OFFLINE_REPO = "/Users/chaithanyahegde/CIC-MalMem2022-Binary-Malware-Detection"` | Non-blocking (`os.path.exists(...)` returns `False`, recording `"sibling_offline_repo_checked": false`) |
| `diagnostics/verify_sensitivity_outputs.py` (`L93`) | Fallback `HANDOFF_DIR = "/Users/chaithanyahegde/Downloads/Final offline cicmalmem"` | Non-blocking when `HANDOFF_DIR` is exported |
| `diagnostics/profile_computational_resources.py` (`L42`) | Fallback `DEFAULT_HANDOFF_DIR = "/Users/chaithanyahegde/Downloads/Final offline cicmalmem"`; imports `psutil` | Non-blocking when `HANDOFF_DIR` is exported (`psutil==7.2.2` now in `requirements.txt`) |
| `diagnostics/generate_phase2_verified_report.py` (`L307–308, L343–357`) | Embeds literal `/Users/chaithanyahegde/...` and `/opt/homebrew/bin/python3.11` strings inside generated markdown/manifest output | Cosmetic only in regenerated report text; execution uses `REPO_DIR` and `HANDOFF_DIR` |
| `10_capymoa_streaming.py`, `11_concept_drift_detection.py`, `metrics_utils.py`, `run_experiments.py`, `diagnostics/phase1_diagnostic_and_smoke.py`, `diagnostics/phase2b_{active_learning,constructed_drift,fair_comparison_multiseed,performance_benchmark}.py`, `diagnostics/run_sensitivity_study.py` | None | **Fully portable** (use `os.path.abspath(__file__)`, `HANDOFF_DIR`, and `config.JAVA_HOME`) |

---

## 6. Reproducibility Blockers Status

1. **[RESOLVED in `747967f`] Clean-Clone Test Dependency on Excluded Tier 3 Scripts:**
   - `tests/test_metrics_and_evaluators.py` and `tests/test_phase2b_corrections.py` were refactored to test committed shared/diagnostic modules, isolated 0-based boundary fixtures, and `outputs/verified_v2/online_streaming_drift_results.json`. Verified `18 passed` in clean clone `/tmp/cic_malmem_clean_clone`.
2. **[RESOLVED in `747967f`] Missing Dependencies in `requirements.txt`:**
   - Added `scikit-learn==1.9.0`, `pytest==9.1.1`, and `psutil==7.2.2` to `requirements.txt` and verified clean-clone installation and `joblib.load` compatibility under `-W error`.
3. **[OPEN — EXTERNAL DATA DEPENDENCY] Six Frozen Artifacts (`20.2 MB` total) Outside Git:**
   - None of the streaming scripts, sensitivity runs, or `verify_sensitivity_outputs.py` can execute without obtaining the exact 6 files in Section 3 and exporting `HANDOFF_DIR`.
4. **[OPEN — HARDWARE VARIANCE] Timing & RSS Variance Across Machines:**
   - Accuracy, confusion matrices, abstention counts, and `Stage 1B` metrics are deterministic (`max_err = 0.0`), whereas `throughput_inst_sec`, `latency_us`, and RSS/CPU metrics (`outputs/phase2b/performance_benchmark.csv`, `outputs/resource_profiling/resource_profiling_summary.csv`) vary with CPU model, thermal state, and JVM memory allocation.
5. **[OPEN — UPSTREAM PROVENANCE] Missing Offline `55 -> 29` Feature-Selection Script & Legacy `nn_pso_corrected` Script:**
   - Flagged in `research_documentation/Feature_Selection_Provenance_and_Reproducibility_Audit.md` and `Repository_Provenance_and_Experiment_Recovery_Audit.md`: the upstream offline script that created `feature_schema (1).json` on `/Users/shivanimr/...` is pending retrieval from Shivani, and legacy `outputs/online_streaming_nn_pso_corrected_*` (excluded Tier 3) lacks generating code.
