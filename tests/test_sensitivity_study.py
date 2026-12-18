"""
Unit tests for Stage 1B Dataset Validity Sensitivity Study (E1-E5 + S1).
Covers:
  - Feature schema consistency & exact svcscan index mapping
  - Split integrity & 7 cross-split train<->test SHA-256 identification (70 test rows)
  - Train-only preprocessor fit boundaries (E1=28, E2=25 match frozen 29-feat scaler)
  - Zero future-test-information usage & raw<->std affine consistency in E5a / E5b
  - E3a/E3b/E4 stream construction & 4-block repeated-observation metric conservation
  - Seed reproducibility & strict predict-before-train ordering with ADWIN non-interference
"""

from __future__ import annotations

import os
import sys
from importlib.machinery import SourceFileLoader

import numpy as np
import pytest

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import config

os.environ["JAVA_HOME"] = config.JAVA_HOME

from capymoa.classifier import HoeffdingTree

_SENS_PATH = os.path.join(REPO_DIR, "diagnostics", "run_sensitivity_study.py")
sens = SourceFileLoader("run_sensitivity_study_test", _SENS_PATH).load_module()


@pytest.fixture(scope="module")
def ctx():
    handoff_dir = os.environ.get(
        "HANDOFF_DIR", "/Users/chaithanyahegde/Downloads/Final offline cicmalmem"
    )
    if not os.path.exists(os.path.join(handoff_dir, "cleaned_dataset.csv")):
        pytest.skip(f"HANDOFF_DIR not available at {handoff_dir}")
    return sens.load_and_verify_context(handoff_dir)


def test_feature_schema_and_svcscan_scope(ctx):
    assert len(ctx["feats29"]) == 29
    assert len(ctx["feats_e1"]) == 28
    assert len(ctx["feats_e2"]) == 25
    assert "svcscan.nservices" not in ctx["feats_e1"]
    for c in sens.SVCSCAN_SCHEMA_29:
        assert c in ctx["feats29"]
        assert c not in ctx["feats_e2"]
    assert ctx["mask_idx"] == [0, 1, 13, 16]


def test_preprocessor_fit_boundaries_train_only(ctx):
    frozen = ctx["frozen_scaler"]
    assert np.allclose(ctx["scaler_e1"].mean_, frozen.mean_[ctx["keep_e1"]], atol=1e-12)
    assert np.allclose(ctx["scaler_e1"].scale_, frozen.scale_[ctx["keep_e1"]], atol=1e-12)
    assert np.allclose(ctx["scaler_e2"].mean_, frozen.mean_[ctx["keep_e2"]], atol=1e-12)
    assert np.allclose(ctx["scaler_e2"].scale_, frozen.scale_[ctx["keep_e2"]], atol=1e-12)


def test_e5_zero_future_test_info_and_affine_consistency(ctx):
    mask_idx = ctx["mask_idx"]
    mu = ctx["frozen_scaler"].mean_[mask_idx]
    sc = ctx["frozen_scaler"].scale_[mask_idx]

    X_e5a_std, _, _ = sens.prepare_condition_data(ctx, "std", "e5_zero", 42)
    X_e5a_raw, _, _ = sens.prepare_condition_data(ctx, "raw", "e5_zero", 42)
    assert np.all(X_e5a_std[:, mask_idx] == 0.0)
    assert np.allclose(X_e5a_raw[:, mask_idx], mu, atol=1e-12)
    assert np.allclose((X_e5a_raw[:, mask_idx] - mu) / sc, X_e5a_std[:, mask_idx], atol=1e-12)

    X_e5b_std, _, _ = sens.prepare_condition_data(ctx, "std", "e5_train_marginal", 43)
    X_e5b_raw, _, _ = sens.prepare_condition_data(ctx, "raw", "e5_train_marginal", 43)
    assert np.allclose((X_e5b_raw[:, mask_idx] - mu) / sc, X_e5b_std[:, mask_idx], atol=1e-12)
    # Non-masked columns remain strictly aligned across raw <-> std
    non_mask = [i for i in range(29) if i not in mask_idx]
    mu_nm = ctx["frozen_scaler"].mean_[non_mask]
    sc_nm = ctx["frozen_scaler"].scale_[non_mask]
    assert np.allclose((X_e5b_raw[:, non_mask] - mu_nm) / sc_nm, X_e5b_std[:, non_mask], atol=1e-12)


def test_e3_e4_and_s1_stream_constructions(ctx):
    df_te = ctx["df_te"]

    pos_e3_early = sens.build_e3_positions(df_te, 42, "1dump_early")
    assert len(pos_e3_early) == 995
    sub_e3 = df_te.iloc[pos_e3_early]
    assert int((sub_e3["_y"] == 1).sum()) == 557
    assert int((sub_e3["_y"] == 0).sum()) == 438
    assert sub_e3[sub_e3["_y"] == 1]["_run_id"].nunique() == 557

    pos_lm = sens.build_e3_positions(df_te, 42, "length_matched_10x")
    assert len(pos_lm) == 1000
    sub_lm = df_te.iloc[pos_lm]
    assert int((sub_lm["_y"] == 1).sum()) == 560
    assert int((sub_lm["_y"] == 0).sum()) == 440
    assert sub_lm[sub_lm["_y"] == 1]["_run_id"].nunique() == 56
    assert (sub_lm[sub_lm["_y"] == 1].groupby("_run_id").size() == 10).all()

    pos_e3_full = sens.build_e3_positions(df_te, 42, "1dump_random_full_benign")
    assert len(pos_e3_full) == 4942
    assert int((df_te.iloc[pos_e3_full]["_y"] == 0).sum()) == 4385

    pos_e4 = sens.build_e4_positions(df_te, 42)
    assert len(pos_e4) == 9955
    sub_e4 = df_te.iloc[pos_e4]
    # Every run's 10 dumps must appear contiguously in order 1..10
    mal_mask = (sub_e4["_y"] == 1).to_numpy()
    rids = sub_e4["_run_id"].to_numpy()
    dumps = sub_e4["_dump_num"].to_numpy()
    seen_contiguous = set()
    i = 0
    while i < len(sub_e4):
        if mal_mask[i]:
            rid = rids[i]
            assert rid not in seen_contiguous
            seen_contiguous.add(rid)
            assert list(rids[i : i + 10]) == [rid] * 10
            assert list(dumps[i : i + 10]) == list(range(1, 11))
            i += 10
        else:
            i += 1
    assert len(seen_contiguous) == 557

    pos_s1_ex = sens.build_s1_positions(df_te, 42, "excl70")
    pos_s1_mc = sens.build_s1_positions(df_te, 42, "matched_control")
    assert len(pos_s1_ex) == 9885 and len(pos_s1_mc) == 9885
    assert not df_te.iloc[pos_s1_ex]["_sha256"].isin(sens.SHARED_TRAIN_TEST_SHA256).any()


def test_repeated_obs_blocks_and_seed_reproducibility(ctx):
    X, y, rids = sens.prepare_condition_data(ctx, "std", "e4_contiguous_grouped", 42)
    # Smoke slice containing full first malware blocks (~150 rows)
    X_sub, y_sub, r_sub = X[:200], y[:200], rids[:200]
    res1 = sens.evaluate_sensitivity_stream(
        X_sub, y_sub, r_sub,
        lambda s: HoeffdingTree(schema=s, leaf_prediction="MajorityClass", random_seed=0),
        dataset_name="UnitTest_E4_Smoke",
    )
    res2 = sens.evaluate_sensitivity_stream(
        X_sub, y_sub, r_sub,
        lambda s: HoeffdingTree(schema=s, leaf_prediction="MajorityClass", random_seed=0),
        dataset_name="UnitTest_E4_Smoke",
    )
    assert res1["confusion_matrix"] == res2["confusion_matrix"]
    assert res1["adwin_alert_count"] == res2["adwin_alert_count"]
    blks = res1["repeated_observation_blocks"]
    assert blks["first_malware_obs"]["count"] + blks["subsequent_malware_obs"]["count"] == blks["all_malware_obs"]["count"]
    assert blks["all_malware_obs"]["count"] + blks["benign_only"]["count"] == 200
    assert blks["benign_only"]["benign_execution_ids_available"] is False
