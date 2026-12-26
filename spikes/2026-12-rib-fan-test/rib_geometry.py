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


def rib(turn_deg):
    """One rib, pin at the origin, along +x, base lying on z = 0, a tail of TAIL_LENGTH below the pin."""
    tail_end = BASE_WIDTH / 2 - TAIL_LENGTH
    base = (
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
    wires = sections(turn_deg)
    slat = cq.Solid.makeLoft(wires, ruled=True)
    return base.union(cq.Workplane("XY").add(slat)).clean()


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
