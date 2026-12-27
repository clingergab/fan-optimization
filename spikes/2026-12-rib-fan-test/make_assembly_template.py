"""Draws a full-size paper template for laying out the ribs and the cloth. Four US Letter pages.

Usage: python3 make_assembly_template.py <out.pdf>. Print at 100 % ("actual size"), not "fit to page".
"""

import math
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rib_geometry as g
from matplotlib.backends.backend_pdf import PdfPages

SPREAD_DEG = 157.0
CLOTH_R_IN, CLOTH_R_OUT, CLOTH_DEG = 65.0, 230.0, 165.0
PAGE_IN = (11.0, 8.5)
WIN = (250.0, 185.0)
X0, Y0 = -250.0, -30.0
BLEED = 5.0


def rib_angles():
    step = SPREAD_DEG / (g.RIB_COUNT - 1)
    return [-SPREAD_DEG / 2 + i * step for i in range(g.RIB_COUNT)]


def draw(ax):
    half = g.BASE_WIDTH / 2
    for n, deg in enumerate(rib_angles(), 1):
        a = math.radians(deg)
        along, across = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        corners = [
            along * -g.TAIL_LENGTH + across * half,
            along * g.TIP_X + across * half,
            along * g.TIP_X - across * half,
            along * -g.TAIL_LENGTH - across * half,
        ]
        xs, ys = zip(*(corners + corners[:1]), strict=True)
        ax.plot(xs, ys, color="0.55", lw=0.6)
        ax.plot(*zip(along * 20, along * 240, strict=True), color="k", lw=0.4, ls=(0, (6, 3)))
        ax.text(*(along * 246), str(n), ha="center", va="center", fontsize=9)
    for r, deg, style in (
        (CLOTH_R_IN, CLOTH_DEG, "-"),
        (CLOTH_R_OUT, CLOTH_DEG, "-"),
        (g.TIP_X, SPREAD_DEG, ":"),
    ):
        t = np.radians(np.linspace(-deg / 2, deg / 2, 400))
        ax.plot(r * np.sin(t), r * np.cos(t), color="tab:red", lw=0.9, ls=style)
    for sign in (-1, 1):
        a = math.radians(sign * CLOTH_DEG / 2)
        ax.plot(
            [CLOTH_R_IN * math.sin(a), CLOTH_R_OUT * math.sin(a)],
            [CLOTH_R_IN * math.cos(a), CLOTH_R_OUT * math.cos(a)],
            color="tab:red",
            lw=0.9,
        )
    ax.plot([-6, 6], [0, 0], "k", lw=0.5)
    ax.plot([0, 0], [-6, 6], "k", lw=0.5)
    ax.add_patch(plt.Circle((0, 0), g.PIN_HOLE_D / 2, fill=False, lw=0.6))
    ax.text(0, -12, "pin", ha="center", fontsize=8)
    ax.text(
        0,
        150,
        "red: cloth outline (inner 65 mm, outer 230 mm, 165°)\ngrey: ribs, 14.3° apart; dotted red: the tips",
        ha="center",
        fontsize=8,
        color="0.3",
    )


def main(argv):
    with PdfPages(argv[1]) as pdf:
        for row in range(2):
            for col in range(2):
                x0, y0 = X0 + col * WIN[0], Y0 + (1 - row) * WIN[1]
                fig = plt.figure(figsize=PAGE_IN)
                w, h = (WIN[0] + 2 * BLEED) / 25.4, (WIN[1] + 2 * BLEED) / 25.4
                ax = fig.add_axes(
                    [
                        (PAGE_IN[0] - w) / 2 / PAGE_IN[0],
                        (PAGE_IN[1] - h) / 2 / PAGE_IN[1],
                        w / PAGE_IN[0],
                        h / PAGE_IN[1],
                    ]
                )
                draw(ax)
                ax.add_patch(plt.Rectangle((x0, y0), *WIN, fill=False, lw=0.5, color="tab:blue"))
                bx, by = x0 + 20, y0 + 8
                ax.plot([bx, bx + 100], [by, by], "k", lw=1.2)
                for t in range(0, 101, 10):
                    ax.plot([bx + t, bx + t], [by, by + (4 if t % 50 == 0 else 2)], "k", lw=0.6)
                ax.text(bx + 105, by, "100 mm: measure this bar", fontsize=7, va="center")
                ax.text(
                    x0 + WIN[0] / 2,
                    y0 + WIN[1] - 6,
                    f"page {row * 2 + col + 1} of 4 (row {row + 1}, column {col + 1}); cut on the blue line and tape the pages together",
                    ha="center",
                    fontsize=7,
                    color="tab:blue",
                )
                ax.set_xlim(x0 - BLEED, x0 + WIN[0] + BLEED)
                ax.set_ylim(y0 - BLEED, y0 + WIN[1] + BLEED)
                ax.set_aspect("equal")
                ax.axis("off")
                pdf.savefig(fig)
                plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
