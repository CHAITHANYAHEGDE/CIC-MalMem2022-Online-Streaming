"""
Centralized Classification Metrics and Abstention Reporting
CIC-MalMem-2022 Online Streaming Pipeline

Provides a single source of truth for evaluating binary malware detection
streams (0 = Benign, 1 = Malware) across all prequential evaluators.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Tuple

VALID_ABSTENTION_POLICIES: Tuple[str, ...] = ("incorrect", "raise")

FORCED_DECISION_CONVENTION = (
    "Forced-decision evaluation with abstentions (None) counted as incorrect: "
    "fp_fd = fp_raw + abst_benign and fn_fd = fn_raw + abst_malware. "
    "Raw None predictions are retained unmodified; the 6-cell raw 2x3 outcome "
    "matrix, prediction coverage, abstention rate, and covered-only metrics "
    "(non-abstaining instances only) are reported separately without fabricating "
    "synthetic model predictions."
)


def _validate_binary_label(value: Any, name: str, index: int) -> int:
    """Validate that a ground-truth or predicted label is strictly 0 or 1."""
    if isinstance(value, bool):
        raise ValueError(f"{name}[{index}] must be integer 0 or 1, got bool {value!r}.")
    try:
        ival = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name}[{index}] must be integer 0 or 1, got {value!r}.") from exc
    if ival != value or ival not in (0, 1):
        raise ValueError(f"{name}[{index}] must be 0 (Benign) or 1 (Malware), got {value!r}.")
    return ival


def validate_raw_predictions(
    y_true: Iterable[int],
    y_pred_raw: Iterable[Optional[int]],
) -> Tuple[List[int], List[Optional[int]]]:
    """Validate ground-truth labels (0/1) and raw predictions (0/1/None) without altering None.

    :param y_true: Sequence of ground-truth binary labels (0 = Benign, 1 = Malware).
    :param y_pred_raw: Sequence of raw model predictions (0, 1, or None).
    :return: Tuple ``(y_true_validated, y_pred_raw_validated)`` preserving ``None`` entries.
    """
    y_true_list = list(y_true)
    y_pred_list = list(y_pred_raw)

    if len(y_true_list) != len(y_pred_list):
        raise ValueError(
            f"Length mismatch: len(y_true)={len(y_true_list)} != len(y_pred_raw)={len(y_pred_list)}."
        )

    y_true_validated: List[int] = []
    y_pred_validated: List[Optional[int]] = []

    for idx, (yt_raw, yp_raw) in enumerate(zip(y_true_list, y_pred_list)):
        y_true_validated.append(_validate_binary_label(yt_raw, "y_true", idx))
        if yp_raw is None:
            y_pred_validated.append(None)
        else:
            y_pred_validated.append(_validate_binary_label(yp_raw, "y_pred_raw", idx))

    return y_true_validated, y_pred_validated


def _safe_div(num: float, den: float) -> float:
    """Return num / den, or 0.0 when denominator is zero."""
    return num / den if den > 0 else 0.0


def _prf1(tp_cls: int, fp_cls: int, fn_cls: int) -> Tuple[float, float, float]:
    """Compute (precision, recall, f1) for a single class."""
    prec = _safe_div(tp_cls, tp_cls + fp_cls)
    rec = _safe_div(tp_cls, tp_cls + fn_cls)
    f1 = _safe_div(2.0 * prec * rec, prec + rec)
    return prec, rec, f1


def _metrics_from_cm(tn: int, fp: int, fn: int, tp: int) -> Dict[str, Any]:
    """Compute accuracy, per-class P/R/F1, and macro P/R/F1 from a 2x2 confusion matrix."""
    total = tn + fp + fn + tp
    correct = tn + tp
    accuracy = _safe_div(correct, total)

    mal_p, mal_r, mal_f1 = _prf1(tp, fp, fn)
    ben_p, ben_r, ben_f1 = _prf1(tn, fn, fp)

    return {
        "correct_predictions": correct,
        "accuracy": accuracy,
        "malware_precision": mal_p,
        "malware_recall": mal_r,
        "malware_f1": mal_f1,
        "benign_precision": ben_p,
        "benign_recall": ben_r,
        "benign_f1": ben_f1,
        "macro_precision": 0.5 * (mal_p + ben_p),
        "macro_recall": 0.5 * (mal_r + ben_r),
        "macro_f1": 0.5 * (mal_f1 + ben_f1),
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "confusion_matrix_2x2": [[tn, fp], [fn, tp]],
    }


def compute_classification_metrics(
    y_true: Iterable[int],
    y_pred_raw: Iterable[Optional[int]],
    abstention_policy: str = "incorrect",
) -> Dict[str, Any]:
    """Compute forced-decision and covered-only metrics directly from raw (y_true, y_pred_raw).

    Raw ``None`` predictions are NEVER converted into synthetic class predictions.
    Instead, the exact 6-cell 2x3 outcome matrix is tallied directly from raw predictions:
      - Actual Benign (0): ``tn_raw`` (pred=0), ``fp_raw`` (pred=1), ``abst_benign`` (pred=None)
      - Actual Malware (1): ``fn_raw`` (pred=0), ``tp_raw`` (pred=1), ``abst_malware`` (pred=None)

    Under ``abstention_policy="incorrect"``, forced-decision scoring counts every
    abstention as an error against the model:
      - ``tn_fd = tn_raw``, ``tp_fd = tp_raw``
      - ``fp_fd = fp_raw + abst_benign``
      - ``fn_fd = fn_raw + abst_malware``

    Enforces conservation assertions:
      - ``tp_raw + fn_raw + abst_malware == actual_malware``
      - ``tn_raw + fp_raw + abst_benign == actual_benign``
      - ``predicted_instances + abstention_count == evaluated_instances``
      - ``tp_fd + fn_fd == actual_malware``
      - ``tn_fd + fp_fd == actual_benign``
      - ``tn_fd + fp_fd + fn_fd + tp_fd == evaluated_instances``

    :param y_true: Sequence of ground-truth binary labels (0 = Benign, 1 = Malware).
    :param y_pred_raw: Sequence of raw model predictions (0, 1, or None).
    :param abstention_policy: One of ``"incorrect"`` (default) or ``"raise"``.
    :return: Dictionary containing forced-decision metrics, covered-only metrics, raw 2x3 outcomes,
             coverage, and abstention statistics.
    """
    if abstention_policy not in VALID_ABSTENTION_POLICIES:
        raise ValueError(
            f"Unsupported abstention_policy {abstention_policy!r}. "
            f"Expected one of {VALID_ABSTENTION_POLICIES}."
        )

    y_true_val, y_pred_val = validate_raw_predictions(y_true, y_pred_raw)

    tn_raw = 0
    fp_raw = 0
    fn_raw = 0
    tp_raw = 0
    abst_benign = 0
    abst_malware = 0

    for idx, (yt, yp) in enumerate(zip(y_true_val, y_pred_val)):
        if yp is None:
            if abstention_policy == "raise":
                raise ValueError(
                    f"Abstention (None prediction) encountered at index {idx} "
                    "with abstention_policy='raise'."
                )
            if yt == 0:
                abst_benign += 1
            else:
                abst_malware += 1
        elif yt == 1 and yp == 1:
            tp_raw += 1
        elif yt == 1 and yp == 0:
            fn_raw += 1
        elif yt == 0 and yp == 1:
            fp_raw += 1
        else:
            tn_raw += 1

    evaluated_count = len(y_true_val)
    actual_malware = sum(1 for yt in y_true_val if yt == 1)
    actual_benign = sum(1 for yt in y_true_val if yt == 0)

    abstention_count = abst_benign + abst_malware
    predicted_instances = tn_raw + fp_raw + fn_raw + tp_raw

    assert tp_raw + fn_raw + abst_malware == actual_malware, (
        f"Raw outcome invariant violated: tp_raw+fn_raw+abst_malware "
        f"({tp_raw + fn_raw + abst_malware}) != actual_malware ({actual_malware})"
    )
    assert tn_raw + fp_raw + abst_benign == actual_benign, (
        f"Raw outcome invariant violated: tn_raw+fp_raw+abst_benign "
        f"({tn_raw + fp_raw + abst_benign}) != actual_benign ({actual_benign})"
    )
    assert predicted_instances + abstention_count == evaluated_count, (
        f"Coverage invariant violated: predicted ({predicted_instances}) + "
        f"abstained ({abstention_count}) != evaluated ({evaluated_count})"
    )

    tn_fd = tn_raw
    tp_fd = tp_raw
    fp_fd = fp_raw + abst_benign
    fn_fd = fn_raw + abst_malware

    assert tp_fd + fn_fd == actual_malware, (
        f"Forced-decision CM invariant violated: TP+FN ({tp_fd + fn_fd}) != actual_malware ({actual_malware})"
    )
    assert tn_fd + fp_fd == actual_benign, (
        f"Forced-decision CM invariant violated: TN+FP ({tn_fd + fp_fd}) != actual_benign ({actual_benign})"
    )
    assert tn_fd + fp_fd + fn_fd + tp_fd == evaluated_count, (
        f"Forced-decision CM invariant violated: total ({tn_fd + fp_fd + fn_fd + tp_fd}) != evaluated ({evaluated_count})"
    )

    forced = _metrics_from_cm(tn_fd, fp_fd, fn_fd, tp_fd)
    covered = _metrics_from_cm(tn_raw, fp_raw, fn_raw, tp_raw)
    covered["covered_instances"] = predicted_instances

    coverage = _safe_div(predicted_instances, evaluated_count)
    abstention_rate = _safe_div(abstention_count, evaluated_count)

    return {
        "evaluated_instances": evaluated_count,
        "predicted_instances": predicted_instances,
        "coverage": coverage,
        "abstention_count": abstention_count,
        "abstention_rate": abstention_rate,
        "abstentions_by_true_class": {"benign": abst_benign, "malware": abst_malware},
        "abstention_policy": abstention_policy,
        "evaluation_convention": FORCED_DECISION_CONVENTION,
        "actual_malware_count": actual_malware,
        "actual_benign_count": actual_benign,
        "correct_predictions": forced["correct_predictions"],
        "forced_decision_accuracy": forced["accuracy"],
        "accuracy": forced["accuracy"],
        # Backward-compatible aliases (positive class = Malware, forced-decision)
        "precision": forced["malware_precision"],
        "recall": forced["malware_recall"],
        "f1": forced["malware_f1"],
        # Explicit positive-class (Malware = 1, forced-decision)
        "malware_precision": forced["malware_precision"],
        "malware_recall": forced["malware_recall"],
        "malware_f1": forced["malware_f1"],
        # Explicit negative-class (Benign = 0, forced-decision)
        "benign_precision": forced["benign_precision"],
        "benign_recall": forced["benign_recall"],
        "benign_f1": forced["benign_f1"],
        # Macro-averaged (forced-decision)
        "macro_precision": forced["macro_precision"],
        "macro_recall": forced["macro_recall"],
        "macro_f1": forced["macro_f1"],
        # Forced-decision confusion matrix
        "confusion_matrix": forced["confusion_matrix"],
        "confusion_matrix_2x2": forced["confusion_matrix_2x2"],
        # Raw 2x3 outcome matrix (never fabricates predictions)
        "raw_outcome_matrix_2x3": {
            "benign": {
                "pred_benign": tn_raw,
                "pred_malware": fp_raw,
                "abstained": abst_benign,
            },
            "malware": {
                "pred_benign": fn_raw,
                "pred_malware": tp_raw,
                "abstained": abst_malware,
            },
        },
        # Covered-only metrics (strictly non-abstaining predictions)
        "covered_only_metrics": covered,
    }
