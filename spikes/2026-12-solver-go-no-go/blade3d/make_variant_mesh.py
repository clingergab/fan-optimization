"""3D meshes of flat-blade variants for the solver spike: a bent tip, stacked blades with a face gap.

Usage: python3 make_variant_mesh.py --out m.su2 [--wall 0.002] [--blades 1] [--pitch-deg 0]
           [--stack-step 0] [--bend-at 0 --bend-deg 0] [--gap-size 0]

The blade is the flat V1 outline of make_flat_blade_mesh.py (220 mm, 12 to 51 mm wide, 2.5 mm thick, pin at
the origin, along +x, swung about y).
--stack-step   each blade sits this much higher along z than the one before. A step larger than the
               thickness leaves a gap between the faces of neighbours; the blades are then separate bodies.
--bend-at/deg  the part of each blade beyond this distance from the pin is tilted towards +z by this angle
               (a blade with a kinked tip: not a design, a shape that is not symmetric between strokes). The
               outline seen from above stays the flat blade's, so the tip is slightly shorter in plan.
--gap-size     mesh size inside the gap between neighbours' faces (needs a stack step above the thickness).
Markers: "fan_surface", "farfield".
"""

import argparse
import math
import sys

import gmsh

from make_flat_blade_mesh import FAR_SIZE, LENGTH, R_FAR, ROOT_W, THICK, TIP_W


def half_width(x):
    return (ROOT_W + (TIP_W - ROOT_W) * x / LENGTH) / 2


def piece(occ, x0, x1):
    pts = [(x0, -half_width(x0)), (x1, -half_width(x1)), (x1, half_width(x1)), (x0, half_width(x0))]
    tags = [occ.addPoint(x, y, -THICK / 2) for x, y in pts]
    lines = [occ.addLine(tags[i], tags[(i + 1) % 4]) for i in range(4)]
    face = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    return [(d, t) for d, t in occ.extrude([(2, face)], 0, 0, THICK) if d == 3]


def bent_blade(occ, bend_at, bend):
    """A blade whose side view is a mitred kink, cut to the flat outline as seen from above."""
    half = THICK / 2
    tip_len = LENGTH - bend_at
    end = (bend_at + tip_len * math.cos(bend), tip_len * math.sin(bend))
    mitre = half / math.cos(bend / 2)
    side = [
        (0, -half),
        (bend_at + mitre * math.sin(bend / 2), -mitre * math.cos(bend / 2)),
        (end[0] + half * math.sin(bend), end[1] - half * math.cos(bend)),
        (end[0] - half * math.sin(bend), end[1] + half * math.cos(bend)),
        (bend_at - mitre * math.sin(bend / 2), mitre * math.cos(bend / 2)),
        (0, half),
    ]
    tags = [occ.addPoint(x, -0.05, z) for x, z in side]
    lines = [occ.addLine(tags[i], tags[(i + 1) % 6]) for i in range(6)]
    face = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    slab = [(d, t) for d, t in occ.extrude([(2, face)], 0, 0.1, 0) if d == 3]
    x0, x1 = -0.01, LENGTH + 0.01
    pts = [(x0, -half_width(x0)), (x1, -half_width(x1)), (x1, half_width(x1)), (x0, half_width(x0))]
    tags = [occ.addPoint(x, y, -0.05) for x, y in pts]
    lines = [occ.addLine(tags[i], tags[(i + 1) % 4]) for i in range(4)]
    face = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    cutter = [(d, t) for d, t in occ.extrude([(2, face)], 0, 0, 0.2) if d == 3]
    vol, _ = occ.intersect(slab, cutter)
    return vol


def blade(occ, angle, z_shift, bend_at, bend):
    vol = bent_blade(occ, bend_at, bend) if bend_at > 0 and bend != 0 else piece(occ, 0, LENGTH)
    occ.rotate(vol, 0, 0, 0, 0, 0, 1, angle)
    occ.translate(vol, 0, 0, z_shift)
    return vol


def in_outline(x, y, angle):
    xl = x * math.cos(angle) + y * math.sin(angle)
    yl = -x * math.sin(angle) + y * math.cos(angle)
    return -0.002 <= xl <= LENGTH + 0.002 and abs(yl) <= half_width(xl) + 0.002


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--wall", type=float, default=0.002)
    ap.add_argument("--blades", type=int, default=1)
    ap.add_argument("--pitch-deg", type=float, default=0.0)
    ap.add_argument("--stack-step", type=float, default=0.0)
    ap.add_argument("--bend-at", type=float, default=0.0)
    ap.add_argument("--bend-deg", type=float, default=0.0)
    ap.add_argument("--gap-size", type=float, default=0.0)
    a = ap.parse_args(argv)
    n, pitch = a.blades, math.radians(a.pitch_deg)
    angles = [(k - (n - 1) / 2) * pitch for k in range(n)]
    shifts = [(k - (n - 1) / 2) * a.stack_step for k in range(n)]
    separate = a.stack_step > THICK + 1e-9

    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    blades = []
    for ang, dz in zip(angles, shifts, strict=True):
        blades += blade(occ, ang, dz, a.bend_at, math.radians(a.bend_deg))
    if n > 1 and not separate:
        blades, _ = occ.fuse(blades[:1], blades[1:])
    sphere = occ.addSphere(LENGTH / 2, 0, 0, R_FAR)
    occ.cut([(3, sphere)], blades)
    occ.synchronize()
    wall_faces, far_faces = [], []
    for _, tag in gmsh.model.getEntities(2):
        x0, _, _, x1, _, _ = gmsh.model.getBoundingBox(2, tag)
        (far_faces if (x1 - x0) > 1.0 else wall_faces).append(tag)
    gmsh.model.addPhysicalGroup(2, wall_faces, name="fan_surface")
    gmsh.model.addPhysicalGroup(2, far_faces, name="farfield")
    gmsh.model.addPhysicalGroup(3, [t for _, t in gmsh.model.getEntities(3)], name="fluid")
    f = gmsh.model.mesh.field
    dist = f.add("Distance")
    f.setNumbers(dist, "SurfacesList", wall_faces)
    f.setNumber(dist, "Sampling", 60)
    fields = []
    for size_min, d_min, d_max in ((a.wall, 0.005, 0.6), (4 * a.wall, 0.06, 0.8)):
        th = f.add("Threshold")
        f.setNumber(th, "InField", dist)
        f.setNumber(th, "SizeMin", size_min)
        f.setNumber(th, "SizeMax", FAR_SIZE)
        f.setNumber(th, "DistMin", d_min)
        f.setNumber(th, "DistMax", d_max)
        fields.append(th)
    both = f.add("Min")
    f.setNumbers(both, "FieldsList", fields)
    f.setAsBackgroundMesh(both)
    for opt in ("MeshSizeFromPoints", "MeshSizeFromCurvature", "MeshSizeExtendFromBoundary"):
        gmsh.option.setNumber(f"Mesh.{opt}", 0)
    if a.gap_size > 0 and separate:
        gap = a.stack_step - THICK

        def size(_dim, _tag, x, y, z, lc):
            for k in range(n - 1):
                z_low = shifts[k] + THICK / 2
                between = z_low - gap <= z <= z_low + 2 * gap
                if between and in_outline(x, y, angles[k]) and in_outline(x, y, angles[k + 1]):
                    return min(lc, a.gap_size)
            return lc

        gmsh.model.mesh.setSizeCallback(size)
        gmsh.option.setNumber("Mesh.Algorithm3D", 1)
        gmsh.option.setNumber("General.NumThreads", 1)
    else:
        gmsh.option.setNumber("Mesh.Algorithm3D", 10)
        gmsh.option.setNumber("General.NumThreads", 4)
    gmsh.model.mesh.generate(3)
    gmsh.write(a.out)
    n_tet = len(gmsh.model.mesh.getElementsByType(4)[0])
    tets = gmsh.model.mesh.getElementsByType(4)[0]
    quality = gmsh.model.mesh.getElementQualities(list(tets[:200000]), "minSICN")
    print(
        f"{a.out}: {n_tet} tetrahedra, {n} blade(s), wall {a.wall * 1e3:.2f} mm,"
        f" worst cell quality {min(quality):.3f} (of the first {len(quality)})"
    )
    gmsh.finalize()
    return 0


if __name__ == "__main__":
    sys.exit(main())
