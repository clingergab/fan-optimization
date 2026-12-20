"""3D version of the plate check: the 2D plate mesh extruded along z into a thin slab of prisms.

Usage: python3 make_plate_slab_mesh.py <out.su2> [edge_size_m] [span_m] [layers]
With symmetry planes on the two flat faces the flow is the 2D one, but it runs through the solver's
3D code. Markers: "plate", "farfield", "sym".
"""

import sys

import gmsh

WIDTH, THICK, R_FAR, FAR_SIZE = 0.04, 0.002, 1.6, 0.12


def main(argv):
    out = argv[1]
    edge = float(argv[2]) if len(argv) > 2 else 0.001
    span = float(argv[3]) if len(argv) > 3 else 0.004
    layers = int(argv[4]) if len(argv) > 4 else 2
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    disk = occ.addDisk(0, 0, 0, R_FAR, R_FAR)
    plate = occ.addRectangle(-THICK / 2, -WIDTH / 2, 0, THICK, WIDTH)
    cut, _ = occ.cut([(2, disk)], [(2, plate)])
    base = [tag for dim, tag in cut if dim == 2]
    ext = occ.extrude([(2, t) for t in base], 0, 0, span, numElements=[layers], recombine=True)
    occ.synchronize()
    vol = [t for d, t in ext if d == 3]
    wall, far, sym = [], [], []
    for _, tag in gmsh.model.getEntities(2):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(2, tag)
        if abs(z1 - z0) < 1e-5:
            sym.append(tag)
        elif max(abs(x0), abs(x1), abs(y0), abs(y1)) > WIDTH:
            far.append(tag)
        else:
            wall.append(tag)
    gmsh.model.addPhysicalGroup(2, wall, name="plate")
    gmsh.model.addPhysicalGroup(2, far, name="farfield")
    gmsh.model.addPhysicalGroup(2, sym, name="sym")
    gmsh.model.addPhysicalGroup(3, vol, name="fluid")
    f = gmsh.model.mesh.field
    dist = f.add("Distance")
    f.setNumbers(dist, "SurfacesList", wall)
    f.setNumber(dist, "Sampling", 200)
    fields = []
    for size_min, d_min in ((edge, 0.25 * WIDTH), (8 * edge, 3 * WIDTH)):
        th = f.add("Threshold")
        f.setNumber(th, "InField", dist)
        f.setNumber(th, "SizeMin", size_min)
        f.setNumber(th, "SizeMax", FAR_SIZE)
        f.setNumber(th, "DistMin", d_min)
        f.setNumber(th, "DistMax", 30 * WIDTH)
        fields.append(th)
    both = f.add("Min")
    f.setNumbers(both, "FieldsList", fields)
    f.setAsBackgroundMesh(both)
    for opt in ("MeshSizeFromPoints", "MeshSizeFromCurvature", "MeshSizeExtendFromBoundary"):
        gmsh.option.setNumber(f"Mesh.{opt}", 0)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(3)
    gmsh.write(out)
    types, tags, _ = gmsh.model.mesh.getElements(3)
    print(
        f"{out}: {sum(len(t) for t in tags)} volume cells (types {list(types)}), span {span} m, {layers} layers"
    )
    gmsh.finalize()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
