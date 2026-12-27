"""Rib fan test, set A as a plain bar: the slat as thick as the base. One rib and a plate of twelve.

Usage: python3 make_flat_thick.py <output_dir>   (run from this folder). Refuses to overwrite.
"""

import sys
from pathlib import Path

import cadquery as cq
import rib_geometry as g

THICKNESS = 2.5
STEM = "R6_rib-fan-test_2026-12-26_tail22_w12.5_A-flat_t2.5"


def main(argv):
    out = Path(argv[1])
    paths = {k: out / f"{STEM}_{k}.stl" for k in ("rib", "plate-of-12")}
    for path in paths.values():
        if path.exists():
            raise FileExistsError(f"{path} exists; choose a new versioned name")
    g.SLAT_THICKNESS = THICKNESS
    one = g.rib(0.0).val()
    bb = one.BoundingBox()
    shapes = {"rib": cq.Workplane("XY").add(one), "plate-of-12": g.plate(one, round(bb.ylen + 4.0))}
    for name, shape in shapes.items():
        cq.exporters.export(shape, str(paths[name]), tolerance=0.01, angularTolerance=0.1)
        print(paths[name].name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
