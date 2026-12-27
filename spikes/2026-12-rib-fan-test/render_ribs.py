"""Draws the two ribs of the rib fan test from their STL files. Usage: render_ribs.py <stl_dir> <png>."""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

STEM = "R3_rib-fan-test_2026-12-26_tail22_w12.5"


def draw(ax, mesh, title, elev, azim):
    light = np.array([0.3, -0.5, 0.8])
    shade = 0.45 + 0.55 * np.clip(mesh.face_normals @ light / np.linalg.norm(light), 0, 1)
    colours = np.outer(shade, [0.82, 0.70, 0.45])
    ax.add_collection3d(Poly3DCollection(mesh.triangles, facecolors=colours, edgecolors="none"))
    ax.set_xlim(-26, 96)
    ax.set_ylim(-20, 20)
    ax.set_zlim(-2, 20)
    ax.set_box_aspect((122, 40, 22), zoom=1.5)
    ax.set_proj_type("ortho")
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11)


def main(argv):
    src = Path(argv[1])
    fig = plt.figure(figsize=(14, 7))
    views = (("first 95 mm, from above", 30, -62), ("first 95 mm, seen from the cut end", 6, -2))
    rows = (("A-flat", "A: flat rib"), ("B-turned45", "B: turned 45° (as it lies on the bed)"))
    for r, (name, label) in enumerate(rows):
        mesh = trimesh.load(src / f"{STEM}_{name}_rib.stl").slice_plane(
            [95, 0, 0], [-1, 0, 0], cap=True
        )
        for c, (what, elev, azim) in enumerate(views):
            ax = fig.add_subplot(2, 2, 2 * r + c + 1, projection="3d")
            draw(ax, mesh, f"{label}, {what}", elev, azim)
    fig.tight_layout()
    fig.savefig(argv[2], dpi=110, facecolor="white")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
