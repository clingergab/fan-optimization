"""Draws the set-up pictures for the side-on stroke video (evening-facts spike)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle, Wedge

INK, SOFT, FAN, MARK, CAM = "#1f2933", "#9aa5b1", "#2f6fb0", "#e8590c", "#2b8a3e"
BAD, SKIN, FLOOR = "#c92a2a", "#c8ccd1", "#dfe3e8"


def arm(ax, deg, alpha=1.0, squash=1.0, dots=True, face=False, origin=(0.0, 0.0)):
    """One position of forearm, hand and fan, seen from the side."""
    a = np.radians(deg)
    s = np.array([1.0, squash])
    elbow = np.array(origin, dtype=float)
    wrist = elbow + 0.27 * np.array([np.cos(a * 0.45), np.sin(a * 0.45)]) * s
    d = np.array([np.cos(a), np.sin(a)]) * s
    pin, tip = wrist + 0.10 * d, wrist + 0.32 * d
    ax.plot(*zip(elbow, wrist, strict=True), color=INK, lw=9, alpha=alpha, solid_capstyle="round")
    ax.plot(*zip(wrist, pin, strict=True), color=INK, lw=7, alpha=alpha, solid_capstyle="round")
    if face:
        ax.add_patch(Wedge(pin, 0.22, deg - 70, deg + 70, color=FAN, alpha=0.55 * alpha))
    else:
        ax.plot(*zip(pin, tip, strict=True), color=FAN, lw=3.5, alpha=alpha)
    if dots:
        for p in (elbow, wrist, pin, tip):
            ax.add_patch(Circle(p, 0.012, color=MARK, alpha=alpha, zorder=5))
    return elbow, wrist, pin, tip


def frame(ax, title, colour, xlim=(-0.22, 0.88), ylim=(-0.5, 0.5)):
    ax.add_patch(
        Rectangle(
            (xlim[0], ylim[0]),
            xlim[1] - xlim[0],
            ylim[1] - ylim[0],
            fill=False,
            ec=colour,
            lw=3,
            clip_on=False,
            zorder=9,
        )
    )
    ax.set_title(title, fontsize=11.5, loc="left", color=colour, weight="bold")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")


def swing(ax, **kw):
    arm(ax, 38, 0.28, **kw)
    arm(ax, -38, 0.28, **kw)
    return arm(ax, 0, 1.0, **kw)


fig = plt.figure(figsize=(17, 13.5))
grid = fig.add_gridspec(3, 12, height_ratios=[1.15, 1.0, 0.8], hspace=0.22, wspace=0.6)
fig.suptitle(
    "Side-on stroke video: how to set it up",
    fontsize=18,
    color=INK,
    x=0.02,
    ha="left",
    weight="bold",
    y=0.985,
)

# 1. From above.
top = fig.add_subplot(grid[0, 0:4])
top.set_title("1. The room, seen from above", fontsize=13, loc="left", color=INK)
top.add_patch(Rectangle((-0.75, 0.55), 2.0, 0.05, color=SOFT))
top.text(0.25, 0.64, "plain wall (or a door, a sheet)", ha="center", fontsize=10, color=INK)
top.add_patch(Ellipse((0, 0), 0.42, 0.22, color=SKIN))
top.add_patch(Circle((0, 0), 0.10, color=SOFT))
top.text(0, 0, "you", ha="center", va="center", fontsize=9)
top.add_patch(
    FancyArrowPatch((0.0, 0.14), (0.30, 0.14), arrowstyle="->", mutation_scale=12, color=INK, lw=1)
)
top.text(0.15, 0.19, "you face this way", ha="center", fontsize=8.5, color=INK)
top.plot(
    [0.02, 0.12, 0.42],
    [-0.20, -0.28, -0.28],
    color=INK,
    lw=8,
    solid_capstyle="round",
    solid_joinstyle="round",
)
top.add_patch(Wedge((0.50, -0.28), 0.22, -78, 78, color=FAN, alpha=0.6))
top.text(0.80, -0.28, "fan, flat side up,\npointing ahead", va="center", fontsize=9, color=FAN)
top.add_patch(Rectangle((0.37, -1.86), 0.16, 0.08, color=CAM))
top.text(
    0.45, -1.95, "phone, on its side, propped still", ha="center", va="top", fontsize=10, color=CAM
)
top.add_patch(
    FancyArrowPatch(
        (0.45, -1.76), (0.45, -0.56), arrowstyle="->", mutation_scale=16, color=CAM, lw=1.5, ls="--"
    )
)
top.plot([0.45, -0.20], [-1.76, -0.05], color=CAM, lw=0.8, ls=":")
top.plot([0.45, 0.98], [-1.76, -0.05], color=CAM, lw=0.8, ls=":")
top.text(0.50, -1.15, "1.5 to 2 m\n(5 to 6 ft)", fontsize=10, color=CAM)
top.text(
    -1.05,
    -0.75,
    "The phone is at your\nside, on the side of\nthe arm that fans.\n\nIts view (dotted) takes\nin elbow to fan tip.",
    fontsize=9.5,
    color=INK,
    va="top",
)
top.set_xlim(-1.1, 1.3)
top.set_ylim(-2.1, 0.75)
top.set_aspect("equal")
top.axis("off")

# 2. From the front: heights.
front = fig.add_subplot(grid[0, 4:8])
front.set_title("2. Seen from in front of you: heights", fontsize=13, loc="left", color=INK)
front.add_patch(Rectangle((-0.9, -0.03), 2.9, 0.03, color=FLOOR))
front.plot([0, 0], [0.85, 1.42], color=SOFT, lw=26, solid_capstyle="round")
front.plot([-0.08, -0.08], [0.0, 0.85], color=SOFT, lw=11, solid_capstyle="round")
front.plot([0.08, 0.08], [0.0, 0.85], color=SOFT, lw=11, solid_capstyle="round")
front.add_patch(Circle((0, 1.60), 0.11, color=SOFT))
front.plot(
    [0.20, 0.24, 0.26],
    [1.40, 1.15, 1.12],
    color=INK,
    lw=8,
    solid_capstyle="round",
    solid_joinstyle="round",
)
front.plot([0.05, 0.47], [1.12, 1.12], color=FAN, lw=4)
front.text(0.30, 0.98, "fan, edge-on", fontsize=9, color=FAN, ha="left")
front.add_patch(Rectangle((1.45, 0.0), 0.42, 0.46, fc="white", ec=INK, lw=1.5))
front.plot([1.45, 1.45], [0.46, 0.92], color=INK, lw=2.5)
front.text(1.66, 0.20, "chair", ha="center", fontsize=9)
for i in range(6):
    front.add_patch(
        Rectangle((1.50 + 0.01 * (i % 2), 0.46 + 0.10 * i), 0.30, 0.10, fc="#f1f3f5", ec=INK, lw=1)
    )
front.text(1.66, 0.75, "books", ha="center", fontsize=9)
front.add_patch(Rectangle((1.60, 1.06), 0.03, 0.12, color=CAM))
front.plot([-0.6, 1.9], [1.12, 1.12], color=CAM, lw=1, ls="--")
front.text(1.02, 1.16, "lens level with your hand", fontsize=10, color=CAM, ha="center")
front.text(1.66, 1.24, "phone", fontsize=10, color=CAM, ha="center")
front.add_patch(
    FancyArrowPatch(
        (0.50, 0.30), (1.42, 0.30), arrowstyle="<->", mutation_scale=14, color=CAM, lw=1.3
    )
)
front.text(0.96, 0.34, "1.5 to 2 m", fontsize=10, color=CAM, ha="center")
front.text(
    -0.85,
    0.55,
    "Not looking down\nfrom a table edge,\nnot looking up\nfrom the floor.",
    fontsize=9.5,
    color=INK,
)
front.set_xlim(-0.9, 2.0)
front.set_ylim(-0.1, 1.85)
front.set_aspect("equal")
front.axis("off")

# 3. The frame wanted.
good = fig.add_subplot(grid[0, 8:12])
elbow, wrist, pin, tip = swing(good)
good.add_patch(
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
good.text(0.33, 0.42, "top of the swing: still in the frame", fontsize=9.5, ha="center", color=INK)
good.text(
    0.33, -0.45, "bottom of the swing: still in the frame", fontsize=9.5, ha="center", color=INK
)
good.text(0.72, 0.0, "fan is a\nthin line", fontsize=9.5, color=FAN, va="center")
good.text(-0.19, 0.08, "elbow\nin view", fontsize=9.5, color=INK)
frame(good, "3. What the phone should see   ✓", CAM)

# 4. The marks and the ruler.
marks = fig.add_subplot(grid[1, 0:7])
marks.set_title(
    "4. Close-up: four marks of bright tape, and the ruler", fontsize=13, loc="left", color=INK
)
elbow, wrist, pin, tip = arm(marks, 12)
notes = (
    (elbow, (-0.10, 0.17), "ELBOW\non the bony point,\nsleeve rolled up"),
    (wrist, (0.36, -0.14), "WRIST\non the bone at the side\nof the wrist facing the phone"),
    (pin, (0.30, 0.25), "PIN\non the bolt head or nut"),
    (tip, (0.66, 0.02), "TIP\nend of the blade\nnearest the phone"),
)
for p, at, label in notes:
    marks.annotate(
        label,
        p,
        at,
        fontsize=10,
        color=MARK,
        ha="center",
        va="center",
        weight="bold",
        arrowprops={"arrowstyle": "-", "color": MARK, "lw": 1},
    )
marks.add_patch(Rectangle((-0.02, -0.075), 0.30, 0.028, fc="#f5d76e", ec=INK, zorder=6))
for x in np.linspace(-0.02, 0.28, 13):
    marks.plot([x, x], [-0.075, -0.060], color=INK, lw=0.8, zorder=7)
marks.text(
    -0.16,
    -0.20,
    "RULER or tape measure: hold it against\nyour forearm for 2 seconds at the start,\nnumbers towards the phone, then put it down.\n(It tells me the size of everything.)",
    fontsize=9.5,
    color=INK,
    ha="center",
    va="center",
)
marks.annotate(
    "", (0.0, -0.08), (-0.08, -0.14), arrowprops={"arrowstyle": "-", "color": INK, "lw": 1}
)
marks.text(
    0.50,
    -0.29,
    "Tape or stickers of any colour that stands out against your skin, the fan and the wall.",
    fontsize=9.5,
    color=INK,
    ha="center",
)
marks.set_xlim(-0.42, 0.86)
marks.set_ylim(-0.32, 0.33)
marks.set_aspect("equal")
marks.axis("off")

# 5. Steps.
steps = fig.add_subplot(grid[1, 7:12])
steps.set_title("5. Each clip, in order", fontsize=13, loc="left", color=INK)
lines = (
    "1.  Slow motion on (1/4x is enough). Lots of light.",
    "2.  Start recording. Say which fan it is.",
    "3.  Hold the ruler on your forearm, 2 seconds.",
    "4.  Fan as you normally do, about 10 seconds.",
    "     Do not slow down or tidy the swing.",
    "5.  Stop. Next fan.",
    "",
    "Clips:  printed flat fan (taped)",
    "            large store fan",
    "            small store fan",
)
for i, line in enumerate(lines):
    steps.text(0.02, 0.92 - 0.095 * i, line, fontsize=11, color=INK, transform=steps.transAxes)
steps.axis("off")

# 6. What goes wrong.
wrong = (
    (
        "✗  Too close: the tip leaves the frame",
        {"xlim": (-0.10, 0.50), "ylim": (-0.20, 0.20)},
        {},
        "move the phone back",
    ),
    (
        "✗  Phone looks down from above",
        {},
        {"squash": 0.45},
        "swing looks smaller than it is:\nbring the lens to hand height",
    ),
    (
        "✗  Fan turned towards the phone",
        {},
        {"face": True},
        "you see the fan's face, not a line:\nkeep it pointing straight ahead",
    ),
    ("✗  Phone held in a hand", {}, {}, "the picture shakes:\nprop it on something"),
)
for i, (title, lim, kw, fix) in enumerate(wrong):
    ax = fig.add_subplot(grid[2, 3 * i : 3 * i + 3])
    if i == 3:
        for dx, dy in ((0.03, 0.025), (-0.025, -0.03)):
            arm(ax, 38, 0.10, origin=(dx, dy))
            arm(ax, -38, 0.10, origin=(dx, dy))
            arm(ax, 0, 0.30, origin=(dx, dy))
    swing(ax, **kw)
    frame(ax, title, BAD, **lim)
    ax.text(0.5, -0.04, fix, fontsize=10, color=INK, ha="center", va="top", transform=ax.transAxes)

fig.savefig(
    Path(__file__).with_name("side_on_video_guide.png"),
    dpi=120,
    facecolor="white",
    bbox_inches="tight",
)
