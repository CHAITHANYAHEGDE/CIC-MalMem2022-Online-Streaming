# Phase 2 Verification Report — CIC-MalMem-2022 Online Streaming Pipeline

- **Generated (UTC):** 2026-12-17 10:02:25 UTC
- **Git Branch / Commit:** `research-audit-fixes` @ `8a86578d8bc993d60cb1225834673912f73649c3`
- **Environment:** Python `3.11.15`, CapyMOA `0.13.0`, NumPy `2.4.6`, Pandas `2.3.3`, scikit-learn `1.9.0`, Java (`openjdk version "21.0.11" 2026-04-21 LTS | OpenJDK Runtime Environment Temurin-21.0.11+10 (build 21.0.11+10-LTS) | OpenJDK 64-Bit Server VM Temurin-21.0.11+10 (build 21.0.11+10-LTS, mixed mode, sharing)`)
- **Stream:** Frozen `9,955`-instance test partition (`4,385` Benign / `5,570` Malware), `29` authoritative features, fixed randomized order (`seed=42`, non-chronological).

## 1. Evaluation & Abstention Convention

- **Strict Prequential Order:** Every run enforces `predict(x_t) -> evaluate(y_pred_raw, y_t) -> train(x_t, y_t)`.
- **No Synthetic Label Fabrication:** Raw `None` predictions emitted by CapyMOA (`predict_proba` vote sum `<= 1e-2`, `0`, `NaN`, or `Inf`) are retained unmodified. Synthetic forced labels are never presented as actual model predictions.
- **Dual Reporting:**
  1. **Forced-Decision Metrics (Primary):** Abstentions count as incorrect against the model (`fp_fd = fp_raw + abst_benign`, `fn_fd = fn_raw + abst_malware`), guaranteeing `TP + FN = 5,570` (Malware), `TN + FP = 4,385` (Benign), and `TN + FP + FN + TP = 9,955`.
  2. **Coverage & Covered-Only Metrics (Auxiliary):** `coverage = predicted_instances / 9955` and `abstention_rate = abstention_count / 9955` are reported alongside accuracy and Macro-F1 over non-abstaining predictions only.
- **Timing Boundary:** Wall-clock `time.perf_counter()` over the per-instance loop (`next_instance + predict + evaluate [+ replay/adwin/AL] + train`); excludes dataset loading, learner initialization, and JSON serialization.

## 2. Verified Primary Experimental Results (`9,955` Instances)

| Suite | Learner | Accuracy | Mal P / R / F1 | Ben P / R / F1 | Macro-F1 | Coverage (Abst.) | Covered Macro-F1 | Forced CM `[[TN,FP],[FN,TP]]` | Throughput (inst/s) | Extra |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| baseline | HoeffdingTree | 47.47% | 0.5187 / 0.8479 / 0.6437 | 0.0035 / 0.0007 / 0.0011 | 0.3224 | 47.74% (5202) | 0.5895 | `[[3,4382],[847,4723]]` | 29,412 | — |
| baseline | AdaptiveRandomForest | 99.61% | 0.9950 / 0.9980 / 0.9965 | 0.9975 / 0.9936 / 0.9955 | 0.9960 | 99.94% (6) | 0.9966 | `[[4357,28],[11,5559]]` | 12,197 | — |
| baseline | OnlineBagging | 99.53% | 0.9941 / 0.9975 / 0.9958 | 0.9968 / 0.9925 / 0.9946 | 0.9952 | 99.88% (12) | 0.9964 | `[[4352,33],[14,5556]]` | 16,151 | — |
| baseline | HoeffdingTree_MajorityClass | 93.75% | 0.9005 / 0.9987 / 0.9471 | 0.9981 / 0.8597 / 0.9238 | 0.9354 | 99.99% (1) | 0.9355 | `[[3770,615],[7,5563]]` | 55,146 | — |
| replay | HoeffdingTree | 49.59% | 0.5296 / 0.8858 / 0.6629 | 0.0047 / 0.0007 / 0.0012 | 0.3320 | 49.80% (4997) | 0.6100 | `[[3,4382],[636,4934]]` | 60,262 | updates=995 (4975 inst) |
| replay | AdaptiveRandomForest | 99.72% | 0.9961 / 0.9989 / 0.9975 | 0.9986 / 0.9950 / 0.9968 | 0.9971 | 99.98% (2) | 0.9973 | `[[4363,22],[6,5564]]` | 13,613 | updates=995 (4975 inst) |
| replay | OnlineBagging | 99.53% | 0.9939 / 0.9977 / 0.9958 | 0.9970 / 0.9922 / 0.9946 | 0.9952 | 99.91% (9) | 0.9961 | `[[4351,34],[13,5557]]` | 15,090 | updates=995 (4975 inst) |
| replay | HoeffdingTree_MajorityClass | 95.79% | 0.9312 / 0.9986 / 0.9637 | 0.9980 / 0.9063 / 0.9499 | 0.9568 | 99.99% (1) | 0.9569 | `[[3974,411],[8,5562]]` | 62,125 | updates=995 (4975 inst) |
| drift | HoeffdingTree | 47.47% | 0.5187 / 0.8479 / 0.6437 | 0.0035 / 0.0007 / 0.0011 | 0.3224 | 47.74% (5202) | 0.5895 | `[[3,4382],[847,4723]]` | 43,784 | drifts=1 @ [127] |
| drift | AdaptiveRandomForest | 99.61% | 0.9950 / 0.9980 / 0.9965 | 0.9975 / 0.9936 / 0.9955 | 0.9960 | 99.94% (6) | 0.9966 | `[[4357,28],[11,5559]]` | 15,220 | drifts=0 @ [] |
| drift | OnlineBagging | 99.53% | 0.9941 / 0.9975 / 0.9958 | 0.9968 / 0.9925 / 0.9946 | 0.9952 | 99.88% (12) | 0.9964 | `[[4352,33],[14,5556]]` | 16,505 | drifts=0 @ [] |
| drift | HoeffdingTree_MajorityClass | 93.75% | 0.9005 / 0.9987 / 0.9471 | 0.9981 / 0.8597 / 0.9238 | 0.9354 | 99.99% (1) | 0.9355 | `[[3770,615],[7,5563]]` | 49,450 | drifts=0 @ [] |
| active_learning | HoeffdingTree | 85.85% | 0.8859 / 0.8575 / 0.8715 | 0.8260 / 0.8597 / 0.8426 | 0.8570 | 86.21% (1373) | 0.9957 | `[[3770,615],[794,4776]]` | 59,677 | queries=1400 (14.06%) |
| active_learning | AdaptiveRandomForest | 99.03% | 0.9851 / 0.9977 / 0.9913 | 0.9970 / 0.9808 / 0.9888 | 0.9901 | 99.95% (5) | 0.9906 | `[[4301,84],[13,5557]]` | 30,164 | queries=108 (1.08%) |
| active_learning | OnlineBagging | 98.98% | 0.9846 / 0.9973 / 0.9909 | 0.9965 / 0.9802 / 0.9883 | 0.9896 | 99.86% (14) | 0.9910 | `[[4298,87],[15,5555]]` | 21,859 | queries=119 (1.20%) |
| active_learning | HoeffdingTree_MajorityClass | 93.75% | 0.9005 / 0.9987 / 0.9471 | 0.9981 / 0.8597 / 0.9238 | 0.9354 | 99.99% (1) | 0.9355 | `[[3770,615],[7,5563]]` | 54,456 | queries=1400 (14.06%) |
| parallel_ensembles | LeveragingBagging | 99.60% | 0.9952 / 0.9977 / 0.9964 | 0.9970 / 0.9938 / 0.9954 | 0.9959 | 99.88% (12) | 0.9971 | `[[4358,27],[13,5557]]` | 13,073 | — |
| parallel_ensembles | AdaptiveRandomForest (4-core) | 99.61% | 0.9946 / 0.9984 / 0.9965 | 0.9979 / 0.9932 / 0.9955 | 0.9960 | 99.91% (9) | 0.9969 | `[[4355,30],[9,5561]]` | 10,455 | — |

## 3. Discrepancies Against Historical `outputs/` Files

| Suite | Learner | Legacy Acc -> Verified Acc | Legacy P/R/F1 -> Verified Mal P/R/F1 | Cause of Discrepancy |
|---|---|---:|---:|---|
| baseline | HoeffdingTree | 47.47% -> 47.47% | *(absent in legacy JSON)* -> 0.5187 / 0.8479 / 0.6437 | Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely |
| baseline | AdaptiveRandomForest | 99.61% -> 99.61% | *(absent in legacy JSON)* -> 0.9950 / 0.9980 / 0.9965 | Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely |
| baseline | OnlineBagging | 99.53% -> 99.53% | *(absent in legacy JSON)* -> 0.9941 / 0.9975 / 0.9958 | Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely |
| replay | HoeffdingTree | 49.59% -> 49.59% | 0.9958 / 0.4968 / 0.6629 -> 0.5296 / 0.8858 / 0.6629 | Legacy `else: fn += 1` misclassified Benign `None` abstentions as Malware FN (`TP+FN > 5,570`) |
| replay | AdaptiveRandomForest | 99.72% -> 99.72% | 0.9961 / 0.9989 / 0.9975 -> 0.9961 / 0.9989 / 0.9975 | Legacy `else: fn += 1` misclassified 2-10 Benign `None` abstentions as Malware FN |
| replay | OnlineBagging | 99.53% -> 99.53% | 0.9943 / 0.9973 / 0.9958 -> 0.9939 / 0.9977 / 0.9958 | Legacy `else: fn += 1` misclassified 2-10 Benign `None` abstentions as Malware FN |
| drift | HoeffdingTree | 47.47% -> 47.47% | *(absent in legacy JSON)* -> 0.5187 / 0.8479 / 0.6437 | Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely |
| drift | AdaptiveRandomForest | 99.61% -> 99.61% | *(absent in legacy JSON)* -> 0.9950 / 0.9980 / 0.9965 | Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely |
| drift | OnlineBagging | 99.53% -> 99.53% | *(absent in legacy JSON)* -> 0.9941 / 0.9975 / 0.9958 | Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely |
| active_learning | HoeffdingTree | 85.85% -> 85.85% | 0.9938 / 0.7760 / 0.8715 -> 0.8859 / 0.8575 / 0.8715 | Legacy `else: fn += 1` misclassified Benign `None` abstentions as Malware FN (`TP+FN > 5,570`) |
| active_learning | AdaptiveRandomForest | 99.03% -> 99.03% | 0.9851 / 0.9977 / 0.9913 -> 0.9851 / 0.9977 / 0.9913 | Legacy `else: fn += 1` misclassified 2-10 Benign `None` abstentions as Malware FN |
| active_learning | OnlineBagging | 98.98% -> 98.98% | 0.9846 / 0.9973 / 0.9909 -> 0.9846 / 0.9973 / 0.9909 | Legacy `else: fn += 1` misclassified 2-10 Benign `None` abstentions as Malware FN |
| parallel_ensembles | LeveragingBagging | 99.60% -> 99.60% | *(absent in legacy JSON)* -> 0.9952 / 0.9977 / 0.9964 | Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely |
| parallel_ensembles | AdaptiveRandomForest (4-core) | 99.61% -> 99.61% | *(absent in legacy JSON)* -> 0.9946 / 0.9984 / 0.9965 | Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely |

## 4. Scientific Limitations & Scope Boundaries

1. **Non-Chronological Stream:** The `9,955`-instance stream is a fixed randomized permutation (`seed=42`) without timestamps; ADWIN detections reflect internal learner error shifts (e.g., HoeffdingTree cold-start / underflow instability), **not** real-world chronological malware concept drift.
2. **Single-Seed Descriptive Evaluation:** Results reflect a single seed (`42`) on one held-out partition; no statistical significance tests or multi-seed confidence intervals are claimed here.
3. **Unequal Baseline Ensemble Sizes Preserved:** `AdaptiveRandomForest` (`10` trees) and `OnlineBagging` (`15` trees) retain their exact original Phase-1/legacy configurations to avoid silent parameter drift.
4. **Excluded Suites:** Neural-network (`run_nn_*.py`), PSO (`run_pso_optimization.py`), window-size/mintClock sweeps, family-regime drift simulations, and multi-seed validation are intentionally excluded from Phase 2.

## 5. Reproducibility Provenance

- **Unit Tests:** `/opt/homebrew/bin/python3.11 -m pytest /Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/tests/test_metrics_and_evaluators.py -v --rootdir=/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming -p no:cacheprovider`
- **Full Primary Run:** `HANDOFF_DIR="/Users/chaithanyahegde/Downloads/Final offline cicmalmem" /opt/homebrew/bin/python3.11 /Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py --experiment all --output-dir /Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/verified_v2`
- **Manifest & Tables:** [reproducibility_manifest.json](./reproducibility_manifest.json), [consolidated_verified_results.csv](./consolidated_verified_results.csv), [consolidated_verified_results.json](./consolidated_verified_results.json).
