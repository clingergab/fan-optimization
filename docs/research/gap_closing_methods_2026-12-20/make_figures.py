"""Draw the figures of the gap-closing report. Run: python3 make_figures.py (writes PNGs beside itself).

Every sketch is a schematic, not a drawing to scale: thickness is drawn taller than it is so that
features of a millimetre or less can be seen. Numbers printed on the figures are copied from the
repository documents cited in README.md; this script computes only the overlap curve of figure 1,
from the V1 outline (12 mm wide at the pin, 51 mm at the tip, 220 mm long).
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.transforms import Affine2D  # noqa: E402

OUT = Path(__file__).resolve().parent

LOWER = "#4C78A8"
UPPER = "#9ECAE9"
THIRD = "#C6DBEF"
FLEX = "#F58518"
FOREIGN = "#D62728"
MAGNET = "#333333"
AIR = "#888888"
INK = "#222222"
VOID = "#FFFFFF"
FELT = "#B79F7F"

W = 26.0
T = 2.5
LAP = 8.0
PITCH_X = W - LAP

plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})


def blade(ax, x, y, w=W, t=T, fc=LOWER, hollow=True, angle=0.0, pivot=None, zorder=2):
    """One blade in cross-section: a closed shell with an empty middle."""
    tr = ax.transData
    if angle:
        px, py = pivot if pivot else (x + w / 2, y + t / 2)
        tr = Affine2D().rotate_deg_around(px, py, angle) + ax.transData
    ax.add_patch(Rectangle((x, y), w, t, fc=fc, ec=INK, lw=0.8, transform=tr, zorder=zorder))
    if hollow and t > 1.6:
        ax.add_patch(
            Rectangle(
                (x + 1.6, y + 0.6),
                w - 3.2,
                t - 1.2,
                fc=VOID,
                ec="none",
                transform=tr,
                zorder=zorder,
            )
        )


def box(ax, x, y, w, h, fc, zorder=3, ec=INK, lw=0.6):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=zorder))


def arrow(ax, p0, p1, color=AIR, lw=1.2, ls="-", rad=0.0, zorder=6):
    ax.add_patch(
        FancyArrowPatch(
            p0,
            p1,
            arrowstyle="-|>",
            mutation_scale=9,
            color=color,
            lw=lw,
            ls=ls,
            connectionstyle=f"arc3,rad={rad}",
            zorder=zorder,
        )
    )


def note(ax, x, y, text, ha="left", va="center", color=INK, size=8, weight="normal"):
    ax.text(x, y, text, ha=ha, va=va, color=color, fontsize=size, fontweight=weight, zorder=8)


def callout(ax, text, xy, xytext, ha="left", va="center", color=INK, size=8):
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        ha=ha,
        va=va,
        fontsize=size,
        color=color,
        zorder=8,
        arrowprops={"arrowstyle": "-", "color": color, "lw": 0.7, "shrinkA": 1, "shrinkB": 1},
    )


def setup(ax, title):
    ax.set_xlim(-5, 53)
    ax.set_ylim(-4.2, 11.0)
    ax.set_aspect(2.0)
    ax.axis("off")
    ax.text(51, 10.9, title, ha="right", va="top", fontsize=8.5, color="#777777", fontweight="bold")


def pair_open(ax, gap=0.0, lap=LAP, **kw):
    blade(ax, 0, 0, fc=LOWER, **kw)
    blade(ax, W - lap, T + gap, fc=UPPER, **kw)


def pair_folded(ax, gap=0.0, **kw):
    blade(ax, 0, 0, fc=LOWER, **kw)
    blade(ax, 0, T + gap, fc=UPPER, **kw)


TOP = 9.3  # y of the upper text line in a panel
BOT = -3.0  # y of the lower text line in a panel


def m_v1(ao, af):
    blade(ao, 0, 0, fc=LOWER)
    blade(ao, W - 1.0, T + 1.6, fc=UPPER)
    arrow(ao, (25.5, -1.6), (25.5, 7.4), ls="--")
    note(ao, 27, 7.2, "air goes through", color="#555555")
    callout(
        ao,
        "tip overlap only ~0.7 mm; gone if\nthe fan opens 2° too far",
        (25.3, 2.4),
        (-4, TOP - 1.4),
    )
    callout(
        ao, "blade lifts: ~5 mm at the tip when\npushed by hand (measured)", (40, 4.1), (22, BOT)
    )
    pair_folded(af)
    note(af, 28, 2.5, "2.5 mm per blade:\n12 blades = 30 mm at the pin")


def m_lap(ao, af):
    pair_open(ao, gap=0.35)
    arrow(ao, (18.3, 2.68), (26.6, 2.68), ls="--", lw=0.9)
    callout(ao, "8–10 mm of overlap all the way to the tip", (22, 5.3), (-4, TOP))
    callout(
        ao,
        "the leak path is long and thin: a gap HELD under\n0.3–0.5 mm leaks about 1 % or less (calculated)",
        (22, 2.68),
        (-2, BOT),
    )
    pair_folded(af)
    note(af, 28, 2.5, "no added thickness;\ntip 7–10 mm wider")


def m_stop(ao, af):
    pair_open(ao)
    box(ao, 4, T - 1.2, 20.5, 1.2, VOID)
    box(ao, 21.5, T - 1.1, 3.0, 1.6, UPPER)
    callout(ao, "stud under the upper blade", (23, 2.7), (-4, TOP))
    callout(
        ao,
        "blind pocket (a recess, not a hole), curved about\nthe pin; its closed end is the stop",
        (10, 1.9),
        (-4, BOT),
    )
    pair_folded(af)
    box(af, 4, T - 1.2, 20.5, 1.2, VOID)
    box(af, 4.0, T - 1.1, 3.0, 1.6, UPPER)
    note(af, 28, 2.5, "the stud stays in the\npocket: no added\nthickness")


def m_rail(ao, af):
    pair_open(ao)
    box(ao, 0, T - 1.3, 24.5, 1.3, VOID)
    box(ao, 19.5, T - 1.2, 5.0, 1.3, UPPER)
    callout(
        ao,
        "a shoe under the upper blade rides in a groove\nthat follows a circle about the pin",
        (21.5, 1.9),
        (-4, TOP),
    )
    callout(ao, "closed end of the groove\n= the open stop", (24.5, 1.8), (-4, BOT))
    x0, y0 = 36.0, -3.9
    box(ao, x0, y0, 11, 2.6, LOWER)
    box(ao, x0 + 3.0, y0 + 1.1, 5.0, 0.9, VOID)
    box(ao, x0 + 4.4, y0 + 1.95, 2.2, 0.7, VOID, ec="none")
    box(ao, x0, y0 + 2.6, 11, 1.2, UPPER)
    box(ao, x0 + 4.6, y0 + 1.9, 1.8, 0.8, UPPER, ec="none")
    box(ao, x0 + 3.4, y0 + 1.2, 4.2, 0.7, UPPER)
    note(
        ao,
        x0 - 1,
        y0 + 2.0,
        "seen side-on:\nT-shaped, so it\ncannot lift out",
        ha="right",
        size=7.5,
    )
    pair_folded(af)
    box(af, 0, T - 1.3, 24.5, 1.3, VOID)
    box(af, 1.5, T - 1.2, 5.0, 1.3, UPPER)
    note(af, 28, 2.5, "the shoe is in the\ngroove at every angle:\nno added thickness")


def m_twist(ao, af):
    ang = 2.2
    blade(ao, 0, 0.0, fc=LOWER, angle=ang, pivot=(13, 1.25))
    blade(ao, W - LAP, 2.2, fc=UPPER, angle=ang, pivot=(31, 3.45))
    ao.plot([18.3], [2.85], marker="o", ms=5, color=FOREIGN, zorder=9)
    callout(
        ao,
        "each blade printed with a slight twist\n(1–2 mm across its width)",
        (36, 5.3),
        (-4, TOP),
    )
    callout(
        ao,
        "open: neighbours press on each other here,\n0.15–0.9 N per seam (calculated)",
        (18.3, 2.85),
        (0, BOT),
    )
    blade(af, 0, 0.0, fc=LOWER, angle=ang, pivot=(13, 1.25))
    blade(af, 0, T, fc=UPPER, angle=ang, pivot=(13, 1.25))
    note(
        af,
        28,
        3.0,
        "every blade has the\nsame twist, so they nest:\nno added thickness,\nno stress when shut",
    )


def m_lips(ao, af):
    s, b = 1.0, 3.0
    blade(ao, 0, 0, fc=LOWER)
    box(ao, W - b, T, b, s, LOWER)
    xa = W - 2 * b
    blade(ao, xa, T + s, fc=UPPER)
    box(ao, xa, T, b, s, UPPER)
    callout(ao, "a raised lip along each blade's covered edge", (W - 1.5, 3.0), (-4, TOP))
    callout(ao, "open: lip meets lip = a stop\nand two lines of seal", (W - b, 3.0), (0, BOT))
    blade(af, 0, 0, fc=LOWER)
    box(af, W - b, T, b, s, LOWER)
    blade(af, 0, T + s, fc=UPPER)
    box(af, 0, T, b, s, UPPER)
    note(
        af,
        28,
        3.0,
        "each blade rests on the\nlips: 3.5 mm per blade,\n12 blades = 42 mm\n(30 mm only if the body\nis thinned to 1.5 mm)",
    )


def m_zseam(ao, af):
    t, h, p = 0.6, 1.5, 2.5

    def zblade(ax, x, y, fc):
        box(ax, x, y, W, t, fc, zorder=3)
        box(ax, x, y - h + 0.05, 1.6, h, fc, zorder=3)
        box(ax, x + W - 1.6, y + t - 0.05, 1.6, h, fc, zorder=3)

    zblade(ao, 0, 1.5, LOWER)
    zblade(ao, W - 3.2, 1.5 + p, UPPER)
    callout(
        ao,
        "one thin skin (0.45–0.84 mm) with a flange\nup on one edge and down on the other",
        (10, 2.0),
        (-4, TOP),
    )
    callout(ao, "flanges overlap by about 1 mm", (W - 1.6, 3.4), (0, BOT))
    zblade(af, 0, 1.5, LOWER)
    zblade(af, 0, 1.5 + p, UPPER)
    note(
        af,
        28,
        3.2,
        "flanges hang in the\nspace between skins:\n2.0–2.5 mm per blade\n(24–30 mm at the pin)",
    )


def m_claw(ao, af):
    for ax, xa in ((ao, W - LAP), (af, 0.0)):
        blade(ax, 0, 0, fc=LOWER, hollow=False)
        ax.plot([0.3, W - 0.3], [1.25, 1.25], color=VOID, lw=2.0, zorder=4)
        blade(ax, xa, T, fc=UPPER, hollow=False)
        box(ax, xa + 0.6, 1.0, 2.2, 1.5, UPPER, zorder=5)
    note(ao, -4, TOP, "view of the two tip end faces (white line = groove)")
    callout(
        ao,
        "a claw on the upper blade's tip corner hooks\ninto a groove along the lower blade's tip",
        (W - LAP + 1.7, 1.4),
        (-2, BOT),
    )
    note(
        af,
        28,
        2.5,
        "the claw rides along\nthe groove: no added\nthickness. Needs an\narc-shaped tip",
    )


def strap(ao, af, colour, ends):
    pair_open(ao)
    xb, xa = 16.5, 27.5
    ao.plot([xb, xa], [T, T], color=colour, lw=2.6, zorder=7, solid_capstyle="butt")
    pair_folded(af)
    xa_f = xa - PITCH_X
    af.plot(
        [xa_f, xb, xb - 0.6, xa_f + 0.9],
        [T - 0.07, T - 0.07, T + 0.07, T + 0.07],
        color=colour,
        lw=1.8,
        zorder=7,
    )
    for ax, pts in ((ao, (xb, xa)), (af, (xb, xa_f))):
        if ends == "pocket":
            box(ax, pts[0] - 1.6, T - 0.9, 1.6, 0.9, colour, zorder=7)
            box(ax, pts[1], T, 1.6, 0.9, colour, zorder=7)
        else:
            ax.plot(
                [pts[0] - 2.5, pts[0]], [T, T], color=MAGNET, lw=4, zorder=6, solid_capstyle="butt"
            )
            ax.plot(
                [pts[1], pts[1] + 2.5], [T, T], color=MAGNET, lw=4, zorder=6, solid_capstyle="butt"
            )
    return xb, xa


def m_strap_printed(ao, af):
    xb, _ = strap(ao, af, FLEX, "pocket")
    callout(
        ao,
        "a thin strap through the seam; a T-shaped end\nslides into a blind pocket in each blade",
        (22, T),
        (-4, TOP),
    )
    callout(ao, "pulled tight when open = a stop and a cover", (xb - 0.8, T - 0.4), (0, BOT))
    note(
        af,
        28,
        2.7,
        "the strap lies folded\nbetween the blades:\n+0.2–0.4 mm per seam\n(+2 to +4.4 mm in all)",
    )


def m_strip_glued(ao, af):
    xb, _ = strap(ao, af, FOREIGN, "glue")
    callout(
        ao,
        "a film strip through the seam, glued to\nboth blades (black = glue)",
        (22, T),
        (-4, TOP),
    )
    callout(ao, "pulled tight when open = a stop and a cover", (xb - 1, T), (0, BOT))
    note(
        af,
        28,
        2.7,
        "the film folds between\nthe blades:\n+0.1–0.2 mm per seam\n(+1 to +2 mm in all)",
    )


def m_tpu_lip(ao, af):
    gap = 1.2

    def lip(ax, x, y, tip_y):
        ax.add_patch(
            Polygon(
                [
                    (x + W - 0.2, y + 0.9),
                    (x + W - 0.2, y + 1.7),
                    (x + W + 9, tip_y),
                    (x + W + 9, tip_y - 0.5),
                ],
                closed=True,
                fc=FLEX,
                ec=INK,
                lw=0.6,
                zorder=5,
            )
        )

    blade(ao, 0, 0, fc=LOWER)
    blade(ao, W - LAP, T + gap, fc=UPPER)
    lip(ao, 0, 0, T + gap)
    callout(
        ao,
        "a soft lip (TPU) printed along each blade's\ncovered edge, 8–10 mm wide",
        (W + 4, 2.4),
        (-4, TOP),
    )
    callout(
        ao,
        "it wipes the neighbour's underside and follows\na gap of 0–2 mm (calculated)",
        (W + 8.5, 3.4),
        (0, BOT),
    )
    blade(af, 0, 0, fc=LOWER)
    blade(af, 0, T, fc=UPPER)
    lip(af, 0, 0, T - 0.2)
    lip(af, 0, T, 2 * T - 0.2)
    note(
        af,
        0,
        BOT,
        "lips nest beside the stack: no added thickness;\nthe folded fan is 8–10 mm wider",
    )


def m_pleat(ao, af):
    xs = np.linspace(0, 48, 7)
    ys = np.array([1.0, 3.2, 1.0, 3.2, 1.0, 3.2, 1.0])
    for i in range(6):
        ao.plot(
            xs[i : i + 2],
            ys[i : i + 2],
            color=LOWER if i % 2 == 0 else UPPER,
            lw=5,
            zorder=3,
            solid_capstyle="butt",
        )
    ao.plot(xs, ys, "o", color=FLEX, ms=6, zorder=6)
    callout(
        ao,
        "no blades stacked on the pin: stiff panels joined\nedge to edge by soft printed hinges (orange)",
        (xs[2], ys[2]),
        (-4, TOP),
    )
    note(ao, 0, BOT, "the surface is continuous, so there is no seam to close")
    for i in range(6):
        y = 0.3 + i * 0.9
        af.plot(
            [0, 22],
            [y, y + 0.5],
            color=LOWER if i % 2 == 0 else UPPER,
            lw=5,
            zorder=3,
            solid_capstyle="butt",
        )
        af.plot([22 if i % 2 == 0 else 0], [y + 0.72], "o", color=FLEX, ms=5, zorder=6)
    note(
        af,
        26,
        3.0,
        "folds like a paper fan,\nabout 25 mm thick.\nA different fan: flat or\ncone-shaped panels only",
    )


def m_flaps(ao, af):
    pair_open(ao, gap=1.0)
    ao.plot([W - LAP, W - LAP - 7], [T + 1.0 + T, T + 0.05], color=FOREIGN, lw=1.6, zorder=7)
    ao.plot([W, W + 7], [0.0, T + 0.95], color=FOREIGN, lw=1.6, zorder=7)
    callout(
        ao, "a thin film flap on each edge, loose at its free end", (W - LAP - 4, 4.3), (-4, TOP)
    )
    callout(ao, "air pressure pushes one flap shut on each stroke", (W + 4, 2.0), (0, BOT))
    pair_folded(af)
    af.plot([0, -4.5], [2 * T, 2 * T], color=FOREIGN, lw=1.6, zorder=7)
    af.plot([W, W + 4.5], [0, 0], color=FOREIGN, lw=1.6, zorder=7)
    note(af, 33, 3.2, "flaps stick out\n8–15 mm; about\n+0.05 mm per face")


def m_magnets(ao, af):
    pair_open(ao)
    box(ao, 20.5, T - 0.55, 3, 0.5, MAGNET, zorder=6)
    box(ao, 20.5, T + 0.05, 3, 0.5, MAGNET, zorder=6)
    callout(
        ao,
        "a small magnet in each face, inside the overlap;\nthe pair lines up only when the fan is open",
        (22, 2.5),
        (-4, TOP),
    )
    note(ao, 0, BOT, "holds the blades together; does not seal or stop by itself")
    pair_folded(af)
    box(af, 20.5, T - 0.55, 3, 0.5, MAGNET, zorder=6)
    box(af, 20.5 - PITCH_X, T + 0.05, 3, 0.5, MAGNET, zorder=6)
    note(af, 28, 2.5, "flush magnets:\nno added thickness")


def m_felt(ao, af):
    g = 0.9
    pair_open(ao, gap=g)
    box(ao, W - LAP + 0.5, T, LAP - 1, g, FELT, zorder=5)
    callout(ao, "a soft strip (felt or brush) between the faces", (22, T + g / 2), (-4, TOP))
    note(ao, 0, BOT, "fills small gaps only; rubs all the way when folding")
    pair_folded(af, gap=g)
    box(af, W - LAP + 0.5, T, LAP - 1, g, FELT, zorder=5)
    note(af, 28, 2.9, "+0.5–1 mm per seam:\n12 blades = 36–41 mm")


def m_thicker(ao, af):
    t2, w2 = 3.75, 30.0
    blade(ao, -4, 0, w=w2, t=t2, fc=LOWER)
    blade(ao, -4 + w2 - LAP, t2, w=w2, t=t2, fc=UPPER)
    note(
        ao,
        -4,
        TOP,
        "fewer, wider, thicker blades: each about 5 times stiffer\n(calculated), so it bends away from its neighbour less",
    )
    note(ao, 0, BOT, "7 seams in place of 11")
    blade(af, -4, 0, w=w2, t=t2, fc=LOWER)
    blade(af, -4, t2, w=w2, t=t2, fc=UPPER)
    note(
        af, 32, 3.7, "8 x 3.75 mm = 30 mm,\nthe same; folded fan\n85–90 mm wide\n(V1: about 51 mm)"
    )


def m_hub(ao, af):
    for ax, r_face, label in (
        (ao, 6.0, "V1: boss face radius 6 mm"),
        (af, 15.0, "wider faces (12–15 mm) and a set clamp force"),
    ):
        ax.plot([10, 10], [-1.5, 8.3], color=MAGNET, lw=3, zorder=2)
        for k, fc in enumerate((LOWER, UPPER, THIRD)):
            y = 0.5 + k * 2.2
            box(ax, 10 - r_face, y, 2 * r_face, 2.0, fc, zorder=3)
            ax.plot(
                [10 + r_face, 50],
                [y + 1.0, y + 1.0],
                color=fc,
                lw=5,
                zorder=3,
                solid_capstyle="butt",
            )
        box(ax, 10 - r_face - 1, 7.2, 2 * r_face + 2, 0.7, FLEX if ax is af else MAGNET, zorder=4)
        note(ax, -4, BOT, label, weight="bold")
    note(ao, 18, 9.4, "0.1 mm of slack between the bosses\nwould be 3.7 mm at the tip (calculated)")
    note(
        af,
        -4,
        9.4,
        "a spring cap (orange) presses the stack; with the wider\nfaces, 0.1 mm of slack is 1.5 mm at the tip (calculated)",
    )


def m_small(ao, af):
    pair_open(ao, gap=1.0)
    ao.add_patch(
        Polygon(
            [(W - 0.3, 1.9), (W - 0.3, 2.5), (W + 6, 3.5), (W + 6, 3.1)],
            closed=True,
            fc=LOWER,
            ec=INK,
            lw=0.6,
            zorder=5,
        )
    )
    callout(
        ao,
        "a thin lip in the SAME hard plastic is 100–2000 times stiffer\nthan the blade (calculated): it props the neighbour up",
        (W + 4, 3.2),
        (-4, TOP),
    )
    note(ao, 0, BOT, "set aside by the review for single-material prints")
    xs = np.linspace(0, W, 30)
    for k, fc in enumerate((LOWER, UPPER)):
        cam = 1.6 * (1 - ((xs - W / 2) / (W / 2)) ** 2)
        af.fill_between(
            xs + k * 9.0, cam + k * 2.5, cam + k * 2.5 + 1.2, color=fc, ec=INK, lw=0.6, zorder=3 + k
        )
    note(
        af,
        -4,
        TOP,
        "blades curved across their width nest when shut, but must\nclimb over each other's hump half-way through opening",
    )
    note(af, 0, BOT, "parked by the review (cross-wise camber)")


def m_hooked_detent(ao, af):
    pair_open(ao)
    box(ao, 19.0, T - 1.05, 4.6, 1.05, VOID)
    box(ao, 22.3, T - 0.45, 1.3, 0.45, LOWER, ec=INK)
    ao.add_patch(
        Polygon(
            [
                (20.3, T),
                (20.3, T - 0.5),
                (19.7, T - 0.5),
                (19.7, T - 0.95),
                (22.2, T - 0.95),
                (22.2, T - 0.5),
                (21.3, T - 0.5),
                (21.3, T),
            ],
            closed=True,
            fc=UPPER,
            ec=INK,
            lw=0.6,
            zorder=6,
        )
    )
    callout(
        ao,
        "a mushroom-shaped bump slips under a small ledge\nat the open position (a click that hooks)",
        (21, 1.9),
        (-4, TOP),
    )
    note(ao, 0, BOT, "while folding it rides over the neighbour's face on blade flex")
    pair_folded(af)
    box(af, 19.0, T - 1.05, 4.6, 1.05, VOID)
    box(af, 1.0, T - 1.05, 4.6, 1.05, VOID)
    box(af, 2.2, T - 0.9, 2.2, 0.9, UPPER)
    note(af, 28, 2.5, "the bump rests in a\nsecond recess when\nshut: no added thickness")


def m_leaf(ao, af):
    for k, fc in enumerate((LOWER, UPPER, THIRD)):
        box(ao, 2 + k * 17, 0.6 + k * 0.5, 5, 1.6, fc)
    xs = np.array([4.5, 13, 21.5, 30, 38.5])
    ys = np.array([2.3, 4.6, 2.8, 5.1, 3.3])
    ao.plot(xs, ys, color=FOREIGN, lw=1.6, zorder=6)
    callout(
        ao,
        "thin sticks carry a pleated sheet of fabric or film\n(how shop fans are made)",
        (13, 4.6),
        (-4, TOP),
    )
    note(ao, 0, BOT, "the sheet is continuous: no seams. It is glued on, not printed")
    for k, fc in enumerate((LOWER, UPPER, THIRD)):
        box(af, 2, 0.4 + k * 2.0, 5, 1.2, fc)
        af.plot(
            [2, 9, 2],
            [0.4 + k * 2.0 + 1.3, 0.4 + k * 2.0 + 1.65, 0.4 + k * 2.0 + 1.95],
            color=FOREIGN,
            lw=1.2,
            zorder=6,
        )
    note(
        af,
        14,
        3.0,
        "pleats fold between the sticks.\nShop fans weighed: 23.6 g and 126.4 g\n(V1: 212 g)",
    )


def m_elastic(ao, af):
    pair_open(ao, gap=0.6)
    ao.plot([12, 32], [T + 0.02, T + 0.58], color=FOREIGN, lw=1.4, ls=(0, (2, 1)), zorder=7)
    ao.plot([12, 32], [T + 0.02, T + 0.58], "o", color=MAGNET, ms=3.5, zorder=8)
    callout(ao, "a stretched elastic thread or band across the seam", (22, T + 0.3), (-4, TOP))
    note(ao, 0, BOT, "pulls the blades together, but also pulls the fan shut")
    pair_folded(af, gap=0.0)
    note(af, 28, 2.5, "rated 'low' by the\n2026-11-29 study")


def m_tape(ao, af):
    for ax in (ao, af):
        blade(ax, 0, 0, fc=LOWER)
        blade(ax, W - LAP, T, fc=UPPER)
        ax.plot(
            [10, W - LAP, W - LAP, 30],
            [T + 0.12, T + 0.12, 2 * T + 0.12, 2 * T + 0.12],
            color=FOREIGN,
            lw=2.2,
            zorder=7,
        )
    callout(ao, "tape stuck over the seam of the open fan", (14, T + 0.12), (-4, TOP))
    note(ao, 0, BOT, "measured: 3.0 to 3.8 m/s (single runs). A test tool only")
    note(af, -4, TOP, "cannot fold: the tape locks the fan open", weight="bold")


def m_zero_clear(ao, af):
    pair_open(ao, gap=0.0)
    ao.plot([W - LAP, W], [T, T], color=FOREIGN, lw=2.2, zorder=7)
    callout(
        ao,
        "blade exactly as thick as the step between blades\nat the pin, all the way out to the tip",
        (22, T),
        (-4, TOP),
    )
    note(
        ao,
        0,
        BOT,
        "on the V1 files 89 % of the overlap touches (calculated);\nthe printed fan still shows gaps",
    )
    pair_folded(af)
    note(
        af, 28, 2.5, "no added thickness.\nCheck on fan 00:\nfeeler gauge, shut\nand open (test T8)"
    )


def m_sandwich(ao, af):
    for ax, step in ((ao, 9.0), (af, 0.0)):
        for k, fc in enumerate((LOWER, UPPER, THIRD)):
            blade(ax, k * step, 1.0 + k * 1.2, w=22, t=1.2, fc=fc, hollow=False)
        box(ax, -3, 0.2, 14, 0.8, MAGNET)
        box(ax, -3, 4.6, 14, 0.8, MAGNET)
    callout(
        ao,
        "camera-iris way: thin leaves kept flat\nbetween two plates (black)",
        (4, 5.0),
        (-4, TOP),
    )
    note(
        ao,
        0,
        BOT,
        "a fan has plates only at the hub, so this reaches\nonly the first centimetres (see sketch 12)",
        va="center",
    )
    note(af, 26, 3.0, "a sketch of the principle,\nnot a proposal")


def m_cover_leaf(ao, af):
    blade(ao, 0, 0, fc=LOWER)
    blade(ao, W - 3, T + 0.9, fc=UPPER)
    box(ao, W - 12, T, 21, 0.8, THIRD)
    callout(
        ao,
        "a second set of thin leaves, each lying over one seam\n(used in some camera irises to block light)",
        (W - 4, T + 0.4),
        (-4, TOP),
    )
    note(ao, 0, BOT, "each cover leaf needs its own level on the pin")
    blade(af, 0, 0, fc=LOWER)
    box(af, 0, T, 21, 0.8, THIRD)
    blade(af, 0, T + 0.8, fc=UPPER)
    note(af, 28, 2.9, "adds one leaf's thickness\nper seam (11 seams).\nNo figure in any source")


def m_slot_pin(ao, af):
    for ax, xs in ((ao, 21.5), (af, 4.0)):
        blade(ax, 0, 0, fc=LOWER, hollow=False)
        blade(ax, W - LAP if ax is ao else 0, T, fc=UPPER, hollow=False)
        box(ax, 4, 0.0, 20.5, T, VOID, zorder=4)
        box(ax, xs, -0.4, 3.0, T + 0.6, UPPER, zorder=5)
    callout(
        ao,
        "a peg through an arc SLOT cut right through the\nneighbour (how many printed fans stop)",
        (22.5, 1.0),
        (-4, TOP),
    )
    note(
        ao,
        0,
        BOT,
        "a slot is a through-hole: ruled out by row G1.\nSketch 5 is the version without a hole",
        color=FOREIGN,
    )
    note(af, 28, 2.5, "no added thickness")


def m_ribbon_holes(ao, af):
    pair_open(ao, hollow=False)
    for x in (14.0, 20.0):
        box(ao, x, 0, 0.8, T, VOID, zorder=4)
    for x in (31.0, 37.0):
        box(ao, x, T, 0.8, T, VOID, zorder=4)
    ao.plot(
        [8, 14.4, 14.4, 20.4, 20.4, 31.4, 31.4, 37.4, 37.4, 44],
        [T + 0.1, T + 0.1, -0.1, -0.1, T, T, 2 * T + 0.1, 2 * T + 0.1, T + 0.05, T + 0.05],
        color=FOREIGN,
        lw=1.6,
        zorder=7,
    )
    callout(
        ao,
        "a ribbon threaded through slits in every stick\n(the traditional all-stick 'brisé' fan)",
        (26, T),
        (-4, TOP),
    )
    note(
        ao,
        0,
        BOT,
        "the ribbon limits the opening. Slits are through-holes (G1)\nand the ribbon is not printed (Tier 3)",
        color=FOREIGN,
    )
    pair_folded(af, hollow=False)
    for x in (14.0, 20.0):
        box(af, x, 0, 0.8, T, VOID, zorder=4)
        box(af, x - 1.0, T, 0.8, T, VOID, zorder=4)
    af.plot(
        [14.4, 14.4, 20.4, 20.4, 13.4, 13.4, 19.4, 19.4],
        [T + 0.3, -0.1, -0.1, T, T, 2 * T + 0.1, 2 * T + 0.1, T + 0.3],
        color=FOREIGN,
        lw=1.4,
        zorder=7,
    )
    note(af, 28, 2.5, "the ribbon folds\nbetween the sticks")


GROUPS = [
    (
        "fig03_methods_tier1_shape.png",
        "Figure 3 — Tier 1 (one printed material): changes to the blade's outline and shape",
        [
            ("V1 as printed (the starting point, for comparison)", m_v1),
            ("1. Wider, constant overlap out to an arc-shaped tip", m_lap),
            ("2. Designed twist: blades nest when shut and press when open", m_twist),
            (
                "3. Zero-clearance stack: blade as thick as the step at the pin (what V1 already aims at)",
                m_zero_clear,
            ),
            ("4. Stiffer blades: fewer and thicker, or stiffened by the structure step", m_thicker),
        ],
    ),
    (
        "fig04_methods_tier1_features.png",
        "Figure 4 — Tier 1 (one printed material): printed features between neighbours",
        [
            ("5. Printed open stop: a stud in a blind curved pocket", m_stop),
            ("6. Undercut arc rail: holds the blades together at every angle, and stops", m_rail),
            ("7. Hook lips along the edges (on today's thick blade)", m_lips),
            ("8. 'Z-seam': hook flanges on a thin single-skin blade", m_zseam),
            (
                "9. Hooked click (hooked detent, or feather-style catch) inside the overlap",
                m_hooked_detent,
            ),
        ],
    ),
    (
        "fig05_methods_tier1_other.png",
        "Figure 5 — Tier 1 (one printed material): other printed ideas, the hub, and ideas the reviews set aside",
        [
            ("10. Tip claw in a groove along the neighbour's tip", m_claw),
            (
                "11. Printed strap with T-ends in blind pockets (Tier 1 in PETG; Tier 2 in soft TPU)",
                m_strap_printed,
            ),
            (
                "12. The hub: wider boss faces, a set clamp force, a spring cap (side view at the pin)",
                m_hub,
            ),
            (
                "13. Set aside by the reviews: thin hard lips, combs, grooves (left); cross-wise camber (right)",
                m_small,
            ),
        ],
    ),
    (
        "fig06_methods_tier2.png",
        "Figure 6 — Tier 2 (rigid plastic plus a soft plastic, TPU, printed together; nothing glued)",
        [
            ("14. Co-printed soft lip along each blade's covered edge", m_tpu_lip),
            (
                "15. Soft-hinged rigid panels, or a soft web on sticks (a different kind of fan)",
                m_pleat,
            ),
        ],
    ),
    (
        "fig07_methods_tier3_history.png",
        "Figure 7 — Tier 3 (non-printed parts), the last resort under row A1. Mostly history from the V1.1 seam study",
        [
            ("16. Glued film seam strip (ADR-0010; on hold for the fan, row D3)", m_strip_glued),
            ("17. Film flap seals on the blade edges", m_flaps),
            ("18. Magnets in the overlap", m_magnets),
            ("19. Felt or brush strip in the overlap (rejected in the 2026-11-29 study)", m_felt),
            ("20. Elastic tie across the seam", m_elastic),
        ],
    ),
    (
        "fig08_methods_tier3_outside.png",
        "Figure 8 — A sheet over the sticks, tape as a test tool, and four mechanisms from other fans and devices",
        [
            (
                "21. Sticks carrying a pleated sheet (fabric or film leaf), whole fan or outer band only",
                m_leaf,
            ),
            ("22. Tape over the seams (a test tool, not a design)", m_tape),
            (
                "23. Ribbon threaded through slits (traditional brisé fan) [outside example]",
                m_ribbon_holes,
            ),
            ("24. Peg in a through-slot (common in printed fans) [outside example]", m_slot_pin),
            ("25. Leaves held between two plates (camera iris) [outside example]", m_sandwich),
            (
                "26. A second layer of cover leaves over the seams (camera-iris patent) [outside example]",
                m_cover_leaf,
            ),
        ],
    ),
]


def draw_group(fname, heading, rows):
    n = len(rows)
    height = 3.25 * n + 1.1
    fig, axes = plt.subplots(n, 2, figsize=(12.5, height), squeeze=False)
    for (title, fn), (ao, af) in zip(rows, axes, strict=True):
        setup(ao, "OPEN")
        setup(af, "FOLDED")
        fn(ao, af)
        ao.text(
            -5, 12.0, title, fontsize=10.5, fontweight="bold", ha="left", va="bottom", clip_on=False
        )
    fig.suptitle(heading, fontsize=12, fontweight="bold", x=0.02, ha="left", y=1 - 0.12 / height)
    fig.text(
        0.02,
        0.06 / height,
        "Cross-section through two neighbouring blades, looking from the tip towards the pin. Up-down is along the pin "
        "(the way blades stack). Not to scale: thickness is drawn taller.\n"
        "Blue = rigid printed plastic (blades are hollow shells).  Orange = soft printed plastic (TPU), or a printed strap.  "
        "Red / black = non-printed parts (film, glue, tape, magnets, metal).",
        fontsize=8,
        color="#444444",
        ha="left",
        va="bottom",
    )
    fig.subplots_adjust(
        left=0.02, right=0.99, top=1 - 0.95 / height, bottom=0.55 / height, hspace=0.32, wspace=0.04
    )
    fig.savefig(OUT / fname, dpi=120)
    plt.close(fig)


V1_ROOT_MM, V1_TIP_MM, V1_LEN_MM = 12.0, 51.0, 220.0
V1_SEAM_DEG = 13.09


def overlap_mm(r, tip_width, seam_deg):
    width = V1_ROOT_MM + (tip_width - V1_ROOT_MM) * r / V1_LEN_MM
    return width - 2 * r * np.sin(np.radians(seam_deg) / 2)


def fig_overview():
    fig = plt.figure(figsize=(13, 9.8))
    gs = fig.add_gridspec(
        2,
        2,
        height_ratios=[1.15, 1],
        hspace=0.34,
        wspace=0.18,
        left=0.05,
        right=0.98,
        top=0.92,
        bottom=0.07,
    )

    ax = fig.add_subplot(gs[0, 0])
    for k in range(12):
        phi = np.radians(90 + (k - 5.5) * V1_SEAM_DEG)
        c, s = np.cos(phi), np.sin(phi)
        pts = [
            (r * c - half * s, r * s + half * c)
            for r, half in (
                (0, V1_ROOT_MM / 2),
                (V1_LEN_MM, V1_TIP_MM / 2),
                (V1_LEN_MM, -V1_TIP_MM / 2),
                (0, -V1_ROOT_MM / 2),
            )
        ]
        ax.add_patch(Polygon(pts, closed=True, fc=LOWER, ec=INK, lw=0.6, alpha=0.45))
    ax.add_patch(Circle((0, 0), 3, fc=MAGNET))
    ax.set_xlim(-235, 235)
    ax.set_ylim(-30, 268)
    ax.set_aspect(1)
    ax.axis("off")
    ax.set_title(
        "A. The open fan seen face-on: 12 blades on one pin (V1 outline)",
        fontsize=10.5,
        fontweight="bold",
        loc="left",
    )
    ax.annotate(
        "darker wedges = where two blades overlap:\nabout 11–12 mm wide near the pin ...",
        xy=(-9, 62),
        xytext=(-234, -24),
        fontsize=8.5,
        arrowprops={"arrowstyle": "-", "lw": 0.7},
    )
    ax.annotate(
        "... and almost nothing at the tips (about 0.7 mm)",
        xy=(26, 218),
        xytext=(-60, 256),
        fontsize=8.5,
        arrowprops={"arrowstyle": "-", "lw": 0.7},
    )
    ax.text(8, -8, "pin", ha="left", fontsize=8.5)

    ax = fig.add_subplot(gs[0, 1])
    n_show = 6
    for k in range(n_show):
        blade(ax, k * 17.0, k * T, w=24, fc=(LOWER, UPPER)[k % 2])
    ax.set_xlim(-6, 150)
    ax.set_ylim(-6, 24)
    ax.set_aspect(2.6)
    ax.axis("off")
    ax.set_title(
        "B. The same fan cut across the blades: a staircase",
        fontsize=10.5,
        fontweight="bold",
        loc="left",
    )
    ax.annotate(
        "", xy=(115, 0), xytext=(115, T * n_show), arrowprops={"arrowstyle": "<->", "lw": 0.8}
    )
    ax.text(
        118,
        T * n_show / 2,
        "each blade sits one\nthickness (2.5 mm)\nhigher on the pin:\n12 blades = 30 mm",
        fontsize=8.5,
        va="center",
    )
    ax.text(
        -5,
        23.5,
        "Each seam is one blade's edge lying on the next blade's face.\n"
        "Only the blades' own stiffness presses them together.",
        fontsize=8.5,
        va="top",
    )
    ax.annotate(
        "a seam",
        xy=(18, 2.5),
        xytext=(-4, 10.5),
        fontsize=8.5,
        arrowprops={"arrowstyle": "-", "lw": 0.7},
    )
    ax.text(
        -5,
        -5.5,
        "(6 of the 12 blades shown; thickness drawn taller than it is)",
        fontsize=8,
        color="#555555",
    )

    ax = fig.add_subplot(gs[1, 0])
    r = np.linspace(20, 220, 100)
    ax.plot(
        r,
        overlap_mm(r, V1_TIP_MM, V1_SEAM_DEG),
        color=LOWER,
        lw=2.2,
        label="V1 as designed: opened to 144° (13.09° per seam)",
    )
    ax.plot(
        r,
        overlap_mm(r, V1_TIP_MM, 146.0 / 11),
        color=FOREIGN,
        lw=2.2,
        ls="--",
        label="V1 at the measured open angle, about 146°",
    )
    ax.plot(
        r,
        overlap_mm(r, 58.5, V1_SEAM_DEG),
        color="#2CA02C",
        lw=2.2,
        ls="-.",
        label="a wider tip (58.5 mm): about 8 mm all the way",
    )
    ax.axhline(0, color=INK, lw=0.8)
    ax.fill_between(r, -2, 0, color=FOREIGN, alpha=0.12)
    ax.text(24, -1.35, "below zero = an open slot between the blades", fontsize=8.5, color=FOREIGN)
    ax.set_xlabel("distance from the pin (mm)")
    ax.set_ylabel("overlap between neighbours (mm)")
    ax.set_ylim(-2, 15.5)
    ax.set_xlim(20, 222)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper right", frameon=True)
    ax.set_title(
        "C. Overlap runs out towards the tip (calculated from the outline)",
        fontsize=10.5,
        fontweight="bold",
        loc="left",
    )

    sub = gs[1, 1].subgridspec(2, 2, hspace=0.3, wspace=0.08)
    titles = [
        "1. Opened too far (no stop)",
        "2. Blade bends away (too soft)",
        "3. Printed bowed or twisted",
        "4. Tilt at the pin (side view)",
    ]
    captions = [
        "0.18° too far per seam uses up the\n0.7 mm tip overlap (measured angle)",
        "lifting one blade opened ~5 mm at the tip;\npin was tight (measured; force not recorded)",
        "not measured yet (evening test T8);\nargued from how a tall thin wall prints",
        "0.1 mm of slack on a 6 mm boss face would\nbe 3.7 mm at the tip (calculated)",
    ]
    for i in range(4):
        ax = fig.add_subplot(sub[i // 2, i % 2])
        ax.set_xlim(-4, 56)
        ax.set_ylim(-6.5, 10.5)
        ax.set_aspect(1.9)
        ax.axis("off")
        ax.text(-4, 10.3, titles[i], fontsize=9, fontweight="bold", va="top")
        ax.text(-4, -6.4, captions[i], fontsize=7.5, va="bottom")
        if i == 0:
            blade(ax, 0, 0, w=22, fc=LOWER)
            blade(ax, 25, T, w=22, fc=UPPER)
            arrow(ax, (23.5, -1.8), (23.5, 7.2), ls="--")
        elif i == 1:
            blade(ax, 0, 0, w=24, fc=LOWER)
            blade(ax, 16, T + 2.2, w=24, fc=UPPER)
            arrow(ax, (12.5, 3.6), (27.5, 3.6), ls="--")
        elif i == 2:
            blade(ax, 0, 0, w=24, fc=LOWER)
            blade(ax, 16, T + 0.9, w=24, fc=UPPER, angle=3.0, pivot=(16, T + 0.9))
        else:
            ax.plot([4, 4], [-1.5, 6.5], color=MAGNET, lw=3)
            box(ax, 0, 0.5, 8, 2.0, LOWER)
            ax.plot([8, 52], [1.5, 1.5], color=LOWER, lw=5, solid_capstyle="butt")
            box(ax, 0, 2.7, 8, 2.0, UPPER)
            ax.plot([8, 52], [3.9, 6.3], color=UPPER, lw=5, solid_capstyle="butt")
    fig.text(0.535, 0.432, "D. Four ways a seam opens", fontsize=10.5, fontweight="bold")
    fig.suptitle(
        "Figure 1 — Where the gaps between blades come from",
        fontsize=13,
        fontweight="bold",
        x=0.05,
        ha="left",
    )
    fig.savefig(OUT / "fig01_where_gaps_come_from.png", dpi=120)
    plt.close(fig)


LEAK_GAPS_MM = [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0]
LEAK_PCT_AT_10PA = {
    2: [0.04, 0.34, 0.94, 2.5, 4.3, 6.1, 9.5, 13, 19, 32],
    6: [0.01, 0.12, 0.39, 1.5, 3.4, 5.3, 8.9, 12, 19, 32],
    12: [0.01, 0.06, 0.20, 0.9, 2.4, 4.3, 8.1, 12, 19, 32],
}


def fig_leak():
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    styles = {2: ("#7FB2DD", ":"), 6: (LOWER, "-"), 12: ("#1F3B5C", "--")}
    for lap, vals in LEAK_PCT_AT_10PA.items():
        ax.plot(
            LEAK_GAPS_MM,
            vals,
            marker="o",
            ms=4,
            color=styles[lap][0],
            ls=styles[lap][1],
            lw=2,
            label=f"{lap} mm of overlap",
        )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([0.1, 0.2, 0.3, 0.5, 1, 2, 3, 5])
    ax.set_xticklabels(["0.1", "0.2", "0.3", "0.5", "1", "2", "3", "5"])
    ax.set_yticks([0.01, 0.1, 1, 10])
    ax.set_yticklabels(["0.01 %", "0.1 %", "1 %", "10 %"])
    ax.set_ylim(0.007, 60)
    ax.axvspan(0.3, 0.5, color="#2CA02C", alpha=0.15)
    ax.text(
        0.385,
        22,
        "0.3–0.5 mm:\nthe review's\n'closed enough'\n(not decided: row C4)",
        fontsize=8,
        ha="center",
        va="center",
        color="#1B6B1B",
    )
    ax.axhline(1.0, color=INK, lw=0.7, ls=":")
    ax.text(
        1.3,
        0.2,
        "above about 1 mm the overlap\nno longer helps: about 5 % of\nthe air per millimetre of gap",
        fontsize=8.5,
    )
    ax.text(
        0.105,
        3.0,
        "below 0.3 mm the gap is so thin\nthat air barely moves through it,\nand a longer overlap helps",
        fontsize=8.5,
    )
    ax.set_xlabel("gap between the two faces (mm), if it ran the full length of all 11 seams")
    ax.set_ylabel("air leaking through the seams, as a share of\nthe air the fan sweeps")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=9, loc="lower right", title="at 10 Pa across the fan")
    ax.set_title(
        "Figure 2 — How small must a gap be? A CALCULATION, not a measurement\n"
        "(crack-flow formula; architecture review 2026-12-18, report 11 section 2.2; re-run by report 15)",
        fontsize=10.5,
        fontweight="bold",
        loc="left",
    )
    fig.tight_layout()
    fig.savefig(OUT / "fig02_leak_vs_gap_calculated.png", dpi=120)
    plt.close(fig)


STACK_ROWS = [
    ("V1 as printed (12 x 2.5 mm)", 30, 30, "#777777", "operator: about 30 mm"),
    ("1. Wider constant overlap", 30, 30, LOWER, "tip 7–10 mm wider"),
    ("2. Designed twist", 30, 30, LOWER, "blades lean 1–2 mm across their width"),
    ("5, 6. Stud in pocket; arc rail", 30, 30, LOWER, ""),
    ("7. Hook lips 1 mm, body kept", 42, 42, LOWER, "+1 mm per blade"),
    ("7. Hook lips 0.5 mm, body kept", 36, 36, LOWER, "+0.5 mm per blade"),
    ("7. Hook lips, body thinned to 1.5 mm", 30, 30, LOWER, "about half the stiffness"),
    ("8. Z-seam thin skin", 24, 30, LOWER, "2.0–2.5 mm per blade"),
    ("4. Eight blades of 3.75 mm", 30, 30, LOWER, "folded fan 85–90 mm wide"),
    ("11. Printed strap (PETG)", 32.2, 33.3, LOWER, "+0.2–0.3 mm per seam"),
    ("11. Strap in soft plastic (TPU)", 34.4, 34.4, FLEX, "+0.4 mm per seam"),
    ("14. Co-printed soft lip", 30, 30, FLEX, "folded fan 8–10 mm wider"),
    ("15. Soft-hinged panel pleat", 25, 25, FLEX, "a different fan"),
    ("16. Glued film strip", 31.1, 32.2, FOREIGN, "+0.1–0.2 mm per seam"),
    ("18. Magnets, flush", 30, 30, FOREIGN, ""),
    ("19. Felt or brush strip", 36, 41, FOREIGN, "+0.5–1 mm per seam"),
]


def fig_stack():
    fig, ax = plt.subplots(figsize=(10.5, 7.0))
    n = len(STACK_ROWS)
    for i, (_, lo, hi, colour, extra) in enumerate(STACK_ROWS):
        y = n - 1 - i
        ax.barh(y, lo, color=colour, alpha=0.85, height=0.62)
        if hi > lo:
            ax.barh(
                y, hi - lo, left=lo, color=colour, alpha=0.4, height=0.62, hatch="///", ec="white"
            )
        txt = f"{lo:g} mm" if hi == lo else f"{lo:g}–{hi:g} mm"
        ax.text(hi + 0.6, y, txt + (f"   ({extra})" if extra else ""), va="center", fontsize=8.5)
    ax.set_yticks(range(n))
    ax.set_yticklabels([row[0] for row in reversed(STACK_ROWS)], fontsize=9)
    ax.axvline(30, color=INK, lw=0.8, ls=":")
    ax.set_xlim(0, 70)
    ax.set_xlabel(
        "folded thickness at the pin (mm), for a 12-blade fan unless the row says otherwise"
    )
    ax.set_title(
        "Figure 9 — The 'bulgy' question: folded thickness at the pin, by method\n"
        "(arithmetic on each source's own figures; none of the methods has been built)",
        fontsize=10.5,
        fontweight="bold",
        loc="left",
    )
    ax.text(
        0.0,
        -0.12,
        "The pin is not the whole story. A curved blade folds deeper than its hub: the curved V1 blade's folded stack is 71.8 mm over its\n"
        "S-shape, against 30.4 mm for the same blade made flat (calculated from the print files; docs/print_guide.md).\n"
        "Blue = one printed material, orange = with soft printed plastic, red = non-printed parts.",
        transform=ax.transAxes,
        fontsize=8.5,
        color="#444444",
        va="top",
    )
    fig.savefig(OUT / "fig09_folded_thickness_by_method.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


def main():
    fig_overview()
    fig_leak()
    for fname, heading, rows in GROUPS:
        draw_group(fname, heading, rows)
    fig_stack()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
