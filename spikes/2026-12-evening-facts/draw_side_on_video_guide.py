"""Draws the set-up picture for the side-on stroke video (evening-facts spike)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

INK, SOFT, FAN, MARK, CAM = "#1f2933", "#9aa5b1", "#2f6fb0", "#e8590c", "#2b8a3e"


def arm(ax, deg, alpha):
    elbow = np.array([0.0, 0.0])
    a = np.radians(deg)
    wrist = elbow + 0.27 * np.array([np.cos(a * 0.45), np.sin(a * 0.45)])
    d = np.array([np.cos(a), np.sin(a)])
    pin, tip = wrist + 0.10 * d, wrist + 0.32 * d
    ax.plot(*zip(elbow, wrist, strict=True), color=INK, lw=9, alpha=alpha, solid_capstyle="round")
    ax.plot(*zip(wrist, pin, strict=True), color=INK, lw=7, alpha=alpha, solid_capstyle="round")
    ax.plot(*zip(pin, tip, strict=True), color=FAN, lw=3.5, alpha=alpha)
    for p in (elbow, wrist, pin, tip):
        ax.add_patch(Circle(p, 0.012, color=MARK, alpha=alpha, zorder=5))
    return elbow, wrist, pin, tip


fig, (top, view) = plt.subplots(1, 2, figsize=(14, 6.6), gridspec_kw={"width_ratios": [1, 1.35]})

top.set_title("1. Where the phone goes (seen from above)", fontsize=13, loc="left", color=INK)
top.add_patch(Circle((0, 0), 0.11, color=SOFT))
top.text(0, 0, "you", ha="center", va="center", fontsize=10)
top.plot([0.08, 0.30], [-0.16, -0.16], color=INK, lw=8, solid_capstyle="round")
top.plot([0.30, 0.66], [-0.16, -0.16], color=FAN, lw=4)
top.text(0.48, -0.11, "fan, pointing ahead", ha="center", fontsize=9, color=FAN)
top.add_patch(Rectangle((0.28, -1.72), 0.16, 0.08, color=CAM))
top.text(
    0.36,
    -1.82,
    "phone, propped still,\nlens at the height of your hand",
    ha="center",
    va="top",
    fontsize=10,
    color=CAM,
)
top.add_patch(
    FancyArrowPatch(
        (0.36, -1.62), (0.36, -0.22), arrowstyle="->", mutation_scale=16, color=CAM, lw=1.5, ls="--"
    )
)
top.text(0.40, -0.95, "1.5 to 2 m\n(5 to 6 ft)", fontsize=10, color=CAM)
top.plot([0.30, 0.42, 0.42], [-0.24, -0.24, -0.16], color=CAM, lw=1)
top.text(0.44, -0.30, "square on (90°)", fontsize=9, color=CAM)
top.add_patch(Rectangle((-0.35, 0.42), 1.3, 0.04, color=SOFT))
top.text(0.30, 0.50, "plain wall behind you", ha="center", fontsize=10, color=INK)
top.text(
    -0.45,
    -0.62,
    "The fan moves up and\ndown, out of this page.\nThe phone looks at it\nfrom your side.",
    fontsize=9.5,
    color=INK,
    va="top",
)
top.set_xlim(-0.5, 1.05)
top.set_ylim(-2.05, 0.62)
top.set_aspect("equal")
top.axis("off")

view.set_title(
    "2. What the phone should see (frame held sideways)", fontsize=13, loc="left", color=INK
)
view.add_patch(Rectangle((-0.22, -0.52), 1.10, 1.02, fill=False, ec=INK, lw=2))
arm(view, 38, 0.28)
arm(view, -38, 0.28)
elbow, wrist, pin, tip = arm(view, 0, 1.0)
view.add_patch(
    FancyArrowPatch(
        (0.66, 0.27),
        (0.66, -0.27),
        connectionstyle="arc3,rad=-0.25",
        arrowstyle="<->",
        mutation_scale=16,
        color=SOFT,
        lw=1.5,
    )
)
for p, label, dy in (
    (elbow, "elbow", -0.06),
    (wrist, "wrist", -0.06),
    (pin, "pin", 0.045),
    (tip, "tip", 0.045),
):
    view.text(p[0], p[1] + dy, label, ha="center", fontsize=10, color=MARK, weight="bold")
view.text(
    0.30,
    -0.37,
    "orange dots = bits of bright tape or sticker",
    fontsize=9.5,
    color=MARK,
    ha="center",
)
view.add_patch(Rectangle((-0.16, -0.47), 0.30, 0.025, fc="#f5d76e", ec=INK))
for x in np.linspace(-0.16, 0.14, 7):
    view.plot([x, x], [-0.47, -0.455], color=INK, lw=0.8)
view.text(-0.01, -0.435, "ruler, held beside your forearm", fontsize=9, ha="center", color=INK)
view.text(
    0.33,
    0.44,
    "whole swing inside the frame, top and bottom, with room to spare",
    fontsize=9.5,
    ha="center",
    color=INK,
)
view.text(0.70, 0.0, "fan seen\nedge-on:\na thin line", fontsize=9.5, color=FAN, va="center")
view.set_xlim(-0.26, 0.92)
view.set_ylim(-0.56, 0.54)
view.set_aspect("equal")
view.axis("off")

fig.tight_layout()
fig.savefig(Path(__file__).with_name("side_on_video_guide.png"), dpi=130, facecolor="white")
