# Phase 3 Supervisor Decision Brief

**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Repository:** `CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Date:** 2026-12-18  
**Execution Status:** **`NO-GO / EXECUTION LOCKED — PLANNING ONLY (AWAITING SUPERVISOR SIGN-OFF)`**  
**Locked Reference Plan:** [Phase_3_Experimental_Execution_Plan.md](Phase_3_Experimental_Execution_Plan.md) *(note: canonical locked plan filename in `research_documentation/`; no separate `(4)` revision file exists)*

> [!IMPORTANT]
> **Purpose of This Brief:** Summarize the verified state of the project, proposed Phase 3 experiments, statistical decision criteria, scientific boundaries, and open decisions **D1–D6** so the supervisor can issue explicit sign-off before any Phase 3 scripts are created or executed.

---

## 1. Research Objective and Motivation

- **Proposed Manuscript Scope (Main Study):** Address **RQ1–RQ3** using **CIC-MalMem-2022** exclusively:
  - **RQ1:** Prequential baseline performance, silent abstention behavior, and per-instance computational cost.
  - **RQ2:** Dataset-validity sensitivity (`E1–E5 + S1`) across feature perturbations, 1-dump subsampling, contiguous within-execution grouping, and shared binary hashes.
  - **RQ3:** Abstention-decoupled, equal-label-budget per-record active learning (`Baseline_29` + five cross-regime conditions).
- **Explicitly Deferred Scope:**
  - **RQ4 (Earlier-Category Backward-Transfer / Forgetting Retention):** Deferred unless explicitly approved by the supervisor (`D6` / Scope 1).
  - **P14 BODMAS External Dataset:** Deferred to a separate follow-up study because BODMAS contains static Windows PE executable features with monthly timestamps, whereas CIC-MalMem-2022 contains Windows volatile-memory Volatility 2.6 features without wall-clock timestamps; the two feature spaces must not be merged (`D6` / Scope 2).
  - **Secondary Diagnostics & Excluded Legacy Code:** Bounded reservoir Experience Replay (`K=500`) and ADWIN monitoring (`RegimeShift A/B`, `E4`) are retained strictly as secondary throughput/latency and constructed-shift diagnostics (`Scope 3`). Legacy `run_nn_experiment.py`, `run_nn_pytorch_experiment.py`, `run_pso_optimization.py`, `run_window_experiment.py`, and `run_adwin_clock_experiment.py` are preserved in the repository audit trail but excluded from the Phase 3 plan and manuscript (`Scope 4`).
- **Research Contribution Positioning:**
  - **Central Contribution:** Systematic dataset-validity sensitivity analysis (`E1–E5 + S1`) of strict per-record prequential streaming ensembles on volatile-memory malware features (`RQ1–RQ2`), including diagnosis and resolution of CapyMOA `HoeffdingTree` (`NaiveBayesAdaptive`) Gaussian underflow abstentions.
  - **Complementary Contribution (Pending Phase 3 Validation):** Abstention-decoupled, matched-budget per-record active learning (`RQ3`).
  - *Novelty Framing:* Retain *"Among the studies identified and reviewed…"* without claiming generic priority for malware streaming, continual learning, experience replay, or active learning.

---

## 2. What Has Already Been Completed

1. **Stage 1 Literature Verification:** Audited `24` corpus works across [Stage_1_Literature_Verification_and_Matrix.md](Stage_1_Literature_Verification_and_Matrix.md) and [Supervisor_Research_Direction_Package.md](Supervisor_Research_Direction_Package.md); residual library-access debt (`R3`) spans `5` closed-access papers (`P2, P14, C3, C4, C5`) and `4` AAM/preprint publisher comparisons (`P3, P11, C1, S-A`) targeted alongside Phase 3 writing.
2. **Phase 2 & Phase 2B Prequential Baselines (`RQ1`):** Completed `5`-seed runs (`raw` and `std`) plus `5`-repeat timing measurements on `Baseline_29` (`N = 9,955` test rows from the frozen `58,062`-row dataset split `39,312` train / `8,795` validation / `9,955` test with disjoint cleaned-row indices and disjoint malware `Category`-string family labels across splits — **not** strict cross-split binary-hash independence: **`7` SHA-256 hashes overlap between `train` and `test`**, accounting for `70` test malware observations with `0` shared SHA-256 hashes within `test`; `S1` removes those `70` test rows strictly as a sensitivity check [`ΔMacro-F1 ≤ 0.0006`] and does **not** establish strict binary-hash independence), documenting `HT (NBA)` silent abstentions (`31.06%` `std`, `48.79%` `raw`) and latency differences (`~14.9 µs` single trees vs. `~62.0–102.2 µs` 15-tree ensembles). **Formal multi-seed statistical tests for `RQ1` remain to be executed in Phase 3 (`Protocol 3C`).**
3. **Stage 1B Dataset-Validity Sensitivity Study (`RQ2`):** Executed and independently verified `520` full-stream runs (`165.50 s` total, `0.318 s/run` average; [sensitivity_study_results.json](../outputs/sensitivity_study/sensitivity_study_results.json)) covering `Baseline_29`, `E1–E5`, and `S1`, alongside `18/18` passing unit/integration tests (`tests/`).
4. **Phase 2B Active Learning Diagnostic:** Ran abstention-decoupled `uncertainty_adaptive_margin` (`stream_seed = 42` only, unshuffled order) against `5`-seed `random_matched` (`42..46`) on `Baseline_29` (`raw`), exposing `HT_MajClass` collapse (`0.3587` Macro-F1), `OB-15` early stopping (`62` total queries), and `HT (NBA)` post-warmup skipping (`9,905` skipped abstentions). **Existing Phase 2B results do NOT establish statistically reliable AL superiority.**

---

## 3. Proposed Phase 3 Experiments

All Phase 3 runs reuse canonical frozen inputs (`$HANDOFF_DIR`) and read-only stream constructors from [run_sensitivity_study.py](../diagnostics/run_sensitivity_study.py) and metric invariants from [metrics_utils.py](../metrics_utils.py), executing on Python 3.11 / `capymoa 0.13.0` / OpenJDK 21 with `try ... finally: shutdown_moa_executor(learner)`.

- **Protocol 3A — Multi-Seed AL on `Baseline_29` (`N = 9,955`, `d = 29`):**
  - *Joint Seeding:* Varies stream permutation seed AND learner seed jointly across `s ∈ [42..46]` (`n = 5`) or `[42..51]` (`n = 10`, Decision `D1`), preserving `s = 42` exact parity with Phase 2B.
  - *Budget & Abstention Rules:* Nominal `label_budget` `B` in CapyMOA `ActiveLearningStrategy` and `RandomQueryStrategy` includes `warmup_instances` `W`, so `B_post = max(0, B - W) > 0` (`W = 50` [0.50%], `B ∈ {200, 500}` → `B_post ∈ {150, 450}` [`2.01% / 5.02%`]). `query_on_abstention = False` (`adaptive_threshold` ∈ `[0.005, 0.99]`) ensures `None` predictions skip without consuming label budget.
  - *Comparators:* `uncertainty_adaptive_margin` (`Q_unc <= B` realized queries) vs. primary equal-label-budget comparator `random_matched` (`Q_rand == Q_unc` on identical stream/learner seed; inner masks `R = 1` vs. `R = 5` per `D4`). `warmup_only (W)` (`B_post = 0`) serves solely as an unequal-budget marginal-value reference baseline.
  - *Learners:* Core `ARF-15 (1-core)`, `OB-15 (1-core)`, `HT_MajClass`, optional `LB-15 (1-core)` (`D5`), plus `HT (NBA)` abstention diagnostic (`B = 500, W = 50`).
- **Protocol 3B — Cross-Regime AL Across Five Conditions:** Stratified into two budget-homogeneous execution strata so incompatible nominal budgets are never conflated:
  - **Execution Stratum 3A (`W = 50, B ∈ {200, 500}`, `B_post ∈ {150, 450}`):**
    1. `E2_Excl_all_svcscan` (`d = 25`, `N = 9,955`).
    2. `E3b_1Dump_Random_FullBenign` (`d = 29`, `N = 4,942`, `557` Mal + `4,385` Ben; constructed `11.27%` ratio). *(Optional `B = 100` exploratory only.)*
    3. `E4_Contiguous_Grouped` (`d = 29`, `N = 9,955`), logging 4-block recall/coverage (`Dump 1`, `Dumps 2–10`, `all_malware`, `benign_only`) and post-warmup query allocation across blocks.
  - **Execution Stratum 3B (Single primary approved `D3` `(W_D3, B_D3)` with `B_post > 0`):**
    4. `E3a_1Dump_Random` (`d = 29`, `N = 995`, 1 random dump/malware `run_id` + `438` benign).
    5. `E3a_LengthMatched_10x` (`d = 29`, `N = 1,000`, `56` runs × `10` dumps + `440` benign; 10× repetition control for `E3a`).
- **Protocol 3C — Read-Only Statistical Analysis:** Runs standalone `diagnostics/phase3_statistical_analysis.py` over existing `RQ1` (`fair_comparison_multiseed.json`, `sensitivity_study_results.json`) and new `RQ3` outputs generated by `Protocols 3A` and `3B` **without executing or rerunning any learners** (`< 15 s` combined with verifier and pytest, `< 500 MB` RAM).
- **Total Phase 3 Experimental Compute Envelope (`Protocols 3A + 3B` Learner Execution):** **`455`–`1,820` timed learner runs (~`2.5`–`12.5 min`, `< 2 GB` RAM, 1 CPU core)** at `R = 1` across `Protocol 3A` (`80`/`160` `raw` runs) and `Protocol 3B` (`375`/`750` `raw` runs; doubled under `raw + std`), plus incremental runs/time if `R = 5` (`5` inner random runs per matched stream seed in `Protocol 3A` / `3B` random comparators), `D5 = Yes` (`+33%` runs), or an optional secondary `D3` grid (`+150`/`+300` runs, `+1.0–2.0 min`) are approved.

---

## 4. Statistical Analysis and Decision Criteria

- **Endpoints:** **`Macro-F1` is the sole confirmatory primary endpoint** (`H1a`, `H3a-Primary`, `H3b`). **`Malware Recall`, `Coverage`, and Latency/Throughput are secondary endpoints** reported with descriptive 95% CIs, effect sizes ($d_z$, $g_z$), and unadjusted diagnostic p-values without FWER claims.
- **Paired Tests & Assumptions:** Matched-seed pairing ($\Delta_s$) reports both parametric paired $t$-test and exact paired tests: exact $2^n$ sign-flip permutation (retaining $\Delta_s = 0$) and exact Wilcoxon signed-rank (`zero_method="wilcox"`, dropping exact zeros, using exact $2^{n_{\text{eff}}}$ mid-rank permutation on non-zero ties—never asymptotic fallback). Both exact tests rely on null symmetry / sign-exchangeability (neither is assumption-free for arbitrary mean differences); Shapiro–Wilk serves solely as a limited outlier/skewness check (never proof of normality); nominal 95% Student-$t$ CIs are descriptive only. Friedman/Nemenyi on the `26` correlated Stage 1B cells is excluded from confirmatory inference (exploratory rank summary only).
- **Seed Power Floor:** At `n = 5`, exact two-sided $p_{\min} = 2/32 = 0.0625 > 0.05$ (cannot reach two-sided $\alpha = 0.05$). At `n = 10` (`2^{10} = 1,024` sign flips), $p_{\min} \approx 0.001953$ can clear $\alpha/m$ only when $m \le 25$ (e.g., $\alpha/20 = 0.002500$), and **cannot clear step 1 at $m = 30$ ($\alpha/30 \approx 0.001667$)** even with `10/10` positive differences; significance is never guaranteed.
- **Confirmatory Families & Holm–Bonferroni Counts:**
  - **Family 1 (`RQ1`, `Baseline_29`):** `ARF-15 (1-core)` vs. `{OB-15, LB-15, ARF-15 (4-core), HT_MajClass, HT (NBA)}` (`m = 5` in `raw`, `m = 3` in `std`), adjusted separately per representation.
  - **Family 2 (`RQ3-A`, `Baseline_29` `raw`):** `uncertainty_adaptive_margin` vs. `random_matched` across `{ARF-15, OB-15, HT_MajClass [+ LB-15 if D5]} × {200, 500}` (`m = 6` if `D5=No`; `m = 8` if `D5=Yes`). *Phase 2B single-seed runs excluded.*
  - **Confirmatory Family 3 (`RQ3-B` Five-Regime Robustness, `raw` primary ensembles only):**
    - **`p_holm_global_rq3b` (Primary Confirmatory for Global `RQ3-B`):** Adjusts all within-cell primary `Macro-F1` p-values from Strata `3A` + `3B` collectively (**`m_global = 20`** if `D5=No` [`ARF-15`, `OB-15`]; **`m_global = 30`** if `D5=Yes` [`+ LB-15`]), without implying nominal budget equivalence or pooling observations across regimes.
    - **Supplementary Localized Adjustments:** `p_holm_stratum` (`m_stratum = 12/18` for Stratum `3A`; `8/12` for Stratum `3B`) and `p_holm_family` (`m_family = 3` in `3A`; `2` in `3B`) are reported strictly scoped to their respective stratum or `(learner × B)` block without claiming global `RQ3-B` FWER control.
    - **Strict Global Exclusion Guardrail:** Feature-representation sensitivity (`std` under `D2`), optional secondary `D3` grids, optional `E3b B=100`, single-tree diagnostics (`HT_MajClass`, `HT (NBA)`), `warmup_only` reference checks, and secondary endpoints (`Malware Recall`, `Coverage`) never enter `p_holm_global_rq3b`.
- **Distinction Between Global FWER Control and All-Five-Regime Superiority Decision Rule:**
  1. **Global FWER Control (`p_holm_global_rq3b < 0.05`):** Controls family-wise Type I error across the pre-registered `RQ3-B` contrast family (`m_global = 20` or `30`), validating confirmatory claims only on whichever individual contrasts reject `p_holm_global_rq3b < 0.05`.
  2. **Overarching All-Five-Regime Superiority Rule:** Claiming uncertainty AL superiority across **all five regimes** requires **every** pre-registered primary within-cell `Macro-F1` contrast in the global `RQ3-B` family (`m_global = 20` or `30`) to simultaneously: (i) show a **positive observed paired difference** (`uncertainty − random_matched > 0`) and (ii) meet **`p_holm_global_rq3b < 0.05`**. If only a subset satisfies both criteria, conclusions must be restricted strictly to the supported contrasts/regimes; partial rejections must **never** be described as superiority across all five regimes.

---

## 5. Scope Boundaries and Limitations

Phase 3 analysis and manuscript text remain bound by all nine scientific safeguards (`§1.2`) and generalizability limits (`§6.1`, `§10`):

1. **No Authentic Chronological Drift:** CIC-MalMem-2022 lacks inter-execution wall-clock timestamps; stream ordering is constructed/synthetic.
2. **`E4` Within-Execution Progression Only:** `E4_Contiguous_Grouped` captures within-execution dump order (`-1.raw`..`-10.raw`) for malware runs, not real-world temporal evolution; benign rows (`Filename == "Benign"`) lack session IDs (`benign_execution_ids_available = False`) and are interleaved across 558 inter-block slots.
3. **`E3a` vs. `E3a_LengthMatched_10x`:** Distinct conditions (`N = 995` vs. `1,000`); in shuffled `E3a_LengthMatched_10x`, `first_malware_obs` denotes *first-seen encounter*, not Dump 1.
4. **Constructed `E3b` Class Ratio:** `11.27%` malware ratio (`557 / 4,942`) is constructed and not real-world malware prevalence.
5. **`E5b` Marginal Sampling Limitation:** Independently samples the 4 `svcscan.*` columns from their training 1D marginals, breaking joint cross-feature correlations.
6. **`S1` Shared-Hash Limitation:** Removing `70` test rows from `7` train–test shared SHA-256 hashes (`ΔMacro-F1 ≤ 0.0006`) quantifies sensitivity rather than proving strict binary-hash independence across splits.
7. **Experience Replay Scope:** Without deferred `RQ4` backward-transfer experiments, Replay cannot be claimed to prevent catastrophic forgetting; findings remain restricted to throughput overhead (`-10.0%` to `-17.6%`) and constructed shifts.
8. **Single Frozen Split & Current AL Status:** All `n = 5` / `n = 10` seeds resample/permute the single frozen `test_indices` split (`N = 9,955`), limiting inference to stream-order and learner stochasticity on this split; existing Phase 2B single-seed AL does not establish AL superiority.
9. **Operational & Literature Risks (`R1–R3`):** Learner AL pathologies (`HT_MajClass` collapse, `OB-15` early stopping, `HT (NBA)` abstentions) must be logged faithfully without post-hoc threshold tuning; `shutdown_moa_executor(learner)` is mandatory; `5` closed-access PDFs and `4` AAM/preprint publisher checks remain to be retrieved alongside writing.

---

## 6. Decisions Requiring Supervisor Approval (D1–D6)

| ID | Decision & Options Defined in Plan | Methodological Consequence | Plan's Documented Default |
|---|---|---|---|
| **D1** | **Seed Count (`Protocol 3A + 3B`)**<br>• `n = 5` (`[42..46]`)<br>• `n = 10` (`[42..51]`, nested superset of `[42..46]`) | `n = 5` matches Phase 2B/Stage 1B but hits a hard two-sided non-parametric floor $p_{\min} = 0.0625 > 0.05$ (cannot reject any Holm step). `n = 10` (`+~3 min`) achieves $p_{\min} \approx 0.001953$, enabling Holm step-1 rejection when $m \le 25$, while retaining `[42..46]` continuity. Both test stream-order/learner stability on one frozen split. | Plan lists **`n = 10` (`[42..51]`)** as recommended default. |
| **D2** | **Feature Representation (`Phase 3 AL`)**<br>• Gate options: `raw only` vs. `raw + std`<br>• *(Trade-off text also notes `raw` primary + `std` on `Protocol 3A` + `E2`)* | Phase 2B used `raw` only; Stage 1B tested both `std` and `raw`. Adding `std` (`frozen_scaler` / `scaler_e2`) doubles runtime (`+3 min` at `n = 5`; `+6 min` at `n = 10`). Only `raw` enters Families `2` and `p_holm_global_rq3b`; `std`, if approved, runs in a separate non-confirmatory sensitivity family. | Plan trade-off text suggests `raw` primary + `std` on `Protocol 3A` + `E2`, or full `raw + std`; `§11` gate lists **`[ ] raw only / [ ] raw + std`** with no pre-checked default. |
| **D3** | **Single Primary Grid for Stratum 3B (`E3a` / `E3a_LengthMatched_10x`)**<br>• `D3-A1`: `W=10 [1.01%], B ∈ {25, 50}` (`B_post ∈ {15, 40}`, `2.51% / 5.03%`)<br>• `D3-A2`: `W=20 [2.01%], B ∈ {50, 100}` (`B_post ∈ {30, 80}`, `5.03% / 10.05%`)<br>• `D3-B`: `W=50 [5.03%], B ∈ {100, 200}` (`B_post ∈ {50, 150}`, `10.05% / 20.10%`) | CapyMOA `label_budget` includes `W`, so `B_post > 0` is mandatory. Supervisor selects **one primary grid** contributing `8` (`D5=No`) or `12` (`D5=Yes`) tests to `p_holm_global_rq3b`. Any optional second `D3` grid runs as exploratory only (`+150` [`n=5`] / `+300` [`n=10`] runs, `+1–2 min`) and never enters `p_holm_global_rq3b`. | `§11` gate marks **`D3-A1`** as `(Rec.)` (`§10` text lists `D3-A1` or `D3-A2`). |
| **D4** | **Matched Random Inner Sub-Seeds per Stream Seed `s`**<br>• `R = 1` (`query_seed = s`)<br>• `R = 5` (5 inner masks averaged per stream seed `s`) | `R = 1` pairs one uncertainty run against one random mask; `R = 5` evaluates and averages 5 `RandomQueryStrategy` masks (`13` vs. `5` runs per seed in `Protocol 3A`) on the same stream seed `s` before pairing, stabilizing random-baseline variance without pseudoreplication *(canonical `§9` runtime table estimates `R = 1`; `§4` footnote `*` still states `N_pairs = 5`, which becomes `10` pairs under `n = 10`)*. | Plan lists **`R = 5`** as recommended default. |
| **D5** | **Include `LB-15 (1-core)` in Primary Confirmatory AL (`RQ3`)?**<br>• `No` (`m_global_rq3b = 20`)<br>• `Yes` (`m_global_rq3b = 30`) | Aligns learners with `RQ1` (`LB-15`) at `+33%` runtime, raising Family 2 `m: 6→8`, Stratum 3A `m_stratum: 12→18`, Stratum 3B `m_stratum: 8→12`, and primary **`m_global_rq3b: 20→30`**. Critically, under `D5 = Yes`, `n = 10` exact two-sided $p_{\min} \approx 0.001953$ **cannot clear even step 1** of `p_holm_global_rq3b` ($\alpha/30 \approx 0.001667$), whereas `D5 = No` ($\alpha/20 = 0.002500$) keeps global `H3b` non-parametric rejection achievable (`§10` also notes `LB-15` could run solely as an external descriptive diagnostic outside `p_holm_global_rq3b`). | Plan lists **`D5 = No` (`m_global_rq3b = 20`)** as recommended default. |
| **D6** | **Manuscript Scope Gate (`Scope 1–4`)**<br>• Scope 1 (`RQ1–RQ3` only; `RQ4` deferred): `[ ] Approve / [ ] Include RQ4`<br>• Scope 2 (`CIC-MalMem-2022` solely; `BODMAS` deferred): `[ ] Approve / [ ] Add BODMAS track`<br>• Scope 3 (`Replay & ADWIN` secondary latency/shift diagnostics): `[ ] Approve`<br>• Scope 4 (`Legacy NN/PSO` excluded from manuscript, kept in repo): `[ ] Approve` | Expanding scope to include `RQ4` or `BODMAS` requires new benchmark/forgetting protocols outside the current `Phase 3` plan before execution can proceed. Keeping Scope `1–4` confines Phase 3 execution strictly to `Protocol 3A + 3B + 3C` on `CIC-MalMem-2022`. | **No pre-selected default** — explicit Scope Gate (`§11`) awaiting supervisor confirmation. |

---

## 7. What Will Happen After Approval

Once written supervisor approval fixes Scope `1–4` and `D1–D5` (unlocking the execution gate):

1. **Create Only the Four Planned Phase 3 Files:** `diagnostics/phase3_active_learning_multiseed.py`, `diagnostics/phase3_statistical_analysis.py`, `diagnostics/verify_phase3_outputs.py`, and `tests/test_phase3_active_learning.py` (all existing scripts, frozen splits, `outputs/verified_v2/`, `outputs/phase2b/`, `outputs/sensitivity_study/`, and historical `outputs/` remain untouched).
2. **Pre-Flight Integrity & Test Gate:** Snapshot pre-run SHA-256 hashes of all protected inputs and references, then run the existing `18` tests plus `tests/test_phase3_active_learning.py` (smoke run + conservation assertions; `0` skips allowed).
3. **Execute Approved `Protocol 3A`, `3B`, and `3C`:** Save all new results strictly under `outputs/phase3/` (`phase3_al_baseline_multiseed.{json,csv}`, `phase3_al_cross_regime.{json,csv}`, `phase3_e4_query_blocks.csv`, `phase3_statistical_tests.{json,csv}`).
4. **Independent Verification & Final Report:** Run `diagnostics/verify_phase3_outputs.py` (`s = 42` Phase 2B exact parity `<1e-12`, full CSV↔JSON reconciliation, zero `NaN`/`Inf`, conservation checks, post-run SHA-256 parity → `phase3_independent_verification_report.json`) and produce `research_documentation/Phase_3_Results_and_Statistical_Report.md`.

---

## Approval Checklist

| Decision | Supervisor’s selection | Approved / Pending | Comments |
|---|---|---|---|
| **D1** (Seed count: `n=5` vs `n=10`) | | Pending | |
| **D2** (AL features: `raw only` vs `raw + std` [or subset]) | | Pending | |
| **D3** (Single primary Stratum 3B grid: `D3-A1` / `D3-A2` / `D3-B`) | | Pending | |
| **D4** (Matched random inner masks: `R=1` vs `R=5`) | | Pending | |
| **D5** (Include `LB-15` in primary `RQ3-B`: `No [m=20]` vs `Yes [m=30]`) | | Pending | |
| **D6** (Manuscript Scope 1–4: `RQ1–3` / `CIC-MalMem-2022` / Secondary Replay+ADWIN / Exclude NN+PSO) | | Pending | |
