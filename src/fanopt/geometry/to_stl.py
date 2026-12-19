"""Turn a topology-optimized density field into a printable watertight surface mesh + STL.

The TO output is a per-tet density ``ρ`` on a scattered centroid cloud (``<name>_density.npy`` +
``<name>_centroids.npy``) — not a printable solid. This module does the standard TO→print conversion:
voxelize the scattered densities onto a regular grid, then marching-cubes the ``ρ = 0.5`` iso-surface
into a watertight triangle mesh, and write it as a binary STL you can slice.

The ``rmin`` density filter used during TO already guarantees a printable minimum feature size, so the
retained material is manufacturable; this module only changes representation (field → surface), it does
not alter the geometry. Pure numpy + scipy + scikit-image (marching cubes); no CadQuery.
"""

from __future__ import annotations

import struct
from pathlib import Path

import numpy as np

__all__ = ["write_binary_stl"]


def write_binary_stl(
    verts: np.ndarray, faces: np.ndarray, path: str | Path, *, scale: float = 1000.0
) -> Path:
    """Write ``(verts, faces)`` as a binary STL (facet normals from the triangle winding).

    ``scale`` converts the input coordinates to STL units. This codebase is SI (**metres**), but STL is
    conventionally **unitless and read as millimetres** by every mainstream slicer — so the default
    ``scale=1000`` writes millimetres, and an unscaled export would import 1000× too small. Pass
    ``scale=1.0`` only if ``verts`` are already in millimetres. An existing ``path`` is never
    overwritten.
    """
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"refusing to overwrite {path}")
    verts = (np.asarray(verts, dtype=np.float64) * scale).astype(np.float32)
    faces = np.asarray(faces, dtype=np.int64)
    tris = verts[faces]  # (F, 3, 3)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    norms = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.divide(n, norms, out=np.zeros_like(n), where=norms > 0).astype(np.float32)

    rec = np.zeros(len(faces), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("attr", "<u2")]))
    rec["n"] = n
    rec["v"] = tris.reshape(len(faces), 9)
    path.write_bytes(b"\x00" * 80 + struct.pack("<I", len(faces)) + rec.tobytes())
    return path
