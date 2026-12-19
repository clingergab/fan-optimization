"""Coefficient of variation of repeated readings.

Only this calculation is kept from the V1 fabrication-noise gate (ADR-0013
decision 4). How repeated measurements are summarised and judged is for a
measurement ADR.
"""

from __future__ import annotations

import statistics
from collections.abc import Iterable

__all__ = ["coefficient_of_variation_pct"]


def coefficient_of_variation_pct(values: Iterable[float]) -> float:
    """Return `100 · std(ddof=1) / mean` for the given values.

    Sample standard deviation (ddof=1) is used because the three blades
    are a sample of the printer's fabrication-noise population, not the
    full population. With N = 3 this is what "CV across three copies"
    means physically — anything else under-estimates the spread.

    Parameters
    ----------
    values : iterable of floats. Must have at least 2 entries and the
        mean must be > 0; otherwise raises ValueError.

    Returns
    -------
    float : CV in percent (already multiplied by 100).
    """
    data = [float(v) for v in values]
    if len(data) < 2:
        raise ValueError(f"coefficient_of_variation_pct: need ≥ 2 values, got {len(data)}")
    mean = sum(data) / len(data)
    if mean <= 0:
        raise ValueError(f"coefficient_of_variation_pct: mean must be > 0, got {mean}")
    std = statistics.stdev(data)
    return 100.0 * std / mean
