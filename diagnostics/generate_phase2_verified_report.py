"""
Phase 2 Consolidated Results, Reproducibility Manifest, and Verification Report Generator
CIC-MalMem-2022 Online Streaming Pipeline

Reads strictly from outputs/verified_v2/ and legacy outputs/ (read-only), validates
every confusion-matrix and coverage invariant, computes dataset/output hashes,
and writes:
  - outputs/verified_v2/consolidated_verified_results.json
  - outputs/verified_v2/consolidated_verified_results.csv
  - outputs/verified_v2/reproducibility_manifest.json
  - outputs/verified_v2/phase2_verification_report.md
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone

import capymoa
import numpy as np
import pandas as pd
import sklearn

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import config
os.environ["JAVA_HOME"] = config.JAVA_HOME

LEGACY_DIR = os.path.join(REPO_DIR, "outputs")
VERIFIED_DIR = os.path.join(LEGACY_DIR, "verified_v2")

SUITE_FILES = [
    ("baseline", "online_streaming_results.json"),
    ("replay", "online_streaming_replay_results.json"),
    ("drift", "online_streaming_drift_results.json"),
    ("active_learning", "online_streaming_active_learning_results.json"),
    ("parallel_ensembles", "online_streaming_parallel_ensembles_results.json"),
]


def _file_hashes(path: str) -> dict:
    sha256 = hashlib.sha256()
    md5 = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)
            md5.update(chunk)
    return {
        "path": path,
        "size_bytes": os.path.getsize(path),
        "sha256": sha256.hexdigest(),
        "md5": md5.hexdigest(),
    }


def _run_cmd(cmd: list[str]) -> str:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        out = (res.stdout or res.stderr or "").strip()
        return out
    except Exception as exc:
        return f"unavailable ({exc})"


def _build_consolidated_rows() -> tuple[list[dict], dict]:
    rows: list[dict] = []
    suite_data: dict[str, dict] = {}

    for suite, fname in SUITE_FILES:
        fpath = os.path.join(VERIFIED_DIR, fname)
        with open(fpath, "r") as f:
            data = json.load(f)
        suite_data[suite] = data

        for learner_name, m in data.items():
            cm_fd = m["confusion_matrix"]
            raw23 = m["raw_outcome_matrix_2x3"]
            cov = m["covered_only_metrics"]
            abst_cls = m["abstentions_by_true_class"]

            n_eval = m["evaluated_instances"]
            n_pred = m["predicted_instances"]
            n_abst = m["abstention_count"]
            n_mal = m["actual_malware_count"]
            n_ben = m["actual_benign_count"]

            # Strict invariant checks on every consolidated row
            assert n_pred + n_abst == n_eval
            assert cm_fd["tp"] + cm_fd["fn"] == n_mal
            assert cm_fd["tn"] + cm_fd["fp"] == n_ben
            assert cm_fd["tp"] + cm_fd["fp"] + cm_fd["tn"] + cm_fd["fn"] == n_eval
            assert raw23["malware"]["pred_malware"] + raw23["malware"]["pred_benign"] + raw23["malware"]["abstained"] == n_mal
            assert raw23["benign"]["pred_benign"] + raw23["benign"]["pred_malware"] + raw23["benign"]["abstained"] == n_ben

            cfg = m.get("configuration", {})
            row = {
                "experiment_suite": suite,
                "learner": learner_name,
                "configuration": json.dumps(cfg, sort_keys=True),
                "random_seed": cfg.get("random_seed", m.get("stream_metadata", {}).get("stream_seed", 42)),
                "stream_seed": m.get("stream_metadata", {}).get("stream_seed", 42),
                "evaluated_instances": n_eval,
                "predicted_instances": n_pred,
                "coverage": m["coverage"],
                "abstention_count": n_abst,
                "abstention_rate": m["abstention_rate"],
                "abst_benign": abst_cls["benign"],
                "abst_malware": abst_cls["malware"],
                "accuracy": m["accuracy"],
                "malware_precision": m["malware_precision"],
                "malware_recall": m["malware_recall"],
                "malware_f1": m["malware_f1"],
                "benign_precision": m["benign_precision"],
                "benign_recall": m["benign_recall"],
                "benign_f1": m["benign_f1"],
                "macro_precision": m["macro_precision"],
                "macro_recall": m["macro_recall"],
                "macro_f1": m["macro_f1"],
                "covered_accuracy": cov["accuracy"],
                "covered_macro_f1": cov["macro_f1"],
                "tn_raw": raw23["benign"]["pred_benign"],
                "fp_raw": raw23["benign"]["pred_malware"],
                "fn_raw": raw23["malware"]["pred_benign"],
                "tp_raw": raw23["malware"]["pred_malware"],
                "tn_fd": cm_fd["tn"],
                "fp_fd": cm_fd["fp"],
                "fn_fd": cm_fd["fn"],
                "tp_fd": cm_fd["tp"],
                "elapsed_time_sec": m["elapsed_time"],
                "throughput_inst_sec": m["throughput_instances_per_sec"],
                "latency_us": m["latency_us_per_instance"],
                "timing_boundary": m.get("timing_boundary", ""),
                "drift_count": m.get("drift_count", ""),
                "drift_positions": json.dumps(m["drift_positions"]) if "drift_positions" in m else "",
                "replay_updates_performed": m.get("replay_updates_performed", ""),
                "replay_instances_trained": m.get("replay_instances_trained", ""),
                "queried_instances": m.get("queried_instances", ""),
                "query_rate": m.get("query_rate", ""),
            }
            rows.append(row)

    return rows, suite_data


def _compare_against_legacy(suite_data: dict) -> list[dict]:
    discrepancies = []
    for suite, fname in SUITE_FILES:
        leg_path = os.path.join(LEGACY_DIR, fname)
        if not os.path.exists(leg_path):
            continue
        with open(leg_path, "r") as f:
            leg = json.load(f)
        ver = suite_data[suite]
        for learner, lm in leg.items():
            if learner not in ver:
                continue
            vm = ver[learner]
            legacy_prec = lm.get("precision")
            legacy_rec = lm.get("recall")
            legacy_f1 = lm.get("f1")
            discrepancies.append({
                "suite": suite,
                "learner": learner,
                "legacy_acc": lm["accuracy"],
                "verified_acc": vm["accuracy"],
                "legacy_prec": legacy_prec,
                "verified_mal_prec": vm["malware_precision"],
                "legacy_rec": legacy_rec,
                "verified_mal_rec": vm["malware_recall"],
                "legacy_f1": legacy_f1,
                "verified_mal_f1": vm["malware_f1"],
                "verified_macro_f1": vm["macro_f1"],
                "verified_abstentions": vm["abstention_count"],
                "verified_coverage": vm["coverage"],
                "legacy_drift_pos": lm.get("drift_positions"),
                "verified_drift_pos": vm.get("drift_positions"),
                "legacy_queries": lm.get("queried_instances"),
                "verified_queries": vm.get("queried_instances"),
            })
    return discrepancies


def main():
    handoff_dir = os.environ.get("HANDOFF_DIR")
    if not handoff_dir:
        raise EnvironmentError("HANDOFF_DIR environment variable must be set.")

    rows, suite_data = _build_consolidated_rows()

    # 1. Save consolidated CSV & JSON
    csv_path = os.path.join(VERIFIED_DIR, "consolidated_verified_results.csv")
    fieldnames = list(rows[0].keys())
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    json_path = os.path.join(VERIFIED_DIR, "consolidated_verified_results.json")
    with open(json_path, "w") as f:
        json.dump(rows, f, indent=2)

    # 2. Discrepancy comparison vs legacy outputs/
    discrepancies = _compare_against_legacy(suite_data)

    # 3. Git & environment provenance
    git_branch = _run_cmd(["git", "-C", REPO_DIR, "branch", "--show-current"])
    git_commit = _run_cmd(["git", "-C", REPO_DIR, "rev-parse", "HEAD"])
    git_status = _run_cmd(["git", "-C", REPO_DIR, "status", "--porcelain"]).splitlines()
    java_bin = os.path.join(config.JAVA_HOME, "bin", "java")
    java_ver = _run_cmd([java_bin, "-version"]).replace("\n", " | ")

    dataset_hashes = {
        "cleaned_dataset.csv": _file_hashes(os.path.join(handoff_dir, "cleaned_dataset.csv")),
        "feature_schema (1).json": _file_hashes(os.path.join(handoff_dir, "feature_schema (1).json")),
        "test_indices (2).npy": _file_hashes(os.path.join(handoff_dir, "test_indices (2).npy")),
    }

    # Build Phase 2 markdown report first so manifest can hash it too
    report_path = os.path.join(VERIFIED_DIR, "phase2_verification_report.md")
    lines = [
        "# Phase 2 Verification Report — CIC-MalMem-2022 Online Streaming Pipeline",
        "",
        f"- **Generated (UTC):** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        f"- **Git Branch / Commit:** `{git_branch}` @ `{git_commit}`",
        f"- **Environment:** Python `{platform.python_version()}`, CapyMOA `{capymoa.__version__}`, NumPy `{np.__version__}`, Pandas `{pd.__version__}`, scikit-learn `{sklearn.__version__}`, Java (`{java_ver}`)",
        "- **Stream:** Frozen `9,955`-instance test partition (`4,385` Benign / `5,570` Malware), `29` authoritative features, fixed randomized order (`seed=42`, non-chronological).",
        "",
        "## 1. Evaluation & Abstention Convention",
        "",
        "- **Strict Prequential Order:** Every run enforces `predict(x_t) -> evaluate(y_pred_raw, y_t) -> train(x_t, y_t)`.",
        "- **No Synthetic Label Fabrication:** Raw `None` predictions emitted by CapyMOA (`predict_proba` vote sum `<= 1e-2`, `0`, `NaN`, or `Inf`) are retained unmodified. Synthetic forced labels are never presented as actual model predictions.",
        "- **Dual Reporting:**",
        "  1. **Forced-Decision Metrics (Primary):** Abstentions count as incorrect against the model (`fp_fd = fp_raw + abst_benign`, `fn_fd = fn_raw + abst_malware`), guaranteeing `TP + FN = 5,570` (Malware), `TN + FP = 4,385` (Benign), and `TN + FP + FN + TP = 9,955`.",
        "  2. **Coverage & Covered-Only Metrics (Auxiliary):** `coverage = predicted_instances / 9955` and `abstention_rate = abstention_count / 9955` are reported alongside accuracy and Macro-F1 over non-abstaining predictions only.",
        "- **Timing Boundary:** Wall-clock `time.perf_counter()` over the per-instance loop (`next_instance + predict + evaluate [+ replay/adwin/AL] + train`); excludes dataset loading, learner initialization, and JSON serialization.",
        "",
        "## 2. Verified Primary Experimental Results (`9,955` Instances)",
        "",
        "| Suite | Learner | Accuracy | Mal P / R / F1 | Ben P / R / F1 | Macro-F1 | Coverage (Abst.) | Covered Macro-F1 | Forced CM `[[TN,FP],[FN,TP]]` | Throughput (inst/s) | Extra |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|",
    ]

    for r in rows:
        mal_str = f"{r['malware_precision']:.4f} / {r['malware_recall']:.4f} / {r['malware_f1']:.4f}"
        ben_str = f"{r['benign_precision']:.4f} / {r['benign_recall']:.4f} / {r['benign_f1']:.4f}"
        cov_str = f"{r['coverage']*100:.2f}% ({r['abstention_count']})"
        cm_str = f"`[[{r['tn_fd']},{r['fp_fd']}],[{r['fn_fd']},{r['tp_fd']}]]`"
        extra_parts = []
        if r["experiment_suite"] == "drift":
            extra_parts.append(f"drifts={r['drift_count']} @ {r['drift_positions']}")
        elif r["experiment_suite"] == "replay":
            extra_parts.append(f"updates={r['replay_updates_performed']} ({r['replay_instances_trained']} inst)")
        elif r["experiment_suite"] == "active_learning":
            extra_parts.append(f"queries={r['queried_instances']} ({r['query_rate']*100:.2f}%)")
        extra_str = "; ".join(extra_parts) if extra_parts else "—"
        lines.append(
            f"| {r['experiment_suite']} | {r['learner']} | {r['accuracy']*100:.2f}% | "
            f"{mal_str} | {ben_str} | {r['macro_f1']:.4f} | {cov_str} | {r['covered_macro_f1']:.4f} | "
            f"{cm_str} | {r['throughput_inst_sec']:,.0f} | {extra_str} |"
        )

    lines.extend([
        "",
        "## 3. Discrepancies Against Historical `outputs/` Files",
        "",
        "| Suite | Learner | Legacy Acc -> Verified Acc | Legacy P/R/F1 -> Verified Mal P/R/F1 | Cause of Discrepancy |",
        "|---|---|---:|---:|---|",
    ])
    for d in discrepancies:
        if d["legacy_f1"] is None:
            lprf = "*(absent in legacy JSON)*"
        else:
            lprf = f"{d['legacy_prec']:.4f} / {d['legacy_rec']:.4f} / {d['legacy_f1']:.4f}"
        vprf = f"{d['verified_mal_prec']:.4f} / {d['verified_mal_rec']:.4f} / {d['verified_mal_f1']:.4f}"
        if d["learner"] == "HoeffdingTree" and d["suite"] in ("replay", "active_learning"):
            cause = "Legacy `else: fn += 1` misclassified Benign `None` abstentions as Malware FN (`TP+FN > 5,570`)"
        elif d["learner"] in ("AdaptiveRandomForest", "OnlineBagging") and d["suite"] in ("replay", "active_learning"):
            cause = "Legacy `else: fn += 1` misclassified 2-10 Benign `None` abstentions as Malware FN"
        elif d["suite"] in ("baseline", "drift", "parallel_ensembles"):
            cause = "Legacy JSON omitted P/R/F1, Macro-F1, CM, and abstention metrics entirely"
        else:
            cause = "Re-evaluated with centralized metrics"
        lines.append(
            f"| {d['suite']} | {d['learner']} | {d['legacy_acc']*100:.2f}% -> {d['verified_acc']*100:.2f}% | "
            f"{lprf} -> {vprf} | {cause} |"
        )

    lines.extend([
        "",
        "## 4. Scientific Limitations & Scope Boundaries",
        "",
        "1. **Non-Chronological Stream:** The `9,955`-instance stream is a fixed randomized permutation (`seed=42`) without timestamps; ADWIN detections reflect internal learner error shifts (e.g., HoeffdingTree cold-start / underflow instability), **not** real-world chronological malware concept drift.",
        "2. **Single-Seed Descriptive Evaluation:** Results reflect a single seed (`42`) on one held-out partition; no statistical significance tests or multi-seed confidence intervals are claimed here.",
        "3. **Unequal Baseline Ensemble Sizes Preserved:** `AdaptiveRandomForest` (`10` trees) and `OnlineBagging` (`15` trees) retain their exact original Phase-1/legacy configurations to avoid silent parameter drift.",
        "4. **Excluded Suites:** Neural-network (`run_nn_*.py`), PSO (`run_pso_optimization.py`), window-size/mintClock sweeps, family-regime drift simulations, and multi-seed validation are intentionally excluded from Phase 2.",
        "",
        "## 5. Reproducibility Provenance",
        "",
        "- **Unit Tests:** `/opt/homebrew/bin/python3.11 -m pytest /Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/tests/test_metrics_and_evaluators.py -v --rootdir=/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming -p no:cacheprovider`",
        "- **Full Primary Run:** `HANDOFF_DIR=\"/Users/chaithanyahegde/Downloads/Final offline cicmalmem\" /opt/homebrew/bin/python3.11 /Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py --experiment all --output-dir /Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/verified_v2`",
        "- **Manifest & Tables:** [reproducibility_manifest.json](./reproducibility_manifest.json), [consolidated_verified_results.csv](./consolidated_verified_results.csv), [consolidated_verified_results.json](./consolidated_verified_results.json).",
    ])

    with open(report_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    # 4. Write reproducibility_manifest.json with hashes of all verified_v2 outputs
    output_hashes = {}
    for fname in sorted(os.listdir(VERIFIED_DIR)):
        p = os.path.join(VERIFIED_DIR, fname)
        if os.path.isfile(p) and fname != "reproducibility_manifest.json":
            output_hashes[fname] = _file_hashes(p)

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "git": {
            "branch": git_branch,
            "head_commit": git_commit,
            "working_tree_status": git_status,
        },
        "environment": {
            "python_version": platform.python_version(),
            "python_executable": sys.executable,
            "platform": platform.platform(),
            "capymoa_version": capymoa.__version__,
            "numpy_version": np.__version__,
            "pandas_version": pd.__version__,
            "scikit_learn_version": sklearn.__version__,
            "java_home": config.JAVA_HOME,
            "java_version": java_ver,
        },
        "dataset_artefacts": dataset_hashes,
        "execution_commands": {
            "unit_tests": (
                "/opt/homebrew/bin/python3.11 -m pytest "
                "/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/tests/test_metrics_and_evaluators.py "
                "-v --rootdir=/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming -p no:cacheprovider"
            ),
            "primary_experiments": (
                "HANDOFF_DIR=\"/Users/chaithanyahegde/Downloads/Final offline cicmalmem\" "
                "/opt/homebrew/bin/python3.11 "
                "/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/run_experiments.py "
                "--experiment all --output-dir "
                "/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/outputs/verified_v2"
            ),
            "report_generator": (
                "HANDOFF_DIR=\"/Users/chaithanyahegde/Downloads/Final offline cicmalmem\" "
                "/opt/homebrew/bin/python3.11 "
                "/Users/chaithanyahegde/CIC-MalMem2022-Online-Streaming/diagnostics/generate_phase2_verified_report.py"
            ),
        },
        "verified_outputs": output_hashes,
    }

    manifest_path = os.path.join(VERIFIED_DIR, "reproducibility_manifest.json")
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Wrote {len(rows)} consolidated verified rows:")
    print(f"  - {csv_path}")
    print(f"  - {json_path}")
    print(f"  - {report_path}")
    print(f"  - {manifest_path}")


if __name__ == "__main__":
    main()
