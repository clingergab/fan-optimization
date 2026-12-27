"""A small printed gauge that holds two neighbouring rib tips at the right angle while the cloth goes on.

Usage: python3 make_tip_gauge.py <coupons_dir>   (reads the rib STL files there; refuses to overwrite).
The gauge slips over the ends of two neighbouring ribs: each tip goes 8 mm into a sleeve cut to its own
cross-section and butts against the end wall. The two sleeves are set one rib's angle apart and one base
thickness apart in height. Tape the cloth to one rib, move the gauge along by one, tape the next.
"""

import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from shapely.geometry import MultiPoint

STEP_DEG = 157.0 / 11
SLEEVE_X = 217.0
END_X = 228.0
BAR_X = 221.5
FLAT_END_X = 225.6
WALL = 1.6
STACK_STEP = 2.5
TIP_X = 225.0
CLEAR = 0.2
RIBS = {
    "A-flat_t2.5": ("R6_rib-fan-test_2026-12-26_tail22_w12.5_A-flat_t2.5_rib.stl", 0.0),
    "B-turned45": (
        "R5_rib-fan-test_2026-12-26_tail22_w12.5_B-turned45_on-edge_opens-right_rib.stl",
        -90.0,
    ),
}
STEM = "R_rib-fan-test_tip-clip_2026-12-26"


def cross_section(path, turn_deg):
    """The rib's outline across its length near the tip, base lying flat, lowest point on the table."""
    m = trimesh.load(path)
    m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(turn_deg), [1, 0, 0]))
    pts = m.section(plane_origin=[213, 0, 0], plane_normal=[1, 0, 0]).vertices[:, 1:]
    base = m.section(plane_origin=[10, 0, 0], plane_normal=[1, 0, 0]).vertices[:, 1:]
    pts = pts - [base[:, 0].mean(), pts[:, 1].min()]
    return (
        MultiPoint(pts).convex_hull,
        base[:, 1].min()
        - m.section(plane_origin=[213, 0, 0], plane_normal=[1, 0, 0]).vertices[:, 2].min(),
    )


def prism(poly, x0, x1, deg, lift):
    pts = [(float(y), float(z)) for y, z in list(poly.exterior.coords)[:-1]]
    solid = cq.Workplane("YZ").polyline(pts).close().extrude(x1 - x0).translate((x0, 0, lift))
    return solid.rotate((0, 0, 0), (0, 0, 1), deg)


def gauge(section):
    """Two sleeves that slip over neighbouring tips from the end, joined by a bar beyond the tips.

    The upper rib of a pair sits one base thickness higher and is turned towards -y, as the ribs sit on
    the pin when the fan is open. Returned standing on its end wall, the way it prints.
    """
    slot = section.buffer(CLEAR, join_style=2)
    wall = section.buffer(CLEAR + WALL, join_style=2)
    places = ((STEP_DEG / 2, 0.0), (-STEP_DEG / 2, STACK_STEP))
    z_top = section.bounds[3]
    out = (
        cq.Workplane("XY")
        .box(FLAT_END_X - BAR_X, 62.0, z_top + STACK_STEP, centered=(False, True, False))
        .translate((BAR_X, 0, 0))
    )
    for deg, lift in places:
        out = out.union(prism(wall, SLEEVE_X, END_X, deg, lift))
    for deg, lift in places:
        out = out.cut(prism(slot, SLEEVE_X - 5, TIP_X + CLEAR, deg, lift))
    beyond = cq.Workplane("XY").box(40, 200, 80).translate((FLAT_END_X + 20, 0, 0))
    solid = out.cut(beyond).clean().val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
    return solid.translate(cq.Vector(0, 0, -solid.BoundingBox().zmin))


def main(argv):
    folder = Path(argv[1])
    for name, (rib_file, turn) in RIBS.items():
        out = folder / f"{STEM}_{name}.stl"
        if out.exists():
            raise FileExistsError(f"{out} exists; choose a new versioned name")
        section, base_lift = cross_section(folder / rib_file, turn)
        cq.exporters.export(gauge(section), str(out), tolerance=0.01, angularTolerance=0.1)
        m = trimesh.load(out)
        print(
            f"{out.name}: {m.extents.round(1)} mm, bodies {len(m.split())}, watertight {m.is_watertight};"
            f" rib section {np.round(section.bounds, 2)}; base sits {base_lift:.2f} mm above the table"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
