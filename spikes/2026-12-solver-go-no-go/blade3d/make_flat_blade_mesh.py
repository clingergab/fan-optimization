"""3D mesh of one flat trapezoid blade in a spherical domain.

Usage: python3 make_flat_blade_mesh.py <out.su2> <wall_size_m> [n_blades] [pitch_deg] [forward_size_m] [stack_step_m] [seal]
The blade is the V1 flat blade's outline as measured on the printed fan: 220 mm long, 12 mm wide at
the pin widening to 51 mm at the tip, 2.5 mm thick. The pin is at the origin, the blade lies along
+x, its faces are normal to z. It is swung about the y axis. With n_blades > 1 the blades are fanned
about the z axis by pitch_deg per seam (all in one plane; an idealised fan with no overlap).
With forward_size_m, a box ahead of the tip (x 0.2 to 0.65 m, |y| < 0.12 m, |z| < 0.2 m) is meshed at
that size, so that the air stream forward of the fan is resolved.
With stack_step_m, each blade sits that much higher along z than the one before, as blades stacked on a
pin do (a step equal to the thickness makes neighbours touch face to face). forward_size_m = 0 means no box.
A seventh argument "seal" closes any slot between neighbours with a flat patch from 100 mm out to the tip,
so that a fan with open seams can be compared with the same fan sealed.
Markers: "fan_surface", "farfield".
"""

import math
import sys

import gmsh

LENGTH, ROOT_W, TIP_W, THICK = 0.22, 0.012, 0.051, 0.0025
R_FAR = 1.2
FAR_SIZE = 0.15


def blade(occ, angle, z_shift=0.0):
    pts = [(0, -ROOT_W / 2), (LENGTH, -TIP_W / 2), (LENGTH, TIP_W / 2), (0, ROOT_W / 2)]
    tags = [occ.addPoint(x, y, -THICK / 2) for x, y in pts]
    lines = [occ.addLine(tags[i], tags[(i + 1) % 4]) for i in range(4)]
    face = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    vol = [(d, t) for d, t in occ.extrude([(2, face)], 0, 0, THICK) if d == 3]
    occ.rotate(vol, 0, 0, 0, 0, 0, 1, angle)
    occ.translate(vol, 0, 0, z_shift)
    return vol


def seal_patch(occ, angle_low, angle_high, z_mid):
    """A plate between two neighbours' facing edges, 1 mm inside each, from 100 mm out to the tip."""
    pts = []
    for x, sign, angle in (
        (0.1, 1, angle_low),
        (LENGTH, 1, angle_low),
        (LENGTH, -1, angle_high),
        (0.1, -1, angle_high),
    ):
        y = sign * ((ROOT_W + (TIP_W - ROOT_W) * x / LENGTH) / 2 - 0.001)
        pts.append(
            (x * math.cos(angle) - y * math.sin(angle), x * math.sin(angle) + y * math.cos(angle))
        )
    tags = [occ.addPoint(x, y, z_mid - THICK / 2) for x, y in pts]
    lines = [occ.addLine(tags[i], tags[(i + 1) % 4]) for i in range(4)]
    face = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    return [(d, t) for d, t in occ.extrude([(2, face)], 0, 0, THICK) if d == 3]


def main(argv):
    out, wall = argv[1], float(argv[2])
    n = int(argv[3]) if len(argv) > 3 else 1
    pitch = math.radians(float(argv[4])) if len(argv) > 4 else 0.0
    forward = (float(argv[5]) or None) if len(argv) > 5 else None
    step = float(argv[6]) if len(argv) > 6 else 0.0
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    blades = []
    for k in range(n):
        blades += blade(occ, (k - (n - 1) / 2) * pitch, (k - (n - 1) / 2) * step)
    if len(argv) > 7 and argv[7] == "seal":
        for k in range(n - 1):
            low, high = (k - (n - 1) / 2), (k + 1 - (n - 1) / 2)
            blades += seal_patch(occ, low * pitch, high * pitch, (low + high) / 2 * step)
    if n > 1:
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
    # wall size out to 5 mm; 4x the wall size out to 60 mm (the swept, shedding region); then growth
    for size_min, d_min, d_max in ((wall, 0.005, 0.6), (4 * wall, 0.06, 0.8)):
        th = f.add("Threshold")
        f.setNumber(th, "InField", dist)
        f.setNumber(th, "SizeMin", size_min)
        f.setNumber(th, "SizeMax", FAR_SIZE)
        f.setNumber(th, "DistMin", d_min)
        f.setNumber(th, "DistMax", d_max)
        fields.append(th)
    if forward:
        box = f.add("Box")
        for key, val in (
            ("VIn", forward),
            ("VOut", FAR_SIZE),
            ("XMin", 0.2),
            ("XMax", 0.65),
            ("YMin", -0.12),
            ("YMax", 0.12),
            ("ZMin", -0.2),
            ("ZMax", 0.2),
            ("Thickness", 0.15),
        ):
            f.setNumber(box, key, val)
        fields.append(box)
    both = f.add("Min")
    f.setNumbers(both, "FieldsList", fields)
    f.setAsBackgroundMesh(both)
    for opt in ("MeshSizeFromPoints", "MeshSizeFromCurvature", "MeshSizeExtendFromBoundary"):
        gmsh.option.setNumber(f"Mesh.{opt}", 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.option.setNumber("General.NumThreads", 4)
    gmsh.model.mesh.generate(3)
    gmsh.write(out)
    n_tet = len(gmsh.model.mesh.getElementsByType(4)[0])
    n_node = len(gmsh.model.mesh.getNodes()[0])
    print(f"{out}: {n_tet} tetrahedra, {n_node} nodes, wall size {wall * 1e3:.2f} mm, {n} blade(s)")
    gmsh.finalize()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
