"""C2: geometry of the three stop-and-hold test blades (stud, rail, hook). Millimetres throughout.

Blade frame: the pin axis is z, the blade's centre line is +x (pin at the origin, tip at x = 220),
the face that lies on the print bed is z = 0. Angles are in degrees about the pin, from +x towards +y.
In a stack, blade k sits at z = k * THICKNESS and is turned by k * (opening angle): the blade above
turns anticlockwise seen from above, so its -y edge strip lies on the lower blade's +y edge strip.

Every blade carries a raised part on its top face (which rides in the blade above) and a blind
pocket in its bottom face (which the blade below rides in), so all blades of a set are identical.
"""

import math

import cadquery as cq

# --- the flat blade as printed (measured on the 2026-12-19 print file; see the README) ---
LENGTH = 220.0  # pin to tip
HALF_WIDTH_AT_PIN = 6.03
HALF_WIDTH_SLOPE = 0.0883  # half-width gained per mm from the pin (50.9 mm wide at the tip)
THICKNESS = 2.5
TAIL_LENGTH = 22.0  # along the blade's -y edge line, from the pin to the tail's square end
TAIL_FILLET = 5.0  # +y corner of the tail end
TAIL_CHAMFER = 2.5  # -y corner of the tail end
PITCH_DEG = 13.09  # angle between neighbours when open

# --- choices made for this coupon ---
BOLT_HOLE_D = 4.4  # M4 bolt; a printed hole comes out about 0.1-0.2 mm under its drawn size
FEATURE_H = 1.2  # height of every raised part above the top face
POCKET_D = 1.5  # depth of every pocket in the bottom face (leaves a 1.0 mm roof)
SIDE_CLEAR = 0.25  # sideways gap between a sliding part and its pocket wall
EPS = 0.02  # how far cutting solids poke out of the face they cut, for clean booleans

STUD_R = 105.0
STUD_D = 3.0
STUD_POCKET_CLEAR = 0.3
STUD_EDGE_DIST = 3.3  # stud centre to the blade's own +y edge, along the arc

RAIL_R = 105.0
RAIL_NECK = 1.8  # radial width of the shoe where it leaves the face
RAIL_HEAD = 3.6  # radial width of the shoe at its top
RAIL_NECK_H = 0.3  # upright part of the shoe before it flares at 45 degrees
RAIL_SHOE_ARC = 5.0
RAIL_EDGE_MARGIN = 0.3
RAIL_NECK_CLEAR = 0.3
RAIL_FLANK_CLEAR = 0.2  # measured square to the 45-degree faces
RAIL_FUNNEL_START = 0.5  # arc travel from folded at which the groove lips begin
RAIL_FUNNEL_END = 3.5  # arc travel from folded at which the lips are full

HOOK_RADII = (145.0, 80.0)
HOOK_W = 3.0  # radial width
HOOK_BASE = 2.0  # length along the arc where it leaves the face
HOOK_NECK_H = 0.5  # upright part of the hook's front before it leans forward at 45 degrees
HOOK_EDGE_MARGIN = 0.4
HOOK_CHAMFER_FRONT = 0.6  # plan chamfers on the corners that pass the spring finger
HOOK_CHAMFER_REAR = 0.5
HOOK_TOE_CLEAR = (
    0.1  # the stop wall's upright foot stands back, so contact is on the 45-degree faces
)
FINGER_W = 0.9  # two 0.45 mm nozzle lines
FINGER_H = 0.9  # 0.6 mm of air between the finger and the pocket roof
FINGER_RELIEF = 1.0  # empty slot behind the finger for it to bend into
FINGER_TIP = 0.9  # arc distance from the stop to the finger's free end
FINGER_ROOT = 11.0  # arc distance from the stop to where the finger joins the blade
BUMP_PROTRUDE = 1.0  # how far the bump stands into the channel
BUMP_START = 1.4  # arc distance from the stop to the foot of the bump's holding ramp
BUMP_TOP = 0.4
BUMP_ENTRY_DEG = 30.0  # slope of the ramp met when opening
BUMP_HOLD_DEG = 45.0  # slope of the ramp met when folding

Z_AXIS = ((0, 0, 0), (0, 0, 1))


def half_width(x):
    return HALF_WIDTH_AT_PIN + HALF_WIDTH_SLOPE * x


def edge_angle(r):
    """Angle of the blade's +y edge at radius r (the -y edge is at minus this)."""
    t, h0 = HALF_WIDTH_SLOPE, HALF_WIDTH_AT_PIN
    a, b, c = 1 + t * t, 2 * h0 * t, h0 * h0 - r * r
    x = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return math.degrees(math.atan2(h0 + t * x, x))


def arc_deg(length, r):
    return math.degrees(length / r)


def open_overlap(r):
    """Arc length by which neighbours cover each other at radius r when open."""
    return math.radians(2 * edge_angle(r) - PITCH_DEG) * r


def outline_points():
    """The blade's outline, anticlockwise: tip, +y edge, tail (fillet, square end, chamfer), -y edge."""
    t, h0 = HALF_WIDTH_SLOPE, HALF_WIDTH_AT_PIN
    norm = math.hypot(1.0, t)
    along = (1.0 / norm, -t / norm)  # along the -y edge, towards the tip
    up = (t / norm, 1.0 / norm)  # square to the -y edge, towards the pin
    foot = (-up[0] * h0 / norm, -up[1] * h0 / norm)  # the point of the -y edge nearest the pin

    def at(u, v):
        return (foot[0] + u * along[0] + v * up[0], foot[1] + u * along[1] + v * up[1])

    def below_top_edge(p):
        return (t * p[0] - p[1] + h0) / norm

    u_end = -TAIL_LENGTH
    v_lo, v_hi = 0.0, 4 * h0
    for _ in range(60):  # fillet centre: TAIL_FILLET from the end wall and from the +y edge
        v_mid = 0.5 * (v_lo + v_hi)
        if below_top_edge(at(u_end + TAIL_FILLET, v_mid)) > TAIL_FILLET:
            v_lo = v_mid
        else:
            v_hi = v_mid
    centre = at(u_end + TAIL_FILLET, v_lo)
    a_top = math.atan2(1.0, -t)  # towards the +y edge
    a_end = math.atan2(-along[1], -along[0])  # towards the end wall
    if a_end < a_top:
        a_end += 2 * math.pi
    fillet = [
        (
            centre[0] + TAIL_FILLET * math.cos(a_top + (a_end - a_top) * i / 16),
            centre[1] + TAIL_FILLET * math.sin(a_top + (a_end - a_top) * i / 16),
        )
        for i in range(17)
    ]
    return [
        (LENGTH, -half_width(LENGTH)),
        (LENGTH, half_width(LENGTH)),
        *fillet,
        at(u_end, TAIL_CHAMFER),
        at(u_end + TAIL_CHAMFER, 0.0),
    ]


def plain_blade():
    body = cq.Workplane("XY").polyline(outline_points()).close().extrude(THICKNESS)
    hole = cq.Workplane("XY").circle(BOLT_HOLE_D / 2).extrude(THICKNESS + 2 * EPS)
    return body.cut(hole.translate((0, 0, -EPS)))


def turned(solid, angle_deg):
    return solid.rotate(*Z_AXIS, angle_deg)


def sweep(points_rz, a0, a1):
    """A (radius, z) outline swept about the pin from angle a0 to angle a1."""
    solid = cq.Workplane("XZ").polyline(points_rz).close().revolve(a1 - a0, (0, 0, 0), (0, 1, 0))
    return turned(solid, a0)


def ring(r0, r1, z0, z1, a0, a1):
    return sweep([(r0, z0), (r1, z0), (r1, z1), (r0, z1)], a0, a1)


def prism_along_arc(points_sz, r0, r1, angle_deg):
    """An (arc distance, z) outline, extruded from radius r0 to r1, with s = 0 at the given angle."""
    solid = cq.Workplane("YZ").polyline(points_sz).close().extrude(r1 - r0).translate((r0, 0, 0))
    return turned(solid, angle_deg)


def plan_prism(points_rho_s, r, z0, z1, angle_deg):
    """A plan outline in (radius - r, arc distance), from z0 to z1, with s = 0 at the given angle."""
    pts = [(r + rho, s) for rho, s in points_rho_s]
    solid = cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))
    return turned(solid, angle_deg)


def section_wire(points_rz, angle_deg):
    a = math.radians(angle_deg)
    pts = [cq.Vector(r * math.cos(a), r * math.sin(a), z) for r, z in points_rz]
    return cq.Wire.makePolygon([*pts, pts[0]])


# ---------------------------------------------------------------- set A: plain stud


def stud_angle():
    return edge_angle(STUD_R) - arc_deg(STUD_EDGE_DIST, STUD_R)


def stud_blade():
    a_stud = stud_angle()
    pocket_r = STUD_D / 2 + STUD_POCKET_CLEAR
    # The pocket's round end is larger than the stud, so its centre sits short of the stud's.
    a_open = a_stud - PITCH_DEG + arc_deg(STUD_POCKET_CLEAR, STUD_R)
    a_fold = a_stud
    stud = turned(
        cq.Workplane("XY")
        .center(STUD_R, 0)
        .circle(STUD_D / 2)
        .extrude(FEATURE_H + EPS)
        .translate((0, 0, THICKNESS - EPS)),
        a_stud,
    )
    pocket = ring(STUD_R - pocket_r, STUD_R + pocket_r, -EPS, POCKET_D, a_open, a_fold)
    for a in (a_open, a_fold):
        end = cq.Workplane("XY").center(STUD_R, 0).circle(pocket_r).extrude(POCKET_D + EPS)
        pocket = pocket.union(turned(end.translate((0, 0, -EPS)), a))
    return plain_blade().cut(pocket).union(stud)


# ---------------------------------------------------------------- set B: undercut arc rail


def rail_shoe_angles():
    hi = edge_angle(RAIL_R + RAIL_HEAD / 2) - arc_deg(RAIL_EDGE_MARGIN, RAIL_R)
    return hi - arc_deg(RAIL_SHOE_ARC, RAIL_R), hi


def rail_groove_section():
    """Half-widths of the groove: at the bed, where the 45-degree flank starts, and at the roof."""
    neck = RAIL_NECK / 2 + RAIL_NECK_CLEAR
    shift = RAIL_NECK / 2 + RAIL_FLANK_CLEAR * math.sqrt(2.0)
    z_flank = RAIL_NECK_H + (neck - shift)
    return neck, z_flank, shift + (POCKET_D - RAIL_NECK_H)


def rail_blade():
    a_lo, a_hi = rail_shoe_angles()
    r, z0 = RAIL_R, THICKNESS
    n, h = RAIL_NECK / 2, RAIL_HEAD / 2
    shoe = sweep(
        [
            (r - n, z0 - EPS),
            (r + n, z0 - EPS),
            (r + n, z0 + RAIL_NECK_H),
            (r + h, z0 + FEATURE_H),
            (r - h, z0 + FEATURE_H),
            (r - n, z0 + RAIL_NECK_H),
        ],
        a_lo,
        a_hi,
    )
    neck, z_flank, roof = rail_groove_section()
    lipped = [
        (r - neck, -EPS),
        (r + neck, -EPS),
        (r + neck, z_flank),
        (r + roof, POCKET_D),
        (r - roof, POCKET_D),
        (r - neck, z_flank),
    ]
    plain = [
        (r - roof, -EPS),
        (r + roof, -EPS),
        (r + roof, z_flank),
        (r + roof, POCKET_D),
        (r - roof, POCKET_D),
        (r - roof, z_flank),
    ]
    a_stop = a_lo - PITCH_DEG
    a_full = a_lo - arc_deg(RAIL_FUNNEL_END, r)
    a_none = a_lo - arc_deg(RAIL_FUNNEL_START, r)
    a_out = edge_angle(r) + 3.0
    funnel = cq.Solid.makeLoft([section_wire(lipped, a_full), section_wire(plain, a_none)], True)
    blade = plain_blade().cut(sweep(lipped, a_stop, a_full + 0.01))
    blade = blade.cut(cq.Workplane("XY").add(funnel))
    blade = blade.cut(sweep(plain, a_none - 0.01, a_out))
    return blade.union(shoe)


# ---------------------------------------------------------------- set C: hooks with a snap


def hook_front_angle(r):
    """Angle of the hook's front foot (the end that meets the stop) in its own blade's frame."""
    hi = edge_angle(r + HOOK_W / 2) - arc_deg(HOOK_EDGE_MARGIN, r)
    return hi - arc_deg(HOOK_BASE, r)


def hook_solid(r):
    lean = FEATURE_H - HOOK_NECK_H
    w = HOOK_W / 2
    body = prism_along_arc(
        [
            (0, -EPS),
            (HOOK_BASE, -EPS),
            (HOOK_BASE, FEATURE_H),
            (-lean, FEATURE_H),
            (0, HOOK_NECK_H),
        ],
        r - w,
        r + w,
        0.0,
    )
    keep = plan_prism(
        [
            (-w, -lean - 1.0),
            (w - HOOK_CHAMFER_FRONT - lean - 1.0, -lean - 1.0),
            (w, HOOK_CHAMFER_FRONT),
            (w, HOOK_BASE - HOOK_CHAMFER_REAR),
            (w - HOOK_CHAMFER_REAR, HOOK_BASE),
            (-w, HOOK_BASE),
        ],
        r,
        -1.0,
        FEATURE_H + 1.0,
        0.0,
    )
    return turned(body.intersect(keep), hook_front_angle(r)).translate((0, 0, THICKNESS))


def bump_outline():
    """Plan outline of the snap bump, as (radius - hook radius, arc distance from the stop)."""
    wall = HOOK_W / 2 + SIDE_CLEAR
    hold = BUMP_PROTRUDE / math.tan(math.radians(BUMP_HOLD_DEG))
    entry = BUMP_PROTRUDE / math.tan(math.radians(BUMP_ENTRY_DEG))
    return [
        (wall + 0.1, BUMP_START - 0.1),
        (wall, BUMP_START),
        (wall - BUMP_PROTRUDE, BUMP_START + hold),
        (wall - BUMP_PROTRUDE, BUMP_START + hold + BUMP_TOP),
        (wall, BUMP_START + hold + BUMP_TOP + entry),
        (wall + 0.1, BUMP_START + hold + BUMP_TOP + entry + 0.1),
    ]


def hook_pocket(r, with_snap):
    """What is cut from the bottom face at one hook station, and what is put back (the finger)."""
    a_stop = hook_front_angle(r) - PITCH_DEG
    wall = HOOK_W / 2 + SIDE_CLEAR
    undercut = POCKET_D - HOOK_NECK_H - HOOK_TOE_CLEAR
    end = prism_along_arc(
        [
            (-HOOK_TOE_CLEAR, -EPS),
            (1.0, -EPS),
            (1.0, POCKET_D),
            (-HOOK_TOE_CLEAR - undercut, POCKET_D),
            (-HOOK_TOE_CLEAR, HOOK_NECK_H + HOOK_TOE_CLEAR),
        ],
        r - wall,
        r + wall,
        a_stop,
    )
    channel = ring(
        r - wall, r + wall, -EPS, POCKET_D, a_stop + arc_deg(0.5, r), edge_angle(r) + 3.0
    )
    cut = end.union(channel)
    if not with_snap:
        return cut, None
    a_root = a_stop + arc_deg(FINGER_ROOT, r)
    bay = ring(
        r + wall - EPS,
        r + wall + FINGER_W + FINGER_RELIEF,
        -EPS,
        POCKET_D,
        a_stop + arc_deg(0.3, r),
        a_root,
    )
    finger = ring(
        r + wall, r + wall + FINGER_W, 0.0, FINGER_H, a_stop + arc_deg(FINGER_TIP, r), a_root
    )
    bump = plan_prism(bump_outline(), r, 0.0, FINGER_H, a_stop)
    return cut.union(bay), finger.union(bump)


def hook_blade(with_snap=True):
    blade = plain_blade()
    for r in HOOK_RADII:
        cut, back = hook_pocket(r, with_snap)
        blade = blade.cut(cut)
        if back is not None:
            blade = blade.union(back)
        blade = blade.union(hook_solid(r))
    return blade


# ---------------------------------------------------------------- stacking

SETS = {"A-stud": stud_blade, "B-rail": rail_blade, "C-hook": hook_blade}


def placed(blade, level, opening_deg, lift=0.0):
    """The blade as it sits at a level of the stack, with every seam opened by opening_deg."""
    return turned(blade, level * opening_deg).translate((0, 0, level * (THICKNESS + lift)))


def plate_of_three(blade):
    """Three copies side by side, bed faces down, as one shape for the slicer."""
    gap = 2 * half_width(LENGTH) + 5.0
    solid = blade.val()
    return cq.Compound.makeCompound([solid.translate(cq.Vector(0, k * gap, 0)) for k in range(3)])
