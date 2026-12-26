"""A one-piece open fan with a shaped surface, from a dictionary of numbers to an SU2 flow mesh.

Usage: python3 one_piece.py --name flat --out runs/meshes/flat_h2.0.su2 [--wall 0.002]
       python3 one_piece.py --params '{"r2_s0": 25}' --out runs/meshes/x.su2 [--report-only]

Frame (the flat-blade scripts' frame): pin at the origin, the flat fan lies in the x-y plane with its
centre line along +x, and it is swung about the y axis. The fan's outline seen along z is a ring sector:
radius r from r_in to r_out, angle phi from -spread/2 to +spread/2 measured from +x.

The mid-surface is z = h(r, phi), a sum of modes in rho = (r - r_in)/(r_out - r_in), 0 to 1, and
psi = phi/(spread/2), -1 to 1. Every mode is zero at rho = 0. Amplitudes are in millimetres:

  "<radial>_<angular>"  radial part  r1 = rho, r2 = rho^2, r3 = rho^3, w1 = sin(pi rho), w2 = sin(2 pi rho)
                        angular part s0 = 1, s1 = psi, s2 = psi^2, s3 = psi^3
  "pleat_mm", "pleat_count", "pleat_phase_deg", "pleat_power":
                        pleat_mm * rho^pleat_power * cos(pi * pleat_count * psi + phase)
  "pleat_skew":         adds -0.5 * skew * sin(2 * (the same angle)): at 1 or -1 the pleats lean one way,
                        like a saw's teeth or a row of slats (added 2026-12-24)

The solid is the mid-surface given a uniform thickness measured along the surface normal (not along z).
Markers: "fan_surface", "farfield"; volume "fluid".
"""

import argparse
import json
import math
import sys

import gmsh
import numpy as np
import shapely
from shape_set import SHAPES

R_IN, R_OUT, SPREAD_DEG, THICK = 0.020, 0.220, 157.0, 0.0025
R_FAR, FAR_SIZE = 1.2, 0.15
PLA_DENSITY = 1240.0
Z_THICKNESS_ERROR_LIMIT = 0.10

RADIAL = {
    "r1": (lambda q: q, lambda q: np.ones_like(q)),
    "r2": (lambda q: q**2, lambda q: 2 * q),
    "r3": (lambda q: q**3, lambda q: 3 * q**2),
    "w1": (lambda q: np.sin(np.pi * q), lambda q: np.pi * np.cos(np.pi * q)),
    "w2": (lambda q: np.sin(2 * np.pi * q), lambda q: 2 * np.pi * np.cos(2 * np.pi * q)),
}
ANGULAR = {
    "s0": (lambda s: np.ones_like(s), lambda s: np.zeros_like(s)),
    "s1": (lambda s: s, lambda s: np.ones_like(s)),
    "s2": (lambda s: s**2, lambda s: 2 * s),
    "s3": (lambda s: s**3, lambda s: 3 * s**2),
}
MODE_KEYS = [f"{a}_{b}" for a in RADIAL for b in ANGULAR]
PLEAT_DEFAULTS = {
    "pleat_mm": 0.0,
    "pleat_count": 12.0,
    "pleat_phase_deg": 0.0,
    "pleat_power": 1.0,
    "pleat_skew": 0.0,
}


def check_params(params):
    unknown = set(params) - set(MODE_KEYS) - set(PLEAT_DEFAULTS)
    if unknown:
        raise ValueError(f"unknown shape parameters: {sorted(unknown)}")
    if params.get("pleat_power", 1.0) < 1.0:
        raise ValueError(
            "pleat_power must be at least 1, so that the slope at the inner radius is finite"
        )


def height(params, r, phi, r_in=R_IN, r_out=R_OUT, spread_deg=SPREAD_DEG):
    """Mid-surface height h and its derivatives dh/dr and dh/dphi, in metres, at r (m) and phi (rad)."""
    check_params(params)
    half = math.radians(spread_deg) / 2
    r, phi = np.broadcast_arrays(np.asarray(r, float), np.asarray(phi, float))
    rho, psi = (r - r_in) / (r_out - r_in), phi / half
    h, h_rho, h_psi = np.zeros_like(rho), np.zeros_like(rho), np.zeros_like(rho)
    for key in MODE_KEYS:
        amp = params.get(key, 0.0) * 1e-3
        if amp == 0.0:
            continue
        (rad, d_rad), (ang, d_ang) = RADIAL[key[:2]], ANGULAR[key[3:]]
        h += amp * rad(rho) * ang(psi)
        h_rho += amp * d_rad(rho) * ang(psi)
        h_psi += amp * rad(rho) * d_ang(psi)
    pleat = {**PLEAT_DEFAULTS, **{k: v for k, v in params.items() if k in PLEAT_DEFAULTS}}
    amp = pleat["pleat_mm"] * 1e-3
    if amp != 0.0:
        k, power = math.pi * pleat["pleat_count"], pleat["pleat_power"]
        arg = k * psi + math.radians(pleat["pleat_phase_deg"])
        q = np.clip(rho, 0.0, None)
        skew = pleat["pleat_skew"]
        wave = np.cos(arg) - 0.5 * skew * np.sin(2 * arg)
        d_wave = -np.sin(arg) - skew * np.cos(2 * arg)
        h += amp * q**power * wave
        h_rho += amp * power * q ** (power - 1) * wave
        h_psi += amp * q**power * k * d_wave
    return h, h_rho / (r_out - r_in), h_psi / half


def surface(params, r, phi, **outline):
    """Mid-surface points, the two tangents and the unit normal (towards +z), each shaped (..., 3)."""
    h, h_r, h_phi = height(params, r, phi, **outline)
    r, phi = np.broadcast_arrays(np.asarray(r, float), np.asarray(phi, float))
    c, s = np.cos(phi), np.sin(phi)
    point = np.stack([r * c, r * s, h], -1)
    t_r = np.stack([c, s, h_r], -1)
    t_phi = np.stack([-r * s, r * c, h_phi], -1)
    normal = np.cross(t_r, t_phi)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    return point, t_r, t_phi, normal


def skin_quads(params, thick, n_r, n_phi, **outline):
    """Four-cornered patches covering the whole skin of the solid: both faces and the four edge strips."""
    half = math.radians(outline["spread_deg"]) / 2
    r = np.linspace(outline["r_in"], outline["r_out"], n_r)[:, None]
    phi = np.linspace(-half, half, n_phi)[None, :]
    point, _, _, normal = surface(params, r, phi, **outline)
    top, bottom = point + normal * thick / 2, point - normal * thick / 2
    quads = []
    for g in (top, bottom):
        quads.append(
            np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -2).reshape(-1, 4, 3)
        )
    for a, b in (
        (top[0], bottom[0]),
        (top[-1], bottom[-1]),
        (top[:, 0], bottom[:, 0]),
        (top[:, -1], bottom[:, -1]),
    ):
        quads.append(np.stack([a[:-1], a[1:], b[1:], b[:-1]], -2))
    return np.concatenate(quads)


def projected_area(quads, axis):
    """Area of the solid's shadow along a coordinate axis: the union of its skin patches' shadows."""
    keep = [i for i in range(3) if i != axis]
    hulls = shapely.convex_hull(shapely.multipoints(quads[:, :, keep]))
    hulls = hulls[shapely.area(hulls) > 1e-14]
    return float(shapely.area(shapely.union_all(hulls, grid_size=1e-7)))


def shape_report(
    params, r_in=R_IN, r_out=R_OUT, spread_deg=SPREAD_DEG, thick=THICK, n_r=401, n_phi=1601
):
    """Numbers that describe a shape before it is meshed. Lengths in mm, areas in cm2, mass in grams."""
    outline = {"r_in": r_in, "r_out": r_out, "spread_deg": spread_deg}
    half = math.radians(spread_deg) / 2
    r = np.linspace(r_in, r_out, n_r)[:, None]
    phi = np.linspace(-half, half, n_phi)[None, :]
    point, t_r, t_phi, normal = surface(params, r, phi, **outline)
    _, h_r, h_phi = height(params, r, phi, **outline)
    slope = np.sqrt(h_r**2 + (h_phi / r) ** 2)
    d_area = np.sqrt(1 + slope**2) * r
    area = np.trapezoid(np.trapezoid(d_area, phi[0], axis=1), r[:, 0])
    d_r, d_phi = r[1, 0] - r[0, 0], phi[0, 1] - phi[0, 0]
    t_rr, t_rphi = np.gradient(t_r, d_r, axis=0), np.gradient(t_r, d_phi, axis=1)
    t_phiphi = np.gradient(t_phi, d_phi, axis=1)
    e, f, g = (t_r * t_r).sum(-1), (t_r * t_phi).sum(-1), (t_phi * t_phi).sum(-1)
    ll, mm, nn = (t_rr * normal).sum(-1), (t_rphi * normal).sum(-1), (t_phiphi * normal).sum(-1)
    det = e * g - f**2
    mean_curv = (e * nn - 2 * f * mm + g * ll) / (2 * det)
    gauss_curv = (ll * nn - mm**2) / det
    k_max = (np.abs(mean_curv) + np.sqrt(np.clip(mean_curv**2 - gauss_curv, 0, None))).max()
    bend_radius = math.inf if k_max < 1e-9 else 1 / k_max
    solid_points = np.concatenate(
        [(point + normal * w).reshape(-1, 3) for w in (-thick / 2, thick / 2)]
    )
    quads = skin_quads(params, thick, 101, 481, **outline)
    max_slope = float(slope.max())
    z_error = 1 - 1 / math.sqrt(1 + max_slope**2)
    return {
        "surface_area_cm2": float(area) * 1e4,
        "outline_area_cm2": 0.5 * (r_out**2 - r_in**2) * 2 * half * 1e4,
        "area_seen_along_swing_z_cm2": projected_area(quads, 2) * 1e4,
        "area_seen_from_front_x_cm2": projected_area(quads, 0) * 1e4,
        "max_slope": max_slope,
        "max_slope_deg": math.degrees(math.atan(max_slope)),
        "z_thickness_error": z_error,
        "z_thickness_flag": bool(z_error > Z_THICKNESS_ERROR_LIMIT),
        "tightest_bend_radius_mm": bend_radius * 1e3,
        "bend_flag": bool(bend_radius < thick),
        "bounding_box_mm": [
            [float(v) * 1e3 for v in solid_points.min(0)],
            [float(v) * 1e3 for v in solid_points.max(0)],
        ],
        "height_range_mm": [float(point[..., 2].min()) * 1e3, float(point[..., 2].max()) * 1e3],
        "volume_cm3": float(area) * thick * 1e6,
        "mass_pla_g": float(area) * thick * PLA_DENSITY * 1e3,
        "thickness_mm": thick * 1e3,
    }


def foot_point(params, nodes, **outline):
    """The nearest point of the mid-surface to each node (kept inside the outline), with its r and phi."""
    half = math.radians(outline["spread_deg"]) / 2
    r = np.hypot(nodes[:, 0], nodes[:, 1])
    phi = np.arctan2(nodes[:, 1], nodes[:, 0])
    for _ in range(12):
        r, phi = np.clip(r, outline["r_in"], outline["r_out"]), np.clip(phi, -half, half)
        point, t_r, t_phi, _ = surface(params, r, phi, **outline)
        gap = nodes - point
        a, b, c = (t_r * t_r).sum(-1), (t_r * t_phi).sum(-1), (t_phi * t_phi).sum(-1)
        p, q = (gap * t_r).sum(-1), (gap * t_phi).sum(-1)
        det = a * c - b**2
        r = r + (c * p - b * q) / det
        phi = phi + (a * q - b * p) / det
    r, phi = np.clip(r, outline["r_in"], outline["r_out"]), np.clip(phi, -half, half)
    return surface(params, r, phi, **outline)[0], r, phi


def enclosed_volume(params, corners, **outline):
    """Volume inside a closed skin of triangles around the mid-surface (corners shaped (n, 3, 3)).
    A triangle's outward side is away from the mid-surface, or for the edge faces away from its middle.
    """
    half = math.radians(outline["spread_deg"]) / 2
    r_mid = (outline["r_in"] + outline["r_out"]) / 2
    centre = corners.mean(1)
    area_vec = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]) / 2
    foot, r, phi = foot_point(params, centre, **outline)
    inward = surface(
        params, r_mid + 0.99 * (r - r_mid), 0.99 * np.clip(phi, -half, half), **outline
    )[0]
    outward = np.sign((((centre - foot) + (foot - inward)) * area_vec).sum(-1))
    return float((outward * (centre * area_vec).sum(-1)).sum() / 3)


def add_solid(occ, params, thick, n_r, n_phi, **outline):
    """Loft closed cross-sections taken at constant r. Each section's top and bottom curves pass through
    mid-surface points moved half a thickness along the surface normal."""
    half = math.radians(outline["spread_deg"]) / 2
    phis = np.linspace(-half, half, n_phi)
    wires = []
    for r in np.linspace(outline["r_in"], outline["r_out"], n_r):
        point, _, _, normal = surface(params, r, phis, **outline)
        top = [occ.addPoint(*p) for p in point + normal * thick / 2]
        bottom = [occ.addPoint(*p) for p in point - normal * thick / 2]
        curves = [
            occ.addSpline(top),
            occ.addLine(top[-1], bottom[-1]),
            occ.addSpline(bottom[::-1]),
            occ.addLine(bottom[0], top[0]),
        ]
        wires.append(occ.addWire(curves))
    faces = [t for d, t in occ.addThruSections(wires, makeSolid=False, makeRuled=False) if d == 2]
    occ.synchronize()
    # The loft leaves the inner and outer ends open, because a section at constant r is not flat and
    # OpenCASCADE only caps flat ends. Each end is closed with a patch stretched between its own four
    # edges (two long curves, two straight lines along the surface normal), which is a ruled strip.
    seen = {}
    for face in faces:
        for _, curve in gmsh.model.getBoundary([(2, face)], oriented=False):
            seen[curve] = seen.get(curve, 0) + 1
    free = [c for c, n in seen.items() if n == 1]
    if len(free) != 8:
        raise RuntimeError(
            f"the loft has {len(free)} free edges; expected eight (four at each end)"
        )
    r_mid = (outline["r_in"] + outline["r_out"]) / 2
    for end in (True, False):
        at_end = [c for c in free if (math.hypot(*occ.getCenterOfMass(1, c)[:2]) < r_mid) == end]
        faces.append(occ.addBSplineFilling(occ.addWire(at_end), type="Stretch"))
    solid = [(3, occ.addVolume([occ.addSurfaceLoop(faces, sewing=True)]))]
    occ.synchronize()
    return solid


def build_mesh(
    params,
    out,
    wall=0.002,
    thick=THICK,
    r_in=R_IN,
    r_out=R_OUT,
    spread_deg=SPREAD_DEG,
    threads=4,
    n_r=41,
    n_phi=None,
):
    """Mesh the air around the solid inside the far-field sphere and write an SU2 file. Returns numbers
    about the geometry as built and the mesh."""
    outline = {"r_in": r_in, "r_out": r_out, "spread_deg": spread_deg}
    check_params(params)
    count = params.get("pleat_count", 12.0) if params.get("pleat_mm", 0.0) else 0.0
    if n_phi is None:
        n_phi = max(121, int(16 * count) + 1)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    solid = add_solid(occ, params, thick, n_r, n_phi, **outline)
    solid_volume = occ.getMass(3, solid[0][1])
    areas = sorted(occ.getMass(2, t) for _, t in gmsh.model.getBoundary(solid, oriented=False))
    sphere = occ.addSphere(r_out / 2, 0, 0, R_FAR)
    occ.cut([(3, sphere)], solid)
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
    # The flat-blade recipe samples 60 points each way on every face; one face here is a whole fan.
    f.setNumber(dist, "Sampling", 500)
    fields = []
    for size_min, d_min, d_max in ((wall, 0.005, 0.6), (4 * wall, 0.06, 0.8)):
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
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.option.setNumber("General.NumThreads", threads)
    gmsh.model.mesh.generate(3)
    gmsh.write(out)

    by_area = sorted(wall_faces, key=lambda t: occ.getMass(2, t))
    face_nodes = np.concatenate(
        [
            gmsh.model.mesh.getNodes(2, t, includeBoundary=True)[1].reshape(-1, 3)
            for t in by_area[-2:]
        ]
    )
    all_wall = np.concatenate(
        [gmsh.model.mesh.getNodes(2, t, includeBoundary=True)[1].reshape(-1, 3) for t in wall_faces]
    )
    face_dev = np.abs(
        np.linalg.norm(face_nodes - foot_point(params, face_nodes, **outline)[0], axis=1)
        - thick / 2
    )
    tags, coords, _ = gmsh.model.mesh.getNodes()
    xyz = np.zeros((int(tags.max()) + 1, 3))
    xyz[tags.astype(np.int64)] = coords.reshape(-1, 3)
    tri = np.concatenate([gmsh.model.mesh.getElementsByType(2, t)[1] for t in wall_faces]).astype(
        np.int64
    )
    skin_volume = enclosed_volume(params, xyz[tri.reshape(-1, 3)], **outline)
    n_wall_tri = sum(len(gmsh.model.mesh.getElementsByType(2, t)[0]) for t in wall_faces)
    tets = gmsh.model.mesh.getElementsByType(4)[0]
    quality = np.asarray(gmsh.model.mesh.getElementQualities(list(tets), "minSICN"))
    stats = {
        "out": out,
        "wall_mm": wall * 1e3,
        "cells": len(tets),
        "nodes": len(gmsh.model.mesh.getNodes()[0]),
        "wall_triangles": n_wall_tri,
        "wall_faces": len(wall_faces),
        "quality_worst": float(quality.min()),
        "quality_p1": float(np.percentile(quality, 1)),
        "quality_median": float(np.median(quality)),
        "solid_volume_cm3": solid_volume * 1e6,
        "skin_volume_cm3": skin_volume * 1e6,
        "face_area_cm2": float(np.mean(areas[-2:])) * 1e4,
        "thickness_error_max_um": float(face_dev.max()) * 1e6,
        "wall_bounding_box_mm": [
            [float(v) * 1e3 for v in all_wall.min(0)],
            [float(v) * 1e3 for v in all_wall.max(0)],
        ],
        "sections": [n_r, n_phi],
    }
    gmsh.finalize()
    return stats


def tet_quality(su2_path):
    """Worst, 1st-percentile and median cell quality of any SU2 mesh of tetrahedra, with Gmsh's measure
    (minSICN: 1 for a regular tetrahedron, 0 for a flat one), so that meshes made elsewhere can be compared.
    """
    with open(su2_path) as fh:
        lines = fh.read().split("\n")
    at = {
        ln.split("=")[0].strip(): i
        for i, ln in enumerate(lines)
        if ln.startswith(("NELEM", "NPOIN"))
    }
    n_el, n_pt = int(lines[at["NELEM"]].split("=")[1]), int(
        lines[at["NPOIN"]].split("=")[1].split()[0]
    )
    elems = np.array(
        [ln.split()[:5] for ln in lines[at["NELEM"] + 1 : at["NELEM"] + 1 + n_el]], dtype=np.int64
    )
    if not (elems[:, 0] == 10).all():
        raise ValueError("not all cells are tetrahedra")
    pts = np.array(
        [ln.split()[:3] for ln in lines[at["NPOIN"] + 1 : at["NPOIN"] + 1 + n_pt]], dtype=float
    )
    p = pts[elems[:, 1:]]
    edges = np.stack([p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]], -1)
    regular = np.array(
        [[1, 0.5, 0.5], [0, math.sqrt(3) / 2, math.sqrt(3) / 6], [0, 0, math.sqrt(2 / 3)]]
    )
    jac = edges @ np.linalg.inv(regular)
    det = np.linalg.det(jac)
    inv_norm = np.linalg.norm(np.linalg.inv(jac), axis=(1, 2))
    sicn = np.sign(det) * 3 / (np.linalg.norm(jac, axis=(1, 2)) * inv_norm)
    sicn = sicn * np.sign(np.median(sicn))
    return {
        "cells": n_el,
        "quality_worst": float(sicn.min()),
        "quality_p1": float(np.percentile(sicn, 1)),
        "quality_median": float(np.median(sicn)),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--name", help="a shape of shape_set.py")
    ap.add_argument("--params", help="a JSON dictionary of mode amplitudes in mm")
    ap.add_argument("--out", help="the SU2 mesh to write")
    ap.add_argument("--wall", type=float, default=0.002, help="cell size at the fan's surface, m")
    ap.add_argument("--thick", type=float, default=THICK)
    ap.add_argument("--r-in", type=float, default=R_IN)
    ap.add_argument("--r-out", type=float, default=R_OUT)
    ap.add_argument("--spread-deg", type=float, default=SPREAD_DEG)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--quality-of", help="print the cell quality of an existing SU2 mesh and stop")
    a = ap.parse_args(argv)
    if a.quality_of:
        print(json.dumps(tet_quality(a.quality_of), indent=1))
        return 0
    params = SHAPES[a.name]["params"] if a.name else json.loads(a.params or "{}")
    outline = {"r_in": a.r_in, "r_out": a.r_out, "spread_deg": a.spread_deg}
    report = shape_report(params, thick=a.thick, **outline)
    print(json.dumps({"params": params, "shape": report}, indent=1))
    if report["z_thickness_flag"]:
        print(
            f"NOTE: largest slope {report['max_slope_deg']:.1f} degrees; a thickness measured along z would"
            f" be {report['z_thickness_error'] * 100:.0f} % thin there. The solid is built along the normal."
        )
    if report["bend_flag"]:
        print(
            f"WARNING: tightest bend radius {report['tightest_bend_radius_mm']:.2f} mm is under the"
            " thickness; the two faces may cross. Check the mesh's thickness error."
        )
    if a.report_only or not a.out:
        return 0
    stats = build_mesh(params, a.out, wall=a.wall, thick=a.thick, threads=a.threads, **outline)
    print(json.dumps({"mesh": stats}, indent=1))
    with open(a.out + ".json", "w") as fh:
        json.dump(
            {"params": params, "outline": outline, "shape": report, "mesh": stats}, fh, indent=1
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
