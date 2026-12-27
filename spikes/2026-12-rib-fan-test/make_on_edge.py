"""Rib fan test, set B printed standing on its edge, without support. One rib and a plate of twelve.

Usage: python3 make_on_edge.py <output_dir>   (run from this folder). Refuses to overwrite.
"""

import sys
import tempfile
from pathlib import Path

import cadquery as cq
import rib_geometry as g
import trimesh

STEM = "R5_rib-fan-test_2026-12-26_tail22_w12.5_B-turned45_on-edge_opens-right"
MIRROR_Y = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
GAP = 6.0


def main(argv):
    out = Path(argv[1])
    paths = {k: out / f"{STEM}_{k}.stl" for k in ("rib", "plate-of-12")}
    for path in paths.values():
        if path.exists():
            raise FileExistsError(f"{path} exists; choose a new versioned name")
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "uncut.stl"
        cq.exporters.export(
            g.on_edge_uncut(g.TURN_DEG), str(raw), tolerance=0.01, angularTolerance=0.1
        )
        one = trimesh.load(raw).slice_plane([0, 0, 0], [0, 0, 1], cap=True)
    # R4 leaned the slat the way that lets the nearest rib slide only to the left; mirrored here.
    one.apply_transform(MIRROR_Y)
    pitch = round(one.extents[1] + GAP)
    copies = []
    for i in range(g.RIB_COUNT):
        c = one.copy()
        c.apply_translation([0, i * pitch, 0])
        copies.append(c)
    one.export(paths["rib"])
    trimesh.util.concatenate(copies).export(paths["plate-of-12"])
    for path in paths.values():
        m = trimesh.load(path)
        print(f"{path.name}: {m.extents[0]:.1f} x {m.extents[1]:.1f} x {m.extents[2]:.1f} mm")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
