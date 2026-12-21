"""C2: pictures of the three test sets (open from above, folded, and the stop in cross-section).

Usage: python3 render_c2.py            (from this folder; writes PNG files beside this script)

Cross-sections are true cuts of the CAD solids: along the arc through the stop (a cylinder about the
pin, unrolled flat), through the pin axis, or level with the bed.
"""

import math
import sys
from pathlib import Path

import c2_geometry as g
import cadquery as cq
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MplPath

COLOURS = ["#4C78A8", "#F58518", "#54A24B"]
NAMES = ["bottom blade", "middle blade", "top blade"]
INK = "#222222"
T = g.THICKNESS


# ---------------------------------------------------------------- cutting and sampling


def edge_points(edge, n=24):
    return np.array([edge.positionAt(t).toTuple() for t in np.linspace(0.0, 1.0, n)])


def chained(edges):
    """Join sampled edges of one wire, end to end, into a closed loop of points."""
    pieces = [edge_points(e) for e in edges]
    loop = pieces.pop(0)
    while pieces:
        tail = loop[-1]
        gaps = [min(np.linalg.norm(p[0] - tail), np.linalg.norm(p[-1] - tail)) for p in pieces]
        nxt = pieces.pop(int(np.argmin(gaps)))
        if np.linalg.norm(nxt[-1] - tail) < np.linalg.norm(nxt[0] - tail):
            nxt = nxt[::-1]
        loop = np.vstack([loop, nxt[1:]])
    return loop


def cut(solid, face, flatten):
    """Regions of a cutting face that lie inside a solid, as lists of 2D loops (outer first)."""
    regions = []
    for piece in solid.val().intersect(face).Faces():
        loops = [flatten(chained(piece.outerWire().Edges()))]
        loops += [flatten(chained(w.Edges())) for w in piece.innerWires()]
        regions.append(loops)
    return regions


def cylinder_face(r):
    wall = cq.Solid.makeCylinder(r, 40.0, cq.Vector(0, 0, -10), cq.Vector(0, 0, 1))
    face = next(f for f in wall.Faces() if f.geomType() == "CYLINDER")
    return face.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180.0)  # seam away from the blades


def unroll(r, zero_deg):
    def flatten(points):
        ang = np.degrees(np.arctan2(points[:, 1], points[:, 0])) - zero_deg
        return np.column_stack([np.radians(ang) * r, points[:, 2]])

    return flatten


def radial_face(angle_deg, r0, r1):
    a = math.radians(angle_deg)
    pts = [
        cq.Vector(r * math.cos(a), r * math.sin(a), z)
        for r, z in ((r0, -5), (r1, -5), (r1, 20), (r0, 20))
    ]
    return cq.Face.makeFromWires(cq.Wire.makePolygon([*pts, pts[0]]))


def along_radius(angle_deg, r_zero):
    a = math.radians(angle_deg)

    def flatten(points):
        return np.column_stack(
            [points[:, 0] * math.cos(a) + points[:, 1] * math.sin(a) - r_zero, points[:, 2]]
        )

    return flatten


def level_face(z):
    pts = [cq.Vector(x, y, z) for x, y in ((-40, -90), (240, -90), (240, 140), (-40, 140))]
    return cq.Face.makeFromWires(cq.Wire.makePolygon([*pts, pts[0]]))


def local_plan(r, zero_deg):
    """Plan coordinates near a stop: across = distance along the arc, up = radius - r."""

    def flatten(points):
        ang = np.degrees(np.arctan2(points[:, 1], points[:, 0])) - zero_deg
        return np.column_stack([np.radians(ang) * r, np.hypot(points[:, 0], points[:, 1]) - r])

    return flatten


# ---------------------------------------------------------------- drawing helpers


def fill(ax, regions, colour, alpha=1.0, zorder=2):
    for loops in regions:
        verts, codes = [], []
        for loop in loops:
            verts += [*loop.tolist(), loop[0].tolist()]
            codes += [MplPath.MOVETO] + [MplPath.LINETO] * (len(loop) - 1) + [MplPath.CLOSEPOLY]
        patch = PathPatch(
            MplPath(verts, codes), fc=colour, ec=INK, lw=0.8, alpha=alpha, zorder=zorder
        )
        ax.add_patch(patch)


def outline(ax, regions, colour=INK, ls="--", lw=1.0, zorder=6):
    for loops in regions:
        for loop in loops:
            closed = np.vstack([loop, loop[:1]])
            ax.plot(closed[:, 0], closed[:, 1], color=colour, ls=ls, lw=lw, zorder=zorder)


def dim(ax, p0, p1, text, text_at=None, ha="center", va="center", size=9):
    """A double-headed measuring arrow with its label."""
    ax.annotate(
        "", xy=p0, xytext=p1, arrowprops={"arrowstyle": "<->", "color": INK, "lw": 0.9}, zorder=9
    )
    at = text_at or ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    box = {"fc": "white", "ec": "none", "pad": 0.6, "alpha": 0.9}
    ax.text(*at, text, ha=ha, va=va, fontsize=size, color=INK, bbox=box, zorder=10)


def note(ax, text, xy, xytext, size=9, ha="center"):
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        fontsize=size,
        ha=ha,
        va="center",
        color=INK,
        arrowprops={"arrowstyle": "-", "color": INK, "lw": 0.7},
        bbox={"fc": "white", "ec": "none", "pad": 0.6, "alpha": 0.9},
        zorder=10,
    )


def frame(ax, xlim, ylim, title, xlabel, ylabel):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11, loc="left")
    ax.set_xlabel(xlabel, fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.tick_params(labelsize=8)
    ax.grid(True, lw=0.3, color="#cccccc", zorder=0)


def turn(points, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.column_stack(
        [points[:, 0] * c - points[:, 1] * s, points[:, 0] * s + points[:, 1] * c]
    )


def blade_lines(blade):
    """Sampled edges of a blade, split into raised parts (top face) and pocket edges (hidden)."""
    raised, pocket = [], []
    for edge in blade.val().Edges():
        pts = edge_points(edge, 16)
        z = pts[:, 2]
        if z.max() > T + 0.01:
            raised.append(pts[:, :2])
        elif z.min() > 0.5 and z.max() < T - 0.01:
            pocket.append(pts[:, :2])
    return raised, pocket


def draw_plan(ax, blade, opening_deg, view_turn, levels=(0, 1, 2), alpha=0.82, lw=1.0):
    outline = np.array(g.outline_points())
    raised, pocket = blade_lines(blade)
    hole = np.array([[math.cos(t), math.sin(t)] for t in np.linspace(0, 2 * math.pi, 40)]) * (
        g.BOLT_HOLE_D / 2
    )
    for k in levels:
        ang = k * opening_deg + view_turn
        z = 3 * k
        ax.fill(*turn(outline, ang).T, fc=COLOURS[k], ec=INK, lw=0.8, alpha=alpha, zorder=z + 1)
        for pts in pocket:
            ax.plot(*turn(pts, ang).T, color=INK, lw=0.6 * lw, ls=(0, (3, 2)), zorder=z + 2)
        for pts in raised:
            ax.plot(*turn(pts, ang).T, color=INK, lw=1.1 * lw, zorder=z + 3)
    ax.fill(*hole.T, fc="white", ec=INK, lw=0.8, zorder=20)


def stack(blade, opening_deg):
    return [g.placed(blade, k, opening_deg) for k in range(3)]


def draw_arc_cut(ax, blade, opening_deg, r, zero_deg):
    face = cylinder_face(r)
    for k, solid in enumerate(stack(blade, opening_deg)):
        fill(ax, cut(solid, face, unroll(r, zero_deg)), COLOURS[k])


def legend(ax, loc="upper right"):
    handles = [Rectangle((0, 0), 1, 1, fc=c, ec=INK, lw=0.6) for c in COLOURS]
    ax.legend(handles, NAMES, fontsize=8, loc=loc, framealpha=0.95)


def subplots(rows, cols, figsize, gridspec_kw=None):
    fig = Figure(figsize=figsize)
    FigureCanvasAgg(fig)
    return fig, fig.subplots(rows, cols, gridspec_kw=gridspec_kw)


def save(fig, out_dir, name):
    path = out_dir / name
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    print(f"wrote {path.name}")


# ---------------------------------------------------------------- the pictures


def open_view(out_dir, key, blade, title, stations, zoom_text):
    """stations: (radius, angle of the raised part in its own blade's frame, label)."""
    fig, (ax, zoom) = subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [2.1, 1]})
    view = -g.PITCH_DEG
    draw_plan(ax, blade, g.PITCH_DEG, view)
    frame(ax, (-30, 232), (-78, 78), f"{title}: open, seen from above", "mm from the pin", "mm")
    legend(ax, "upper left")
    note(ax, "pin hole for\nthe M4 bolt", (0, -2.5), (-8, -30))
    for i, (r, a_local, label) in enumerate(stations):
        for seam in (0, 1):
            a = math.radians(a_local + seam * g.PITCH_DEG + view)
            ax.plot(
                r * math.cos(a),
                r * math.sin(a),
                "o",
                ms=15,
                mfc="none",
                mec="#d62728",
                mew=1.6,
                zorder=30,
            )
        a = math.radians(a_local + g.PITCH_DEG + view)
        note(ax, label, (r * math.cos(a) - 2.5, r * math.sin(a) + 5), (r - 22 - 12 * i, 64))
    ax.text(
        52,
        -60,
        f"{g.PITCH_DEG} deg between neighbours, {2 * g.PITCH_DEG:.1f} deg across the three.\n"
        f"Neighbours cover each other by {g.open_overlap(stations[0][0]):.1f} mm at the red circles\n"
        f"and by {g.open_overlap(g.LENGTH):.1f} mm at the tip corners. Red circles: where a seam stops.",
        fontsize=9,
        ha="center",
        va="center",
    )
    r, a_local, _ = stations[0]
    centre = math.radians(a_local + view)
    draw_plan(zoom, blade, g.PITCH_DEG, view, lw=1.5)
    raised, _ = blade_lines(blade)
    for pts in raised:
        zoom.plot(*turn(pts, view).T, color="#12325a", lw=2.0, zorder=50)
    cx, cy = r * math.cos(centre), r * math.sin(centre)
    caption = (
        zoom_text + "\nDark blue: the bottom blade's raised part, seen through the\n"
        "middle blade. Dashed: the pocket under the middle blade."
    )
    frame(
        zoom,
        (cx - 11, cx + 11),
        (cy - 11, cy + 11),
        "Close-up of the lower red circle, from above",
        "mm\n\n" + caption,
        "mm",
    )
    save(fig, out_dir, f"C2_{key}_1_open.png")


def folded_view(out_dir, key, blade, title, r, zero_deg, s_range):
    fig, (ax, sec) = subplots(2, 1, figsize=(13, 8.4), gridspec_kw={"height_ratios": [1.25, 1]})
    draw_plan(ax, blade, 0.0, 0.0)
    frame(
        ax,
        (-30, 232),
        (-32, 32),
        f"{title}: folded, seen from above (the three blades lie exactly on each other)",
        "mm from the pin",
        "mm",
    )
    arc = np.radians(np.linspace(-g.edge_angle(r) - 1, g.edge_angle(r) + 1, 30))
    ax.plot(r * np.cos(arc), r * np.sin(arc), color="#d62728", lw=1.4, ls="--", zorder=30)
    ax.text(r + 3, -28, "the cut below follows this red line", fontsize=9, color="#d62728")
    draw_arc_cut(sec, blade, 0.0, r, zero_deg)
    top = 3 * T
    frame(
        sec,
        (s_range[0] - 10.0, s_range[1] + 10.0),
        (-3.6, top + 4.6),
        f"Folded stack cut along the red line ({r:.0f} mm from the pin), drawn to scale",
        "mm along the arc",
        "mm above the bottom face",
    )
    x0 = s_range[0] + 6.0
    dim(
        sec, (x0, 0), (x0, top), f"{top:.1f} mm\n= 3 x {T}", text_at=(x0 - 0.5, top / 2), ha="right"
    )
    x1 = s_range[1] - 6.5
    dim(
        sec,
        (x1, 0),
        (x1, top + g.FEATURE_H),
        f"{top + g.FEATURE_H:.1f} mm at the\nthickest point",
        text_at=(x1 + 0.5, top / 2),
        ha="left",
    )
    sec.text(
        sum(s_range) / 2,
        top + 2.9,
        "Each raised part sits inside the pocket of the blade above, so the stack is no thicker than plain blades.\n"
        f"Only the top blade's own raised part stands proud, by {g.FEATURE_H} mm, once for the whole fan.",
        fontsize=9,
        ha="center",
        va="center",
    )
    legend(sec, "lower center")
    sec.get_legend().set(ncols=3)
    save(fig, out_dir, f"C2_{key}_2_folded.png")


def stud_pictures(out_dir):
    blade = g.stud_blade()
    title = "Set A, plain stud (the control)"
    r, a = g.STUD_R, g.stud_angle()
    open_view(
        out_dir,
        "A-stud",
        blade,
        title,
        [(r, a, f"stud and pocket,\n{r:.0f} mm from the pin")],
        "The round stud of the lower blade has reached the\nend of the pocket in the blade above: the stop.",
    )
    folded_view(out_dir, "A-stud", blade, title, r, a, (-30.0, 12.0))

    fig, ax = subplots(1, 1, figsize=(12, 7))
    draw_arc_cut(ax, blade, g.PITCH_DEG, r, a)
    frame(
        ax,
        (-7.5, 9.5),
        (-1.2, 8.6),
        f"{title}: the stop when open, cut along the arc {r:.0f} mm from the pin",
        "mm along the arc (0 = centre of the bottom blade's stud)",
        "mm above the bottom face",
    )
    half = g.STUD_D / 2
    dim(ax, (-half, T + 0.6), (half, T + 0.6), f"stud {g.STUD_D:.0f} mm", text_at=(0, T + 0.6))
    dim(
        ax,
        (3.6, T),
        (3.6, T + g.FEATURE_H),
        f"stud {g.FEATURE_H} mm high",
        text_at=(3.9, T + 0.45),
        ha="left",
    )
    dim(
        ax,
        (5.2, T),
        (5.2, T + g.POCKET_D),
        f"pocket {g.POCKET_D} mm deep",
        text_at=(5.5, T + 1.05),
        ha="left",
    )
    dim(
        ax,
        (2.6, T + g.POCKET_D),
        (2.6, 2 * T),
        f"roof {T - g.POCKET_D:.1f} mm",
        text_at=(2.9, T + 2.0),
        ha="left",
    )
    wall_left = math.radians(-g.edge_angle(r) + g.PITCH_DEG - a) * r
    dim(ax, (wall_left, T + 0.3), (-half, T + 0.3), "", text_at=(0, 0))
    note(
        ax,
        f"stop wall {-half - wall_left:.1f} mm",
        ((wall_left - half) / 2, T + 0.3),
        (-5.0, T - 1.6),
    )
    note(ax, "the bottom blade's own pocket\n(empty: nothing rides in it)", (2.6, 0.7), (6.0, 0.4))
    note(
        ax,
        f"{g.STUD_POCKET_CLEAR} mm gap\nover the stud",
        (0.9, T + g.FEATURE_H + 0.15),
        (1.6, 2 * T + 1.4),
    )
    note(ax, "the stud's side meets\nthe pocket's end here", (-half, T + 0.9), (-5.2, T + 3.6))
    ax.annotate(
        "opening pushes the\nmiddle blade this way",
        xy=(9.2, 2 * T + 1.0),
        xytext=(4.6, 2 * T + 1.0),
        fontsize=9,
        va="center",
        arrowprops={"arrowstyle": "->", "color": INK},
    )
    ax.text(
        -7.2,
        -0.85,
        "Nothing here stops the faces lifting apart: if the middle blade rises 1.2 mm the stud passes under the wall.",
        fontsize=9,
    )
    legend(ax, "upper left")
    save(fig, out_dir, "C2_A-stud_3_stop_section.png")


def rail_pictures(out_dir):
    blade = g.rail_blade()
    title = "Set B, undercut arc rail"
    r = g.RAIL_R
    a_lo, a_hi = g.rail_shoe_angles()
    open_view(
        out_dir,
        "B-rail",
        blade,
        title,
        [(r, 0.5 * (a_lo + a_hi), f"shoe and groove,\n{r:.0f} mm from the pin")],
        "The shoe of the lower blade has reached the closed\nend of the groove in the blade above: the stop.",
    )
    folded_view(out_dir, "B-rail", blade, title, r, a_lo, (-30.0, 12.0))

    fig, (ax, side) = subplots(1, 2, figsize=(15, 6.6), gridspec_kw={"width_ratios": [1, 1.25]})
    mid = 0.5 * (a_lo + a_hi)
    face = radial_face(mid, r - 12, r + 12)
    for k, solid in enumerate(stack(blade, g.PITCH_DEG)):
        fill(ax, cut(solid, face, along_radius(mid, r)), COLOURS[k])
    frame(
        ax,
        (-5.2, 5.2),
        (-0.8, 8.6),
        f"{title}: across the rail (cut through the pin axis), open",
        f"mm outward from the {r:.0f} mm circle",
        "mm above the bottom face",
    )
    neck, _, roof = g.rail_groove_section()
    dim(
        ax,
        (-g.RAIL_NECK / 2, T + 0.12),
        (g.RAIL_NECK / 2, T + 0.12),
        f"neck {g.RAIL_NECK}",
        text_at=(0, T - 0.45),
    )
    dim(
        ax,
        (-g.RAIL_HEAD / 2, T + 0.95),
        (g.RAIL_HEAD / 2, T + 0.95),
        f"head {g.RAIL_HEAD} mm",
        text_at=(0, T + 0.72),
    )
    dim(
        ax,
        (-roof, T + g.POCKET_D + 0.25),
        (roof, T + g.POCKET_D + 0.25),
        f"groove {2 * roof:.1f} mm at its roof",
        text_at=(0, T + g.POCKET_D + 0.65),
    )
    dim(
        ax,
        (3.6, T),
        (3.6, T + g.FEATURE_H),
        f"shoe {g.FEATURE_H} high",
        text_at=(3.75, T - 0.45),
        ha="center",
    )
    dim(
        ax,
        (4.3, T + g.POCKET_D),
        (4.3, 2 * T),
        f"roof {T - g.POCKET_D:.1f}",
        text_at=(4.3, 2 * T + 0.4),
    )
    note(
        ax,
        f"45 deg faces, {g.RAIL_FLANK_CLEAR} mm apart:\nthe faces of the two blades can\nlift {g.RAIL_FLANK_CLEAR * math.sqrt(2):.2f} mm, then the lip catches",
        (-1.5, T + 0.72),
        (-2.6, 2 * T + 2.2),
    )
    note(ax, f"lip covers the\nhead by {g.RAIL_HEAD / 2 - neck:.1f} mm", (1.5, T + 0.2), (3.4, 1.0))
    legend(ax, "lower left")

    draw_arc_cut(side, blade, g.PITCH_DEG, r, a_lo)
    frame(
        side,
        (-6.5, 11.5),
        (-0.8, 8.6),
        "Along the rail (cut along the arc), open: shoe end against the groove end",
        "mm along the arc (0 = the stop face)",
        "mm above the bottom face",
    )
    dim(
        side,
        (0, T + 0.6),
        (g.RAIL_SHOE_ARC, T + 0.6),
        f"shoe {g.RAIL_SHOE_ARC:.0f} mm long",
        text_at=(g.RAIL_SHOE_ARC / 2, T + 0.6),
    )
    wall_left = math.radians(-g.edge_angle(r) + g.PITCH_DEG - a_lo) * r
    dim(side, (wall_left, T + 0.3), (0, T + 0.3), "", text_at=(0, 0))
    note(
        side,
        "stop wall, 1.0 to 1.2 mm\nacross the groove",
        (wall_left / 2, T + 0.3),
        (-3.6, T - 1.9),
    )
    note(
        side,
        "flat end of the shoe meets\nthe closed end of the groove",
        (0, T + 0.9),
        (-3.4, 2 * T + 2.0),
    )
    side.annotate(
        "opening pushes the\nmiddle blade this way",
        xy=(11.2, 2 * T + 1.0),
        xytext=(5.4, 2 * T + 1.0),
        fontsize=9,
        va="center",
        arrowprops={"arrowstyle": "->", "color": INK},
    )
    save(fig, out_dir, "C2_B-rail_3_stop_section.png")

    fig, ax = subplots(1, 1, figsize=(13, 5.2))
    flat = local_plan(r, a_lo - g.PITCH_DEG)
    fill(ax, cut(blade, level_face(0.15), flat), COLOURS[1])
    outline(ax, cut(blade, level_face(1.35), flat))
    frame(
        ax,
        (-3.5, 31),
        (-6.5, 7.5),
        f"{title}: the groove seen from underneath one blade",
        "mm along the arc from the stop",
        f"mm outward from {r:.0f} mm",
    )
    ax.text(
        13.5,
        -3.3,
        "orange: solid at the bed face.  black dashes: the groove's wider outline just under its roof (so the strip between is the lip)",
        fontsize=8.5,
        ha="center",
    )
    travel = math.radians(g.PITCH_DEG) * r
    full = travel - g.RAIL_FUNNEL_END
    none = travel - g.RAIL_FUNNEL_START
    dim(ax, (0, -4.6), (full, -4.6), "lips: the shoe is held in here", text_at=(full / 2, -4.6))
    dim(ax, (full, -4.6), (none, -4.6), "funnel", text_at=((full + none) / 2, -5.6))
    dim(ax, (none, -4.6), (30.8, -4.6), "no lips: plain slot", text_at=((none + 30.8) / 2, -5.6))
    for start, label in ((0.0, "shoe when open"), (travel, "shoe when folded")):
        ax.add_patch(
            Rectangle(
                (start, -g.RAIL_HEAD / 2),
                g.RAIL_SHOE_ARC,
                g.RAIL_HEAD,
                fc="none",
                ec=COLOURS[0],
                lw=1.8,
                ls="--",
                zorder=8,
            )
        )
        ax.text(
            start + g.RAIL_SHOE_ARC / 2,
            0,
            label,
            fontsize=8.5,
            ha="center",
            va="center",
            color=COLOURS[0],
            zorder=9,
            bbox={"fc": "white", "ec": "none", "pad": 0.5, "alpha": 0.85},
        )
    ax.text(
        13.5,
        5.4,
        "Folded, the shoe sits in the plain slot, so the blades stack straight onto the bolt.\nOpening draws it through the funnel and under the lips within the first 8.5 mm of travel (4.6 deg).",
        fontsize=9,
        ha="center",
        va="center",
    )
    save(fig, out_dir, "C2_B-rail_4_groove_from_below.png")


def hook_pictures(out_dir):
    blade = g.hook_blade()
    title = "Set C, hooks with a snap"
    r = g.HOOK_RADII[0]
    a = g.hook_front_angle(r)
    open_view(
        out_dir,
        "C-hook",
        blade,
        title,
        [
            (
                rr,
                g.hook_front_angle(rr) + g.arc_deg(g.HOOK_BASE / 2, rr),
                f"{name} hook,\n{rr:.0f} mm from the pin",
            )
            for rr, name in zip(g.HOOK_RADII, ("outer", "inner"), strict=True)
        ],
        "The hook of the lower blade is against the stop wall,\nand the bump on the spring finger sits behind it.",
    )
    folded_view(out_dir, "C-hook", blade, title, r, a, (-40.0, 10.0))

    fig, (ax, plan) = subplots(1, 2, figsize=(16, 6.8), gridspec_kw={"width_ratios": [1, 1.15]})
    draw_arc_cut(ax, blade, g.PITCH_DEG, r, a)
    frame(
        ax,
        (-5.5, 7.5),
        (-0.8, 8.6),
        f"Set C: outer hook when open, cut along the arc at {r:.0f} mm",
        "mm along the arc (0 = the hook's front foot)",
        "mm above the bottom face",
    )
    dim(
        ax,
        (0, T + 0.2),
        (g.HOOK_BASE, T + 0.2),
        f"foot {g.HOOK_BASE:.0f} mm",
        text_at=(g.HOOK_BASE / 2, T - 0.45),
    )
    dim(
        ax,
        (3.0, T),
        (3.0, T + g.FEATURE_H),
        f"hook {g.FEATURE_H} mm high",
        text_at=(3.25, T + 0.5),
        ha="left",
    )
    dim(
        ax,
        (5.0, T),
        (5.0, T + g.POCKET_D),
        f"channel {g.POCKET_D} mm deep",
        text_at=(5.25, T + 1.1),
        ha="left",
    )
    dim(
        ax,
        (2.2, T + g.POCKET_D),
        (2.2, 2 * T),
        f"roof {T - g.POCKET_D:.1f} mm",
        text_at=(2.5, T + 2.0),
        ha="left",
    )
    wall_left = math.radians(-g.edge_angle(r) + g.PITCH_DEG - a) * r
    dim(ax, (wall_left, T + 0.2), (-g.HOOK_TOE_CLEAR, T + 0.2), "", text_at=(0, 0))
    note(ax, "stop wall, 1.8 to 1.9 mm\nat its foot", (wall_left / 2, T + 0.2), (-3.4, T - 1.8))
    note(
        ax,
        "the hook leans forward at 45 deg\nand tucks under the wall, which\nleans the same way: pushed against\nthe stop, the two faces are\npulled together",
        (-0.45, T + 0.95),
        (-2.6, 2 * T + 2.0),
    )
    ax.annotate(
        "opening pushes the\nmiddle blade this way",
        xy=(7.3, 2 * T + 1.0),
        xytext=(2.6, 2 * T + 1.0),
        fontsize=9,
        va="center",
        arrowprops={"arrowstyle": "->", "color": INK},
    )
    legend(ax, "lower right")

    flat = local_plan(r, a)
    level = level_face(T + 0.45)
    for k, solid in enumerate(stack(blade, g.PITCH_DEG)[:2]):
        fill(plan, cut(solid, level, flat), COLOURS[k], zorder=2 + k)
    frame(
        plan,
        (-4.5, 14.5),
        (-4.6, 6.8),
        "The same hook from above (cut level, 0.45 mm above the seam)",
        "mm along the arc (0 = the hook's front foot)",
        f"mm outward from {r:.0f} mm",
    )
    wall = g.HOOK_W / 2 + g.SIDE_CLEAR
    note(plan, "hook (bottom blade)", (0.9, -0.6), (1.4, -3.2))
    note(
        plan,
        f"spring finger, {g.FINGER_W} mm wide,\njoined to the blade only at this end",
        (g.FINGER_ROOT - 0.3, wall + 0.45),
        (10.4, 5.6),
    )
    note(
        plan,
        f"bump: stands {g.BUMP_PROTRUDE:.0f} mm into the channel",
        (3.0, wall - 0.6),
        (9.2, -2.9),
    )
    note(
        plan,
        f"empty slot {g.FINGER_RELIEF:.0f} mm:\nroom for the finger to bend",
        (5.0, wall + g.FINGER_W + 0.5),
        (3.2, 5.6),
    )
    note(plan, "stop wall", (-1.2, 0.5), (-3.0, 3.6))
    dim(
        plan,
        (12.6, -wall),
        (12.6, wall),
        f"channel\n{2 * wall:.1f} mm",
        text_at=(13.0, 0),
        ha="left",
        size=8,
    )
    dim(
        plan,
        (-1.9, -g.HOOK_W / 2),
        (-1.9, g.HOOK_W / 2),
        f"hook\n{g.HOOK_W:.0f} mm",
        text_at=(-2.3, 0),
        ha="right",
        size=8,
    )
    plan.set_xlabel(
        "mm along the arc (0 = the hook's front foot)\n\n"
        f"To fold, the hook's corner must push the bump aside by {g.BUMP_PROTRUDE - 2 * g.SIDE_CLEAR:.1f} mm;\n"
        "past the bump the channel is free all the way.",
        fontsize=9,
    )
    save(fig, out_dir, "C2_C-hook_3_stop_section.png")


def main():
    out_dir = Path(__file__).resolve().parent
    stud_pictures(out_dir)
    rail_pictures(out_dir)
    hook_pictures(out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
