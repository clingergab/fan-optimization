"""C2: open-stop and hold test blades (plain stud, arc rail, hooks with a snap). Writes STL in mm.

Usage: python3 make_c2.py <output_dir>        (run from this folder)
For each set it writes one blade and a plate of three (bed face down, 5 mm apart). It refuses to
overwrite an existing file. The shapes are in c2_geometry.py; the checks are in check_c2.py.
"""

import sys
from pathlib import Path

import c2_geometry as g
import cadquery as cq

STEM = "C2_stop-hold-coupon_2026-12-21"


def main(argv):
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    parts = {}
    for name, build in g.SETS.items():
        blade = build()
        parts[f"{name}_blade"] = blade.val()
        parts[f"{name}_plate-of-3"] = g.plate_of_three(blade)
    paths = {name: out / f"{STEM}_{name}.stl" for name in parts}
    for path in paths.values():
        if path.exists():
            raise FileExistsError(f"{path} exists; choose a new versioned name")
    for name, shape in parts.items():
        cq.exporters.export(
            cq.Workplane("XY").add(shape), str(paths[name]), tolerance=0.01, angularTolerance=0.1
        )
        bb = shape.BoundingBox()
        print(
            f"{paths[name].name}: volume {shape.Volume():.1f} mm3, "
            f"x {bb.xmin:.1f}..{bb.xmax:.1f} y {bb.ymin:.1f}..{bb.ymax:.1f} z {bb.zmin:.1f}..{bb.zmax:.1f}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
