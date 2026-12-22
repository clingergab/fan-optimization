"""Pictures for the README: one small map per mode, and a 3D view and a height map of each shape.

Usage: python3 make_figures.py      (writes figures/modes.png and figures/shape_<name>.png)
Every map is the fan seen from its +z side with the tip at the top. Blue is towards -z, red towards +z,
grey is the flat plane.
"""

import math
import pathlib
import sys

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from one_piece import ANGULAR, R_IN, R_OUT, RADIAL, SPREAD_DEG, height, surface
from shape_set import SHAPES

HERE = pathlib.Path(__file__).resolve().parent
CMAP = LinearSegmentedColormap.from_list(
    "blue_grey_red", ["#1f4e9c", "#6f9ad6", "#efefef", "#e58a7a", "#b3261e"]
)
INK, MUTED = "#1a1a1a", "#6b6b6b"
RADIAL_TEXT = {"r1": "ρ", "r2": "ρ²", "r3": "ρ³", "w1": "sin(πρ)", "w2": "sin(2πρ)"}
ANGULAR_TEXT = {"s0": "1", "s1": "ψ", "s2": "ψ²", "s3": "ψ³"}


def grid(n_r=121, n_phi=361):
    half = math.radians(SPREAD_DEG) / 2
    r = np.linspace(R_IN, R_OUT, n_r)[:, None]
    phi = np.linspace(-half, half, n_phi)[None, :]
    return r, phi, r * np.cos(phi), r * np.sin(phi)


def draw_map(ax, params, limit=None, lines=None):
    """A filled height map in mm, seen from +z with +x up (so +y is to the left)."""
    r, phi, x, y = grid()
    h = height(params, r, phi)[0] * 1e3
    limit = limit or max(1e-9, float(np.abs(h).max()))
    mesh = ax.pcolormesh(
        -y * 1e3, x * 1e3, h, cmap=CMAP, norm=TwoSlopeNorm(0, -limit, limit), shading="gouraud"
    )
    if lines is not None and np.ptp(h) > 0:
        ax.contour(-y * 1e3, x * 1e3, h, levels=lines, colors=INK, linewidths=0.4, alpha=0.5)
    edge_x = np.concatenate([x[0], x[:, -1], x[-1, ::-1], x[::-1, 0]])
    edge_y = np.concatenate([y[0], y[:, -1], y[-1, ::-1], y[::-1, 0]])
    ax.plot(-edge_y * 1e3, edge_x * 1e3, color=MUTED, linewidth=0.6)
    ax.set_aspect("equal")
    ax.axis("off")
    return mesh, h


def modes_figure(path):
    fig, axes = plt.subplots(6, 4, figsize=(11, 11.5))
    for i, rad in enumerate(RADIAL):
        for j, ang in enumerate(ANGULAR):
            ax = axes[i, j]
            draw_map(ax, {f"{rad}_{ang}": 1.0}, limit=1.0, lines=np.arange(-0.875, 1, 0.25))
            ax.set_title(
                f"{rad}_{ang}:  {RADIAL_TEXT[rad]} × {ANGULAR_TEXT[ang]}", fontsize=10, color=INK
            )
    extras = (
        ({"pleat_mm": 1.0, "pleat_count": 12.0}, "pleat_mm, pleat_count 12"),
        ({"pleat_mm": 1.0, "pleat_count": 6.0, "pleat_power": 2.0}, "pleat_count 6, pleat_power 2"),
        (
            {"pleat_mm": 1.0, "pleat_count": 6.0, "pleat_phase_deg": 90.0},
            "pleat_count 6, pleat_phase_deg 90",
        ),
    )
    for ax, (params, title) in zip(axes[5], extras, strict=False):
        draw_map(ax, params, limit=1.0)
        ax.set_title(title, fontsize=10, color=INK)
    ax = axes[5, 3]
    ax.axis("off")
    ax.text(
        0.0,
        0.5,
        "Each map: the fan from above (+z side),\ngrip at the bottom, tip at the top.\n"
        "Red: raised towards +z.  Blue: towards −z.\nGrey: in the flat plane.\n"
        "Drawn at an amplitude of +1; a negative\namplitude swaps red and blue.\n"
        "ρ: 0 at the grip, 1 at the tip.\nψ: −1 at one side edge, +1 at the other.",
        fontsize=9,
        color=MUTED,
        va="center",
        transform=ax.transAxes,
    )
    fig.suptitle(
        "The 20 modes (radial part × angular part) and the pleat term", fontsize=13, color=INK
    )
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def shape_figure(name, path):
    params = SHAPES[name]["params"]
    fig = plt.figure(figsize=(12, 4.8))
    spec = fig.add_gridspec(1, 2, width_ratios=(1.15, 1))
    ax3 = fig.add_subplot(spec[0], projection="3d")
    r, phi, x, y = grid(161, 641)
    h = height(params, r, phi)[0]
    limit = max(1e-9, float(np.abs(h).max()))
    normal = surface(params, r, phi)[3]
    light = np.array([-0.35, -0.85, 0.40]) / np.linalg.norm([-0.35, -0.85, 0.40])
    grey = np.clip(0.74 + 1.1 * ((normal * light).sum(-1) - light[2]), 0.25, 1.0)
    colours = np.stack([grey, grey, grey, np.ones_like(grey)], -1)
    ax3.plot_surface(
        x * 1e3,
        y * 1e3,
        h * 1e3,
        facecolors=colours,
        rstride=1,
        cstride=2,
        linewidth=0,
        antialiased=False,
        shade=False,
    )
    span = max(60.0, 2.2 * limit * 1e3)
    ax3.set_zlim(-span / 2, span / 2)
    ax3.set_box_aspect((216, 431, span), zoom=1.2)
    ax3.view_init(elev=24, azim=-155)
    ax3.set_xlabel("x, mm", fontsize=8, color=MUTED)
    ax3.set_ylabel("y, mm", fontsize=8, color=MUTED)
    ax3.set_zlabel("z, mm", fontsize=8, color=MUTED)
    ax3.tick_params(labelsize=7, colors=MUTED)
    ax3.set_title(
        "Mid-surface in true proportions, lit low from the right (contrast raised)",
        fontsize=10,
        color=INK,
    )
    ax2 = fig.add_subplot(spec[1])
    step = 1.0 if limit < 0.008 else 5.0
    mesh, h_mm = draw_map(ax2, params, lines=np.arange(-60, 60 + step, step))
    bar = fig.colorbar(mesh, ax=ax2, shrink=0.8, pad=0.02)
    bar.set_label("height above the flat plane, mm", fontsize=9, color=INK)
    bar.ax.tick_params(labelsize=8, colors=MUTED)
    low, high = float(h_mm.min()), float(h_mm.max())
    ax2.set_title(
        f"Height map from the +z side, tip at the top; lines every {step:g} mm\nlowest {low:+.1f} mm, highest {high:+.1f} mm",
        fontsize=10,
        color=INK,
    )
    listing = ", ".join(f"{k} = {v:g}" for k, v in params.items()) or "all amplitudes zero"
    fig.suptitle(f"{name}:  {listing}", fontsize=12, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main(argv=None):
    matplotlib.use("Agg")
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    modes_figure(out / "modes.png")
    for name in SHAPES:
        shape_figure(name, out / f"shape_{name}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
