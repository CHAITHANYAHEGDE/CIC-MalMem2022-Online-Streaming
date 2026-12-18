# Computational Resource & Memory Profiling Report (Python RSS, JVM Heap & CPU)

**Project:** Continuous Online Streaming and Incremental Learning for Volatile Memory Malware Detection using CIC-MalMem-2022  
**Author:** Chaithanya R Hegde  
**Repository:** `/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming` (`research-audit-fixes` branch)  
**Profiling Date:** 2026-12-18  
**Profiling Script:** `diagnostics/profile_computational_resources.py`  
**Saved Outputs:** [resource_profiling_summary.csv](../outputs/resource_profiling/resource_profiling_summary.csv), [resource_profiling_results.json](../outputs/resource_profiling/resource_profiling_results.json)

---

## 1. Environment & Hardware Specifications

Verified directly from `outputs/resource_profiling/resource_profiling_results.json` (`metadata`):

| Component | Measured Value |
|---|---|
| **CPU / Architecture** | `Apple M3` (`arm64`), `8` logical cores (`available_processors_jvm = 8`) |
| **System RAM** | `16.0 GiB` (`17,179,869,184` bytes) |
| **Operating System** | `macOS-26.6.2-arm64-arm-64bit` (`Darwin`) |
| **Python Runtime** | `Python 3.11.15` (`psutil 7.2.2`, `numpy 2.4.6`, `pandas 2.3.3`) |
| **Stream Mining Framework** | `CapyMOA 0.13.0` (`jpype 1.7.1`) |
| **Embedded JVM** | `OpenJDK 64-Bit Server VM 21.0.11+10-LTS` (`Java 21.0.11`) |
| **Stream Configuration** | Frozen `test_indices (2).npy` (`N = 9,955`, raw `29` features, `seed = 42`), strict `predict -> evaluate -> train` |
| **Isolation Protocol** | `7` learners × `3` fresh isolated subprocesses (`21` total trials), each with explicit `shutdown_moa_executor(learner)` |

---

## 2. Staged Python vs. Embedded JVM Memory & Compute Measurements

Because JPype embeds OpenJDK inside the Python OS process, each subprocess captures three explicit boundaries: **Stage 0 (`Pre-JVM`)** after loading Pandas/NumPy (`~216 MiB` RSS; `115.63–115.67 MiB` Python `tracemalloc` peak), **Stage 1 (`Post-JVM`)** after starting OpenJDK and `NumpyStream` (`+317.8` to `+332.9 MiB` fixed JVM startup RSS), and **Stage 2 (`Learner + Stream Run`)** after resetting `MemoryPoolMXBean` peak counters and sampling RSS at `10 ms` alongside `resource.getrusage(RUSAGE_SELF).ru_maxrss`:

| Learner Config (`3` isolated runs each) | Forced Acc / Macro-F1 *(Parity Check)* | Process Peak RSS Median `[Min, Max]` (`MiB`) | Pre-JVM Base RSS (`MiB`) | JVM Init Delta (`MiB`) | Learner Run RSS Delta (`MiB`) | Python `tracemalloc` Peak (`MiB`) | JVM Heap Peak Pools (`MiB`) | JVM Non-Heap Peak (`MiB`) | Cold-Subprocess Elapsed (`s`) / Thru (`inst/s`) | Process CPU Total (`s`) / Util (`%`) |
|---|---|---|---|---|---|---|---|---|---|---|
| **`HoeffdingTree` (`NBA`, seed=0)** | `0.474736` / `0.322413` (`5,202` abst) | **`565.02`** `[549.52, 573.66]` | `215.97` | `+332.80` | `+11.95` | `115.67` | **`40.75`** (`56.0` comm.) | `12.39` | `0.4104 s` / `24,257.3` | `0.8141 s` / `176.7%` |
| **`HoeffdingTree_MajorityClass` (seed=0)** | `0.937519` / `0.935424` (`1` abst) | **`553.95`** `[550.55, 564.05]` | `215.69` | `+332.91` | `+9.42` | `115.67` | **`28.90`** (`40.0` comm.) | `12.28` | `0.4953 s` / `20,099.4` | `0.8048 s` / `172.5%` |
| **`AdaptiveRandomForest_10_1core` (seed=42)** | `0.996082` / `0.996024` (`6` abst) | **`596.91`** `[594.58, 609.72]` | `215.97` | `+317.83` | `+75.98` | `115.63` | **`90.46`** (`96.0` comm.) | `13.77` | `1.3510 s` / `7,368.5` | `2.4865 s` / `184.0%` |
| **`AdaptiveRandomForest_15_1core` (seed=42)** | `0.996082` / `0.996024` (`9` abst) | **`602.19`** `[601.44, 602.22]` | `215.94` | `+325.67` | `+60.61` | `115.63` | **`78.71`** (`80.0` comm.) | `13.84` | `1.7329 s` / `5,744.8` | `3.1967 s` / `187.1%` |
| **`AdaptiveRandomForest_15_4core` (seed=42)** | `0.996082` / `0.996024` (`9` abst) | **`603.28`** `[596.09, 662.30]` | `216.50` | `+324.19` | `+62.31` | `115.63` | **`78.93`** (`80.0` comm.) | `14.38` | `1.7523 s` / `5,681.2` | `4.1521 s` / **`230.7%`** |
| **`OnlineBagging_15_1core` (seed=42)** | `0.995279` / `0.995209` (`12` abst) | **`609.00`** `[603.44, 648.45]` | `216.05` | `+330.31` | `+62.73` | `115.63` | **`78.48`** (`84.0` comm.) | `13.18` | `1.2301 s` / `8,092.9` | `2.3364 s` / `189.9%` |
| **`LeveragingBagging_15_1core` (seed=42)** | `0.995982` / `0.995923` (`12` abst) | **`602.06`** `[601.95, 614.72]` | `215.98` | `+324.59` | `+61.52` | `115.63` | **`78.80`** (`80.0` comm.) | `13.50` | `1.4447 s` / `6,890.8` | `2.7508 s` / `181.1%` |

---

## 3. Key Findings & Steady-State Cross-Check

1. **Fixed Runtime Overhead Dominates Peak RSS; Model State Is Compact:** Starting the embedded HotSpot JVM (`+318` to `+333 MiB`) plus Python/Pandas/NumPy (`~216 MiB`) accounts for ~`90%` (`~534–549 MiB`) of total process footprint. Actual incremental runtime RAM across `9,955` volatile-memory records adds only **`+9.4` to `+12.0 MiB` (`29–41 MiB` JVM heap peak)** for single Hoeffding Trees and **`+60.6` to `+76.0 MiB` (`78–90 MiB` JVM heap peak)** for `10–15`-tree adaptive ensembles (`< 0.67 GiB` worst-case Peak RSS overall vs. `16 GiB` host RAM).
2. **`ARF-15` `1`-Core vs. `4`-Core Memory & CPU Trade-Off:** Median Peak RSS is nearly identical (`602.19 MiB` vs. `603.28 MiB`, with `r3` reaching `662.30 MiB` during parallel pool allocation), while **effective CPU utilization increases from `187.1%` (`3.20 s` CPU time) to `230.7%` (`4.15 s` CPU time)** due to MOA's `4`-worker `ThreadPoolExecutor`, without accelerating throughput (`5,681.2` vs. `5,744.8 inst/s`). This matches Phase 2B's steady-state JIT-warmed finding (`9,790.0` vs. `11,376.9 inst/s`, `outputs/phase2b/performance_benchmark.csv`): on `29` features, multi-core thread synchronization overhead outweighs parallel split evaluation.
3. **Cold-JVM vs. Steady-State Throughput:** Isolated subprocesses measure **cold-JVM JIT startup** (`5,681–24,257 inst/s`), whereas discarding `500`-instance warm-up passes in `outputs/phase2b/performance_benchmark.csv` measures **JIT-warmed steady state** (`9,790–67,156 inst/s`). Accuracy and Macro-F1 across all `21` subprocess runs match Phase 2 (`consolidated_verified_results.json`) identically.

---

## 4. Explicit Measurement Limitations

1. **In-Process Combined OS RSS:** Because `jpype` loads HotSpot inside the Python PID, OS `ru_maxrss` and `psutil.Process().memory_info().rss` sum Python native buffers, CPython heap, and JVM Heap + Non-Heap + thread stacks together; they are separated analytically via Stage 0/1 deltas, `tracemalloc` (CPython heap only), and Java `MemoryPoolMXBean`.
2. **GC Timing & Pool Variance:** Java G1GC collection timing shifts committed heap allocations slightly between runs (e.g., `ARF_10_1core` `r1` peaked at `110.89 MiB` heap before GC while `r2` peaked at `74.16 MiB`; `ARF_15_4core` `r3` reached `662.30 MiB` RSS vs. `596–603 MiB` in `r1–r2`). Using `3` isolated repeats with median + `[min, max]` exposes this spread transparently.
3. **Concurrent JVM Threads Inflate `1`-Core CPU %:** Even `number_of_jobs = 1` learners show `~172–190%` process CPU during short `<1.8 s` runs because HotSpot runs parallel G1GC and C1/C2 JIT compiler threads alongside the main Python/MOA thread.
4. **No Phase 3 Runs Profiled:** Active Learning (`Protocol 3A/3B`) remains locked pending supervisor decisions `D1–D6`.
