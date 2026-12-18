"""
Stage 1B Dataset Validity Sensitivity Study Runner (E1-E5 + S1)
CIC-MalMem-2022 Online Streaming Pipeline

Executes multi-seed (42..46) sensitivity experiments across both standardized
(train-fit StandardScaler) and raw (unscaled, Phase 2/2B aligned) representations.
All outputs are written strictly to outputs/sensitivity_study/.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import time
from importlib.machinery import SourceFileLoader
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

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
from capymoa.stream import NumpyStream

from metrics_utils import compute_classification_metrics

_PIPELINE_PATH = os.path.join(REPO_DIR, "10_capymoa_streaming.py")
_capy = SourceFileLoader("capy_sensitivity", _PIPELINE_PATH).load_module()
shutdown_moa_executor = _capy.shutdown_moa_executor

OUT_DIR = os.path.join(REPO_DIR, "outputs", "sensitivity_study")
SEEDS: List[int] = [42, 43, 44, 45, 46]
WINDOW_SIZE = 1000

SVCSCAN_CSV_ALL: List[str] = [
    "svcscan.nservices",
    "svcscan.kernel_drivers",
    "svcscan.fs_drivers",
    "svcscan.process_services",
    "svcscan.shared_process_services",
    "svcscan.interactive_process_services",
    "svcscan.nactive",
]
SVCSCAN_SCHEMA_29: List[str] = [
    "svcscan.nservices",
    "svcscan.kernel_drivers",
    "svcscan.nactive",
    "svcscan.process_services",
]
SHARED_TRAIN_TEST_SHA256: Tuple[str, ...] = (
    "0ac65ef522fce501a7328c5461e241105f07b24b281107cf88e04d5b8ceae8b2",
    "0cd0fbba001b8627976e5aeee0c982e446c85869a09f7bfa9a38d4100427e724",
    "0e39013d7ad8d9747b0cee02ff8ec471edd1dfe2648c0dd9aece1e3ceda55087",
    "0e849a92eeec9329959842a0cd52565b4bafd2d9b37f72c1e48461ea8c6fe875",
    "0ed1b9d72a061afb7b9ba53a204b71fc5f49f3ebe64e25aadbbe11bebbd9217e",
    "0fce3922da54c3485156c7275d797468dafd73599bd813ab02b103ba3f1cb2c6",
    "1b282f412e5c5c8509d12cb4976213dcbcfc38771253ab6def1cc94ef20669b4",
)
BENIGN_PROVENANCE_NOTE = (
    "All benign rows share Filename == 'Benign'; benign execution/session "
    "identities and real-vs-SMOTE provenance cannot be reconstructed from CIC-MalMem-2022."
)

LEARNER_ORDER: List[str] = [
    "HoeffdingTree",
    "HoeffdingTree_MajorityClass",
    "AdaptiveRandomForest_15_1core",
    "OnlineBagging_15_1core",
]


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _snapshot_protected_hashes(handoff_dir: str) -> Dict[str, str]:
    targets = {
        "cleaned_dataset.csv": os.path.join(handoff_dir, "cleaned_dataset.csv"),
        "feature_schema (1).json": os.path.join(handoff_dir, "feature_schema (1).json"),
        "preprocessor.joblib": os.path.join(handoff_dir, "preprocessor.joblib"),
        "train_indices (2).npy": os.path.join(handoff_dir, "train_indices (2).npy"),
        "validation_indices (2).npy": os.path.join(handoff_dir, "validation_indices (2).npy"),
        "test_indices (2).npy": os.path.join(handoff_dir, "test_indices (2).npy"),
        "fair_comparison_multiseed.json": os.path.join(
            REPO_DIR, "outputs", "phase2b", "fair_comparison_multiseed.json"
        ),
        "consolidated_verified_results.json": os.path.join(
            REPO_DIR, "outputs", "verified_v2", "consolidated_verified_results.json"
        ),
    }
    return {name: _sha256_file(path) for name, path in targets.items() if os.path.exists(path)}


def parse_run_and_hash_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Attach run_id, dump_num, sha256 columns without modifying feature columns."""
    out = df.copy()
    is_mal = out["Class"] == "Malware"
    run_id = np.full(len(out), "Benign", dtype=object)
    dump_num = np.full(len(out), 0, dtype=int)
    sha256 = np.full(len(out), "Benign", dtype=object)

    mal_fn = out.loc[is_mal, "Filename"].astype(str)
    r_split = mal_fn.str.rsplit("-", n=1)
    mal_run = r_split.str[0]
    mal_dump_str = r_split.str[1].str.replace(".raw", "", regex=False)
    mal_sha = mal_run.str.rsplit("-", n=1).str[1]

    run_id[is_mal.to_numpy()] = mal_run.to_numpy()
    dump_num[is_mal.to_numpy()] = mal_dump_str.astype(int).to_numpy()
    sha256[is_mal.to_numpy()] = mal_sha.to_numpy()

    out["_run_id"] = run_id
    out["_dump_num"] = dump_num
    out["_sha256"] = sha256
    out["_y"] = (out["Class"] == "Malware").astype(int).to_numpy()
    return out


def load_and_verify_context(handoff_dir: str) -> Dict[str, Any]:
    """Load frozen dataset artifacts, build train-only scalers, and enforce all invariants."""
    df_all = pd.read_csv(os.path.join(handoff_dir, "cleaned_dataset.csv"))
    with open(os.path.join(handoff_dir, "feature_schema (1).json"), "r") as f:
        feats29: List[str] = json.load(f)["features"]

    tr_idx = np.load(os.path.join(handoff_dir, "train_indices (2).npy"))
    va_idx = np.load(os.path.join(handoff_dir, "validation_indices (2).npy"))
    te_idx = np.load(os.path.join(handoff_dir, "test_indices (2).npy"))
    frozen_scaler: StandardScaler = joblib.load(os.path.join(handoff_dir, "preprocessor.joblib"))

    # 1. Split integrity assertions
    assert len(df_all) == 58062, f"Expected 58,062 cleaned rows, got {len(df_all)}"
    assert len(tr_idx) == 39312 and len(va_idx) == 8795 and len(te_idx) == 9955
    s_tr, s_va, s_te = set(tr_idx.tolist()), set(va_idx.tolist()), set(te_idx.tolist())
    assert len(s_tr & s_va) == 0 and len(s_tr & s_te) == 0 and len(s_va & s_te) == 0
    assert (s_tr | s_va | s_te) == set(range(len(df_all)))

    df_tr = parse_run_and_hash_columns(df_all.iloc[tr_idx])
    df_va = parse_run_and_hash_columns(df_all.iloc[va_idx])
    df_te = parse_run_and_hash_columns(df_all.iloc[te_idx])

    # Zero family overlap across splits
    f_tr = set(df_tr[df_tr["_y"] == 1]["Category"].unique())
    f_va = set(df_va[df_va["_y"] == 1]["Category"].unique())
    f_te = set(df_te[df_te["_y"] == 1]["Category"].unique())
    assert len(f_tr & f_va) == 0 and len(f_tr & f_te) == 0 and len(f_va & f_te) == 0

    # Test stream structure assertions
    assert int((df_te["_y"] == 0).sum()) == 4385
    assert int((df_te["_y"] == 1).sum()) == 5570
    te_mal = df_te[df_te["_y"] == 1]
    assert te_mal["_run_id"].nunique() == 557
    assert te_mal["_sha256"].nunique() == 557
    assert (te_mal.groupby("_run_id").size() == 10).all()

    # Exact 7 cross-split train<->test SHA-256 hashes (70 test rows)
    shared_shas = sorted(set(df_tr[df_tr["_y"] == 1]["_sha256"]) & set(te_mal["_sha256"]))
    assert tuple(shared_shas) == SHARED_TRAIN_TEST_SHA256, (
        f"Unexpected train<->test shared SHA-256 set: {shared_shas}"
    )
    assert int(te_mal["_sha256"].isin(SHARED_TRAIN_TEST_SHA256).sum()) == 70

    # 2. Feature schema & svcscan reconciliation assertions
    assert len(feats29) == 29
    for meta in ("Class", "Category", "Filename"):
        assert meta not in feats29
    all_csv_svcscan = [c for c in df_all.columns if c.startswith("svcscan.")]
    assert set(all_csv_svcscan) == set(SVCSCAN_CSV_ALL)
    svcscan_in_29 = [c for c in feats29 if c.startswith("svcscan.")]
    assert svcscan_in_29 == SVCSCAN_SCHEMA_29, f"Unexpected 29-feat svcscan order: {svcscan_in_29}"
    mask_idx = [feats29.index(c) for c in SVCSCAN_SCHEMA_29]
    assert mask_idx == [0, 1, 13, 16]

    feats_e1 = [c for c in feats29 if c != "svcscan.nservices"]
    feats_e2 = [c for c in feats29 if c not in SVCSCAN_SCHEMA_29]
    assert len(feats_e1) == 28 and len(feats_e2) == 25
    keep_e1 = [feats29.index(c) for c in feats_e1]
    keep_e2 = [feats29.index(c) for c in feats_e2]

    # 3. Preprocessor fit boundary assertions (strictly train_indices)
    assert getattr(frozen_scaler, "n_features_in_", None) == 29
    assert list(frozen_scaler.feature_names_in_) == feats29
    X_tr_29_df = df_tr[feats29]
    X_te_29_df = df_te[feats29]

    refit_tr = StandardScaler().fit(X_tr_29_df)
    refit_te = StandardScaler().fit(X_te_29_df)
    assert np.allclose(frozen_scaler.mean_, refit_tr.mean_, atol=1e-12)
    assert np.allclose(frozen_scaler.scale_, refit_tr.scale_, atol=1e-12)
    assert not np.allclose(frozen_scaler.mean_, refit_te.mean_, atol=1e-3)

    # Dedicated feature-specific train-only scalers for E1 (28) and E2 (25)
    scaler_e1 = StandardScaler().fit(df_tr[feats_e1])
    scaler_e2 = StandardScaler().fit(df_tr[feats_e2])
    assert np.allclose(scaler_e1.mean_, frozen_scaler.mean_[keep_e1], atol=1e-12)
    assert np.allclose(scaler_e1.scale_, frozen_scaler.scale_[keep_e1], atol=1e-12)
    assert np.allclose(scaler_e2.mean_, frozen_scaler.mean_[keep_e2], atol=1e-12)
    assert np.allclose(scaler_e2.scale_, frozen_scaler.scale_[keep_e2], atol=1e-12)

    X_tr_raw_29 = X_tr_29_df.to_numpy(dtype=float)
    X_tr_std_29 = frozen_scaler.transform(X_tr_29_df)
    X_te_raw_29 = X_te_29_df.to_numpy(dtype=float)
    X_te_std_29 = frozen_scaler.transform(X_te_29_df)

    # Verify sliced vs feature-specific transform identity
    assert np.allclose(scaler_e1.transform(df_te[feats_e1]), X_te_std_29[:, keep_e1], atol=1e-12)
    assert np.allclose(scaler_e2.transform(df_te[feats_e2]), X_te_std_29[:, keep_e2], atol=1e-12)

    # Reset index positional mapping on df_te so positional indexing matches X_te_*
    df_te = df_te.reset_index(drop=True)
    df_te["_pos"] = np.arange(len(df_te), dtype=int)

    return {
        "df_tr": df_tr.reset_index(drop=True),
        "df_va": df_va.reset_index(drop=True),
        "df_te": df_te,
        "feats29": feats29,
        "feats_e1": feats_e1,
        "feats_e2": feats_e2,
        "keep_e1": keep_e1,
        "keep_e2": keep_e2,
        "mask_idx": mask_idx,
        "frozen_scaler": frozen_scaler,
        "scaler_e1": scaler_e1,
        "scaler_e2": scaler_e2,
        "X_tr_raw_29": X_tr_raw_29,
        "X_tr_std_29": X_tr_std_29,
        "X_te_raw_29": X_te_raw_29,
        "X_te_std_29": X_te_std_29,
    }


def _baseline_perm_indices(n_rows: int, seed: int) -> np.ndarray:
    """Match Phase 2B permutation rule (seed 42 preserves frozen test_indices order)."""
    if seed == 42:
        return np.arange(n_rows, dtype=int)
    return np.random.default_rng(seed).permutation(n_rows)


def build_e3_positions(
    df_te: pd.DataFrame,
    seed: int,
    variant: str,
) -> np.ndarray:
    """Build positional index array into df_te for E3 variants."""
    rng = np.random.default_rng(seed)
    mal = df_te[df_te["_y"] == 1]
    ben_pos = df_te[df_te["_y"] == 0]["_pos"].to_numpy()

    if variant in ("1dump_early", "1dump_mid", "1dump_late"):
        target_dump = {"1dump_early": 1, "1dump_mid": 5, "1dump_late": 10}[variant]
        mal_pos = mal[mal["_dump_num"] == target_dump]["_pos"].to_numpy()
        assert len(mal_pos) == 557
        ben_sel = rng.choice(ben_pos, size=438, replace=False)
        pos = np.concatenate([mal_pos, ben_sel])
    elif variant == "1dump_random":
        # Pick 1 dump per run_id deterministically in sorted run_id order
        sel = []
        for _, grp in mal.groupby("_run_id", sort=True):
            sel.append(int(rng.choice(grp["_pos"].to_numpy())))
        mal_pos = np.asarray(sel, dtype=int)
        assert len(mal_pos) == 557
        ben_sel = rng.choice(ben_pos, size=438, replace=False)
        pos = np.concatenate([mal_pos, ben_sel])
    elif variant == "length_matched_10x":
        runs = sorted(mal["_run_id"].unique().tolist())
        chosen_runs = rng.choice(runs, size=56, replace=False)
        mal_pos = mal[mal["_run_id"].isin(chosen_runs)]["_pos"].to_numpy()
        assert len(mal_pos) == 560
        ben_sel = rng.choice(ben_pos, size=440, replace=False)
        pos = np.concatenate([mal_pos, ben_sel])
    elif variant in ("1dump_early_full_benign", "1dump_random_full_benign"):
        if variant == "1dump_early_full_benign":
            mal_pos = mal[mal["_dump_num"] == 1]["_pos"].to_numpy()
        else:
            sel = [int(rng.choice(grp["_pos"].to_numpy())) for _, grp in mal.groupby("_run_id", sort=True)]
            mal_pos = np.asarray(sel, dtype=int)
        assert len(mal_pos) == 557
        pos = np.concatenate([mal_pos, ben_pos])
    else:
        raise ValueError(f"Unknown E3 variant: {variant}")

    return rng.permutation(pos)


def build_e4_positions(df_te: pd.DataFrame, seed: int) -> np.ndarray:
    """Build contiguous 10-dump malware blocks (-1..-10) with deterministic 558-slot benign interleaving."""
    rng = np.random.default_rng(seed)
    mal = df_te[df_te["_y"] == 1]
    ben_pos = rng.permutation(df_te[df_te["_y"] == 0]["_pos"].to_numpy())
    assert len(ben_pos) == 4385

    runs = sorted(mal["_run_id"].unique().tolist())
    assert len(runs) == 557
    perm_runs = rng.permutation(runs)

    # 558 inter-block slots around 557 malware blocks: 479*8 + 79*7 = 3832 + 553 = 4385
    slot_sizes = np.array([8] * 479 + [7] * 79, dtype=int)
    assert int(slot_sizes.sum()) == 4385 and len(slot_sizes) == 558
    slot_sizes = rng.permutation(slot_sizes)

    run_blocks = {}
    for run_id, grp in mal.groupby("_run_id", sort=False):
        grp_sorted = grp.sort_values("_dump_num", ascending=True)
        assert grp_sorted["_dump_num"].tolist() == list(range(1, 11))
        run_blocks[run_id] = grp_sorted["_pos"].to_numpy()

    ordered_chunks: List[np.ndarray] = []
    b_cursor = 0
    for i in range(557):
        sz = int(slot_sizes[i])
        ordered_chunks.append(ben_pos[b_cursor : b_cursor + sz])
        b_cursor += sz
        ordered_chunks.append(run_blocks[str(perm_runs[i])])
    sz_last = int(slot_sizes[557])
    ordered_chunks.append(ben_pos[b_cursor : b_cursor + sz_last])
    b_cursor += sz_last
    assert b_cursor == 4385

    out = np.concatenate(ordered_chunks)
    assert len(out) == 9955
    assert len(set(out.tolist())) == 9955
    return out


def build_s1_positions(df_te: pd.DataFrame, seed: int, variant: str) -> np.ndarray:
    """Build positional index array for S1 (Excl 70 shared-SHA256 vs 70-row matched control)."""
    rng = np.random.default_rng(seed)
    shared_set = set(SHARED_TRAIN_TEST_SHA256)
    if variant == "excl70":
        keep_mask = ~df_te["_sha256"].isin(shared_set).to_numpy()
        pos = df_te.loc[keep_mask, "_pos"].to_numpy()
        assert len(pos) == 9885
    elif variant == "matched_control":
        spy180 = df_te[(df_te["Category"] == "Spyware-180solutions") & (~df_te["_sha256"].isin(shared_set))]
        cand_runs = sorted(spy180["_run_id"].unique().tolist())
        assert len(cand_runs) == 193
        drop_runs = set(rng.choice(cand_runs, size=7, replace=False).tolist())
        keep_mask = ~df_te["_run_id"].isin(drop_runs).to_numpy()
        pos = df_te.loc[keep_mask, "_pos"].to_numpy()
        assert len(pos) == 9885
    else:
        raise ValueError(f"Unknown S1 variant: {variant}")
    return rng.permutation(pos)


def apply_e5_masking(
    X_ordered: np.ndarray,
    ctx: Dict[str, Any],
    representation: str,
    mask_mode: str,
    seed: int,
) -> np.ndarray:
    """Apply E5a (neutral zero/mu_train) or E5b (train-marginal sampling) to svcscan indices [0,1,13,16]."""
    X_out = X_ordered.copy()
    mask_idx = ctx["mask_idx"]
    mu_train = ctx["frozen_scaler"].mean_[mask_idx]

    if mask_mode == "zero":
        if representation == "std":
            X_out[:, mask_idx] = 0.0
            assert np.all(X_out[:, mask_idx] == 0.0)
        elif representation == "raw":
            X_out[:, mask_idx] = mu_train
            assert np.allclose(X_out[:, mask_idx], mu_train, atol=1e-12)
        else:
            raise ValueError(representation)
    elif mask_mode == "train_marginal":
        # Dedicated deterministic RNG independent of row permutation so std/raw share exact sampled indices
        rng = np.random.default_rng(seed + 10000)
        n_rows = len(X_out)
        n_tr = len(ctx["X_tr_raw_29"])
        sampled_tr_rows = rng.integers(0, n_tr, size=(n_rows, len(mask_idx)))
        src = ctx["X_tr_std_29"] if representation == "std" else ctx["X_tr_raw_29"]
        for k, col_idx in enumerate(mask_idx):
            col_vals = src[sampled_tr_rows[:, k], col_idx]
            X_out[:, col_idx] = col_vals
            # Assert strictly zero test values used outside training support
            assert np.isin(X_out[:, col_idx], src[:, col_idx]).all()
    else:
        raise ValueError(f"Unknown E5 mask_mode: {mask_mode}")
    return X_out


def _subset_binary_block(
    y_true: List[int],
    y_pred_raw: List[Optional[int]],
    indices: List[int],
    expected_label: int,
) -> Dict[str, Any]:
    """Compute exact raw + forced-decision accuracy/recall on a single-class subset."""
    n = len(indices)
    if n == 0:
        return {
            "count": 0,
            "expected_label": expected_label,
            "correct": 0,
            "wrong_pred": 0,
            "abstained": 0,
            "predicted": 0,
            "recall_forced": None,
            "coverage": None,
            "abstention_rate": None,
            "covered_recall": None,
        }
    correct = 0
    wrong_pred = 0
    abstained = 0
    for i in indices:
        yt = y_true[i]
        assert yt == expected_label
        yp = y_pred_raw[i]
        if yp is None:
            abstained += 1
        elif yp == expected_label:
            correct += 1
        else:
            wrong_pred += 1
    predicted = correct + wrong_pred
    assert predicted + abstained == n
    return {
        "count": n,
        "expected_label": expected_label,
        "correct": correct,
        "wrong_pred": wrong_pred,
        "abstained": abstained,
        "predicted": predicted,
        "recall_forced": correct / n,
        "coverage": predicted / n,
        "abstention_rate": abstained / n,
        "covered_recall": (correct / predicted) if predicted > 0 else 0.0,
    }


def evaluate_sensitivity_stream(
    X: np.ndarray,
    y: np.ndarray,
    run_ids: Sequence[str],
    learner_factory: Callable[[Any], Any],
    dataset_name: str,
    window_size: int = WINDOW_SIZE,
) -> Dict[str, Any]:
    """Run strict predict -> evaluate -> ADWIN observe -> train over numpy arrays."""
    stream = NumpyStream(X, y, dataset_name=dataset_name)
    schema = stream.get_schema()
    learner = learner_factory(schema)
    adwin = ADWIN(delta=0.002)

    y_true_list: List[int] = []
    y_pred_raw_list: List[Optional[int]] = []
    first_mal_idx: List[int] = []
    subseq_mal_idx: List[int] = []
    all_mal_idx: List[int] = []
    benign_idx: List[int] = []
    seen_runs = set()

    drift_alerts: List[int] = []
    predict_time_sec = 0.0
    train_time_sec = 0.0
    t_start = time.perf_counter()

    try:
        idx = 0
        while stream.has_more_instances():
            instance = stream.next_instance()
            yt = int(instance.y_index)

            t_p0 = time.perf_counter()
            yp_raw = learner.predict(instance)
            t_p1 = time.perf_counter()
            predict_time_sec += t_p1 - t_p0

            yp = int(yp_raw) if yp_raw is not None else None
            y_true_list.append(yt)
            y_pred_raw_list.append(yp)

            if yt == 1:
                rid = str(run_ids[idx])
                all_mal_idx.append(idx)
                if rid not in seen_runs:
                    seen_runs.add(rid)
                    first_mal_idx.append(idx)
                else:
                    subseq_mal_idx.append(idx)
            else:
                benign_idx.append(idx)

            err = 0.0 if (yp is not None and yp == yt) else 1.0
            adwin.add_element(err)
            if adwin.detected_change():
                drift_alerts.append(idx)

            t_l0 = time.perf_counter()
            learner.train(instance)
            t_l1 = time.perf_counter()
            train_time_sec += t_l1 - t_l0

            idx += 1
    finally:
        shutdown_moa_executor(learner)

    elapsed = time.perf_counter() - t_start
    metrics = compute_classification_metrics(y_true_list, y_pred_raw_list, abstention_policy="incorrect")

    n_eval = metrics["evaluated_instances"]
    assert n_eval == len(X)
    assert len(first_mal_idx) + len(subseq_mal_idx) == len(all_mal_idx)
    assert len(all_mal_idx) + len(benign_idx) == n_eval

    first_blk = _subset_binary_block(y_true_list, y_pred_raw_list, first_mal_idx, expected_label=1)
    subseq_blk = _subset_binary_block(y_true_list, y_pred_raw_list, subseq_mal_idx, expected_label=1)
    all_mal_blk = _subset_binary_block(y_true_list, y_pred_raw_list, all_mal_idx, expected_label=1)
    ben_blk = _subset_binary_block(y_true_list, y_pred_raw_list, benign_idx, expected_label=0)
    ben_blk["benign_execution_ids_available"] = False
    ben_blk["benign_provenance_note"] = BENIGN_PROVENANCE_NOTE

    # Cross-check block sums against global confusion matrix
    cm = metrics["confusion_matrix"]
    assert all_mal_blk["correct"] == cm["tp"]
    assert ben_blk["correct"] == cm["tn"]
    assert first_blk["correct"] + subseq_blk["correct"] == cm["tp"]

    metrics.update({
        "elapsed_time_sec": elapsed,
        "predict_time_sec": predict_time_sec,
        "train_time_sec": train_time_sec,
        "throughput_inst_sec": (n_eval / elapsed) if elapsed > 0 else 0.0,
        "latency_us_per_instance": (elapsed / n_eval * 1e6) if n_eval > 0 else 0.0,
        "predict_latency_us": (predict_time_sec / n_eval * 1e6) if n_eval > 0 else 0.0,
        "train_latency_us": (train_time_sec / n_eval * 1e6) if n_eval > 0 else 0.0,
        "adwin_alert_count": len(drift_alerts),
        "adwin_alert_indices": drift_alerts,
        "repeated_observation_blocks": {
            "first_malware_obs": first_blk,
            "subsequent_malware_obs": subseq_blk,
            "all_malware_obs": all_mal_blk,
            "benign_only": ben_blk,
        },
    })
    return metrics


def make_learner_specs(seed: int) -> Dict[str, Tuple[Callable[[Any], Any], Dict[str, Any]]]:
    """Return canonical learner factories preserving exact Phase 2B hyperparameters."""
    return {
        "HoeffdingTree": (
            lambda schema: HoeffdingTree(schema=schema, random_seed=0),
            {"classifier": "HoeffdingTree", "leaf_prediction": "NaiveBayesAdaptive", "random_seed": 0},
        ),
        "HoeffdingTree_MajorityClass": (
            lambda schema: HoeffdingTree(schema=schema, leaf_prediction="MajorityClass", random_seed=0),
            {"classifier": "HoeffdingTree", "leaf_prediction": "MajorityClass", "random_seed": 0},
        ),
        "AdaptiveRandomForest_15_1core": (
            lambda schema, s=seed: AdaptiveRandomForestClassifier(
                schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=s
            ),
            {"classifier": "AdaptiveRandomForestClassifier", "ensemble_size": 15, "number_of_jobs": 1, "random_seed": seed},
        ),
        "OnlineBagging_15_1core": (
            lambda schema, s=seed: OnlineBagging(
                schema=schema, ensemble_size=15, number_of_jobs=1, random_seed=s
            ),
            {"classifier": "OnlineBagging", "ensemble_size": 15, "number_of_jobs": 1, "random_seed": seed},
        ),
    }


def _build_condition_catalog() -> List[Tuple[str, str, str]]:
    """Return ordered list of (representation, experiment_id, builder_key)."""
    std_conditions = [
        ("std", "Baseline_29", "baseline_29"),
        ("std", "E1_Excl_nservices", "e1_excl_nservices"),
        ("std", "E2_Excl_all_svcscan", "e2_excl_all_svcscan"),
        ("std", "E3a_1Dump_Early", "e3_1dump_early"),
        ("std", "E3a_1Dump_Mid", "e3_1dump_mid"),
        ("std", "E3a_1Dump_Late", "e3_1dump_late"),
        ("std", "E3a_1Dump_Random", "e3_1dump_random"),
        ("std", "E3a_LengthMatched_10x", "e3_length_matched_10x"),
        ("std", "E3b_1Dump_Early_FullBenign", "e3_1dump_early_full_benign"),
        ("std", "E3b_1Dump_Random_FullBenign", "e3_1dump_random_full_benign"),
        ("std", "E4_Contiguous_Grouped", "e4_contiguous_grouped"),
        ("std", "E5a_Masked_Zero", "e5_zero"),
        ("std", "E5b_TrainMarginal", "e5_train_marginal"),
        ("std", "S1_Excl70_SharedSHA256", "s1_excl70"),
        ("std", "S1_MatchedControl", "s1_matched_control"),
    ]
    raw_conditions = [
        ("raw", "Baseline_29", "baseline_29"),
        ("raw", "E1_Excl_nservices", "e1_excl_nservices"),
        ("raw", "E2_Excl_all_svcscan", "e2_excl_all_svcscan"),
        ("raw", "E3a_1Dump_Random", "e3_1dump_random"),
        ("raw", "E3a_LengthMatched_10x", "e3_length_matched_10x"),
        ("raw", "E3b_1Dump_Random_FullBenign", "e3_1dump_random_full_benign"),
        ("raw", "E4_Contiguous_Grouped", "e4_contiguous_grouped"),
        ("raw", "E5a_Masked_TrainMean", "e5_zero"),
        ("raw", "E5b_TrainMarginal", "e5_train_marginal"),
        ("raw", "S1_Excl70_SharedSHA256", "s1_excl70"),
        ("raw", "S1_MatchedControl", "s1_matched_control"),
    ]
    return std_conditions + raw_conditions


def prepare_condition_data(
    ctx: Dict[str, Any],
    representation: str,
    builder_key: str,
    seed: int,
) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    """Build (X, y, run_ids) deterministically for a condition and seed."""
    df_te = ctx["df_te"]
    n_te = len(df_te)

    # 1. Row ordering / selection
    if builder_key in ("baseline_29", "e1_excl_nservices", "e2_excl_all_svcscan", "e5_zero", "e5_train_marginal"):
        pos = _baseline_perm_indices(n_te, seed)
    elif builder_key.startswith("e3_"):
        pos = build_e3_positions(df_te, seed, builder_key.replace("e3_", ""))
    elif builder_key == "e4_contiguous_grouped":
        pos = build_e4_positions(df_te, seed)
    elif builder_key == "s1_excl70":
        pos = build_s1_positions(df_te, seed, "excl70")
    elif builder_key == "s1_matched_control":
        pos = build_s1_positions(df_te, seed, "matched_control")
    else:
        raise ValueError(f"Unknown builder_key: {builder_key}")

    sub_df = df_te.iloc[pos]
    y = sub_df["_y"].to_numpy(dtype=int)
    run_ids = sub_df["_run_id"].astype(str).tolist()

    # 2. Feature matrix selection & representation scaling (zero test-fit)
    if builder_key == "e1_excl_nservices":
        cols = ctx["feats_e1"]
        X_raw = sub_df[cols].to_numpy(dtype=float)
        X = ctx["scaler_e1"].transform(sub_df[cols]) if representation == "std" else X_raw
    elif builder_key == "e2_excl_all_svcscan":
        cols = ctx["feats_e2"]
        X_raw = sub_df[cols].to_numpy(dtype=float)
        X = ctx["scaler_e2"].transform(sub_df[cols]) if representation == "std" else X_raw
    else:
        base_29 = ctx["X_te_std_29"] if representation == "std" else ctx["X_te_raw_29"]
        X = base_29[pos].copy()
        if builder_key == "e5_zero":
            X = apply_e5_masking(X, ctx, representation, "zero", seed)
        elif builder_key == "e5_train_marginal":
            X = apply_e5_masking(X, ctx, representation, "train_marginal", seed)

    assert len(X) == len(y) == len(run_ids)
    return X, y, run_ids


def _stats(vals: List[float]) -> Dict[str, Optional[float]]:
    clean = [float(v) for v in vals if v is not None]
    if not clean:
        return {"mean": None, "std": None, "median": None, "min": None, "max": None}
    arr = np.asarray(clean, dtype=float)
    return {
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
        "median": float(np.median(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
    }


def _aggregate_summary(per_seed: List[Dict[str, Any]], catalog: List[Tuple[str, str, str]]) -> List[Dict[str, Any]]:
    rows = []
    for rep, exp_id, _ in catalog:
        for lname in LEARNER_ORDER:
            sub = [
                r for r in per_seed
                if r["representation"] == rep and r["experiment_id"] == exp_id and r["learner"] == lname
            ]
            assert len(sub) == len(SEEDS)
            cm_mean = {
                k: float(np.mean([r["confusion_matrix"][k] for r in sub]))
                for k in ("tn", "fp", "fn", "tp")
            }
            blk_summary = {}
            for bname in ("first_malware_obs", "subsequent_malware_obs", "all_malware_obs", "benign_only"):
                cnts = [r["repeated_observation_blocks"][bname]["count"] for r in sub]
                recs = [r["repeated_observation_blocks"][bname]["recall_forced"] for r in sub]
                covs = [r["repeated_observation_blocks"][bname]["coverage"] for r in sub]
                abst = [r["repeated_observation_blocks"][bname]["abstention_rate"] for r in sub]
                blk_summary[bname] = {
                    "count_mean": float(np.mean(cnts)),
                    "recall_forced": _stats(recs),
                    "coverage": _stats(covs),
                    "abstention_rate": _stats(abst),
                }
            rows.append({
                "representation": rep,
                "experiment_id": exp_id,
                "learner": lname,
                "n_seeds": len(sub),
                "seeds": SEEDS,
                "evaluated_instances": sub[0]["evaluated_instances"],
                "feature_count": sub[0]["feature_count"],
                "accuracy": _stats([r["accuracy"] for r in sub]),
                "macro_f1": _stats([r["macro_f1"] for r in sub]),
                "malware_precision": _stats([r["malware_precision"] for r in sub]),
                "malware_recall": _stats([r["malware_recall"] for r in sub]),
                "malware_f1": _stats([r["malware_f1"] for r in sub]),
                "benign_precision": _stats([r["benign_precision"] for r in sub]),
                "benign_recall": _stats([r["benign_recall"] for r in sub]),
                "benign_f1": _stats([r["benign_f1"] for r in sub]),
                "coverage": _stats([r["coverage"] for r in sub]),
                "abstention_rate": _stats([r["abstention_rate"] for r in sub]),
                "abstention_count_mean": float(np.mean([r["abstention_count"] for r in sub])),
                "adwin_alert_count": _stats([r["adwin_alert_count"] for r in sub]),
                "throughput_inst_sec": _stats([r["throughput_inst_sec"] for r in sub]),
                "elapsed_time_sec": _stats([r["elapsed_time_sec"] for r in sub]),
                "confusion_matrix_mean": cm_mean,
                "confusion_matrix_seed42": sub[0]["confusion_matrix"],
                "repeated_observation_blocks": blk_summary,
                "benign_execution_ids_available": False,
            })
    return rows


def main(seeds_override: Optional[List[int]] = None) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    handoff_dir = os.environ.get("HANDOFF_DIR")
    if not handoff_dir:
        raise EnvironmentError("HANDOFF_DIR environment variable must be set.")

    seeds = seeds_override if seeds_override is not None else SEEDS
    hashes_before = _snapshot_protected_hashes(handoff_dir)
    ctx = load_and_verify_context(handoff_dir)
    catalog = _build_condition_catalog()

    # Dedicated 1-pass JVM warm-up before timed runs (discarded)
    X_w, y_w, r_w = prepare_condition_data(ctx, "std", "baseline_29", 42)
    _ = evaluate_sensitivity_stream(
        X_w[:500], y_w[:500], r_w[:500],
        lambda s: HoeffdingTree(schema=s, random_seed=0),
        dataset_name="JVM_Warmup",
    )

    per_seed_records: List[Dict[str, Any]] = []
    total_runs = len(catalog) * len(seeds) * len(LEARNER_ORDER)
    run_counter = 0
    t_suite_start = time.perf_counter()

    for rep, exp_id, builder_key in catalog:
        for seed in seeds:
            X, y, run_ids = prepare_condition_data(ctx, rep, builder_key, seed)
            specs = make_learner_specs(seed)
            for lname in LEARNER_ORDER:
                factory, cfg = specs[lname]
                res = evaluate_sensitivity_stream(
                    X, y, run_ids, factory, dataset_name=f"{exp_id}_{rep}_s{seed}"
                )
                res["representation"] = rep
                res["experiment_id"] = exp_id
                res["builder_key"] = builder_key
                res["learner"] = lname
                res["seed"] = seed
                res["feature_count"] = int(X.shape[1])
                res["configuration"] = cfg
                res["benign_execution_ids_available"] = False
                res["benign_provenance_note"] = BENIGN_PROVENANCE_NOTE
                per_seed_records.append(res)
                run_counter += 1
        print(
            f"[{run_counter:3d}/{total_runs}] Completed {rep:3s} | {exp_id:28s} "
            f"(elapsed {time.perf_counter() - t_suite_start:.1f}s)",
            flush=True,
        )

    # Seed reproducibility check: repeat E5b_TrainMarginal (std, seed=42, ARF-15 1core)
    X_rep, y_rep, r_rep = prepare_condition_data(ctx, "std", "e5_train_marginal", 42)
    rep_factory, _ = make_learner_specs(42)["AdaptiveRandomForest_15_1core"]
    rep_check = evaluate_sensitivity_stream(X_rep, y_rep, r_rep, rep_factory, dataset_name="SeedRepro_Check")
    orig_match = [
        r for r in per_seed_records
        if r["representation"] == "std"
        and r["experiment_id"] == "E5b_TrainMarginal"
        and r["learner"] == "AdaptiveRandomForest_15_1core"
        and r["seed"] == 42
    ][0]
    assert rep_check["confusion_matrix"] == orig_match["confusion_matrix"]
    assert abs(rep_check["macro_f1"] - orig_match["macro_f1"]) < 1e-12
    assert rep_check["adwin_alert_count"] == orig_match["adwin_alert_count"]

    summary_rows = _aggregate_summary(per_seed_records, catalog)

    # Verify protected files unchanged
    hashes_after = _snapshot_protected_hashes(handoff_dir)
    assert hashes_before == hashes_after, "Protected input or benchmark artifact changed during run!"

    out_json = os.path.join(OUT_DIR, "sensitivity_study_results.json")
    payload = {
        "metadata": {
            "seeds": seeds,
            "learners": LEARNER_ORDER,
            "svcscan_csv_all": SVCSCAN_CSV_ALL,
            "svcscan_schema_29": SVCSCAN_SCHEMA_29,
            "shared_train_test_sha256": list(SHARED_TRAIN_TEST_SHA256),
            "protected_sha256_before": hashes_before,
            "protected_sha256_after": hashes_after,
            "seed_reproducibility_check_passed": True,
            "total_timed_runs": run_counter,
            "suite_elapsed_sec": time.perf_counter() - t_suite_start,
            "benign_provenance_note": BENIGN_PROVENANCE_NOTE,
        },
        "summary": summary_rows,
        "per_seed": per_seed_records,
    }
    with open(out_json, "w") as f:
        json.dump(payload, f, indent=2)

    out_summary_csv = os.path.join(OUT_DIR, "sensitivity_study_summary.csv")
    sum_fields = [
        "representation", "experiment_id", "learner", "n_seeds", "evaluated_instances", "feature_count",
        "acc_mean", "acc_std", "macro_f1_mean", "macro_f1_std",
        "mal_prec_mean", "mal_rec_mean", "mal_f1_mean",
        "ben_prec_mean", "ben_rec_mean", "ben_f1_mean",
        "coverage_mean", "abstention_rate_mean", "abstention_count_mean",
        "adwin_alerts_mean", "throughput_mean", "elapsed_sec_mean",
        "cm_seed42_tn", "cm_seed42_fp", "cm_seed42_fn", "cm_seed42_tp",
    ]
    with open(out_summary_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sum_fields)
        w.writeheader()
        for r in summary_rows:
            cm42 = r["confusion_matrix_seed42"]
            w.writerow({
                "representation": r["representation"],
                "experiment_id": r["experiment_id"],
                "learner": r["learner"],
                "n_seeds": r["n_seeds"],
                "evaluated_instances": r["evaluated_instances"],
                "feature_count": r["feature_count"],
                "acc_mean": f"{r['accuracy']['mean']:.6f}",
                "acc_std": f"{r['accuracy']['std']:.6f}",
                "macro_f1_mean": f"{r['macro_f1']['mean']:.6f}",
                "macro_f1_std": f"{r['macro_f1']['std']:.6f}",
                "mal_prec_mean": f"{r['malware_precision']['mean']:.6f}",
                "mal_rec_mean": f"{r['malware_recall']['mean']:.6f}",
                "mal_f1_mean": f"{r['malware_f1']['mean']:.6f}",
                "ben_prec_mean": f"{r['benign_precision']['mean']:.6f}",
                "ben_rec_mean": f"{r['benign_recall']['mean']:.6f}",
                "ben_f1_mean": f"{r['benign_f1']['mean']:.6f}",
                "coverage_mean": f"{r['coverage']['mean']:.6f}",
                "abstention_rate_mean": f"{r['abstention_rate']['mean']:.6f}",
                "abstention_count_mean": f"{r['abstention_count_mean']:.2f}",
                "adwin_alerts_mean": f"{r['adwin_alert_count']['mean']:.2f}",
                "throughput_mean": f"{r['throughput_inst_sec']['mean']:.2f}",
                "elapsed_sec_mean": f"{r['elapsed_time_sec']['mean']:.4f}",
                "cm_seed42_tn": cm42["tn"],
                "cm_seed42_fp": cm42["fp"],
                "cm_seed42_fn": cm42["fn"],
                "cm_seed42_tp": cm42["tp"],
            })

    out_blocks_csv = os.path.join(OUT_DIR, "repeated_observation_metrics.csv")
    blk_fields = [
        "representation", "experiment_id", "learner", "block_name",
        "count_mean", "recall_forced_mean", "recall_forced_std",
        "coverage_mean", "abstention_rate_mean", "benign_execution_ids_available",
    ]
    with open(out_blocks_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=blk_fields)
        w.writeheader()
        for r in summary_rows:
            for bname, bstats in r["repeated_observation_blocks"].items():
                rf_m = bstats["recall_forced"]["mean"]
                rf_s = bstats["recall_forced"]["std"]
                cov_m = bstats["coverage"]["mean"]
                abs_m = bstats["abstention_rate"]["mean"]
                w.writerow({
                    "representation": r["representation"],
                    "experiment_id": r["experiment_id"],
                    "learner": r["learner"],
                    "block_name": bname,
                    "count_mean": f"{bstats['count_mean']:.2f}",
                    "recall_forced_mean": "" if rf_m is None else f"{rf_m:.6f}",
                    "recall_forced_std": "" if rf_s is None else f"{rf_s:.6f}",
                    "coverage_mean": "" if cov_m is None else f"{cov_m:.6f}",
                    "abstention_rate_mean": "" if abs_m is None else f"{abs_m:.6f}",
                    "benign_execution_ids_available": "False",
                })

    print(f"Saved -> {out_json}")
    print(f"Saved -> {out_summary_csv}")
    print(f"Saved -> {out_blocks_csv}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Stage 1B Sensitivity Study E1-E5 + S1.")
    parser.add_argument("--dry-verify-only", action="store_true", help="Run pre-flight checks only.")
    args = parser.parse_args()
    if args.dry_verify_only:
        h = os.environ.get("HANDOFF_DIR")
        if not h:
            raise EnvironmentError("HANDOFF_DIR must be set.")
        load_and_verify_context(h)
        print("Dry verification passed.")
    else:
        main()
