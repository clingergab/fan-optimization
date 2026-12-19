"""Plain strips for the tip-deflection test. Writes one STL per thickness, in millimetres.

Usage: python3 make_strips.py <output_dir>
Each strip is a 150 x 20 mm bar. Two small notches near one end hold the string of the weight.
Infill and print orientation are chosen in the slicer, not here.
"""

import sys
from pathlib import Path

import cadquery as cq

LENGTH = 150.0  # x
WIDTH = 20.0  # y
THICKNESSES = [1.6, 2.0, 2.5, 3.0]  # z
NOTCH_X = (
    140.0  # centre of the string notches; the clamp edge goes at x = 30, so the free length is 110
)
NOTCH_W = 1.5  # along x
NOTCH_D = 1.0  # into each long edge


def strip(thickness):
    bar = cq.Workplane("XY").box(LENGTH, WIDTH, thickness, centered=False)
    for y0 in (0.0, WIDTH - NOTCH_D):
        notch = (
            cq.Workplane("XY")
            .box(NOTCH_W, NOTCH_D, thickness, centered=False)
            .translate((NOTCH_X - NOTCH_W / 2, y0, 0))
        )
        bar = bar.cut(notch)
    return bar


def main(argv):
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for t in THICKNESSES:
        path = out / f"TD_strip_2026-12-19_150x20_t{t:.1f}mm.stl"
        if path.exists():
            raise FileExistsError(f"{path} exists; choose a new versioned name")
        solid = strip(t)
        cq.exporters.export(solid, str(path), tolerance=0.01, angularTolerance=0.1)
        print(f"{path.name}: volume {solid.val().Volume():.0f} mm3")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
