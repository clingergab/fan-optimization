"""Shapes for the rib fan test: a flat rib and one whose slat is turned about its own length. mm."""

import math

import cadquery as cq

PIN_HOLE_D = 4.4
BASE_WIDTH = 12.5
BASE_THICKNESS = 2.5
BASE_END_X = 30.0
TAIL_LENGTH = 22.0
TURN_END_X = 60.0
TIP_X = 225.0
SLAT_WIDTH_ROOT = 12.5
SLAT_WIDTH_TIP = 12.5
SLAT_THICKNESS = 1.5
RIB_COUNT = 12
TURN_DEG = 45.0
TAIL_CHAMFER = 4.0


def section(x, width, thickness, deg):
    """A rectangle across the rib at x, turned deg about the rib's length, its lowest corner at z = 0."""
    a = math.radians(deg)
    zc = width / 2 * abs(math.sin(a)) + thickness / 2 * math.cos(a)
    pts = []
    for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        y, z = sy * width / 2, sz * thickness / 2
        pts.append(
            cq.Vector(x, y * math.cos(a) - z * math.sin(a), zc + y * math.sin(a) + z * math.cos(a))
        )
    return cq.Wire.makePolygon(pts, close=True)


def sections(turn_deg):
    out = [section(BASE_END_X, BASE_WIDTH, BASE_THICKNESS, 0.0)]
    steps = 15
    for i in range(1, steps + 1):
        f = i / steps
        ease = 0.5 - 0.5 * math.cos(math.pi * f)
        out.append(
            section(
                BASE_END_X + f * (TURN_END_X - BASE_END_X),
                BASE_WIDTH + ease * (SLAT_WIDTH_ROOT - BASE_WIDTH),
                BASE_THICKNESS + ease * (SLAT_THICKNESS - BASE_THICKNESS),
                ease * turn_deg,
            )
        )
    out.append(section(TIP_X, SLAT_WIDTH_TIP, SLAT_THICKNESS, turn_deg))
    return out


def base():
    """The flat base with its pin hole at the origin and a tail of TAIL_LENGTH below the pin."""
    tail_end = BASE_WIDTH / 2 - TAIL_LENGTH
    return (
        cq.Workplane("XY")
        .center((BASE_END_X + tail_end) / 2, 0)
        .rect(BASE_END_X - tail_end, BASE_WIDTH)
        .extrude(BASE_THICKNESS)
        .union(
            cq.Workplane("XY").center(tail_end, 0).circle(BASE_WIDTH / 2).extrude(BASE_THICKNESS)
        )
        .faces(">Z")
        .workplane(origin=(0, 0, 0))
        .hole(PIN_HOLE_D)
    )


def rib(turn_deg):
    """One rib, pin at the origin, along +x, base lying on z = 0."""
    slat = cq.Solid.makeLoft(sections(turn_deg), ruled=True)
    return base().union(cq.Workplane("XY").add(slat)).clean()


def foot_sink(thickness, lean_deg):
    """How far a strip leaning lean_deg from upright is lowered so that its whole lower edge face is cut
    off at the bed, leaving a flat foot the full thickness of the strip."""
    return thickness * math.sin(math.radians(lean_deg))


def on_edge_uncut(turn_deg):
    """A turned rib standing on its long edge: the base upright, the slat leaning turn_deg from upright.

    No face then looks down at less than 45 degrees from the bed, so it prints without support. The
    tail's end is cut at 45 degrees in place of the round end, for the same reason. The slat is lowered
    below z = 0 by the rise of its lower edge face; cutting it off at z = 0 (done on the mesh in
    make_on_edge.py, since the CAD kernel's cut fails on this loft) gives it a flat foot about 2 mm wide.
    """
    tail_end = -TAIL_LENGTH
    cut = TAIL_CHAMFER
    half = BASE_WIDTH / 2
    outline = [
        (BASE_END_X, -half),
        (tail_end + cut, -half),
        (tail_end, -half + cut),
        (tail_end, half - cut),
        (tail_end + cut, half),
        (BASE_END_X, half),
    ]
    flat = (
        cq.Workplane("XY")
        .polyline(outline)
        .close()
        .extrude(BASE_THICKNESS)
        .faces(">Z")
        .workplane(origin=(0, 0, 0))
        .hole(PIN_HOLE_D)
    )
    upright = flat.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, BASE_THICKNESS / 2, half))
    steps = 15
    wires = [section(BASE_END_X, BASE_WIDTH, BASE_THICKNESS, 90.0)]
    for i in range(1, steps + 1):
        f = i / steps
        ease = 0.5 - 0.5 * math.cos(math.pi * f)
        thick = BASE_THICKNESS + ease * (SLAT_THICKNESS - BASE_THICKNESS)
        w = section(
            BASE_END_X + f * (TURN_END_X - BASE_END_X),
            BASE_WIDTH + ease * (SLAT_WIDTH_ROOT - BASE_WIDTH),
            thick,
            90.0 - ease * turn_deg,
        )
        wires.append(w.translate(cq.Vector(0, 0, -foot_sink(thick, ease * turn_deg))))
    tip = section(TIP_X, SLAT_WIDTH_TIP, SLAT_THICKNESS, 90.0 - turn_deg)
    wires.append(tip.translate(cq.Vector(0, 0, -foot_sink(SLAT_THICKNESS, turn_deg))))
    slat = cq.Solid.makeLoft(wires, ruled=True)
    return upright.union(cq.Workplane("XY").add(slat)).clean()


def as_printed(shape, turn_deg):
    """The rib turned so that the long slat lies flat on the bed, lowest point at z = 0."""
    s = shape.val().rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -turn_deg)
    return s.translate(cq.Vector(0, 0, -s.BoundingBox().zmin))


def plate(shape, pitch):
    out = cq.Workplane("XY")
    for i in range(RIB_COUNT):
        out = out.add(shape.translate(cq.Vector(0, i * pitch, 0)))
    return out


def folded_gap(turn_deg):
    """Room between neighbouring slats when folded: stack step across the slat, less its thickness."""
    return BASE_THICKNESS * math.cos(math.radians(turn_deg)) - SLAT_THICKNESS
