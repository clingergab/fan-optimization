"""2D mesh of a thin flat plate in a large circular domain, for the oscillating-plate known-answer check.

Usage: python3 make_plate_mesh.py <out.su2> [edge_size_m]
The plate is WIDTH tall (along y) and THICK wide (along x), centred at the origin; it will be
oscillated along x. Markers: "plate" and "farfield".
"""

import sys

import gmsh

WIDTH = 0.04  # D, the dimension facing the motion
THICK = 0.002  # 5 % of D
R_FAR = 1.6  # 40 D
FAR_SIZE = 0.12


def main(argv):
    out = argv[1]
    edge = float(argv[2]) if len(argv) > 2 else 0.0005
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    disk = occ.addDisk(0, 0, 0, R_FAR, R_FAR)
    plate = occ.addRectangle(-THICK / 2, -WIDTH / 2, 0, THICK, WIDTH)
    occ.cut([(2, disk)], [(2, plate)])
    occ.synchronize()
    curves = gmsh.model.getEntities(1)
    far, wall = [], []
    for _, tag in curves:
        x0, y0, _, x1, y1, _ = gmsh.model.getBoundingBox(1, tag)
        (far if max(abs(x0), abs(x1), abs(y0), abs(y1)) > WIDTH else wall).append(tag)
    gmsh.model.addPhysicalGroup(1, wall, name="plate")
    gmsh.model.addPhysicalGroup(1, far, name="farfield")
    gmsh.model.addPhysicalGroup(2, [s for _, s in gmsh.model.getEntities(2)], name="fluid")
    f = gmsh.model.mesh.field
    dist = f.add("Distance")
    f.setNumbers(dist, "CurvesList", wall)
    f.setNumber(dist, "Sampling", 200)
    near = f.add("Threshold")
    f.setNumber(near, "InField", dist)
    f.setNumber(near, "SizeMin", edge)
    f.setNumber(near, "SizeMax", FAR_SIZE)
    f.setNumber(near, "DistMin", 0.25 * WIDTH)
    f.setNumber(near, "DistMax", 30 * WIDTH)
    # the wake region the plate sweeps and sheds into: keep it at most 8x the edge size within 3 D
    wake = f.add("Threshold")
    f.setNumber(wake, "InField", dist)
    f.setNumber(wake, "SizeMin", 8 * edge)
    f.setNumber(wake, "SizeMax", FAR_SIZE)
    f.setNumber(wake, "DistMin", 3 * WIDTH)
    f.setNumber(wake, "DistMax", 30 * WIDTH)
    both = f.add("Min")
    f.setNumbers(both, "FieldsList", [near, wake])
    f.setAsBackgroundMesh(both)
    for opt in ("MeshSizeFromPoints", "MeshSizeFromCurvature", "MeshSizeExtendFromBoundary"):
        gmsh.option.setNumber(f"Mesh.{opt}", 0)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)
    gmsh.option.setNumber("Mesh.SaveAll", 0)
    gmsh.write(out)
    n_tri = len(gmsh.model.mesh.getElementsByType(2)[0])
    print(f"{out}: {n_tri} triangles, edge size {edge * 1e3:.2f} mm")
    gmsh.finalize()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
