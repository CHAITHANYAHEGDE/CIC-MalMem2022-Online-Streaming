# Repository Provenance and Experiment Recovery Audit

**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming`  
**Referenced Baseline Commit:** `8a86578d8bc993d60cb1225834673912f73649c3` (`chore: finalize portability, documentation, and academic report`)  
**Initial Forensic Audit Snapshot:** `research-audit-fixes` @ `8a86578d8bc993d60cb1225834673912f73649c3`  
**Branch HEAD at Historical Reconciliation (`§6.1.1`):** `research-audit-fixes` @ `331dcb6e507cce8b7115242a291a96be2fab50d4`  
**Audit Date:** 2026-12-18  
**Governance Constraints:** Read-only forensic audit. No Phase 3 execution, no frozen dataset modifications, no historical output overwrites, no `git add` / `git commit` / `git push`, and no history rewrites.

---

## Executive Summary

Shivani’s cross-review finding is **confirmed and fully explained**: commit `8a86578d8bc993d60cb1225834673912f73649c3` (parent of `research-audit-fixes`) contained only the **14 original baseline files**, while remote `origin/main` also holds `dae7a907f34fac422137298a6d997d76bd5b7103` (`outputs_metrics/` + `CIC_MalMem2022_Online_Streaming_Metrics.ipynb`; reconciled in `§6.1.1`). All subsequent Phase 1, Phase 2, Phase 2B, Stage 1B sensitivity, computational resource profiling, neural-network, PSO, `mintClock`/window sweep, unit test, and audit documentation files exist **locally on disk** in the `research-audit-fixes` working tree (with Tier 1–2 files committed through `331dcb6e507cce8b7115242a291a96be2fab50d4` on `research-audit-fixes`). Items 1–4 below preserve the **Initial Forensic Audit Snapshot (`8a86578`)** explicitly alongside the later committed branch state (**`331dcb6`**):

Key audit conclusions:
1. **Git State (Initial Snapshot vs. Later Branch State):**
   - *Initial Forensic Audit Snapshot (`8a86578d8bc993d60cb1225834673912f73649c3`):* At the time of initial recovery, `main`, `research-audit-fixes`, and local `origin/main` all pointed to `8a86578` (`0` commits ahead / `0` commits behind local `origin/main`), with all recovery work residing in **4 modified tracked files**, **163 untracked files**, and **26 git-ignored files** (`0` stashes, `0` tags, `0` deleted scripts).
   - *Branch State at Historical Reconciliation (`331dcb6e507cce8b7115242a291a96be2fab50d4`):* `research-audit-fixes` subsequently advanced atop `8a86578` via **committed Tier 1–2** changes (`04c769b`, `747967f`, `331dcb6`: repaired core pipeline `metrics_utils.py`/`10_capymoa_streaming.py`/`run_experiments.py`, `tests/`, verified `diagnostics/` scripts, `outputs/verified_v2/`, `outputs/phase2b/`, `outputs/sensitivity_study/`, `outputs/resource_profiling/`, and canonical `.md` documentation). Remote `origin/main` also holds `dae7a907f34fac422137298a6d997d76bd5b7103` (`outputs_metrics/` + `CIC_MalMem2022_Online_Streaming_Metrics.ipynb`).
2. **Recovery vs. Commit Disposition (Committed vs. Locally Recovered/Excluded-Untracked vs. Unrecoverable):**
   - **Committed on `research-audit-fixes` (`04c769b..331dcb6`, Tier 1–2):** All verified primary pipeline scripts, unit tests, Phase 1/2/2B/Stage 1B/resource-profiling diagnostics and outputs, HT abstention diagnostics, and canonical Markdown reports.
   - **Locally recovered on disk, excluded from manuscript scope, and intentionally left untracked (Tier 3 / local archive):** Standalone legacy NN, PyTorch NN, PSO, `mintClock`, and window-sweep runners (`run_nn_experiment.py`, `run_nn_pytorch_experiment.py`, `run_pso_optimization.py`, `run_adwin_clock_experiment.py`, `run_window_experiment.py`), their CSV/JSON outputs and plot directories (`outputs/online_streaming_nn*_`, `outputs/online_streaming_adwin_clock_*`, `outputs/online_streaming_window_*`, `outputs/*_plots/`), legacy `authoritative_*`/`final_results_table.*` summaries, and duplicate compiled PDF/ZIP bundles.
   - **Genuinely unrecoverable source scripts/artifacts:**
     - The generating script for `outputs/online_streaming_nn_pso_corrected_{results.json,summary.csv}` (`OptimizedPyTorchNN_Corrected`).
     - The upstream offline `55 -> 29` feature-selection and split-generation script (`CIC-MalMem-2022-FS-v1`, created on `/Users/shivanimr/...`; forensically reconstructed 29/29 from `train_indices (2).npy`, but direct source code is absent).
     *(Also `outputs/nn_pso_experiment_plots/` is an empty `0 B` directory, and `Sir_CIC_Paper_Instructions_Full.pdf` is absent locally.)*
3. **Family-Overlap Discrepancy Resolved:** Direct recomputation on the frozen `cleaned_dataset.csv` and `*_indices (2).npy` (`39,312 / 8,795 / 9,955`) confirms **`family_overlap = {0, 0, 0}`** and **`exact_row_overlap = {0, 0, 0}`**, matching `split_audit (3).json` and `leakage_audit (2).json`. The conflicting report (`family_overlap: {0, 2, 2}`, `family_isolation_pass: false`) comes from an earlier Sep 6 18:57 draft (`/Users/chaithanyahegde/Downloads/leakage_audit.json`) that erroneously copied the `train_test: 2, validation_test: 2` 55-feature signature collision counts into `family_overlap` before being corrected at 20:20 (`leakage_audit (1).json`) and finalized at 22:07 (`leakage_audit (2).json`).
4. **Git Safety Warning (Initial Snapshot Finding — Subsequently Restored):** At the `8a86578` snapshot, two previously tracked historical outputs (`outputs/online_streaming_active_learning_results.json` and `outputs/online_streaming_replay_results.json`) had been modified locally in the working tree prior to Phase 1/2 output guards; those accidental overwrites were restored before committing (`0` diff verified in `8a86578..331dcb6`). No secrets, raw datasets (`.csv`), `.npy`, `.joblib`, or `.pkl` files reside inside the Git repository.

---

## 1. Git Status and Branch Information (Initial Forensic Audit Snapshot @ `8a86578`)

*(Historical Evidence — Initial Forensic Audit Snapshot recorded on `research-audit-fixes` at `8a86578d8bc993d60cb1225834673912f73649c3`, prior to recovery commits `04c769b`, `747967f`, and `331dcb6e507cce8b7115242a291a96be2fab50d4`. Subsequent reconciliation at `331dcb6` is documented in `§6.1.1`.)*

All six initial inspection commands were run on `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` at the `8a86578` snapshot:

### 1.1 `git status -sb`
```text
## research-audit-fixes
 M 10_capymoa_streaming.py
 M outputs/online_streaming_active_learning_results.json
 M outputs/online_streaming_replay_results.json
 M run_experiments.py
?? CIC_MalMem2022_Online_Streaming_Academic_Report_FINAL.pdf
?? CIC_MalMem2022_Online_Streaming_Final_PDF_Audit.pdf
?? a_clean_infographic_diagram_on_a_white_background.png
?? diagnostics/
?? metrics_utils.py
?? outputs/adwin_clock_experiment_plots/
?? outputs/authoritative_experimental_results.csv
?? outputs/authoritative_experimental_results.json
?? outputs/authoritative_results_summary.md
?? outputs/diff_calculations.json
?? outputs/final_figures/
?? outputs/final_results_table.csv
?? outputs/final_results_table.md
?? outputs/nn_experiment_plots/
?? outputs/nn_pytorch_experiment_plots/
?? outputs/online_streaming_adwin_clock_experiment_results.json
?? outputs/online_streaming_adwin_clock_experiment_summary.csv
?? outputs/online_streaming_nn_experiment_results.json
?? outputs/online_streaming_nn_experiment_summary.csv
?? outputs/online_streaming_nn_pso_corrected_results.json
?? outputs/online_streaming_nn_pso_corrected_summary.csv
?? outputs/online_streaming_nn_pso_results.json
?? outputs/online_streaming_nn_pso_summary.csv
?? outputs/online_streaming_nn_pytorch_experiment_results.json
?? outputs/online_streaming_nn_pytorch_experiment_summary.csv
?? outputs/online_streaming_window_experiment_results.json
?? outputs/online_streaming_window_experiment_summary.csv
?? outputs/phase2b/
?? outputs/resource_profiling/
?? outputs/sensitivity_study/
?? outputs/verified_v2/
?? outputs/window_experiment_plots/
?? patch_file.py
?? research_documentation/
?? run_adwin_clock_experiment.py
?? run_nn_experiment.py
?? run_nn_pytorch_experiment.py
?? run_pso_optimization.py
?? run_window_experiment.py
?? tests/
```

### 1.2 `git branch -vv`
```text
  main                 8a86578 [origin/main] chore: finalize portability, documentation, and academic report
* research-audit-fixes 8a86578 chore: finalize portability, documentation, and academic report
```
- At the `8a86578` snapshot, `research-audit-fixes` had **no upstream tracking branch** configured (later pushed to `origin/research-audit-fixes` through `331dcb6e507cce8b7115242a291a96be2fab50d4`).
- `main` tracked local `origin/main` at `8a86578` with **0 commits ahead / 0 commits behind** *(note: remote `origin/main` also received `dae7a907f34fac422137298a6d997d76bd5b7103`)*.

### 1.3 `git log --oneline --decorate -20`
```text
8a86578 (HEAD -> research-audit-fixes, origin/main, main) chore: finalize portability, documentation, and academic report
682ccfd chore: finalize online streaming reproducibility
d824883 Refine online pipeline documentation
bd02310 Polish README and add .gitignore for repository presentation
a589c18 Add parallel ensemble results and finalize online streaming notebook
d435d71 Add full online streaming notebook with executed cells and correct results
d9d17f7 Add full online streaming notebook
f74b6bf Initial online streaming pipeline
```
Total commit count in repository history at the `8a86578` snapshot: **8 commits** *(subsequently **11 commits** on `research-audit-fixes` through `331dcb6e507cce8b7115242a291a96be2fab50d4`)*.

### 1.4 `git remote -v`
```text
origin	https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming.git (fetch)
origin	https://github.com/CHAITHANYAHEGDE/CIC-MalMem2022-Online-Streaming.git (push)
```

### 1.5 `git diff --stat` and `git diff --cached --stat`
- **`git diff --stat`:**
  ```text
   10_capymoa_streaming.py                            | 726 +++++++++++++++------
   .../online_streaming_active_learning_results.json  |  21 +-
   outputs/online_streaming_replay_results.json       |  45 +-
   run_experiments.py                                 | 357 +++++++---
   4 files changed, 802 insertions(+), 347 deletions(-)
  ```
- **`git diff --cached --stat`:** *(empty — 0 staged files)*.

### 1.6 Stashes, Tags, Reflog, All Branches, and `.gitignore`
- **`git stash list`:** Empty (`0` stashes).
- **`git tag -l`:** Empty (`0` tags).
- **`git branch -a`:** `main`, `* research-audit-fixes`, `remotes/origin/main`.
- **`git reflog -n 20`:** Only `HEAD@{0}: checkout: moving from main to research-audit-fixes` above `8a86578`..`f74b6bf`.
- **`.gitignore` (49 lines):** Ignores `__pycache__/`, `*.py[cod]`, `*.pyo`, `*.pyd`, `.Python`, `*.egg*`, `dist/`, `build/`, `.eggs/`, `.venv/`, `venv/`, `env/`, `.ipynb_checkpoints/`, `*.bak`, `*.bak2`, `hs_err_pid*.log`, `replay_pid*.log`, `run_notebook.py`, `scratch_*.py`, `.DS_Store`, `.AppleDouble`, `.LSOverride`, `.vscode/`, `.idea/`, `*.swp`, `*.swo`, `logs/`, `*.log`, `.env`.
  - **Crucial observation (at `8a86578` snapshot):** None of `outputs/`, `diagnostics/`, `tests/`, `research_documentation/`, `metrics_utils.py`, or `run_*.py` were ignored by `.gitignore`; they had simply not yet been staged or committed at that snapshot (Tier 1–2 files were subsequently committed in `04c769b..331dcb6`, while Tier 3 legacy items and duplicate bundles remain uncommitted).

---

## 2. Missing-File Inventory (Categories A–F — Initial Snapshot @ `8a86578`)

*(Initial Forensic Audit Snapshot at `8a86578d8bc993d60cb1225834673912f73649c3`, prior to `research-audit-fixes` recovery commits `04c769b`, `747967f`, and `331dcb6e507cce8b7115242a291a96be2fab50d4`, which subsequently moved Tier 1–2 items from Category B into Git history.)*

Classification rubric:
- **A.** Exists locally and is committed (at `8a86578`).
- **B.** Exists locally but is uncommitted (untracked or locally modified).
- **C.** Exists locally but is ignored by Git (`.gitignore`).
- **D.** Exists in another branch or stash.
- **E.** Exists in a local archive, external directory, or backup outside this Git repo.
- **F.** Cannot currently be located.

| File / Directory | Class | Size / Scope | Notes |
|---|---|---|---|
| `.gitignore`, `11_concept_drift_detection.py`, `CIC_MalMem2022_Online_Streaming_Academic_Report.pdf`, `CIC_MalMem2022_Online_Streaming_Full.ipynb`, `README.md`, `config.py`, `requirements.txt` | **A** | 7 files | Committed at `8a86578`, unmodified locally |
| `outputs/online_streaming_results.json`, `outputs/online_streaming_drift_results.json`, `outputs/online_streaming_parallel_ensembles_results.json` | **A** | 3 files | Committed at `8a86578`, unmodified locally |
| `10_capymoa_streaming.py`, `run_experiments.py` | **A → B** | 976 L, 545 L | Committed at `8a86578`, heavily refactored locally (`+802/-347` across 4 `M` files) |
| `outputs/online_streaming_active_learning_results.json`, `outputs/online_streaming_replay_results.json` | **A → B** | 2 files | Committed at `8a86578`, overwritten locally before Phase 2 output guards (injects coerced P/R/F1; removes `replay_configuration`) |
| `metrics_utils.py` | **B** | 265 lines (12 KB) | Centralized forced-decision + covered-only metrics & abstention invariants |
| `tests/test_metrics_and_evaluators.py`, `tests/test_phase2b_corrections.py`, `tests/test_sensitivity_study.py` | **B** | 3 files (817 L total, 228 KB w/ cache) | `18/18` unit & integration tests |
| `diagnostics/*.py` (10 scripts) | **B** | 10 files (236 KB) | Phase 1, Phase 2 report, Phase 2B (5 scripts), Stage 1B runner + verifier, Resource profiler |
| `outputs/verified_v2/` (11 files) | **B** | 180 KB | Phase 1 diagnostics (`phase1_ht_diagnostic.json`, `phase1_evaluator_smoke_test.json`), Phase 2 repaired suite JSONs, `consolidated_verified_results.{csv,json}`, `phase2_verification_report.md`, `reproducibility_manifest.json` |
| `outputs/phase2b/` (9 files) | **B** | 128 KB | `fair_comparison_multiseed.{csv,json}`, `performance_benchmark.{csv,json}`, `active_learning_comparison.{csv,json}`, `constructed_regime_shift_drift.{csv,json}`, `dataset_separability_audit.json` |
| `outputs/sensitivity_study/` (5 files) | **B** | 3.5 MB | `sensitivity_study_results.json` (3.4 MB), `sensitivity_study_summary.csv`, `repeated_observation_metrics.csv`, `independent_verification_report.json`, `independent_verification_report_initial.json` |
| `outputs/resource_profiling/` (2 files) | **B** | 68 KB | `resource_profiling_results.json` (61 KB), `resource_profiling_summary.csv` (1.6 KB) |
| `run_nn_experiment.py`, `run_nn_pytorch_experiment.py`, `run_pso_optimization.py`, `run_adwin_clock_experiment.py`, `run_window_experiment.py`, `patch_file.py` | **B** | 6 scripts | Standalone legacy / semi-migrated experiment runners and historical patch utility |
| `outputs/online_streaming_nn_experiment_{results.json,summary.csv}`, `outputs/online_streaming_nn_pytorch_experiment_{results.json,summary.csv}`, `outputs/online_streaming_nn_pso_{results.json,summary.csv}`, `outputs/online_streaming_nn_pso_corrected_{results.json,summary.csv}`, `outputs/online_streaming_adwin_clock_experiment_{results.json,summary.csv}`, `outputs/online_streaming_window_experiment_{results.json,summary.csv}` | **B** | 12 files | Standalone legacy NN/PSO/Clock/Window outputs (`nn_pso_corrected_*` lacks generating script) |
| `outputs/{nn_experiment_plots,nn_pytorch_experiment_plots,adwin_clock_experiment_plots,window_experiment_plots,final_figures}/` | **B** | 36 PNGs (~3.3 MB) | Plot artifacts; `outputs/nn_pso_experiment_plots/` is empty (`0 B`) |
| `outputs/authoritative_experimental_results.{csv,json}`, `outputs/authoritative_results_summary.md`, `outputs/final_results_table.{csv,md}`, `outputs/diff_calculations.json` | **B** | 6 files | Legacy pre-Phase-1 summary tables |
| `research_documentation/` (54 files prior to this audit) | **B** | 23 MB | Markdown reports, PDFs, `Chaithanya_Submission_PDFs/`, `CIC_MALMEM_SUPERVISOR_MEETING/`, `Supervisor_Review_Package_7_PDFs.zip` (4.4 MB) |
| `CIC_MalMem2022_Online_Streaming_Academic_Report_FINAL.pdf`, `CIC_MalMem2022_Online_Streaming_Final_PDF_Audit.pdf`, `a_clean_infographic_diagram_on_a_white_background.png` | **B** | 3 files (~1.25 MB) | Root-level compiled PDFs & infographic |
| `CIC_MalMem2022_Online_Streaming_Full.ipynb.bak`, `.bak2`, `run_notebook.py`, 12 × `hs_err_pid*.log`, `__pycache__/`, `diagnostics/__pycache__/`, `tests/__pycache__/` | **C** | 26 ignored paths | Ignored by `.gitignore` |
| *(Any other branch or stash)* | **D** | 0 files | At `8a86578` snapshot: `git stash list` empty; local `main` and `research-audit-fixes` both at `8a86578` *(remote `origin/main` later added `dae7a90`)* |
| `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/` (16 files) | **E** | ~20 MB | Frozen dataset (`cleaned_dataset.csv`), splits (`*_indices (2).npy`), `feature_schema (1).json`, `preprocessor.joblib`, `split_audit (3).json`, `leakage_audit (2).json`, `dataset_info.json`, `final_model.joblib`, etc. |
| `/Users/chaithanyahegde/Downloads/{split_audit*,leakage_audit*,*_indices*.npy,MalMem2022*.csv}` | **E** | Archive / drafts | Earlier draft split/leakage audits (`leakage_audit.json`, `split_audit.json`, `MalMem2022_split_audit_v1.json`, etc.) |
| `/Users/chaithanyahegde/CIC-MalMem2022-Binary-Malware-Detection/` | **E** | Sibling repo | Separate earlier offline pipeline (80/20 `RobustScaler`, 14 features) |
| Generating script for `outputs/online_streaming_nn_pso_corrected_{results.json,summary.csv}` | **F** | Unrecovered | Absent from working tree, `git log --all`, sibling repo, and `Downloads/` |
| Upstream offline `55 -> 29` feature-selection & split script (`CIC-MalMem-2022-FS-v1`) | **F** | Unrecovered | Created on `/Users/shivanimr/...` (`dataset_info.json:6`); forensically reconstructed 29/29 from `train_indices (2).npy`, but literal source script absent |
| Contents of `outputs/nn_pso_experiment_plots/` | **F** | Empty (`0 B`) | Directory exists locally with no plot files |
| `Sir_CIC_Paper_Instructions_Full.pdf` | **F** | Governance PDF | Absent locally; reconstructed via `Supervisor_Instructions_and_Research_Preparation_Pack.pdf` |

*(Note: Phase 3 scripts/outputs—e.g., `diagnostics/phase3_statistical_analysis.py` and 10-seed AL sweeps—are intentionally unexecuted due to the active supervisor execution lock, not lost files.)*

---

## 3. Local-versus-Remote Comparison (Initial Snapshot @ `8a86578`)

*(Initial Forensic Audit Snapshot comparing `origin/main` @ `8a86578` against the local `research-audit-fixes` working tree prior to recovery commits `04c769b..331dcb6`.)*

| Aspect | Baseline Commit (`8a86578`) | Local `research-audit-fixes` Tree (at `8a86578` Snapshot) |
|---|---|---|
| **HEAD Commit** | `8a86578d8bc993d60cb1225834673912f73649c3` | `8a86578d8bc993d60cb1225834673912f73649c3` (0 ahead, 0 behind) |
| **Tracked Files** | 14 files | 14 tracked files (**4 locally modified**, 0 staged) |
| **Core Streaming Evaluator (`10_capymoa_streaming.py`, `metrics_utils.py`)** | Legacy `else: fn += 1` / `None -> 0` coercion; no `metrics_utils.py`; no `MOAExecutor` shutdown | Repaired 6-cell raw matrix, forced-decision + covered-only metrics, `ActiveLearningStrategy` abstention decoupling, `RandomQueryStrategy`, `shutdown_moa_executor` |
| **Diagnostics (`diagnostics/`)** | Absent (0 files) | 10 scripts (`phase1_*`, `phase2b_*`, `run_sensitivity_study.py`, `verify_sensitivity_outputs.py`, `profile_computational_resources.py`, `generate_phase2_verified_report.py`) |
| **Verified & Phase 2B / Stage 1B Outputs** | Absent (`outputs/verified_v2/`, `outputs/phase2b/`, `outputs/sensitivity_study/`, `outputs/resource_profiling/` do not exist) | Complete outputs on disk (`180 KB` + `128 KB` + `3.5 MB` + `68 KB`) |
| **Standalone NN / PSO / Clock / Window Experiments** | Absent | 5 experiment scripts + `patch_file.py` + CSV/JSON outputs + 28 plot PNGs |
| **Test Suite (`tests/`)** | Absent | 3 test modules (`18/18` passing tests) |
| **Research Documentation (`research_documentation/`)** | Absent | 54 files (23 MB of `.md` audits, PDFs, and ZIP package) |
| **Git-Ignored Local Artifacts** | Absent | 26 ignored files (`*.bak`, `hs_err_pid*.log`, `run_notebook.py`, `__pycache__/`) |

**Root Cause (at `8a86578` snapshot):** All experimental, diagnostic, and documentation work performed after `8a86578` had remained uncommitted in the local working tree after switching from `main` to `research-audit-fixes`. Tier 1–2 repaired pipeline, test, diagnostic, output, and canonical documentation files were subsequently committed on `research-audit-fixes` through `331dcb6e507cce8b7115242a291a96be2fab50d4`.

---

## 4. Recovered Experiment Files

Every recovered experiment located on disk is cataloged below with its exact source script, outputs, configuration, seeds, dataset/split version, and provenance:

### 4.1 Phase 1 Hoeffding Tree Abstention Diagnostic & Evaluator Smoke Test
- **Source Script:** `diagnostics/phase1_diagnostic_and_smoke.py` (305 lines) [Category B]
- **Output Files:** `outputs/verified_v2/phase1_ht_diagnostic.json` (18 KB), `outputs/verified_v2/phase1_evaluator_smoke_test.json` (18 KB) [Category B]
- **Configuration & Seeds:** Tests `HoeffdingTree_Default_Raw` (`NaiveBayesAdaptive`), `HoeffdingTree_MajorityClass_Raw`, `HoeffdingTree_NaiveBayes_Raw`, `HoeffdingTree_VFMLObserver_Raw`, `HoeffdingTree_Default_WelfordScaled`, `AdaptiveRandomForest_10_Raw` (`seed=42`), and `OnlineBagging_15_Raw` (`seed=42`); stream seed `42`; smoke test covers `PrequentialEvaluator`, `PrequentialDriftEvaluator`, `PrequentialReplayEvaluator` (`K=100, batch=5, seed=42`), and `PrequentialActiveLearningEvaluator` (`budget=150, warmup=50, thresh=0.5, seed=42`).
- **Dataset/Split:** Frozen `$HANDOFF_DIR/cleaned_dataset.csv`, `feature_schema (1).json` (29 features), `test_indices (2).npy` (`N = 9,955`).
- **Provenance:** Uncommitted on `research-audit-fixes` atop `8a86578`.

### 4.2 Phase 2 Verified Core Streaming Suite
- **Source Scripts:** `run_experiments.py` (545 lines), `10_capymoa_streaming.py` (976 lines), `metrics_utils.py` (265 lines), `diagnostics/generate_phase2_verified_report.py` (375 lines) [Category B / modified from `8a86578`]
- **Output Files (`outputs/verified_v2/`):** `online_streaming_results.json`, `online_streaming_replay_results.json`, `online_streaming_drift_results.json`, `online_streaming_active_learning_results.json`, `online_streaming_parallel_ensembles_results.json`, `consolidated_verified_results.{csv,json}`, `phase2_verification_report.md`, `reproducibility_manifest.json` [Category B]
- **Configuration & Seeds:** Stream `seed=42`, window `W=1000`, raw 29 features. Learners: `HoeffdingTree` (`NBA`, `random_seed=null/0`), `HoeffdingTree_MajorityClass` (`random_seed=null/0`), `AdaptiveRandomForest` (`ensemble_size=10, jobs=1, seed=42`), `OnlineBagging` (`ensemble_size=15, jobs=1, seed=42`), `LeveragingBagging` (`ensemble_size=15, jobs=1, seed=42`), `AdaptiveRandomForest (4-core)` (`ensemble_size=15, jobs=4, seed=42`). Replay: `K=500, batch=5, interval=10, seed=42`. Drift: ADWIN `delta=0.002`. AL (legacy Phase 2 settings): `budget=2000, thresh=0.5, warmup=100, seed=42`.
- **Dataset/Split:** Frozen `cleaned_dataset.csv`, `feature_schema (1).json`, `test_indices (2).npy` (`N = 9,955`).
- **Provenance:** Executed `2026-12-17T10:02:25Z` on `research-audit-fixes` (`8a86578`), SHA-256 snapshotted in `reproducibility_manifest.json`.

### 4.3 Phase 2B Fair Multi-Seed Comparison
- **Source Script:** `diagnostics/phase2b_fair_comparison_multiseed.py` (218 lines) [Category B]
- **Output Files:** `outputs/phase2b/fair_comparison_multiseed.json` (29 KB), `outputs/phase2b/fair_comparison_multiseed.csv` (998 B) [Category B]
- **Configuration & Seeds:** `SEEDS = [42, 43, 44, 45, 46]`, raw 29 features, matched 15-member ensembles (`ARF-15 1-core`, `ARF-15 4-core`, `OB-15 1-core`, `LB-15 1-core`) + `HoeffdingTree` (`NBA`, `seed=0`) + `HoeffdingTree_MajorityClass` (`seed=0`). Seed `42` preserves frozen test order; seeds `43..46` permute stream and drive ensemble `random_seed`.
- **Dataset/Split:** Frozen `cleaned_dataset.csv`, `feature_schema (1).json`, `test_indices (2).npy` (`N = 9,955`).
- **Provenance:** Uncommitted on `research-audit-fixes` (`Dec 17 16:06`).

### 4.4 Phase 2B Repeated JVM-Warmed Performance Benchmark
- **Source Script:** `diagnostics/phase2b_performance_benchmark.py` (213 lines) [Category B]
- **Output Files:** `outputs/phase2b/performance_benchmark.json` (39 KB), `outputs/phase2b/performance_benchmark.csv` (1.3 KB) [Category B]
- **Configuration & Seeds:** `SEED = 42`, `500`-instance discarded JVM warm-up + `TIMED_REPEATS = 5` using `time.perf_counter()` decomposing `predict`, `train`, and total `elapsed`. Compares `baseline` vs. `replay` (`K=500, batch=5, interval=10, seed=42`) across all 6 models.
- **Dataset/Split:** Frozen `test_indices (2).npy` (`N = 9,955`, raw 29 features).
- **Provenance:** Uncommitted on `research-audit-fixes` (`Dec 17 16:07`).

### 4.5 Phase 2B Active Learning (Uncertainty vs. Matched-Random & Warmup-Only)
- **Source Script:** `diagnostics/phase2b_active_learning_experiment.py` (279 lines), importing `ActiveLearningStrategy` and `RandomQueryStrategy` from `10_capymoa_streaming.py` [Category B]
- **Output Files:** `outputs/phase2b/active_learning_comparison.json` (16 KB), `outputs/phase2b/active_learning_comparison.csv` (3.4 KB) [Category B]
- **Configuration & Seeds:** Stream `SEED = 42`, `warmup = 50`, `BUDGETS = [200, 500]`, `query_on_abstention = False`, `adaptive_threshold` step `0.02` in `[0.005, 0.99]`. Uncertainty (`1` seed `42`) matched to exact realized query count `Q` under `RandomQueryStrategy` across `RANDOM_SEEDS = [42, 43, 44, 45, 46]` (`5` seeds) plus `warmup_only` (`50`). Learners: `HT_MajClass`, `ARF-15 (1-core)`, `OB-15 (1-core)`, plus diagnostic `HT (default NBA)` at `B=500`.
- **Dataset/Split:** Frozen `test_indices (2).npy` (`N = 9,955`, raw 29 features).
- **Provenance:** Uncommitted on `research-audit-fixes` (`Dec 17 16:05`).

### 4.6 Phase 2B Constructed Regime-Shift Drift Experiment
- **Source Script:** `diagnostics/phase2b_constructed_drift_experiment.py` (254 lines) [Category B]
- **Output Files:** `outputs/phase2b/constructed_regime_shift_drift.json` (9.4 KB), `outputs/phase2b/constructed_regime_shift_drift.csv` (3.5 KB) [Category B]
- **Configuration & Seeds:** `SEED = 42`, ADWIN `delta = 0.002`, `reset_on_drift = False`, `0`-based indexing. Two constructed streams: `RegimeShift_A_Category_Abrupt` (`N = 9,000`, shifts at `[3000, 6000]` across Spyware -> Ransomware -> Trojan mixed 50/50 with Benign) and `RegimeShift_B_ServiceMasking_FeatureShift` (`N = 6,000`, shift at `[3000]` masking `svcscan.*` to benign medians). Learners: `HT_MajClass`, `ARF-15`, `OB-15`, `ARF-15 + Replay`.
- **Dataset/Split:** Constructed samples drawn from `cleaned_dataset.csv` (`random_state=42`, 29 features, raw).
- **Provenance:** Uncommitted on `research-audit-fixes` (`Dec 17 16:06`).

### 4.7 Phase 2B Dataset Separability & Scaler Parity Audit
- **Source Script:** `diagnostics/phase2b_dataset_separability_audit.py` (212 lines) [Category B]
- **Output File:** `outputs/phase2b/dataset_separability_audit.json` (12 KB) [Category B]
- **Configuration & Seeds:** Deterministic read-only inspection (`random_state=42` where applicable). Audits `svcscan.nservices` distributions, 1-split threshold accuracy, 29-feature collisions, and `preprocessor.joblib` parity vs. `train_indices (2).npy`.
- **Dataset/Split:** Full `cleaned_dataset.csv` (`58,062`) and `train/validation/test_indices (2).npy`.
- **Provenance:** Uncommitted on `research-audit-fixes` (`Dec 17 16:05`).

### 4.8 Stage 1B Dataset-Validity Sensitivity Study (`E1–E5 + S1`)
- **Source Scripts:** `diagnostics/run_sensitivity_study.py` (923 lines), `diagnostics/verify_sensitivity_outputs.py` (453 lines) [Category B]
- **Output Files (`outputs/sensitivity_study/`):** `sensitivity_study_results.json` (3.4 MB), `sensitivity_study_summary.csv` (22 KB), `repeated_observation_metrics.csv` (46 KB), `independent_verification_report.json` (1.6 KB), `independent_verification_report_initial.json` (440 B) [Category B]
- **Configuration & Seeds:** `SEEDS = [42, 43, 44, 45, 46]`, `2` representations (`std`, `raw`) × `13` conditions (`Baseline_29`, `E1_Excl_nservices`, `E2_Excl_all_svcscan`, `E3a_1Dump_Random`, `E3a_LengthMatched_10x`, `E3b_1Dump_Random_FullBenign`, `E4_Contiguous_Grouped`, `E5a_Drop_svcscan`, `E5b_TrainMarginal`, `E5c_BenignExactMatched`, `E5d_TrainMarginal_FullNoise`, `S1_Excl70_SharedSHA256`, `S1_MatchedControl`) × `4` learners (`HT_NBA`, `HT_MajClass`, `ARF-15 1-core`, `OB-15 1-core`) = **104 cells × 5 seeds = 520 runs**.
- **Dataset/Split:** Frozen `cleaned_dataset.csv`, `feature_schema (1).json`, `preprocessor.joblib`, `train_indices (2).npy`, `test_indices (2).npy`.
- **Provenance:** Uncommitted on `research-audit-fixes` (`Dec 17 23:46–23:56`). Independently verified (`verification_passed: true`, `max_err = 0.0`).

### 4.9 Computational Resource & Memory Profiling
- **Source Script:** `diagnostics/profile_computational_resources.py` (518 lines) [Category B]
- **Output Files (`outputs/resource_profiling/`):** `resource_profiling_results.json` (61 KB), `resource_profiling_summary.csv` (1.6 KB) [Category B]
- **Configuration & Seeds:** `SEED = 42`, `REPEATS = 3`, tracks process RSS, `ru_maxrss`, `tracemalloc`, JVM heap/non-heap peaks, CPU time/utilization across `HT_NBA`, `HT_MajClass`, `ARF-10 (1-core)`, `ARF-15 (1-core)`, `ARF-15 (4-core)`, `OB-15 (1-core)`, `LB-15 (1-core)`.
- **Dataset/Split:** Frozen `test_indices (2).npy` (`N = 9,955`, raw 29 features).
- **Provenance:** Uncommitted on `research-audit-fixes` (`Dec 18 10:04`).

### 4.10 Neural-Network Experiments (Sklearn MLP & PyTorch Strict Prequential)
- **Source Scripts:** `run_nn_experiment.py` (319 lines), `run_nn_pytorch_experiment.py` (410 lines) [Category B]
- **Output Files:** `outputs/online_streaming_nn_experiment_{results.json,summary.csv}`, `outputs/nn_experiment_plots/*.png` (7 PNGs); `outputs/online_streaming_nn_pytorch_experiment_{results.json,summary.csv}`, `outputs/nn_pytorch_experiment_plots/*.png` (7 PNGs) [Category B]
- **Configuration & Seeds:** `SEED = 42` (`random`, `numpy`, `torch`). `OnlineNeuralNetworkWrapper`: `MLPClassifier(hidden_layer_sizes=(64, 32), solver='sgd', learning_rate_init=0.01, max_iter=1)` + `WelfordOnlineNormalizer`. `StrictPrequentialPyTorchNN`: `29 -> 64 -> 32 -> 1` (4,033 params, `BCEWithLogitsLoss`, `SGD lr=0.01`, `clip_grad_norm_=1.0`) + `WelfordOnlineNormalizer`.
- **Dataset/Split:** Frozen `test_indices (2).npy` (`N = 9,955`, 29 features).
- **Provenance:** Uncommitted legacy experiments on `research-audit-fixes` (executed Sep 15; not migrated to `metrics_utils.py`).

### 4.11 PSO Hyperparameter Optimization Experiments
- **Source Script:** `run_pso_optimization.py` (355 lines) for `nn_pso_*` [Category B]; **NO source script found for `nn_pso_corrected_*`** [Category F].
- **Output Files:** `outputs/online_streaming_nn_pso_{results.json,summary.csv}`, `outputs/online_streaming_nn_pso_corrected_{results.json,summary.csv}` [Category B]; `outputs/nn_pso_experiment_plots/` is empty (`0 B`).
- **Configuration & Seeds:** `SEED = 42`, `10` particles × `10` iterations (`W=0.7, C1=1.5, C2=1.5`), objective `0.6*F1 + 0.4*Recall` (penalized if `lat > 1000 µs`). Best found: `lr=0.027241374740443105, l1=96, l2=54, grad_clip_norm=5.0`.
- **Dataset/Split:** Pools `all_idx - test_idx_set` (`train + validation` = `48,107` shuffled, taking 5,000-row dev stream) instead of `validation_indices (2).npy`; then evaluates on `test_indices (2).npy` (`N = 9,955`).
- **Provenance:** `run_pso_optimization.py` is uncommitted legacy (`EXCLUDE` due to pooled `train+val`, hardcoded `"drifts": 0`, blank CSV `elapsed_time`); `nn_pso_corrected_*` has **no source provenance**.

### 4.12 ADWIN `mintClock` & Rolling Window Sensitivity Sweeps
- **Source Scripts:** `run_adwin_clock_experiment.py` (730 lines), `run_window_experiment.py` (644 lines) [Category B]
- **Output Files:** `outputs/online_streaming_adwin_clock_experiment_{results.json,summary.csv}` + 10 PNGs in `outputs/adwin_clock_experiment_plots/`; `outputs/online_streaming_window_experiment_{results.json,summary.csv}` + 7 PNGs in `outputs/window_experiment_plots/` [Category B]
- **Configuration & Seeds:** `SEED = 42`. `mintClock ∈ {1, 8, 32, 64, 128, 256, 512, 1000, 2000, 5000}` (`delta = 0.002`); `window_size ∈ {500, 1000, 2000, 5000}` (`delta = 0.002`). Learners: `HT`, `ARF-10`, `OB-15`.
- **Dataset/Split:** Frozen `test_indices (2).npy` (`N = 9,955`, 29 features).
- **Provenance:** Scripts were later migrated in code to `metrics_utils.py` and `0`-based indexing, **but** saved CSV/JSON outputs on disk are stale pre-migration outputs from Sep 15.

---

## 5. Unrecoverable Files

Searches across the entire working tree, `.gitignore`-ignored paths, `git log --all --stat`, reflog, `/Users/chaithanyahegde/Downloads/`, and sibling repo `/Users/chaithanyahegde/CIC-MalMem2022-Binary-Malware-Detection/` confirm the following items **cannot currently be located**:

1. **Generating Script for `OptimizedPyTorchNN_Corrected` (`outputs/online_streaming_nn_pso_corrected_{results.json,summary.csv}`):**
   - No `.py` or `.ipynb` file in the repository, Git history, or `Downloads/` references `OptimizedPyTorchNN_Corrected` or writes `online_streaming_nn_pso_corrected_*`.
   - The JSON/CSV report rounded `"learning_rate": 0.02724`, throughput `5,896.91 inst/s` (vs. `6,118.68`), identical accuracy `0.997589`, blank `elapsed_time`, and hardcoded `"drifts": 0`. Because no source script exists, these outputs are **UNREPRODUCIBLE** and must remain excluded.
2. **Upstream Offline `55 -> 29` Feature-Selection & Split Script (`CIC-MalMem-2022-FS-v1`):**
   - `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/dataset_info.json:6` records `"original_path": "/Users/shivanimr/Desktop/datasets/MalMem2022.csv"`, establishing the handoff package was generated on Shivani’s machine.
   - The sibling repo (`CIC-MalMem2022-Binary-Malware-Detection`) uses `RobustScaler`, an 80/20 split, and `53 -> 14` features (`config.SELECTED_14_FEATURES`), so it is a different pipeline.
   - While `research_documentation/Feature_Selection_Provenance_and_Reproducibility_Audit.md` forensically reproduces the exact `29/29` features and `0..28` ordering from `train_indices (2).npy` (`nunique > 1` -> `mutual_info_classif(..., random_state=42) > 0` -> greedy `|r| <= 0.95`), **direct source-code verification remains pending Shivani’s original `.py`/`.ipynb` file**.
3. **Contents of `outputs/nn_pso_experiment_plots/`:** Empty directory (`0 B`) on disk; no plots exist locally or in Git history.
4. **Raw `Sir_CIC_Paper_Instructions_Full.pdf`:** Governance document absent locally (reconstructed via `Supervisor_Instructions_and_Research_Preparation_Pack.pdf`).

---

## 6. Result-to-Source Mapping & Reconciliation

All numbers below are taken **directly from the primary output artifacts on disk**. No numbers have been altered to force agreement; discrepancies between legacy/secondary reports and verified outputs are explicitly documented.

### 6.1 Hoeffding Tree (`NBA`) Abstention Diagnosis
- **Primary Source:** `diagnostics/phase1_diagnostic_and_smoke.py` -> `outputs/verified_v2/phase1_ht_diagnostic.json` & `outputs/verified_v2/consolidated_verified_results.json`.
- **Root Cause Verified:** Default `HoeffdingTree` (`NaiveBayesAdaptive`) abstained (`pred = None`) on **`5,202 / 9,955` (`52.26%`)** instances (`4,355 / 4,385` Benign, `847 / 5,570` Malware) on the raw seed-`42` stream (`48.79%` 5-seed mean on `raw`; `31.06%` on `std` in Stage 1B). Inspection of raw MOA votes proves this is **Gaussian likelihood underflow** (`5,175` instances with vote sum `<= 1e-2`, down to `2.33e-33`, plus `27` exact `0.0` sums across late windows `w1..w10 = [973, 650, 450, 408, 431, 446, 449, 476, 465, 454]`), **not** cold start.
- **Why Legacy Reports Conflicted:** Legacy scripts (`run_nn_*.py`, `run_window_experiment.py`, `run_adwin_clock_experiment.py`, and pre-fix `10_capymoa_streaming.py`) counted `None` wrong in `accuracy` (`47.47%` = `4,726 / 9,955`) while simultaneously either coercing `None -> 0` in `sklearn` binary metrics (`P = 0.9943`, `R = 0.8479`, **`F1 = 0.9153`**) or routing `None` to `else: fn += 1` (producing `TP + FN > 5,570` in `outputs/online_streaming_{replay,active_learning}_results.json`).
- **Repaired Metrics (`metrics_utils.py`):** Under forced-decision (`abstentions -> incorrect`), `HT (NBA)` yields `accuracy = 0.474736`, `malware_f1 = 0.643680`, `benign_f1 = 0.001146`, **`macro_f1 = 0.322413`**, `CM = [[3, 4382], [847, 4723]]`, `coverage = 47.74%`. Switching to `HoeffdingTree(leaf_prediction="MajorityClass")` reduces abstentions to **`1`** (`coverage = 99.99%`), lifting forced accuracy to **`93.75%`** (`macro_f1 = 0.935424`, `CM = [[3770, 615], [7, 5563]]`).

### 6.1.1 Historical 99.36% Result: Provenance and Reconciliation

1. **Historical Commit and Exact File Paths:**
   - Traced to GitHub remote `origin/main` commit `dae7a907f34fac422137298a6d997d76bd5b7103` (`"Add streaming evaluation metrics and plots"`, author `Shivani030625`, timestamp `2026-09-16T07:33:35Z`, parent `8a86578d8bc993d60cb1225834673912f73649c3`; inspected from GitHub remote because local `research-audit-fixes` branched from `8a86578` at `HEAD = 331dcb6e507cce8b7115242a291a96be2fab50d4`).
   - Relevant committed files at `dae7a90`:
     - `CIC_MalMem2022_Online_Streaming_Metrics.ipynb` (`560,572` bytes, `46` cells)
     - `outputs_metrics/online_streaming_results.json` (`539,371` bytes)
     - `outputs_metrics/online_streaming_drift_results.json` (`539,877` bytes)
2. **Notebook Execution Environment (`CIC_MalMem2022_Online_Streaming_Metrics.ipynb`, Cell 4):**
   - Executed under `Python 3.11.15`, `CapyMOA 0.13.0`, `NumPy 2.4.6`, `Pandas 2.3.3`, `Matplotlib 3.11.1`, `JAVA_HOME: /opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home`.
3. **What the Notebook Demonstrates (`Cells 0, 6, 10, 12, 14–26, 28–40`):**
   - Loads `cleaned_dataset.csv` (`58,062 × 58`), `feature_schema (1).json` (`29` unscaled features), and `9,955` rows (`5,570` Malware, `4,385` Benign) in stored `test_indices (2).npy` order via `OnlineStreamAdapter(feature_list=feature_list, preprocessor=None)` with no additional shuffle (`Cells 6, 9, 10`).
   - Demonstrates `HoeffdingTree(schema=schema_capy)` in a **five-record example only** (`Cell 12`: `prediction -> ?`, `?`, `Malware`, `Malware`, `Malware`).
   - Explicitly states (`Cell 0`): *"It does not re-run the full 9,955-instance experiments."* `Cells 14–26` read `outputs/` (`47.47%` baseline, `1` ADWIN drift), while `Cells 28–40` set `OUTPUT_DIR = "outputs_metrics"` to read pre-saved `outputs_metrics/*.json` files.
4. **What the Notebook Does NOT Establish:**
   - Does **not** establish the full-run random seed, leaf predictor, numeric observer, feature scaling, or exact full-run input order/generating script used to produce `outputs_metrics/online_streaming_results.json` or `outputs_metrics/online_streaming_drift_results.json`.
5. **Independently Recomputed Raw `2 × 3` Confusion Matrix (`outputs_metrics/` `HoeffdingTree` arrays):**

   | Actual Class | Predicted Benign (`0`) | Predicted Malware (`1`) | Abstained (`None`) | Row Total |
   |---|---:|---:|---:|---:|
   | **Benign (`0`)** | `4,344` | `30` | `11` | **`4,385`** |
   | **Malware (`1`)** | `7` | `5,547` | `16` | **`5,570`** |

6. **Independently Recomputed Accuracy, Coverage, and Covered-Only Accuracy:**
   - `ground_truths` matches the frozen `test_indices (2).npy` label sequence identically (`N = 9,955`).
   - Correct predictions = `4,344 + 5,547 = 9,891`; incorrect predictions = `30 + 7 = 37`; abstentions = `11 + 16 = 27`; covered predictions = `9,891 + 37 = 9,928`; total = `9,891 + 37 + 27 = 9,955`.
   - **Forced accuracy:** `9,891 / 9,955 = 0.99357107` (**`99.36%`** rounded).
   - **Coverage:** `9,928 / 9,955 = 0.99728780` (**`99.73%`** rounded).
   - **Covered-only accuracy:** `9,891 / 9,928 = 0.99627317` (**`99.63%`** rounded).
7. **Identical Baseline / ADWIN Prediction-Array Finding:**
   - Element-by-element comparison establishes that both `ground_truths` (`9,955` items) and `predictions` (`9,955` items) in `outputs_metrics/online_streaming_results.json` and `outputs_metrics/online_streaming_drift_results.json` are `100%` identical (`y_true_baseline == y_true_drift` and `y_pred_baseline == y_pred_drift`).
8. **Missing ADWIN `delta` and Configuration Metadata:**
   - `outputs_metrics/online_streaming_drift_results.json` records `"warning_count": 0`, `"drift_count": 0`, `"warning_positions": []`, `"drift_positions": []`, and `"drift_configuration": {"detector_type": "ADWIN"}` — **without recording ADWIN `delta`** or the full-run seed, leaf predictor, numeric observer, or scaling metadata.
9. **Comparison Against Canonical Phase 1/2 Configuration (Distinct Configurations Preserved):**

   | Distinct Artifact / Configuration | Leaf Predictor / Numeric Observer | Forced Acc | Coverage (Abstentions) | ADWIN Metadata / Delta | Role in Study |
   |---|---|---:|---:|---|---|
   | **Canonical HT default** (`outputs/verified_v2/`) | `NaiveBayesAdaptive` / `GaussianNumericAttributeClassObserver` | **`47.47%`** | **`47.74%`** (`5,202`) | `1` alert @ `[127]` (`delta=0.002`, 0-based) | **Reproducible canonical default baseline** |
   | **Canonical `HT_MajorityClass`** (`outputs/verified_v2/`) | `MajorityClass` / N/A | **`93.75%`** | **`99.99%`** (`1`) | `0` alerts (`delta=0.002`) | **Reproducible leaf-predictor control** |
   | **Historical `dae7a90` HT baseline** (`outputs_metrics/`) | *Unresolved* | `99.36%` | `99.73%` (`27`) | N/A | **Archive / excluded from canonical comparisons** |
   | **Historical `dae7a90` ADWIN metadata** (`outputs_metrics/`) | *Unresolved* (predictions identical to historical baseline) | `99.36%` | `99.73%` (`27`) | `0` alerts; **`delta` omitted** | **Recorded historical metadata; detector config incomplete** |
   | **Phase 2B constructed-drift ADWIN** (`outputs/phase2b/`) | `HT_MajClass`, `ARF_15`, `OB_15`, `ARF_15_Replay` | *(RegimeShift A/B)* | *(Verified via `metrics_utils.py`)* | `0` on `RegimeShift_A`; `3` `[3039, 3071, 3103]` for `HT_MajClass` on `RegimeShift_B` (`delta=0.002`) | **Reproducible Phase 2B constructed-shift diagnostic** |

   | Result | Classification |
   |---|---|
   | `47.47%` | Verified canonical default-configuration result |
   | `99.36%` | Verified historical saved result; generating configuration unresolved |
   | `99.63%` | Historical covered-only accuracy |
   | Zero ADWIN alerts | Recorded historical metadata; detector configuration incomplete |

10. **Final Scientific Interpretation & Manuscript-Safe Text:**
    - The `99.36%` historical output is a genuine saved artifact whose arithmetic is internally consistent, not fabricated or arithmetically invalid, while its full-run generating configuration remains unresolved. Neither the algorithmic cause of the discrepancy nor any claim that the 5-record notebook demo generated the full-run JSONs is inferred.
    - **“The discrepancy is explained at the artifact level but not at the algorithmic level.”**
    - **Manuscript-Safe Formulation:**

      > “A historical result committed in dae7a90 reports 99.36% forced accuracy and 99.73% coverage on the same 9,955-record test set. Independent recomputation of its saved predictions confirms 9,891 correct predictions and 27 abstentions. Its covered-only accuracy is 99.63%. However, the full-run generating script and configuration could not be established. The associated metrics notebook demonstrates a default Hoeffding Tree configuration on a five-record example but does not prove that this configuration generated the full-run outputs. Consequently, the historical result is retained as an unresolved-provenance artifact and excluded from canonical baseline comparisons. The documented Phase 1/2 configuration remains the source of the reported 47.47% accuracy and 47.74% coverage.”

### 6.2 Preliminary Uncertainty vs. Matched-Random Active Learning
Two distinct AL runs exist in the repository and must not be conflated:
1. **Phase 2 Legacy-Parameter Verified Baseline (`outputs/verified_v2/online_streaming_active_learning_results.json`, `run_experiments.py`):** `B = 2000, warmup = 100, thresh = 0.5, seed = 42` (`query_on_abstention` not disabled at `PrequentialActiveLearningEvaluator` level): `HT (NBA)` queried `1,400` times (`85.85%` acc, `0.8570` Macro-F1, `1,373` abstentions); `ARF-10` queried `108` (`99.03%` acc, `0.9901` Macro-F1); `OB-15` queried `119` (`98.98%` acc, `0.9896` Macro-F1); `HT_MajClass` queried `1,400` (`93.75%` acc, `0.9354` Macro-F1).
2. **Phase 2B Repaired Controlled Comparison (`outputs/phase2b/active_learning_comparison.{csv,json}`, `diagnostics/phase2b_active_learning_experiment.py`):** Abstention decoupled (`query_on_abstention=False`), `warmup = 50`, `B ∈ {200, 500}`, single-seed (`stream_seed=42`) uncertainty matched to exact realized queries `Q` across `5` random seeds (`[42..46]`):
   - **`AdaptiveRandomForest_15`:** `warmup_only (Q=50)` = `0.966500` Macro-F1; `B=200 (Q=200)`: uncertainty **`0.991439`** (`20` skipped abstentions) vs. `5`-seed random **`0.972876 ± 0.008004`**; `B=500 (Q=335)`: uncertainty **`0.993275`** (`20` skipped abstentions) vs. `5`-seed random **`0.974636 ± 0.010888`**.
   - **`OnlineBagging_15`:** `warmup_only (Q=50)` = **`0.985218`**; `B=200` & `B=500` both stopped querying at `Q=62` (`12` post-warmup queries, `66` skipped abstentions): uncertainty **`0.984608`** vs. `5`-seed random **`0.978645 ± 0.001577`**.
   - **`HoeffdingTree_MajorityClass`:** `warmup_only` = `0.358735`; `B=200` unc & rand = `0.358735`; `B=500` unc = `0.358735` vs. rand = `0.403438 ± 0.099960` (`4/5` seeds collapsed to `0.358735`; only seed `43` reached `0.582252`).
   - **`HoeffdingTree (default NBA)` diagnostic (`B=500`):** Skipped all `9,905` post-warmup abstentions (`Q=50` warmup only), yielding `accuracy = 0.001909`, `macro_f1 = 0.001905`, `coverage = 0.27%`.
- **Audit Note — Newly Caught Transcription Errors in `research_documentation/Chaithanya_Shivani_Cross_Review.md`:**
  - Line 78 of `Chaithanya_Shivani_Cross_Review.md` misquoted `OB-15` Phase 2B AL Macro-F1 as `0.9663` vs. `0.9788` / `0.9776 ± 0.0079`; the actual values in `outputs/phase2b/active_learning_comparison.csv` are **`0.984608`** (uncertainty) vs. **`0.985218`** (`warmup_only`) / **`0.978645 ± 0.001577`** (`random_matched`).
  - Line 80 misquoted `HT (NBA)` AL Macro-F1 as `0.4150`; the actual value in `outputs/phase2b/active_learning_comparison.json` is **`0.001905`** (`accuracy = 0.001909`, `coverage = 0.27%`).
  - Line 46 misstated `RegimeShift A/B` ADWIN alert positions; the actual values in `outputs/phase2b/constructed_regime_shift_drift.csv` are **`0` alerts** on `RegimeShift_A` for all 4 learners, and **`3` alerts `[3039, 3071, 3103]`** for `HT_MajClass` (`0` for `ARF_15`, `OB_15`, `ARF_15_Replay`) on `RegimeShift_B`.
  *(Status update: These three transcription discrepancies in `Chaithanya_Shivani_Cross_Review.md` were corrected against the primary CSV/JSON artifacts during the approved pre-commit verification.)*
- **Scientific Status:** Because uncertainty AL ran on only **1 seed (`s=42`)** on `Baseline_29` (`raw`), AL superiority is **preliminary and not statistically established**.

### 6.3 Repeated Benchmarks & Resource Profiling
- **5-Seed Fair Comparison (`outputs/phase2b/fair_comparison_multiseed.csv`, seeds `[42..46]`, `raw`, `N=9,955`):**
  - `AdaptiveRandomForest_15_1core`: Acc `0.996866 ± 0.000726`, Macro-F1 **`0.996820 ± 0.000737`**, Coverage `99.91%`.
  - `AdaptiveRandomForest_15_4core`: Acc `0.996866 ± 0.000726`, Macro-F1 **`0.996820 ± 0.000737`** (bit-identical predictions to 1-core across all 5 seeds).
  - `LeveragingBagging_15_1core`: Acc `0.995922 ± 0.000754`, Macro-F1 **`0.995862 ± 0.000765`**.
  - `OnlineBagging_15_1core`: Acc `0.994837 ± 0.000845`, Macro-F1 **`0.994760 ± 0.000857`**.
  - `HoeffdingTree_MajorityClass`: Acc `0.948689 ± 0.017291`, Macro-F1 **`0.947131 ± 0.018031`**, Coverage `99.99%`.
  - `HoeffdingTree (NBA)`: Acc `0.510136 ± 0.052186`, Macro-F1 **`0.365131 ± 0.081775`**, Abstention `48.79%`.
- **5-Repeat JVM-Warmed Timing (`outputs/phase2b/performance_benchmark.csv`, `500`-inst warmup + `5` repeats):**
  - Resolves the Phase 2 single-run cold-JVM anomaly where Replay (`60,262 inst/s` HT, `13,613 inst/s` ARF) looked faster than Baseline (`29,412` HT, `12,197` ARF).
  - Warmed median Baseline vs. Replay throughput: `HT (NBA)` `67,155.8 -> 56,874.2 inst/s` (`-15.31%`); `HT_MajClass` `66,908.2 -> 59,982.8` (`-10.35%`); `ARF-15 (1-core)` `11,376.9 -> 9,379.2` (`-17.56%`); `ARF-15 (4-core)` `9,790.0 -> 8,409.3` (`-14.10%`); `OB-15` `16,142.9 -> 14,524.9` (`-10.02%`); `LB-15` `12,937.8 -> 10,854.9` (`-16.10%`).
- **3-Repeat Resource Profiling (`outputs/resource_profiling/resource_profiling_summary.csv`):**
  - Median peak RSS spans **`553.95 MB`** (`HT_MajClass`) to **`609.00 MB`** (`OB-15`), with JVM initialization accounting for `317.83–332.91 MB` and JVM heap peak `28.90–90.46 MB`. `ARF-15 (4-core)` raises CPU utilization to `230.7%` (vs. `187.1%` 1-core) with no throughput advantage (`5,681.2` vs. `5,744.8 inst/s`).

### 6.4 Stage 1B Sensitivity Study (`E1–E5 + S1`)
- **Primary Sources:** `diagnostics/run_sensitivity_study.py` + `diagnostics/verify_sensitivity_outputs.py` -> `outputs/sensitivity_study/`.
- **Verification Status:** `verification_passed = true` across `104` summary conditions and `520` per-seed runs (`71,543` finite JSON leaves, `0` NaN/Inf, `max_per_seed_metric_recomputation_err = 0.0`, `max_summary_aggregation_err = 0.0`, `20/20` exact confusion-matrix match to `phase2b`).
- **Key Findings (`std` `ARF-15` Macro-F1 unless noted):** `Baseline_29` `0.9968 ± 0.0008` (`HT_NBA` `0.6571`, `31.06%` abstention); `E1_Excl_nservices` `0.9966 ± 0.0004`; `E2_Excl_all_svcscan` `0.9950 ± 0.0010`; `E3a_1Dump_Random` (`N=995`) `0.9806 ± 0.0032` (vs. length-matched `E3a_LengthMatched_10x` `0.9848 ± 0.0029`, isolating `1`-dump removal `-0.0042` from horizon contraction `-0.012`); `E3b_1Dump_Random_FullBenign` (`11.27%` malware) `0.9862 ± 0.0034`; `E4_Contiguous_Grouped` `0.9962 ± 0.0002` (Dump 1 recall `99.14%` -> Dumps 2–10 recall `99.77%`); `E5b_TrainMarginal` `0.9955 ± 0.0006`; `S1_Excl70_SharedSHA256` `0.9966 ± 0.0007` (vs. `S1_MatchedControl` `0.9972`, `Δ <= 0.0006`).

### 6.5 Neural-Network, PSO, and Window/Clock Legacy Results
- **Sklearn Online MLP (`run_nn_experiment.py` -> `outputs/online_streaming_nn_experiment_results.json`):** `56.04%` acc (`F1 = 0.6779`, `1,353 inst/s`, `3` drifts `[512, 608, 1152]`). Coerces comparator `None -> 0` (`HT F1 = 0.9153`, 1-based `[128]`). Status: **`EXCLUDE` (`Scope 4`)**.
- **PyTorch Strict Prequential NN (`run_nn_pytorch_experiment.py` -> `outputs/online_streaming_nn_pytorch_experiment_results.json`):** `99.04%` acc (`F1 = 0.9914`, `4,353.31 inst/s`, `0` drifts). Single seed `42`, comparator `None -> 0` (`HT F1 = 0.9153`), `predict()` caches `instance.y_index` (L170), per-step `get_params_copy()` inflates latency (`229.71 µs`). Status: **`Scope 4 Excluded`**.
- **PSO PyTorch NN (`run_pso_optimization.py` -> `outputs/online_streaming_nn_pso_results.json` & `_summary.csv`):** `OptimizedPyTorchNN` reports `99.7589%` acc (`F1 = 0.997847`, `6,118.68 inst/s`). Methodologically flawed: pools `train + validation` (`L147–152`), hardcodes `"drifts": 0` (`L334`), leaves CSV `elapsed_time` blank, caches `instance.y_index` in `predict()`. Status: **`EXCLUDE` (`Scope 4`)**.
- **PSO Corrected (`outputs/online_streaming_nn_pso_corrected_{results.json,summary.csv}`):** `OptimizedPyTorchNN_Corrected` reports `99.7589%` acc, `5,896.91 inst/s`, rounded `lr=0.02724`, blank `elapsed_time`, `"drifts": 0`, **no generating Python script**. Status: **`EXCLUDE / UNREPRODUCIBLE`**.
- **`ADWIN mintClock` & Rolling Window (`run_adwin_clock_experiment.py`, `run_window_experiment.py`):** Scripts were updated in code to `metrics_utils.py` and `0`-based indexing, but saved CSVs (`outputs/online_streaming_{adwin_clock,window}_experiment_summary.csv`) still contain stale pre-migration legacy outputs (`HT F1 = 0.9153`, `1`-based `[128]`/`[122]` in `adwin_clock` and `[127]` in `window`).

---

## 7. Dataset and Split Provenance

All frozen artifacts reside externally at `/Users/chaithanyahegde/Downloads/Final offline cicmalmem/` (never copied into Git; verified via SHA-256 in `outputs/verified_v2/reproducibility_manifest.json` and `outputs/sensitivity_study/independent_verification_report.json`):

| Artifact | Size | Dimensions / Composition | SHA-256 |
|---|---|---|---|
| Raw `MalMem2022.csv` *(referenced in `dataset_info.json:6` at `/Users/shivanimr/Desktop/datasets/MalMem2022.csv`)* | — | `58,596` rows (`29,298` Ben / `29,298` Mal), `58` cols | `cc7a637a174ffe797e0af0375bce3c09561f0dc8b8115c0a6292718034f5012a` |
| `cleaned_dataset.csv` | `19,703,367 B` | `58,062` rows (`29,231` Ben / `28,831` Mal; `534` exact dupes removed), **`58` actual cols** *(metadata erroneously says `59` w/ `malware_family`)* | `313d8df17eee75da8a4426a7d4a730a5659baa8002d7e7d01c8612c7b040221f` |
| `feature_schema (1).json` | `1,053 B` | `29` selected numeric Volatility 2.6 features (`CIC-MalMem-2022-FS-v1`) | `555ccd911c38687a0e4bd5b7b5453b4a04debbe2ba8d25fd5ccebad0b0fe6c71` |
| `preprocessor.joblib` | `~2.2 KB` | `StandardScaler` matching `train_indices` to `0.00e+00` max diff | `789e965e11c4f4e64b8448a29c7f96275584ce58dba09dfb978d706115f22d30` |
| `train_indices (2).npy` | `~307 KB` | `39,312` rows (`20,461` Ben, `18,851` Mal, `10` families; `seed=42`) | `fa8674df190a4cf65feec0c69726a2276dc0378acd14324b1deaa7df6cfeb30f` |
| `validation_indices (2).npy` | `~69 KB` | `8,795` rows (`4,385` Ben, `4,410` Mal, `2` families: `Spyware-Transponder`, `Trojan-Scar`) | `4aae32a0b5e2c39b8d737dcf1ecfb23050d651d3c6e0909b662f43d93669e660` |
| `test_indices (2).npy` | `79,768 B` | `9,955` rows (`4,385` Ben, `5,570` Mal, `3` families: `Ransomware-Ako`, `Spyware-180solutions`, `Trojan-Reconyc`) | `14f3be1d54641e8bdf63384772676fe72877f24bede10e01ef29aaa5a2c81ee7` |

**Important provenance limitations:**
- The offline script that produced the `55 -> 29` feature schema and family-aware split on Shivani’s machine is absent (`UNVERIFIED_FROM_CODE`).
- `CIC-MalMem-2022` lacks authentic timestamps; Benign rows lack execution IDs (`benign_execution_ids_available = False`) and contain an undocumented pre-release SMOTE proportion.

---

## 8. Family-Overlap Discrepancy Investigation (`split_audit.json` vs. `leakage_audit.json`)

### 8.1 Forensic File Timeline in `/Users/chaithanyahegde/Downloads/`

| Timestamp (Sep 6) | File Path | `family_overlap` (`tr-va` / `tr-te` / `va-te`) | `family_isolation_pass` | `feature_signature_overlap` | Status / Relationship |
|---|---|---|---|---|---|
| `18:57` | `Downloads/leakage_audit.json` (771 B) | **`0 / 2 / 2`** | **`false`** | `5 / 2 / 2` (`9` unique, `19` rows) | **Earlier buggy draft** (no `dataset`, `features_used`, or `interpretation` fields) |
| `20:20` | `Downloads/split_audit.json` (1.6 KB) | `0 / 0 / 0` | `true` | *(not in split_audit)* | Clean split audit (pre-`actual_proportions`) |
| `20:20` | `Downloads/leakage_audit (1).json` (1.0 KB) | **`0 / 0 / 0`** | **`true`** | `5 / 2 / 2` (`features_used: 55`, `9` unique) | **Corrected leakage audit** with explicit `interpretation` |
| `20:34` | `Downloads/split_audit (1).json` (1.9 KB) | `0 / 0 / 0` | `true` | *(not in split_audit)* | Added `actual_proportions` & `proportion_basis` |
| `20:47` | `Downloads/split_audit (2).json` (1.9 KB) | `0 / 0 / 0` | `true` | *(not in split_audit)* | Identical content to `(1)` |
| `22:07` | `Downloads/Final offline cicmalmem/split_audit (3).json` | **`0 / 0 / 0`** | **`true`** | *(not in split_audit)* | **Final frozen handoff** (identical to `split_audit (2).json`) |
| `22:07` | `Downloads/Final offline cicmalmem/leakage_audit (2).json` | **`0 / 0 / 0`** | **`true`** | `5 / 2 / 2` (`features_used: 55`, `9` unique) | **Final frozen handoff** (identical to `leakage_audit (1).json`) |

### 8.2 Direct Independent Recomputation on Frozen `cleaned_dataset.csv` + `*_indices (2).npy`
Direct Python verification on the frozen `39,312 / 8,795 / 9,955` indices confirms:
1. **Malware Family (`Category` excluding `Benign`):** `10` train families, `2` validation families, `3` test families — **pairwise overlap is strictly `0 / 0 / 0`**.
2. **Exact Row Indices:** **`0 / 0 / 0`**.
3. **55-Feature Signature Collisions:** Exactly **`5` (`tr∩va`), `2` (`tr∩te`), `2` (`va∩te`) = `9` unique signatures across `19` malware rows**, and every cross-split colliding pair belongs to **two distinct malware families** (e.g., `Spyware-Gator` vs. `Spyware-180solutions`; `Ransomware-Pysa` vs. `Ransomware-Ako`; `Spyware-Transponder` vs. `Spyware-180solutions`; `Trojan-Scar` vs. `Spyware-180solutions`).
   - **Why `leakage_audit.json` (18:57) differed:** Its `5 / 2 / 2` (`9` signatures, `19` rows) match the frozen `39,312 / 8,795 / 9,955` split exactly, proving it ran on the same split and **erroneously echoed the `2` `tr∩te` and `2` `va∩te` feature-signature collision counts into `family_overlap` (`0 / 2 / 2`)** before being corrected 83 minutes later in `leakage_audit (1).json`.

### 8.3 Other Distinct Overlap Metrics (Do Not Conflate)
- **29-feature signature collisions:** Projecting from `55` down to `29` features yields `28` unique `train ↔ test` collisions (`31` test rows) — not family leakage; online learners never train on `train_indices`.
- **Raw binary SHA-256 hash overlap (parsed from `Filename`):** `2` (`tr∩va`), **`7` (`tr∩te`, `70` test rows)**, `0` (`va∩te`), because Carrier et al. assigned 19 identical VirusTotal SHA-256 hashes to two different `Category` prefixes (directly tested in Stage 1B `S1`, `ΔMacro-F1 <= 0.0006`).
- **Coarse malware category (`Ransomware`/`Spyware`/`Trojan`):** `2 / 3 / 2` (expected by design).
- **Separate legacy splits in `Downloads/` (NOT used by this pipeline):** Unsuffixed `Downloads/*_indices.npy` (`37,175 / 9,255 / 11,632`, `15 / 15 / 15` family overlap) and `MalMem2022_split_audit_v1.json` (`37,158 / 9,289 / 11,615`, 64/16/20 group-disjoint split).

---

## 9. Reproducibility Assessment

| Experiment / Component | Source & Config Verified? | Reproducible Today? | Conditions / Caveats |
|---|---|---|---|
| **Phase 1 HT Diagnostic & Smoke Test** (`diagnostics/phase1_diagnostic_and_smoke.py`) | Yes | **Yes** | Requires external `$HANDOFF_DIR`, OpenJDK 21, CapyMOA 0.13.0 |
| **Phase 2 Verified Core Streaming Suite** (`run_experiments.py` -> `outputs/verified_v2/`) | Yes | **Yes** | Single seed (`42`); verified by `18/18` pytest |
| **Phase 2B Fair Multi-Seed Comparison** (`diagnostics/phase2b_fair_comparison_multiseed.py`) | Yes | **Yes** | `5` seeds `[42..46]`; exact CM match `20/20` |
| **Phase 2B Warmed Timing Benchmark** (`diagnostics/phase2b_performance_benchmark.py`) | Yes | **Yes** (metrics exact; timings hardware-dependent) | `500`-inst warmup + `5` repeats |
| **Phase 2B Constructed Drift** (`diagnostics/phase2b_constructed_drift_experiment.py`) | Yes | **Yes** | Synthetic regime shifts, not authentic temporal drift |
| **Phase 2B Dataset Separability Audit** (`diagnostics/phase2b_dataset_separability_audit.py`) | Yes | **Yes** | Deterministic read-only checks |
| **Phase 2B Active Learning Comparison** (`diagnostics/phase2b_active_learning_experiment.py`) | Yes | **Yes** *(code & `s=42` + 5-seed random)* | Uncertainty AL is single-seed (`s=42`) only; statistical superiority pending Phase 3 |
| **Stage 1B Sensitivity Study (`520` runs)** (`diagnostics/run_sensitivity_study.py`) | Yes | **Yes** (`max_err = 0.0`) | Independently verified by `verify_sensitivity_outputs.py` (`71,543` finite leaves) |
| **Resource Profiling** (`diagnostics/profile_computational_resources.py`) | Yes | **Yes** (metrics exact; RSS/CPU hardware-dependent) | `3` repeats across `7` models |
| **Unit & Integration Test Suite** (`tests/`) | Yes | **Yes** (`18/18` passing) | Verified on `2026-12-18` in `17.37 s` |
| **ADWIN `mintClock` & Rolling Window** (`run_adwin_clock_experiment.py`, `run_window_experiment.py`) | Yes | **Yes if re-run** | Code migrated to `metrics_utils.py`, but saved CSVs on disk are stale Sep 15 outputs |
| **NN & PSO (`run_nn_experiment.py`, `run_nn_pytorch_experiment.py`, `run_pso_optimization.py`)** | Yes | **Code deterministic, methodologically flawed** | Legacy `None -> 0` coercion, pooled `train+val`, hardcoded `"drifts": 0`; excluded (`Scope 4`) |
| **PSO Corrected (`outputs/online_streaming_nn_pso_corrected_*`)** | **NO** | **NO — UNREPRODUCIBLE** | Generating script missing |
| **Upstream `55 -> 29` Feature Selection (`CIC-MalMem-2022-FS-v1`)** | **NO** (forensic only) | **Forensic 29/29 match only** | Literal upstream script on `/Users/shivanimr/...` missing (`UNVERIFIED_FROM_CODE`) |

---

## 10. Recommended Files to Commit and Push (Historical Pre-Commit Proposal @ `8a86578`)

*(Historical Pre-Commit Proposal recorded at the Initial Forensic Audit Snapshot `8a86578`. Subsequently, Tier 1–2 recovery commits `04c769b`, `747967f`, and `331dcb6` committed the repaired pipeline, tests, diagnostics, verified outputs, and canonical documentation onto `research-audit-fixes` and restored the two accidentally overwritten historical JSONs, while Tier 3 legacy items and duplicate bundles remain excluded/untracked.)*

### 10.1 Pre-Commit Safety & Hygiene Scan Results
- **Secrets / Credentials:** `0` API keys, tokens, passwords, private keys, or `.env` files detected in tracked or untracked files.
- **Large Datasets / Binary Models:** `0` raw dataset CSVs, `.npy`, `.joblib`, or `.pkl` files exist inside `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (all remain externally in `$HANDOFF_DIR`).
- **Files > 1 MB in Working Tree:**
  - `outputs/sensitivity_study/sensitivity_study_results.json` (`3.4 MB`) — **safe & required** for independent Stage 1B verification (`verify_sensitivity_outputs.py`).
  - `research_documentation/Supervisor_Review_Package_7_PDFs.zip` (`4.4 MB`) — **exclude** (redundant binary bundle).
  - Compiled PDFs (`1.3–2.0 MB` each + duplicate copies in `Chaithanya_Submission_PDFs/` and `CIC_MALMEM_SUPERVISOR_MEETING/`, ~`18 MB` total) — **exclude** duplicates and heavy generated PDFs from Git.
- **Critical Historical Output Protection Alert (at `8a86578` snapshot):**
  - `outputs/online_streaming_active_learning_results.json` and `outputs/online_streaming_replay_results.json` had been modified (`M`) in the working tree relative to `8a86578` (overwritten locally before `resolve_output_dir` guards were added, injecting coerced P/R/F1 and dropping `replay_configuration`). **Those local overwrites were excluded and subsequently restored (`0` diff in `8a86578..331dcb6`)** so historical baseline files remain preserved untouched while repaired outputs live in `outputs/verified_v2/`.

### 10.2 Proposed Commit Tiers (Initial Snapshot Proposal)

At the `8a86578` snapshot, no Git commands mutating state had been run. The following staged structure preserved `8a86578` cleanly on `research-audit-fixes` (no history rewrite, no force-push):

1. **Tier 1 — Core Repaired Pipeline, Tests, Diagnostics & Verified Outputs (RECOMMENDED MUST-COMMIT):**
   - `metrics_utils.py`, `10_capymoa_streaming.py`, `run_experiments.py`
   - `tests/test_metrics_and_evaluators.py`, `tests/test_phase2b_corrections.py`, `tests/test_sensitivity_study.py`
   - `diagnostics/` (all 10 Python scripts)
   - `outputs/verified_v2/` (all 11 files)
   - `outputs/phase2b/` (all 9 files)
   - `outputs/sensitivity_study/` (all 5 files)
   - `outputs/resource_profiling/` (all 2 files)
2. **Tier 2 — Canonical Markdown Research & Audit Documentation (RECOMMENDED TO COMMIT):**
   - All canonical `.md` reports in `research_documentation/` (including `research_documentation/Repository_Provenance_and_Experiment_Recovery_Audit.md`), excluding duplicate PDF/ZIP bundles.
3. **Tier 3 — Legacy Scripts & Legacy Outputs (OPTIONAL / ARCHIVAL):**
   - Only if full legacy provenance in Git is desired alongside `Legacy_Experiment_Disposition_Register.md`: `run_nn_experiment.py`, `run_nn_pytorch_experiment.py`, `run_pso_optimization.py`, `run_adwin_clock_experiment.py`, `run_window_experiment.py`, and their `outputs/online_streaming_{nn,adwin_clock,window}_*.{json,csv}` + `outputs/authoritative_*` + `outputs/final_results_table.*` + plot PNGs (explicitly annotating `nn_pso_corrected_*` as missing-source/unverified and `adwin_clock`/`window` CSVs as stale pre-migration outputs).
4. **Exclude / Do NOT Commit:**
   - Local overwrites to `outputs/online_streaming_active_learning_results.json` and `outputs/online_streaming_replay_results.json` (recommend `git checkout 8a86578 -- ...` after approval).
   - `research_documentation/Supervisor_Review_Package_7_PDFs.zip`, `research_documentation/Chaithanya_Submission_PDFs/`, `research_documentation/CIC_MALMEM_SUPERVISOR_MEETING/` duplicate PDFs, `CIC_MalMem2022_Online_Streaming_Academic_Report_FINAL.pdf`, `CIC_MalMem2022_Online_Streaming_Final_PDF_Audit.pdf`, `a_clean_infographic_diagram_on_a_white_background.png`, `patch_file.py`, empty `outputs/nn_pso_experiment_plots/`, and all `.gitignore`-ignored files (`*.bak`, `*.bak2`, `hs_err_pid*.log`, `run_notebook.py`, `__pycache__/`).

### 10.3 Proposed Push Workflow (After Approval)
1. Restore the 2 accidentally overwritten historical JSONs from `8a86578` (`outputs/online_streaming_{active_learning,replay}_results.json`).
2. Stage and commit Tier 1 and Tier 2 (plus Tier 3 if approved) onto `research-audit-fixes`.
3. Push `research-audit-fixes` to `origin` (`git push -u origin research-audit-fixes`) and merge cleanly into `main` via PR or fast-forward—preserving commit `8a86578` intact with zero history rewrite.
