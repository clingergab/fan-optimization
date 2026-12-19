"""Rank and linear correlation statistics: Pearson r², Kendall τ, Spearman ρ.

All three are scale-invariant. r² cannot tell agreement from exact reversal
(``y = -x`` gives 1), so it is not a pass mark on its own.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

__all__ = [
    "pearson_r2",
    "kendall_tau",
    "spearman_rho",
]


def pearson_r2(x: np.ndarray, y: np.ndarray) -> float:
    """Coefficient of determination R² = (Pearson r)²."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.shape != y.shape or x.ndim != 1:
        raise ValueError(f"x, y must be equal-length 1D arrays; got {x.shape}, {y.shape}")
    if x.size < 2:
        raise ValueError("need at least 2 points to correlate")
    if np.std(x) == 0 or np.std(y) == 0:
        return 0.0  # a constant series has no linear correlation
    r = float(np.corrcoef(x, y)[0, 1])
    return r * r


def kendall_tau(x: np.ndarray, y: np.ndarray) -> float:
    """Kendall rank correlation τ (scale-free ranking agreement)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.size < 2:
        raise ValueError("need at least 2 points to correlate")
    tau = stats.kendalltau(x, y).correlation
    return 0.0 if np.isnan(tau) else float(tau)


def spearman_rho(x: np.ndarray, y: np.ndarray) -> float:
    """Spearman rank correlation ρ (monotone-agreement, complements Kendall τ)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.size < 2:
        raise ValueError("need at least 2 points to correlate")
    if np.std(x) == 0 or np.std(y) == 0:
        return 0.0  # a constant series has no rank correlation (avoids scipy warning)
    rho = stats.spearmanr(x, y).correlation
    return 0.0 if np.isnan(rho) else float(rho)
