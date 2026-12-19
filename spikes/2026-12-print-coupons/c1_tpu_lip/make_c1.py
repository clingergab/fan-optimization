"""C1: two-material lip coupons (rigid base + flexible lip). Writes STL parts in millimetres.

Usage: python3 make_c1.py <output_dir>
Both parts of a coupon share one coordinate frame, so they line up when loaded as one object.
"""
import sys
from pathlib import Path

import cadquery as cq

LENGTH = 60.0          # x
BASE_W = 12.0          # y, rigid base
BASE_T = 2.5           # z, about one blade thickness
LIP_W = 8.0            # y, lip beyond the base edge
LIP_T = 0.8            # z, four 0.2 mm layers, on the bed
KEY_DEPTH = 4.0        # y, how far the lip's keys reach into the base
KEY_NECK = 3.0         # x width of a key where it leaves the base edge
KEY_BACK = 5.0         # x width of a key at its deepest point (wider: a dovetail)
PIN_D = 1.6            # rigid pin through each key
KEY_X = [6.0 + 8.0 * k for k in range(7)]
B_OFFSET_Y = -24.0     # coupon B sits beside coupon A


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def keys():
    out = None
    for xc in KEY_X:
        pts = [
            (xc - KEY_NECK / 2, BASE_W),
            (xc + KEY_NECK / 2, BASE_W),
            (xc + KEY_BACK / 2, BASE_W - KEY_DEPTH),
            (xc - KEY_BACK / 2, BASE_W - KEY_DEPTH),
        ]
        k = cq.Workplane("XY").polyline(pts).close().extrude(LIP_T)
        out = k if out is None else out.union(k)
    return out


def pins():
    out = None
    for xc in KEY_X:
        p = cq.Workplane("XY").center(xc, BASE_W - KEY_DEPTH / 2).circle(PIN_D / 2).extrude(LIP_T)
        out = p if out is None else out.union(p)
    return out


def coupon_a():
    base = box(0, LENGTH, 0, BASE_W, 0, BASE_T).cut(keys()).union(pins())
    lip = box(0, LENGTH, BASE_W, BASE_W + LIP_W, 0, LIP_T).union(keys()).cut(pins())
    return base, lip


def coupon_b():
    base = box(0, LENGTH, 0, BASE_W, 0, BASE_T).translate((0, B_OFFSET_Y, 0))
    lip = box(0, LENGTH, BASE_W, BASE_W + LIP_W, 0, LIP_T).translate((0, B_OFFSET_Y, 0))
    return base, lip


def main(argv):
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    stem = "C1_tpu-lip-coupon_2026-12-18"
    parts = {}
    parts["A-keyed_RIGID"], parts["A-keyed_FLEX"] = coupon_a()
    parts["B-butt_RIGID"], parts["B-butt_FLEX"] = coupon_b()
    for name, solid in parts.items():
        path = out / f"{stem}_{name}.stl"
        if path.exists():
            raise FileExistsError(f"{path} exists; choose a new versioned name")
        cq.exporters.export(solid, str(path), tolerance=0.01, angularTolerance=0.1)
        bb = solid.val().BoundingBox()
        print(f"{path.name}: volume {solid.val().Volume():.1f} mm3, "
              f"x {bb.xmin:.1f}..{bb.xmax:.1f} y {bb.ymin:.1f}..{bb.ymax:.1f} z {bb.zmin:.1f}..{bb.zmax:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
