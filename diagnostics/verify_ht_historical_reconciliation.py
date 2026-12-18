"""
Read-only static verification for historical dae7a90 Hoeffding Tree reconciliation.

Verifies arithmetic invariants from saved prediction arrays, element-by-element
baseline/ADWIN array equality, canonical Phase 1/2 baseline immutability, all six
frozen external dataset/split/preprocessor SHA-256 checksums, independent
reconstruction of historical ground_truths against cleaned_dataset.csv +
test_indices (2).npy when available, and canonical manuscript-safe wording without
importing CapyMOA, modifying files, or relying on bare assert statements (so all
checks remain active under python -O).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import pathlib
import sys

REPO_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_HANDOFF = pathlib.Path("/Users/chaithanyahegde/Downloads/Final offline cicmalmem")

FROZEN_ARTIFACTS_SHA256: tuple[tuple[str, str], ...] = (
    ("cleaned_dataset.csv", "313d8df17eee75da8a4426a7d4a730a5659baa8002d7e7d01c8612c7b040221f"),
    ("feature_schema (1).json", "555ccd911c38687a0e4bd5b7b5453b4a04debbe2ba8d25fd5ccebad0b0fe6c71"),
    ("preprocessor.joblib", "789e965e11c4f4e64b8448a29c7f96275584ce58dba09dfb978d706115f22d30"),
    ("train_indices (2).npy", "fa8674df190a4cf65feec0c69726a2276dc0378acd14324b1deaa7df6cfeb30f"),
    ("validation_indices (2).npy", "4aae32a0b5e2c39b8d737dcf1ecfb23050d651d3c6e0909b662f43d93669e660"),
    ("test_indices (2).npy", "14f3be1d54641e8bdf63384772676fe72877f24bede10e01ef29aaa5a2c81ee7"),
)

EXPECTED_CONCLUSION = "The discrepancy is explained at the artifact level but not at the algorithmic level."
EXPECTED_PARAGRAPH = (
    "A historical result committed in dae7a90 reports 99.36% forced accuracy and 99.73% coverage "
    "on the same 9,955-record test set. Independent recomputation of its saved predictions confirms "
    "9,891 correct predictions and 27 abstentions. Its covered-only accuracy is 99.63%. However, the "
    "full-run generating script and configuration could not be established. The associated metrics "
    "notebook demonstrates a default Hoeffding Tree configuration on a five-record example but does "
    "not prove that this configuration generated the full-run outputs. Consequently, the historical "
    "result is retained as an unresolved-provenance artifact and excluded from canonical baseline "
    "comparisons. The documented Phase 1/2 configuration remains the source of the reported 47.47% "
    "accuracy and 47.74% coverage."
)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_frozen_hashes(handoff_dir: pathlib.Path) -> tuple[str, list[str]]:
    expected_map = dict(FROZEN_ARTIFACTS_SHA256)
    manifest = json.loads(
        (REPO_DIR / "outputs/verified_v2/reproducibility_manifest.json").read_text(encoding="utf-8")
    )
    for name, info in manifest["dataset_artefacts"].items():
        _require(name in expected_map, f"Unexpected manifest dataset_artefacts entry: {name}")
        _require(
            info["sha256"] == expected_map[name],
            f"Manifest SHA-256 mismatch against recorded reference for {name}",
        )

    total_artifacts = len(FROZEN_ARTIFACTS_SHA256)
    verified_count = 0
    missing: list[str] = []
    per_artifact_lines: list[str] = []

    for idx, (name, expected_sha) in enumerate(FROZEN_ARTIFACTS_SHA256, start=1):
        fpath = handoff_dir / name
        if not fpath.is_file():
            missing.append(name)
            per_artifact_lines.append(f"FROZEN_ARTIFACT [{idx}/{total_artifacts}] {name}: NOT VERIFIED (missing)")
            continue
        actual_sha = _sha256(fpath)
        _require(
            actual_sha == expected_sha,
            f"Frozen artifact SHA-256 mismatch for {name}: expected {expected_sha}, got {actual_sha}",
        )
        verified_count += 1
        per_artifact_lines.append(f"FROZEN_ARTIFACT [{idx}/{total_artifacts}] {name}: VERIFIED ({actual_sha})")

    if missing:
        aggregate = f"NOT VERIFIED ({verified_count}/{total_artifacts} verified; missing: {', '.join(missing)})"
    else:
        aggregate = f"VERIFIED ({verified_count}/{total_artifacts})"
    return aggregate, per_artifact_lines


def _verify_ground_truths_against_dataset(handoff_dir: pathlib.Path, expected_gt: list[int]) -> str:
    dataset_path = handoff_dir / "cleaned_dataset.csv"
    indices_path = handoff_dir / "test_indices (2).npy"
    missing = [p.name for p in (dataset_path, indices_path) if not p.is_file()]
    if missing:
        return f"NOT VERIFIED (missing: {', '.join(missing)})"

    try:
        import numpy as np
    except ImportError:
        return "NOT VERIFIED (numpy unavailable)"

    test_indices = np.load(indices_path)
    _require(
        test_indices.ndim == 1 and test_indices.shape == (len(expected_gt),),
        f"Unexpected test_indices shape: {test_indices.shape}",
    )

    label_map = {"Benign": 0, "Malware": 1}
    dataset_labels: list[int] = []
    with dataset_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        _require(
            reader.fieldnames is not None and "Class" in reader.fieldnames,
            "cleaned_dataset.csv missing required 'Class' column",
        )
        for row_num, row in enumerate(reader):
            raw_cls = row["Class"]
            if raw_cls not in label_map:
                raise RuntimeError(f"Unexpected Class label {raw_cls!r} at row {row_num}")
            dataset_labels.append(label_map[raw_cls])

    reconstructed_gt: list[int] = []
    for pos, raw_idx in enumerate(test_indices):
        idx = int(raw_idx)
        _require(
            0 <= idx < len(dataset_labels),
            f"Out-of-range test index {idx} at position {pos} (dataset rows={len(dataset_labels)})",
        )
        reconstructed_gt.append(dataset_labels[idx])

    _require(
        reconstructed_gt == expected_gt,
        "Historical ground_truths do not match labels reconstructed from cleaned_dataset.csv + test_indices (2).npy",
    )
    return f"VERIFIED ({len(reconstructed_gt)}/{len(expected_gt)} exact match)"


def verify(dae7a90_dir: pathlib.Path, handoff_dir: pathlib.Path) -> None:
    base_json = dae7a90_dir / "outputs_metrics" / "online_streaming_results.json"
    drift_json = dae7a90_dir / "outputs_metrics" / "online_streaming_drift_results.json"
    if not base_json.is_file() or not drift_json.is_file():
        raise FileNotFoundError(
            f"Historical dae7a90 outputs_metrics JSONs not found under {dae7a90_dir}"
        )

    ht_b = json.loads(base_json.read_text(encoding="utf-8"))["HoeffdingTree"]
    ht_d = json.loads(drift_json.read_text(encoding="utf-8"))["HoeffdingTree"]

    yt_b, yp_b = ht_b["ground_truths"], ht_b["predictions"]
    yt_d, yp_d = ht_d["ground_truths"], ht_d["predictions"]

    _require(len(yt_b) == 9955 and len(yp_b) == 9955, f"Expected 9955 records, got {len(yt_b)}/{len(yp_b)}")
    _require(yt_b == yt_d, "Baseline vs ADWIN ground_truths differ")
    _require(yp_b == yp_d, "Baseline vs ADWIN predictions differ")
    _require(ht_d.get("drift_count") == 0, f"Expected drift_count == 0, got {ht_d.get('drift_count')!r}")
    _require(
        "delta" not in ht_d.get("drift_configuration", {}),
        "Expected ADWIN drift_configuration to omit delta in dae7a90 artifact",
    )

    tn = fp = abst_b = fn = tp = abst_m = 0
    for yt, yp in zip(yt_b, yp_b):
        if yt == 0:
            if yp is None:
                abst_b += 1
            elif yp == 0:
                tn += 1
            elif yp == 1:
                fp += 1
            else:
                raise RuntimeError(f"Unexpected prediction {yp!r} for Benign label")
        elif yt == 1:
            if yp is None:
                abst_m += 1
            elif yp == 0:
                fn += 1
            elif yp == 1:
                tp += 1
            else:
                raise RuntimeError(f"Unexpected prediction {yp!r} for Malware label")
        else:
            raise RuntimeError(f"Unexpected ground truth label {yt!r}")

    benign_total = tn + fp + abst_b
    malware_total = fn + tp + abst_m
    correct = tn + tp
    incorrect = fp + fn
    abstained = abst_b + abst_m
    covered = correct + incorrect
    total = covered + abstained

    _require(benign_total == 4385, f"Benign conservation failed: {benign_total} != 4385")
    _require(malware_total == 5570, f"Malware conservation failed: {malware_total} != 5570")
    _require(total == 9955, f"Total conservation failed: {total} != 9955")
    _require((tn, fp, abst_b) == (4344, 30, 11), f"Unexpected Benign CM row: {(tn, fp, abst_b)}")
    _require((fn, tp, abst_m) == (7, 5547, 16), f"Unexpected Malware CM row: {(fn, tp, abst_m)}")
    _require(correct == 9891, f"Unexpected correct count: {correct}")
    _require(incorrect == 37, f"Unexpected incorrect count: {incorrect}")
    _require(abstained == 27, f"Unexpected abstention count: {abstained}")

    forced_acc_pct = (correct / total) * 100.0
    coverage_pct = (covered / total) * 100.0
    covered_acc_pct = (correct / covered) * 100.0
    _require(round(forced_acc_pct, 2) == 99.36, f"Unexpected forced accuracy: {forced_acc_pct:.6f}%")
    _require(round(coverage_pct, 2) == 99.73, f"Unexpected coverage: {coverage_pct:.6f}%")
    _require(round(covered_acc_pct, 2) == 99.63, f"Unexpected covered accuracy: {covered_acc_pct:.6f}%")

    # Canonical Phase 1/2 check (read-only)
    canon = json.loads(
        (REPO_DIR / "outputs/verified_v2/consolidated_verified_results.json").read_text(encoding="utf-8")
    )
    ht_canon = next(
        (
            row for row in canon
            if row.get("experiment_suite") == "baseline" and row.get("learner") == "HoeffdingTree"
        ),
        None,
    )
    _require(ht_canon is not None, "Canonical Phase 1/2 HoeffdingTree entry not found")
    _require(
        abs(ht_canon["accuracy"] - 4726 / 9955) < 1e-12,
        f"Canonical HoeffdingTree accuracy mismatch: {ht_canon['accuracy']!r}",
    )
    _require(
        ht_canon["abstention_count"] == 5202,
        f"Canonical HoeffdingTree abstention mismatch: {ht_canon['abstention_count']!r}",
    )
    _require(
        round(ht_canon["coverage"] * 100.0, 2) == 47.74,
        f"Canonical HoeffdingTree coverage mismatch: {ht_canon['coverage']!r}",
    )

    frozen_status, frozen_lines = _verify_frozen_hashes(handoff_dir)
    gt_status = _verify_ground_truths_against_dataset(handoff_dir, yt_b)

    # Verify manuscript-safe wording in canonical audit doc
    doc_text = (
        REPO_DIR / "research_documentation/Repository_Provenance_and_Experiment_Recovery_Audit.md"
    ).read_text(encoding="utf-8")
    _require(EXPECTED_CONCLUSION in doc_text, "Missing required conclusion sentence")
    _require(EXPECTED_PARAGRAPH in doc_text, "Missing required manuscript-safe paragraph")

    print(
        "HT_HISTORICAL_RECONCILIATION_VERIFIED: "
        f"CM=[[{tn},{fp},{abst_b}],[{fn},{tp},{abst_m}]], total={total}, correct={correct}, "
        f"incorrect={incorrect}, abstained={abstained}, "
        f"forced_acc={forced_acc_pct:.2f}%, coverage={coverage_pct:.2f}%, "
        f"covered_acc={covered_acc_pct:.2f}%, arrays_identical=True, "
        f"canonical_ht={ht_canon['accuracy']*100:.2f}% ({ht_canon['abstention_count']} abst), "
        f"frozen_hashes={frozen_status}, ground_truths_vs_dataset={gt_status}, "
        f"python_optimize={not __debug__}"
    )
    for line in frozen_lines:
        print(line)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only verification for historical dae7a90 Hoeffding Tree reconciliation."
    )
    parser.add_argument(
        "--dae7a90-dir",
        type=pathlib.Path,
        required=True,
        help="Directory containing historical outputs_metrics/ JSON files from commit dae7a90",
    )
    parser.add_argument("--handoff-dir", type=pathlib.Path, default=DEFAULT_HANDOFF)
    args = parser.parse_args()
    verify(args.dae7a90_dir, args.handoff_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
