"""
Expanded Independent Verification Audit of Sensitivity Study Outputs (E1-E5 + S1).

Reads:
  - outputs/sensitivity_study/sensitivity_study_results.json
  - outputs/sensitivity_study/sensitivity_study_summary.csv
  - outputs/sensitivity_study/repeated_observation_metrics.csv
  - outputs/phase2b/fair_comparison_multiseed.json
  - On-disk protected dataset & Phase 2/2B artifacts

Verifies:
  1. Every numeric & identifier field in sensitivity_study_summary.csv vs JSON summary (respecting CSV rounding).
  2. Every row & numeric field in repeated_observation_metrics.csv vs JSON repeated_observation_blocks.
  3. Zero NaN/Inf across all numeric values in JSON (metadata, summary, per_seed) and both CSVs.
  4. Full recomputation of all summary means, sample SDs (ddof=1), CM means, seed-42 CM, and 4-block summaries from per_seed.
  5. Full 4-block repeated-observation conservation (count, correct, wrong_pred, predicted, abstained, coverage, recall_forced, covered_recall) across all 520 per_seed runs.
  6. Phase 2B Baseline_29 (raw) exact CM & metric cross-check (20/20) + live on-disk SHA-256 checksums of all protected artifacts.

Writes outputs/sensitivity_study/independent_verification_report.json.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
from typing import Any, Dict, List, Tuple

import numpy as np

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SENS_DIR = os.path.join(REPO_DIR, "outputs", "sensitivity_study")
P2B_PATH = os.path.join(REPO_DIR, "outputs", "phase2b", "fair_comparison_multiseed.json")
P2_PATH = os.path.join(REPO_DIR, "outputs", "verified_v2", "consolidated_verified_results.json")


def _safe_div(a: float, b: float) -> float:
    return a / b if b > 0 else 0.0


def _prf1(tp: int, fp: int, fn: int) -> Tuple[float, float, float]:
    p = _safe_div(tp, tp + fp)
    r = _safe_div(tp, tp + fn)
    f = _safe_div(2.0 * p * r, p + r)
    return p, r, f


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _scan_finite(obj: Any, path: str = "root") -> int:
    """Recursively verify every numeric leaf in JSON is finite (zero NaN/Inf); return numeric leaf count."""
    if isinstance(obj, bool):
        return 0
    if isinstance(obj, (int, float)):
        if not math.isfinite(float(obj)):
            raise AssertionError(f"Non-finite value at {path}: {obj!r}")
        return 1
    if isinstance(obj, list):
        return sum(_scan_finite(v, f"{path}[{i}]") for i, v in enumerate(obj))
    if isinstance(obj, dict):
        return sum(_scan_finite(v, f"{path}.{k}") for k, v in obj.items())
    return 0


def _live_protected_hashes(handoff_dir: str) -> Dict[str, str]:
    targets = {
        "cleaned_dataset.csv": os.path.join(handoff_dir, "cleaned_dataset.csv"),
        "feature_schema (1).json": os.path.join(handoff_dir, "feature_schema (1).json"),
        "preprocessor.joblib": os.path.join(handoff_dir, "preprocessor.joblib"),
        "train_indices (2).npy": os.path.join(handoff_dir, "train_indices (2).npy"),
        "validation_indices (2).npy": os.path.join(handoff_dir, "validation_indices (2).npy"),
        "test_indices (2).npy": os.path.join(handoff_dir, "test_indices (2).npy"),
        "fair_comparison_multiseed.json": P2B_PATH,
        "consolidated_verified_results.json": P2_PATH,
    }
    out: Dict[str, str] = {}
    for name, path in targets.items():
        assert os.path.exists(path), f"Missing protected artifact: {path}"
        out[name] = _sha256_file(path)
    return out


def main() -> None:
    handoff_dir = os.environ.get(
        "HANDOFF_DIR", "/Users/chaithanyahegde/Downloads/Final offline cicmalmem"
    )
    res_path = os.path.join(SENS_DIR, "sensitivity_study_results.json")
    sum_csv_path = os.path.join(SENS_DIR, "sensitivity_study_summary.csv")
    blk_csv_path = os.path.join(SENS_DIR, "repeated_observation_metrics.csv")

    with open(res_path, "r") as f:
        data = json.load(f)
    with open(P2B_PATH, "r") as f:
        p2b = json.load(f)

    meta = data["metadata"]
    summary = data["summary"]
    per_seed = data["per_seed"]

    # Check 0: NaN / Inf scan across full JSON
    json_numeric_leaves = _scan_finite(data, "sensitivity_study_results")

    # Check 6a: Protected SHA-256 live on-disk verification
    assert meta["protected_sha256_before"] == meta["protected_sha256_after"]
    live_hashes = _live_protected_hashes(handoff_dir)
    assert live_hashes == meta["protected_sha256_before"], (
        f"Live protected SHA-256 mismatch: live={live_hashes} vs recorded={meta['protected_sha256_before']}"
    )
    assert meta["seed_reproducibility_check_passed"] is True

    # Check 1 & 5: Per-seed metric recomputation and 4-block repeated-observation conservation
    max_metric_err = 0.0
    max_block_err = 0.0
    for idx, rec in enumerate(per_seed):
        n = rec["evaluated_instances"]
        pred_n = rec["predicted_instances"]
        abst_n = rec["abstention_count"]
        assert pred_n + abst_n == n, f"Record {idx}: pred+abst != n"
        assert abs(rec["coverage"] - (pred_n / n)) < 1e-12
        assert abs(rec["abstention_rate"] - (abst_n / n)) < 1e-12
        assert abs(rec["coverage"] + rec["abstention_rate"] - 1.0) < 1e-12

        cm = rec["confusion_matrix"]
        tn, fp, fn, tp = cm["tn"], cm["fp"], cm["fn"], cm["tp"]
        assert tn + fp == rec["actual_benign_count"]
        assert tp + fn == rec["actual_malware_count"]
        assert tn + fp + fn + tp == n

        acc_re = (tn + tp) / n
        mp, mr, mf = _prf1(tp, fp, fn)
        bp, br, bf = _prf1(tn, fn, fp)
        mac_p_re = 0.5 * (mp + bp)
        mac_r_re = 0.5 * (mr + br)
        mac_re = 0.5 * (mf + bf)

        for val_name, re_val in (
            ("accuracy", acc_re),
            ("malware_precision", mp),
            ("malware_recall", mr),
            ("malware_f1", mf),
            ("benign_precision", bp),
            ("benign_recall", br),
            ("benign_f1", bf),
            ("macro_precision", mac_p_re),
            ("macro_recall", mac_r_re),
            ("macro_f1", mac_re),
        ):
            diff = abs(rec[val_name] - re_val)
            max_metric_err = max(max_metric_err, diff)
            assert diff < 1e-9, f"Record {idx} {val_name} diff={diff}"

        raw = rec["raw_outcome_matrix_2x3"]
        assert raw["benign"]["pred_benign"] == tn
        assert raw["benign"]["pred_malware"] == fp - raw["benign"]["abstained"]
        assert raw["malware"]["pred_malware"] == tp
        assert raw["malware"]["pred_benign"] == fn - raw["malware"]["abstained"]
        assert raw["benign"]["abstained"] + raw["malware"]["abstained"] == abst_n

        # Full 4-block conservation
        blks = rec["repeated_observation_blocks"]
        b1 = blks["first_malware_obs"]
        b2 = blks["subsequent_malware_obs"]
        bm = blks["all_malware_obs"]
        bb = blks["benign_only"]
        assert b1["count"] + b2["count"] == bm["count"] == tp + fn
        assert bm["count"] + bb["count"] == n
        assert bm["correct"] == tp and bb["correct"] == tn
        assert b1["correct"] + b2["correct"] == tp
        assert b1["wrong_pred"] + b2["wrong_pred"] == bm["wrong_pred"]
        assert b1["abstained"] + b2["abstained"] == bm["abstained"] == raw["malware"]["abstained"]
        assert bb["abstained"] == raw["benign"]["abstained"]
        assert b1["predicted"] + b2["predicted"] == bm["predicted"]
        assert bm["predicted"] + bb["predicted"] == pred_n
        assert bb["benign_execution_ids_available"] is False

        for bname, blk in blks.items():
            cnt = blk["count"]
            if cnt == 0:
                assert blk["correct"] == 0 and blk["wrong_pred"] == 0 and blk["abstained"] == 0 and blk["predicted"] == 0
                assert blk["recall_forced"] is None and blk["coverage"] is None and blk["abstention_rate"] is None
            else:
                assert blk["correct"] + blk["wrong_pred"] == blk["predicted"]
                assert blk["predicted"] + blk["abstained"] == cnt
                cov_re = blk["predicted"] / cnt
                abs_re = blk["abstained"] / cnt
                rec_re = blk["correct"] / cnt
                crec_re = (blk["correct"] / blk["predicted"]) if blk["predicted"] > 0 else 0.0
                for d in (
                    abs(blk["coverage"] - cov_re),
                    abs(blk["abstention_rate"] - abs_re),
                    abs(blk["coverage"] + blk["abstention_rate"] - 1.0),
                    abs(blk["recall_forced"] - rec_re),
                    abs(blk["covered_recall"] - crec_re),
                ):
                    max_block_err = max(max_block_err, d)
                    assert d < 1e-9, f"Record {idx} block {bname} diff={d}"

    # Check 4: Recompute ALL summary fields (mean & sample SD ddof=1) from per_seed
    max_summary_err = 0.0
    summary_by_key: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
    summary_metrics = (
        "accuracy", "macro_f1",
        "malware_precision", "malware_recall", "malware_f1",
        "benign_precision", "benign_recall", "benign_f1",
        "coverage", "abstention_rate",
        "adwin_alert_count", "throughput_inst_sec", "elapsed_time_sec",
    )
    for srow in summary:
        key = (srow["representation"], srow["experiment_id"], srow["learner"])
        assert key not in summary_by_key, f"Duplicate summary key {key}"
        summary_by_key[key] = srow

        sub = [
            r for r in per_seed
            if (r["representation"], r["experiment_id"], r["learner"]) == key
        ]
        assert len(sub) == srow["n_seeds"] == 5

        for metric in summary_metrics:
            arr = np.asarray([r[metric] for r in sub], dtype=float)
            m_re = float(np.mean(arr))
            sd_re = float(np.std(arr, ddof=1))
            med_re = float(np.median(arr))
            min_re = float(np.min(arr))
            max_re = float(np.max(arr))
            for a, b in (
                (srow[metric]["mean"], m_re),
                (srow[metric]["std"], sd_re),
                (srow[metric]["median"], med_re),
                (srow[metric]["min"], min_re),
                (srow[metric]["max"], max_re),
            ):
                d = abs(a - b)
                max_summary_err = max(max_summary_err, d)
                assert d < 1e-9, f"Summary {key} {metric} diff={d}"

        abst_mean_re = float(np.mean([r["abstention_count"] for r in sub]))
        max_summary_err = max(max_summary_err, abs(srow["abstention_count_mean"] - abst_mean_re))
        assert abs(srow["abstention_count_mean"] - abst_mean_re) < 1e-9

        for cm_k in ("tn", "fp", "fn", "tp"):
            cm_mean_re = float(np.mean([r["confusion_matrix"][cm_k] for r in sub]))
            d = abs(srow["confusion_matrix_mean"][cm_k] - cm_mean_re)
            max_summary_err = max(max_summary_err, d)
            assert d < 1e-9
        seed42_row = [r for r in sub if r["seed"] == 42][0]
        assert srow["confusion_matrix_seed42"] == seed42_row["confusion_matrix"]

        for bname in ("first_malware_obs", "subsequent_malware_obs", "all_malware_obs", "benign_only"):
            bstat = srow["repeated_observation_blocks"][bname]
            cnt_re = float(np.mean([r["repeated_observation_blocks"][bname]["count"] for r in sub]))
            max_summary_err = max(max_summary_err, abs(bstat["count_mean"] - cnt_re))
            assert abs(bstat["count_mean"] - cnt_re) < 1e-9
            for bfield in ("recall_forced", "coverage", "abstention_rate"):
                vals = [
                    r["repeated_observation_blocks"][bname][bfield]
                    for r in sub
                    if r["repeated_observation_blocks"][bname][bfield] is not None
                ]
                if not vals:
                    assert bstat[bfield]["mean"] is None and bstat[bfield]["std"] is None
                else:
                    arr = np.asarray(vals, dtype=float)
                    for a, b in (
                        (bstat[bfield]["mean"], float(np.mean(arr))),
                        (bstat[bfield]["std"], float(np.std(arr, ddof=1))),
                    ):
                        d = abs(a - b)
                        max_summary_err = max(max_summary_err, d)
                        assert d < 1e-9

    # Check 1 (CSV): Compare every row and numeric cell in sensitivity_study_summary.csv against JSON
    with open(sum_csv_path, "r") as f:
        sum_csv_rows = list(csv.DictReader(f))
    assert len(sum_csv_rows) == len(summary)
    csv_numeric_cells = 0
    max_summary_csv_err_6f = 0.0
    max_summary_csv_err_2f = 0.0
    seen_sum_keys = set()

    float_6f_map = [
        ("acc_mean", ("accuracy", "mean")),
        ("acc_std", ("accuracy", "std")),
        ("macro_f1_mean", ("macro_f1", "mean")),
        ("macro_f1_std", ("macro_f1", "std")),
        ("mal_prec_mean", ("malware_precision", "mean")),
        ("mal_rec_mean", ("malware_recall", "mean")),
        ("mal_f1_mean", ("malware_f1", "mean")),
        ("ben_prec_mean", ("benign_precision", "mean")),
        ("ben_rec_mean", ("benign_recall", "mean")),
        ("ben_f1_mean", ("benign_f1", "mean")),
        ("coverage_mean", ("coverage", "mean")),
        ("abstention_rate_mean", ("abstention_rate", "mean")),
    ]
    float_4f_map = [("elapsed_sec_mean", ("elapsed_time_sec", "mean"))]
    float_2f_direct = [
        ("abstention_count_mean", "abstention_count_mean"),
    ]
    float_2f_nested = [
        ("adwin_alerts_mean", ("adwin_alert_count", "mean")),
        ("throughput_mean", ("throughput_inst_sec", "mean")),
    ]
    int_direct = ["n_seeds", "evaluated_instances", "feature_count"]

    for row in sum_csv_rows:
        key = (row["representation"], row["experiment_id"], row["learner"])
        assert key in summary_by_key and key not in seen_sum_keys
        seen_sum_keys.add(key)
        srow = summary_by_key[key]

        for col in int_direct:
            val = int(row[col])
            csv_numeric_cells += 1
            assert val == srow[col], f"CSV int mismatch {key} {col}"

        cm42 = srow["confusion_matrix_seed42"]
        for ccol, ckey in (
            ("cm_seed42_tn", "tn"),
            ("cm_seed42_fp", "fp"),
            ("cm_seed42_fn", "fn"),
            ("cm_seed42_tp", "tp"),
        ):
            val = int(row[ccol])
            csv_numeric_cells += 1
            assert val == cm42[ckey], f"CSV CM mismatch {key} {ccol}"

        for col, (j1, j2) in float_6f_map:
            fval = float(row[col])
            assert math.isfinite(fval)
            csv_numeric_cells += 1
            err = abs(fval - srow[j1][j2])
            max_summary_csv_err_6f = max(max_summary_csv_err_6f, err)
            assert err <= 5.01e-7, f"CSV .6f mismatch {key} {col}: err={err}"

        for col, (j1, j2) in float_4f_map:
            fval = float(row[col])
            assert math.isfinite(fval)
            csv_numeric_cells += 1
            err = abs(fval - srow[j1][j2])
            assert err <= 5.01e-5, f"CSV .4f mismatch {key} {col}: err={err}"

        for col, jkey in float_2f_direct:
            fval = float(row[col])
            assert math.isfinite(fval)
            csv_numeric_cells += 1
            err = abs(fval - srow[jkey])
            max_summary_csv_err_2f = max(max_summary_csv_err_2f, err)
            assert err <= 5.01e-3, f"CSV .2f mismatch {key} {col}: err={err}"

        for col, (j1, j2) in float_2f_nested:
            fval = float(row[col])
            assert math.isfinite(fval)
            csv_numeric_cells += 1
            err = abs(fval - srow[j1][j2])
            max_summary_csv_err_2f = max(max_summary_csv_err_2f, err)
            assert err <= 5.01e-3, f"CSV .2f mismatch {key} {col}: err={err}"

    assert seen_sum_keys == set(summary_by_key.keys())

    # Check 2 (CSV): Compare every row and numeric cell in repeated_observation_metrics.csv against JSON
    with open(blk_csv_path, "r") as f:
        blk_csv_rows = list(csv.DictReader(f))
    assert len(blk_csv_rows) == len(summary) * 4
    seen_blk_keys = set()
    max_blocks_csv_err_6f = 0.0
    max_blocks_csv_err_2f = 0.0

    for row in blk_csv_rows:
        skey = (row["representation"], row["experiment_id"], row["learner"])
        bname = row["block_name"]
        bkey = (*skey, bname)
        assert skey in summary_by_key and bkey not in seen_blk_keys
        seen_blk_keys.add(bkey)
        assert row["benign_execution_ids_available"] == "False"

        bstat = summary_by_key[skey]["repeated_observation_blocks"][bname]
        cnt_f = float(row["count_mean"])
        assert math.isfinite(cnt_f)
        csv_numeric_cells += 1
        err_cnt = abs(cnt_f - bstat["count_mean"])
        max_blocks_csv_err_2f = max(max_blocks_csv_err_2f, err_cnt)
        assert err_cnt <= 5.01e-3

        for csv_col, (j1, j2) in (
            ("recall_forced_mean", ("recall_forced", "mean")),
            ("recall_forced_std", ("recall_forced", "std")),
            ("coverage_mean", ("coverage", "mean")),
            ("abstention_rate_mean", ("abstention_rate", "mean")),
        ):
            jval = bstat[j1][j2]
            raw_cell = row[csv_col]
            if jval is None:
                assert raw_cell == "", f"Expected empty string for None at {bkey} {csv_col}"
            else:
                fval = float(raw_cell)
                assert math.isfinite(fval)
                csv_numeric_cells += 1
                err = abs(fval - jval)
                max_blocks_csv_err_6f = max(max_blocks_csv_err_6f, err)
                assert err <= 5.01e-7, f"Blocks CSV .6f mismatch {bkey} {csv_col}: err={err}"

    # Check 6b: Phase 2B Baseline_29 (raw) exact cross-check
    p2b_per_seed = {(r["learner"], r["seed"]): r for r in p2b["per_seed"]}
    raw_base_rows = [
        r for r in per_seed
        if r["representation"] == "raw" and r["experiment_id"] == "Baseline_29"
    ]
    assert len(raw_base_rows) == 20
    max_p2b_err = 0.0
    for r in raw_base_rows:
        ref = p2b_per_seed[(r["learner"], r["seed"])]
        assert r["confusion_matrix"] == ref["confusion_matrix"]
        for m in ("accuracy", "malware_recall", "macro_f1", "coverage", "abstention_rate"):
            d = abs(r[m] - ref[m])
            max_p2b_err = max(max_p2b_err, d)
            assert d < 1e-9

    report = {
        "verification_passed": True,
        "summary_conditions_verified": len(summary),
        "per_seed_runs_verified": len(per_seed),
        "json_numeric_leaves_finite_checked": json_numeric_leaves,
        "csv_numeric_cells_finite_and_matched": csv_numeric_cells,
        "nan_or_inf_count": 0,
        "max_per_seed_metric_recomputation_err": max_metric_err,
        "max_block_recall_recomputation_err": max_block_err,
        "max_summary_aggregation_err": max_summary_err,
        "max_summary_csv_vs_json_err_6f": max_summary_csv_err_6f,
        "max_summary_csv_vs_json_err_2f": max_summary_csv_err_2f,
        "max_blocks_csv_vs_json_err_6f": max_blocks_csv_err_6f,
        "max_blocks_csv_vs_json_err_2f": max_blocks_csv_err_2f,
        "max_phase2b_baseline_raw_err": max_p2b_err,
        "phase2b_baseline_exact_cm_match_20_of_20": True,
        "protected_artifacts_live_sha256_verified": True,
        "protected_sha256": live_hashes,
        "csv_row_counts": {"summary_csv": len(sum_csv_rows), "blocks_csv": len(blk_csv_rows)},
    }
    out_ver = os.path.join(SENS_DIR, "independent_verification_report.json")
    with open(out_ver, "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
