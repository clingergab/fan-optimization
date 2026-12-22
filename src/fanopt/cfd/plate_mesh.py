"""2D mesh of the plate of ADR-0015 row S17. A SOLVER CHECK mesh (row S12), not a design mesh."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import gmsh
import numpy as np

from fanopt.cfd.plate_check import (
    PLATE_FARFIELD_MARKER,
    PLATE_THICKNESS_M,
    PLATE_WALL_MARKER,
    PLATE_WIDTH_M,
)

# The spike's fine mesh, which row S17 names.
PLATE_EDGE_SIZE_M = 0.0005
PLATE_FARFIELD_RADIUS_M = 1.6
PLATE_FARFIELD_CELL_SIZE_M = 0.12


def build_plate_mesh(out_path: Path, edge_size_m: float = PLATE_EDGE_SIZE_M) -> dict[str, Any]:
    """Write the plate's SU2 mesh (triangles) and return its size and quality.

    The plate is PLATE_WIDTH_M tall along y and PLATE_THICKNESS_M along x, centred on the origin in
    a disc; it is moved along x. Cells are `edge_size_m` out to a quarter width from the plate and
    at most eight times that within three widths, the region the plate sweeps and sheds into.
    """
    if not (0 < edge_size_m <= PLATE_THICKNESS_M):
        raise ValueError(
            f"edge_size_m must be positive and at most the plate's thickness, got {edge_size_m!r}"
        )
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        disc = occ.addDisk(0, 0, 0, PLATE_FARFIELD_RADIUS_M, PLATE_FARFIELD_RADIUS_M)
        plate = occ.addRectangle(
            -PLATE_THICKNESS_M / 2, -PLATE_WIDTH_M / 2, 0, PLATE_THICKNESS_M, PLATE_WIDTH_M
        )
        occ.cut([(2, disc)], [(2, plate)])
        occ.synchronize()
        wall: list[int] = []
        far: list[int] = []
        for _, tag in gmsh.model.getEntities(1):
            box = gmsh.model.getBoundingBox(1, tag)
            (far if max(abs(v) for v in box) > PLATE_WIDTH_M else wall).append(tag)
        gmsh.model.addPhysicalGroup(1, wall, name=PLATE_WALL_MARKER)
        gmsh.model.addPhysicalGroup(1, far, name=PLATE_FARFIELD_MARKER)
        gmsh.model.addPhysicalGroup(2, [s for _, s in gmsh.model.getEntities(2)], name="fluid")
        field = gmsh.model.mesh.field
        distance = field.add("Distance")
        field.setNumbers(distance, "CurvesList", wall)
        field.setNumber(distance, "Sampling", 200)
        thresholds = []
        for size_min, dist_min in ((edge_size_m, 0.25), (8 * edge_size_m, 3.0)):
            threshold = field.add("Threshold")
            field.setNumber(threshold, "InField", distance)
            field.setNumber(threshold, "SizeMin", size_min)
            field.setNumber(threshold, "SizeMax", PLATE_FARFIELD_CELL_SIZE_M)
            field.setNumber(threshold, "DistMin", dist_min * PLATE_WIDTH_M)
            field.setNumber(threshold, "DistMax", 30 * PLATE_WIDTH_M)
            thresholds.append(threshold)
        smallest = field.add("Min")
        field.setNumbers(smallest, "FieldsList", thresholds)
        field.setAsBackgroundMesh(smallest)
        for option in ("MeshSizeFromPoints", "MeshSizeFromCurvature", "MeshSizeExtendFromBoundary"):
            gmsh.option.setNumber(f"Mesh.{option}", 0)
        gmsh.option.setNumber("Mesh.Algorithm", 6)
        gmsh.model.mesh.generate(2)
        gmsh.option.setNumber("Mesh.SaveAll", 0)
        gmsh.write(str(out_path))
        triangles = gmsh.model.mesh.getElementsByType(2)[0]
        quality = np.asarray(gmsh.model.mesh.getElementQualities(triangles, "minSICN"))
        return {
            "kind": "2D solver check (ADR-0015 rows S12, S17)",
            "edge_size_m": edge_size_m,
            "triangles": len(triangles),
            "quality_measure": "gmsh minSICN (1 is an equilateral triangle)",
            "quality_min": float(quality.min()),
            "quality_mean": float(quality.mean()),
        }
    finally:
        gmsh.finalize()
