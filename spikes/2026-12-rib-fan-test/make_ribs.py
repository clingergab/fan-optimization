"""Rib fan test. Writes STL in mm: one rib and a plate of twelve for each set, as they are printed.

Usage: python3 make_ribs.py <output_dir>   (run from this folder). Refuses to overwrite.
"""

import sys
from pathlib import Path

import cadquery as cq
import rib_geometry as g

STEM = "R3_rib-fan-test_2026-12-26_tail22_w12.5"
SETS = {"A-flat": 0.0, "B-turned45": g.TURN_DEG}


def main(argv):
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    parts = {}
    for name, deg in SETS.items():
        one = g.as_printed(g.rib(deg), deg)
        bb = one.BoundingBox()
        parts[f"{name}_rib"] = cq.Workplane("XY").add(one)
        parts[f"{name}_plate-of-12"] = g.plate(one, round(bb.ylen + 4.0))
    paths = {name: out / f"{STEM}_{name}.stl" for name in parts}
    for path in paths.values():
        if path.exists():
            raise FileExistsError(f"{path} exists; choose a new versioned name")
    for name, shape in parts.items():
        cq.exporters.export(shape, str(paths[name]), tolerance=0.01, angularTolerance=0.1)
        bb = (
            shape.combine().val().BoundingBox()
            if len(shape.vals()) > 1
            else shape.val().BoundingBox()
        )
        print(f"{paths[name].name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
