"""
Phase 2B Priority 5: Constructed Malware-Family & Feature-Masking Regime-Shift Experiments
CIC-MalMem-2022 Online Streaming Pipeline

EXPLICIT LABEL:
These are CONSTRUCTED REGIME-SHIFT EXPERIMENTS built from static CIC-MalMem-2022
memory snapshots to evaluate ADWIN and learner adaptation against known synthetic
change points. They do NOT represent authentic chronological malware drift.

Writes strictly to outputs/phase2b/constructed_regime_shift_drift.{json,csv}.
"""

from __future__ import annotations

import csv
import json
import os
import sys
from importlib.machinery import SourceFileLoader

import numpy as np
import pandas as pd

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import config

os.environ["JAVA_HOME"] = config.JAVA_HOME

from capymoa.classifier import (
    AdaptiveRandomForestClassifier,
    HoeffdingTree,
    OnlineBagging,
)
from capymoa.drift.detectors import ADWIN

_PIPELINE_PATH = os.path.join(REPO_DIR, "10_capymoa_streaming.py")
_capy = SourceFileLoader("capy_p2b_drift", _PIPELINE_PATH).load_module()

OnlineStreamAdapter = _capy.OnlineStreamAdapter
ConceptDriftDetector = _capy.ConceptDriftDetector
PrequentialDriftEvaluator = _capy.PrequentialDriftEvaluator
ExperienceReplay = _capy.ExperienceReplay
compute_classification_metrics = _capy.compute_classification_metrics

OUT_DIR = os.path.join(REPO_DIR, "outputs", "phase2b")
SEED = 42


def _build_regime_shift_a(df_all: pd.DataFrame) -> pd.DataFrame:
    """Abrupt Malware-Category Shift (N=9,000, change points at t=3000 and t=6000)."""
    rng = np.random.default_rng(SEED)
    benign = df_all[df_all["Class"] == "Benign"].sample(n=4500, random_state=SEED)
    spy = df_all[df_all["Category"].str.startswith("Spyware-")].sample(n=1500, random_state=SEED)
    ransom = df_all[df_all["Category"].str.startswith("Ransomware-")].sample(n=1500, random_state=SEED)
    troj = df_all[df_all["Category"].str.startswith("Trojan-")].sample(n=1500, random_state=SEED)

    segs = []
    for i, mal_part in enumerate((spy, ransom, troj)):
        ben_part = benign.iloc[i * 1500:(i + 1) * 1500]
        seg = pd.concat([ben_part, mal_part], axis=0)
        seg = seg.iloc[rng.permutation(len(seg))].copy()
        segs.append(seg)
    return pd.concat(segs, axis=0).reset_index(drop=True)


def _build_regime_shift_b(df_all: pd.DataFrame, ti: np.ndarray) -> pd.DataFrame:
    """Constructed Service-Masking Shift on test_indices (N=6,000, shift at t=3000).

    For t >= 3000, Malware rows have svcscan.nservices and svcscan.kernel_drivers
    replaced by empirical Benign values (simulating rootkit/service-count masking).
    """
    rng = np.random.default_rng(SEED + 100)
    df_sub = df_all.iloc[ti[:6000]].copy().reset_index(drop=True)
    ben_pool = df_all[df_all["Class"] == "Benign"]
    ben_nserv = ben_pool["svcscan.nservices"].to_numpy()
    ben_kdrv = ben_pool["svcscan.kernel_drivers"].to_numpy()

    mask_mal_post = (df_sub.index >= 3000) & (df_sub["Class"] == "Malware")
    n_post = int(mask_mal_post.sum())
    draw_idx = rng.integers(0, len(ben_nserv), size=n_post)
    df_sub.loc[mask_mal_post, "svcscan.nservices"] = ben_nserv[draw_idx]
    df_sub.loc[mask_mal_post, "svcscan.kernel_drivers"] = ben_kdrv[draw_idx]
    return df_sub


def _eval_drift_stream(
    stream,
    learner,
    use_replay: bool = False,
    window_size: int = 500,
) -> dict:
    """Run strict prequential ADWIN monitoring (0-based, reset_on_drift=False) and capture slice metrics."""
    stream.restart()
    det = ConceptDriftDetector(ADWIN(delta=0.002), reset_on_drift=False)
    buf = ExperienceReplay(buffer_size=500, replay_batch_size=5, random_seed=SEED) if use_replay else None

    y_true = []
    y_pred_raw = []
    idx = 0
    while stream.has_more_instances():
        inst = stream.next_instance()
        pred = learner.predict(inst)
        yt = int(inst.y_index)
        rp = None if pred is None else int(pred)
        is_corr = (rp is not None and rp == yt)
        y_true.append(yt)
        y_pred_raw.append(rp)
        det.update(0.0 if is_corr else 1.0, idx)
        learner.train(inst)
        if buf is not None:
            buf.add(inst)
            if (idx + 1) % 10 == 0:
                for past in buf.sample():
                    learner.train(past)
        idx += 1

    overall = compute_classification_metrics(y_true, y_pred_raw, abstention_policy="incorrect")
    return {
        "overall": overall,
        "y_true": y_true,
        "y_pred_raw": y_pred_raw,
        "drift_count": det.drift_count,
        "drift_positions": det.drift_positions,
        "warning_count": det.warning_count,
        "warning_positions": det.warning_positions,
        "index_convention": "0-based",
        "reset_on_drift": False,
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    h = os.environ.get("HANDOFF_DIR")
    if not h:
        raise EnvironmentError("HANDOFF_DIR environment variable must be set.")

    df_all = pd.read_csv(os.path.join(h, "cleaned_dataset.csv"))
    with open(os.path.join(h, "feature_schema (1).json"), "r") as f:
        feats = json.load(f)["features"]
    ti = np.load(os.path.join(h, "test_indices (2).npy"))

    adapter = OnlineStreamAdapter(feature_list=feats, preprocessor=None)

    scenarios = [
        (
            "RegimeShift_A_Category_Abrupt",
            _build_regime_shift_a(df_all),
            [3000, 6000],
            [(2000, 3000, "pre_shift_1"), (3000, 3500, "post_shift_1"), (6000, 6500, "post_shift_2")],
            "CONSTRUCTED: Benign+Spyware [0..2999] -> Benign+Ransomware [3000..5999] -> Benign+Trojan [6000..8999]",
        ),
        (
            "RegimeShift_B_ServiceMasking_FeatureShift",
            _build_regime_shift_b(df_all, ti),
            [3000],
            [(2000, 3000, "pre_shift"), (3000, 3500, "immediate_post_shift"), (5000, 6000, "recovery")],
            "CONSTRUCTED: Clean test stream [0..2999] -> Malware svcscan.nservices & kernel_drivers masked to Benign distribution [3000..5999]",
        ),
    ]

    all_rows = []
    for sname, df_sc, change_points, slices, desc in scenarios:
        stream = adapter.create_stream(df_sc, dataset_name=sname)
        schema = stream.get_schema()

        configs = [
            ("HoeffdingTree_MajorityClass", lambda: HoeffdingTree(schema=schema, leaf_prediction="MajorityClass", random_seed=0), False),
            ("AdaptiveRandomForest_15", lambda: AdaptiveRandomForestClassifier(schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED), False),
            ("OnlineBagging_15", lambda: OnlineBagging(schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED), False),
            ("AdaptiveRandomForest_15_Replay", lambda: AdaptiveRandomForestClassifier(schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=SEED), True),
        ]

        for lname, factory, use_rep in configs:
            res = _eval_drift_stream(stream, factory(), use_replay=use_rep)
            ov = res["overall"]
            dps = res["drift_positions"]
            t0 = change_points[0]
            false_alarms_pre = [p for p in dps if p < t0]
            post_det = [p for p in dps if p >= t0]
            delay = (post_det[0] - t0) if post_det else None

            slice_metrics = {}
            for lo, hi, label in slices:
                sm = compute_classification_metrics(res["y_true"][lo:hi], res["y_pred_raw"][lo:hi])
                slice_metrics[label] = {
                    "accuracy": sm["accuracy"],
                    "macro_f1": sm["macro_f1"],
                    "malware_recall": sm["malware_recall"],
                }

            all_rows.append({
                "scenario": sname,
                "scenario_type": "CONSTRUCTED_REGIME_SHIFT_NOT_CHRONOLOGICAL",
                "description": desc,
                "ground_truth_change_points": change_points,
                "learner": lname,
                "evaluated_instances": ov["evaluated_instances"],
                "overall_accuracy": ov["accuracy"],
                "overall_macro_f1": ov["macro_f1"],
                "overall_malware_recall": ov["malware_recall"],
                "overall_coverage": ov["coverage"],
                "drift_count": res["drift_count"],
                "drift_positions": dps,
                "false_alarms_before_first_shift": len(false_alarms_pre),
                "first_shift_detection_delay": delay,
                "index_convention": "0-based",
                "reset_on_drift": False,
                "slice_metrics": slice_metrics,
            })

    out_json = os.path.join(OUT_DIR, "constructed_regime_shift_drift.json")
    with open(out_json, "w") as f:
        json.dump(all_rows, f, indent=2)

    out_csv = os.path.join(OUT_DIR, "constructed_regime_shift_drift.csv")
    fields = [
        "scenario", "learner", "ground_truth_change_points",
        "overall_accuracy", "overall_macro_f1", "overall_malware_recall",
        "drift_count", "drift_positions", "false_alarms_before_first_shift",
        "first_shift_detection_delay", "slice_metrics",
    ]
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in all_rows:
            w.writerow({
                "scenario": r["scenario"],
                "learner": r["learner"],
                "ground_truth_change_points": json.dumps(r["ground_truth_change_points"]),
                "overall_accuracy": f"{r['overall_accuracy']:.6f}",
                "overall_macro_f1": f"{r['overall_macro_f1']:.6f}",
                "overall_malware_recall": f"{r['overall_malware_recall']:.6f}",
                "drift_count": r["drift_count"],
                "drift_positions": json.dumps(r["drift_positions"]),
                "false_alarms_before_first_shift": r["false_alarms_before_first_shift"],
                "first_shift_detection_delay": r["first_shift_detection_delay"],
                "slice_metrics": json.dumps(r["slice_metrics"]),
            })

    print(f"Saved -> {out_json}")
    print(f"Saved -> {out_csv}")
    for r in all_rows:
        print(
            f"  {r['scenario']:40s} | {r['learner']:30s} | acc={r['overall_accuracy']:.4f} "
            f"| macF1={r['overall_macro_f1']:.4f} | drifts={r['drift_count']} @ {r['drift_positions']} "
            f"| delay={r['first_shift_detection_delay']}"
        )


if __name__ == "__main__":
    main()
