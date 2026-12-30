"""Choosing the auto-approve threshold. A document is auto-approved when score >= threshold."""

import math

import numpy as np
from scipy.stats import beta


def crc_threshold(scores: np.ndarray, wrong: np.ndarray, alpha: float) -> float:
    """Conformal risk control (Angelopoulos et al., arXiv 2208.02814).

    Guarantees E[wrong AND approved] <= alpha, averaged over calibration draws. Note this is the share of
    ALL documents that slip through wrong, not the error rate among approved ones.
    """
    n = len(scores)
    best = math.inf
    for t in np.unique(scores)[::-1]:
        if (wrong[scores >= t].sum() + 1) / (n + 1) <= alpha:
            best = float(t)
        else:
            break
    return best


def upper_bound(errors: int, n: int, delta: float) -> float:
    """One-sided Clopper-Pearson upper bound on an error rate."""
    return 1.0 if errors >= n else float(beta.ppf(1 - delta, errors + 1, n - errors))


def selective_threshold(scores: np.ndarray, wrong: np.ndarray, alpha: float, delta: float = 0.1) -> float:
    """Learn-then-Test with fixed-sequence testing on the error rate AMONG approved documents.

    With probability >= 1 - delta over the calibration set, error among approved is <= alpha.
    """
    n_min = math.ceil(math.log(delta) / math.log(1 - alpha))  # fewer approvals can never certify alpha
    best = math.inf
    for t in np.unique(scores)[::-1]:
        approved = scores >= t
        if approved.sum() < n_min:
            continue
        if upper_bound(int(wrong[approved].sum()), int(approved.sum()), delta) > alpha:
            break
        best = float(t)
    return best


def aurc(scores: np.ndarray, wrong: np.ndarray) -> float:
    """Area under the risk-coverage curve (lower is better). Ties share their group's mean error."""
    order = np.argsort(-scores, kind="stable")
    s, w = scores[order], wrong[order].astype(float)
    for t in np.unique(s):
        w[s == t] = w[s == t].mean()
    return float((np.cumsum(w) / np.arange(1, len(w) + 1)).mean())
