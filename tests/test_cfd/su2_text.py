"""Test support: read a written SU2 text mesh back (points, elements, boundary markers)."""

from __future__ import annotations

from pathlib import Path

import numpy as np

_NODES_PER_KIND = {3: 2, 5: 3, 9: 4, 10: 4}  # line, triangle, quadrilateral, tetrahedron


def _elements(lines: list[str]) -> np.ndarray:
    rows = [s.split() for s in lines]
    return np.array([[int(t) for t in r[1 : 1 + _NODES_PER_KIND[int(r[0])]]] for r in rows])


def read_su2(path: Path) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    """``(points (n, ndime), elements (m, k), {marker name: boundary elements})`` of an SU2 mesh."""
    lines = [s.strip() for s in Path(path).read_text().splitlines() if s.strip()]
    heads = ("NDIME", "NELEM", "NPOIN")
    at = {s.split("=")[0]: i for i, s in enumerate(lines) if s.startswith(heads)}
    count = {k: int(lines[i].split("=")[1]) for k, i in at.items()}
    elements = _elements(lines[at["NELEM"] + 1 : at["NELEM"] + 1 + count["NELEM"]])
    rows = lines[at["NPOIN"] + 1 : at["NPOIN"] + 1 + count["NPOIN"]]
    points = np.array([[float(t) for t in s.split()[: count["NDIME"]]] for s in rows])
    markers = {}
    for i, s in enumerate(lines):
        if s.startswith("MARKER_TAG"):
            n = int(lines[i + 1].split("=")[1])
            markers[s.split("=")[1].strip()] = _elements(lines[i + 2 : i + 2 + n])
    return points, elements, markers
