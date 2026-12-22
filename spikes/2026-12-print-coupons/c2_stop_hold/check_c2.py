"""C2: interference and printability checks on the three test sets. Prints a report.

Usage: python3 check_c2.py            (from this folder; add "> check_results.txt" to keep it)

"Overlap volume" is the volume two neighbouring blades would share if both were rigid. It must be
zero wherever they are meant to slide. The blade above is lifted 0.005 mm for these checks so that
faces which only touch do not count.
"""

import math
import sys

import c2_geometry as g

LIFT = 0.005
TOUCH = 1e-3  # mm3; below this two blades are counted as not overlapping
SWEEP = [0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 12.5, 13.0, 13.05]


def overlap_volume(blade, opening_deg, shift=(0.0, 0.0, 0.0), lift=LIFT):
    lower = g.placed(blade, 0, opening_deg).translate(shift)
    upper = g.placed(blade, 1, opening_deg).translate((0, 0, lift))
    return lower.val().intersect(upper.val()).Volume()


def first_contact(blade, lo, hi, measure):
    """Smallest value between lo (clear) and hi (overlapping) at which the blades overlap."""
    if measure(blade, hi) <= TOUCH:
        return None
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        if measure(blade, mid) > TOUCH:
            hi = mid
        else:
            lo = mid
    return hi


def by_angle(blade, angle):
    return overlap_volume(blade, angle)


def by_lift_at(angle):
    def measure(blade, lift):
        return overlap_volume(blade, angle, lift=lift)

    return measure


def edge_wall(r, angle_in_upper_frame):
    """Arc distance from a point of the pocket to the upper blade's -y edge, at radius r."""
    return math.radians(angle_in_upper_frame + g.edge_angle(r)) * r


def report_sweep(name, blade, out):
    worst = 0.0
    for angle in SWEEP:
        worst = max(worst, overlap_volume(blade, angle))
    out(
        f"{name}: largest overlap volume over {len(SWEEP)} angles from 0 to 13.05 deg: {worst:.5f} mm3"
    )
    stop = first_contact(blade, g.PITCH_DEG - 0.5, g.PITCH_DEG + 0.5, by_angle)
    out(
        f"{name}: the stop is met at {stop:.3f} deg (design {g.PITCH_DEG}); "
        f"overlap volume 0.3 deg past it: {overlap_volume(blade, g.PITCH_DEG + 0.3):.3f} mm3"
    )
    fold = first_contact(blade, 0.0, -1.0, by_angle)
    out(
        f"{name}: turning up to 1 deg past folded, first contact at: {'none' if fold is None else f'{fold:.3f} deg'}"
    )
    worst_shift = 0.0
    for angle in (0.0, 3.0, 6.0, 9.0, 12.0):
        for shift in ((0.2, 0, 0), (-0.2, 0, 0), (0, 0.2, 0), (0, -0.2, 0)):
            worst_shift = max(worst_shift, overlap_volume(blade, angle, shift=shift))
    out(
        f"{name}: lower blade pushed 0.2 mm sideways in four directions at 0, 3, 6, 9 and 12 deg: "
        f"largest overlap volume {worst_shift:.5f} mm3"
    )
    for label, angle in (
        ("folded", 0.0),
        ("half open", 6.5),
        ("0.02 deg short of the stop", g.PITCH_DEG - 0.02),
    ):
        lift = first_contact(blade, LIFT, 0.6, by_lift_at(angle))
        out(
            f"{name}: {label}, the faces can be pulled apart by: "
            f"{'any distance (nothing catches)' if lift is None else f'{lift:.2f} mm before the parts catch'}"
        )


def report_snap(out):
    blade = g.hook_blade(with_snap=True)
    out(
        "C-hook with the spring finger (overlap here is the designed snap: the finger bends out of the way):"
    )
    zone = []
    for i in range(0, 41):
        angle = g.PITCH_DEG - 4.0 + 0.1 * i
        vol = overlap_volume(blade, angle)
        if vol > TOUCH:
            zone.append((angle, vol))
    if zone:
        peak = max(zone, key=lambda av: av[1])
        out(
            f"  finger is pushed between {zone[0][0]:.2f} and {zone[-1][0]:.2f} deg of opening; "
            f"most at {peak[0]:.2f} deg ({peak[1]:.3f} mm3); "
            f"at the open stop less 0.02 deg: {overlap_volume(blade, g.PITCH_DEG - 0.02):.5f} mm3"
        )
    clear = max(overlap_volume(blade, a) for a in (0.0, 2.0, 4.0, 6.0, 8.0))
    out(f"  largest overlap volume from 0 to 8 deg (free travel): {clear:.5f} mm3")
    deflect = g.BUMP_PROTRUDE - 2 * g.SIDE_CLEAR
    arm = g.FINGER_ROOT - (g.BUMP_START + g.BUMP_PROTRUDE + g.BUMP_TOP / 2)
    inertia = g.FINGER_H * g.FINGER_W**3 / 12.0
    for modulus in (2300.0, 3000.0, 3500.0):
        stiffness = 3 * modulus * inertia / arm**3
        push = stiffness * deflect
        mu, hold, entry = 0.3, math.radians(g.BUMP_HOLD_DEG), math.radians(g.BUMP_ENTRY_DEG)
        release = push * (math.tan(hold) + mu) / (1 - mu * math.tan(hold))
        engage = push * (math.tan(entry) + mu) / (1 - mu * math.tan(entry))
        torque = release * sum(g.HOOK_RADII) / 1000.0
        out(
            f"  E = {modulus:.0f} MPa: finger bends {deflect:.2f} mm over {arm:.1f} mm, side push {push:.2f} N, "
            f"force along the arc to open {engage:.2f} N and to release {release:.2f} N per hook "
            f"(friction 0.3), holding torque per seam {torque:.3f} N.m"
        )
    strain = 3 * deflect * g.FINGER_W / (2 * arm**2)
    out(f"  largest strain in the finger while it is pushed: {100 * strain:.2f} %")


def report_walls(out):
    out("Walls and small features (0.4 mm nozzle: one line is about 0.42-0.45 mm wide):")
    r = g.STUD_R
    pocket_r = g.STUD_D / 2 + g.STUD_POCKET_CLEAR
    a_open = g.stud_angle() - g.PITCH_DEG + g.arc_deg(g.STUD_POCKET_CLEAR, r)
    out(
        f"  A-stud: stud {g.STUD_D} mm across, {g.FEATURE_H} mm high; open-stop wall "
        f"{edge_wall(r, a_open) - pocket_r:.2f} mm; fold-end wall {g.STUD_EDGE_DIST - pocket_r:.2f} mm; "
        f"pocket {2 * pocket_r:.1f} mm wide (the widest bridge), roof {g.THICKNESS - g.POCKET_D:.1f} mm"
    )
    a_lo, _ = g.rail_shoe_angles()
    neck, _, roof = g.rail_groove_section()
    walls = [
        edge_wall(rr, a_lo - g.PITCH_DEG) for rr in (g.RAIL_R - roof, g.RAIL_R, g.RAIL_R + roof)
    ]
    out(
        f"  B-rail: shoe neck {g.RAIL_NECK} mm, head {g.RAIL_HEAD} mm, {g.RAIL_SHOE_ARC} mm long; open-stop wall "
        f"{min(walls):.2f} to {max(walls):.2f} mm; groove {2 * neck:.1f} mm wide at the bed and {2 * roof:.2f} mm "
        f"at the roof (the widest bridge); lip overlaps the shoe head by {g.RAIL_HEAD / 2 - neck:.2f} mm a side; "
        f"flank gap {g.RAIL_FLANK_CLEAR} mm square to the face = {g.RAIL_FLANK_CLEAR * math.sqrt(2):.2f} mm up-down"
    )
    for r in g.HOOK_RADII:
        a_stop = g.hook_front_angle(r) - g.PITCH_DEG
        wall = g.HOOK_W / 2 + g.SIDE_CLEAR
        toe = min(edge_wall(rr, a_stop) for rr in (r - wall, r + wall)) - g.HOOK_TOE_CLEAR
        undercut = g.POCKET_D - g.HOOK_NECK_H - g.HOOK_TOE_CLEAR
        out(
            f"  C-hook at {r:.0f} mm: open overlap there {g.open_overlap(r):.2f} mm; stop wall {toe:.2f} mm at the "
            f"bed, {toe - undercut:.2f} mm under the roof; hook {g.HOOK_W} x {g.HOOK_BASE} mm at its foot; finger "
            f"{g.FINGER_W} x {g.FINGER_H} mm, {g.FINGER_ROOT - g.FINGER_TIP:.1f} mm long; bridge over channel, "
            f"finger and slot {2 * wall + g.FINGER_W + g.FINGER_RELIEF:.1f} mm"
        )
    out(
        "  Steepest overhang on any part: 45 deg (shoe flanks, hook front). Bridges are listed above."
    )


def report_stiffness(out):
    out("Bending weakness from the pocket (solid-section estimate; the roof is 1.0 of 2.5 mm):")
    ratio = (g.THICKNESS / (g.THICKNESS - g.POCKET_D)) ** 3
    base = g.LENGTH**3 / 3.0
    bands = {
        "A-stud": [(g.STUD_R, g.STUD_D + 2 * g.STUD_POCKET_CLEAR)],
        "B-rail": [(g.RAIL_R, 2 * g.rail_groove_section()[2])],
        "C-hook": [(r, g.HOOK_W + 2 * g.SIDE_CLEAR) for r in g.HOOK_RADII],
    }
    for name, items in bands.items():
        extra = sum((g.LENGTH - r) ** 2 * width * (ratio - 1.0) for r, width in items)
        out(
            f"  {name}: tip moves about {100 * extra / base:.0f} % further under the same load at the tip"
        )


def report_sizes(out):
    out("Sizes and volumes:")
    for name, build in g.SETS.items():
        blade = build()
        box = blade.val().BoundingBox()
        plate = g.plate_of_three(blade).BoundingBox()
        volume = blade.val().Volume()
        out(
            f"  {name}: one blade {box.xlen:.1f} x {box.ylen:.1f} x {box.zlen:.1f} mm, {volume / 1000:.2f} cm3 "
            f"({volume * 1.24 / 1000:.1f} g if printed solid in PLA); plate of three {plate.xlen:.1f} x "
            f"{plate.ylen:.1f} mm; bed contact {100 * bed_contact(blade):.0f} % of the outline"
        )
        stack = 3 * g.THICKNESS
        out(
            f"  {name}: folded, three blades: {stack:.1f} mm at the pin, {stack + g.FEATURE_H:.1f} mm at the "
            f"thickest point (the top blade's own raised part); plain blades: {stack:.1f} mm"
        )


def bed_contact(blade):
    """Share of the plain outline's area that the blade's first 0.1 mm covers."""
    box = g.plain_blade().val().BoundingBox()
    slab = (
        g.cq.Workplane("XY")
        .box(box.xlen + 2, box.ylen + 2, 0.1, centered=False)
        .translate((box.xmin - 1, box.ymin - 1, 0.0))
        .val()
    )
    return blade.val().intersect(slab).Volume() / g.plain_blade().val().intersect(slab).Volume()


def main():
    out = print
    out(
        f"Open overlap along the arc at 80/105/145/200/220 mm from the pin: "
        f"{', '.join(f'{g.open_overlap(r):.2f}' for r in (80, 105, 145, 200, 220))} mm"
    )
    out("")
    out("Rigid sweep, neighbouring blades (blades are identical, so every seam is the same):")
    report_sweep("A-stud", g.stud_blade(), out)
    report_sweep("B-rail", g.rail_blade(), out)
    report_sweep("C-hook (finger left out)", g.hook_blade(with_snap=False), out)
    out("")
    report_snap(out)
    out("")
    report_walls(out)
    out("")
    report_stiffness(out)
    out("")
    report_sizes(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
