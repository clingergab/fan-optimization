"""Design selection: the Pareto mask, a diverse subset, and rank agreement between two evaluations.

Pure numpy plus the rank-correlation helpers of :mod:`fanopt.cfd.correlation`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from fanopt.cfd.correlation import kendall_tau, spearman_rho

__all__ = ["non_dominated_mask", "select_diverse", "FidelityAgreement", "ranking_agreement"]


def non_dominated_mask(y_max: np.ndarray) -> np.ndarray:
    """Boolean mask of Pareto-optimal rows (all objectives *maximized*)."""
    y = np.atleast_2d(np.asarray(y_max, dtype=float))
    n = y.shape[0]
    dominated = np.zeros(n, dtype=bool)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            # j dominates i: j >= i on every objective and strictly better on one.
            if np.all(y[j] >= y[i]) and np.any(y[j] > y[i]):
                dominated[i] = True
                break
    return ~dominated


def select_diverse(
    x: np.ndarray,
    indices: list[int],
    k: int,
    *,
    span_bounds: tuple[np.ndarray, np.ndarray],
) -> list[int]:
    """Pick ``k`` maximally-spread designs from ``indices`` (greedy max-min).

    Distances are in the bounds-normalized vector space, so no single axis (e.g.
    thickness scale) dominates the spread. Seeds from the most off-centre design.
    ``span_bounds`` is the ``(low, high)`` box to normalize against.
    """
    if k <= 0 or not indices:
        return []
    if len(indices) <= k:
        return list(indices)
    low, high = span_bounds
    span = np.where(high > low, high - low, 1.0)
    xn = (x[indices] - low) / span
    centre = xn.mean(axis=0)
    chosen = [int(np.argmax(np.linalg.norm(xn - centre, axis=1)))]
    while len(chosen) < k:
        dmin = np.min(np.stack([np.linalg.norm(xn - xn[c], axis=1) for c in chosen]), axis=0)
        dmin[chosen] = -1.0
        chosen.append(int(np.argmax(dmin)))
    return [indices[c] for c in chosen]


@dataclass(frozen=True)
class FidelityAgreement:
    """Does coarse-3D preserve the fine-3D ranking? (paired over the same designs)."""

    n: int
    kendall_tau: float | None
    spearman_rho: float | None
    ranking_preserved: bool | None


def ranking_agreement(
    coarse: np.ndarray, fine: np.ndarray, *, tau_threshold: float = 0.7
) -> FidelityAgreement:
    """Kendall τ / Spearman ρ between coarse- and fine-3D values over the same designs.

    ``ranking_preserved`` is ``True`` iff ``τ ≥ tau_threshold`` — i.e. the cheap tier orders
    designs closely enough to drive the BO and let the fine tier confirm. Non-finite pairs
    (a diverged eval at either fidelity) are dropped; ``None`` if fewer than 2 pairs remain.
    """
    c = np.asarray(coarse, dtype=float)
    f = np.asarray(fine, dtype=float)
    mask = np.isfinite(c) & np.isfinite(f)
    c, f = c[mask], f[mask]
    if c.size < 2:
        return FidelityAgreement(int(c.size), None, None, None)
    tau = float(kendall_tau(c, f))
    return FidelityAgreement(int(c.size), tau, float(spearman_rho(c, f)), bool(tau >= tau_threshold))
