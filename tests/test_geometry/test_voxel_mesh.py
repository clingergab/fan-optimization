"""Tests for the voxel rebuild and surface-mesh core (fanopt.geometry.voxel_mesh)."""

from __future__ import annotations

import importlib.util
import itertools

import numpy as np
import pytest

for _dep in ("skimage", "manifold3d"):
    if importlib.util.find_spec(_dep) is None:  # pragma: no cover - env-dependent
        pytest.skip(f"{_dep} not installed", allow_module_level=True)

import manifold3d  # noqa: E402

from fanopt.geometry.voxel_mesh import (  # noqa: E402
    VoxelGrid,
    boundary_shell,
    drop_sliver_shells,
    grid_for_points,
    keep_largest_component,
    layer_thin_fraction,
    merge_vertices,
    mesh_volume,
    rasterize_tets,
    simplify_manifold,
    solid_surface_mesh,
)

MM = 1e-3
# A box "blade" in the CAD frame: radial x, chord y (side walls at ±10 mm), pin axis z through the origin.
BOX_LO = np.array([-5.0, -10.0, -2.0]) * MM
BOX_HI = np.array([50.0, 10.0, 2.0]) * MM


def _box_tets(lo, hi, cells):
    """Structured box split into Kuhn tetrahedra (6 per cell)."""
    axes = [np.linspace(lo[d], hi[d], cells[d] + 1) for d in range(3)]
    nodes = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
    shape = [c + 1 for c in cells]

    def nid(i, j, k):
        return (i * shape[1] + j) * shape[2] + k

    tets = []
    for i, j, k in itertools.product(*[range(c) for c in cells]):
        for perm in itertools.permutations(range(3)):
            corner = [i, j, k]
            path = [nid(*corner)]
            for axis in perm:
                corner[axis] += 1
                path.append(nid(*corner))
            tets.append(path)
    return nodes, np.array(tets)


def test_rasterize_marks_exactly_the_samples_inside_the_box():
    nodes, tets = _box_tets(BOX_LO, BOX_HI, (11, 4, 2))
    grid = grid_for_points(nodes, 0.5 * MM)
    code = rasterize_tets(nodes, tets, np.ones(len(tets)), grid)
    pts = grid.points(np.argwhere(np.ones(grid.shape, dtype=bool)))
    eps = 1e-9
    inside = np.all((pts >= BOX_LO - eps) & (pts <= BOX_HI + eps), axis=1).reshape(grid.shape)
    assert np.array_equal(code > 0, inside)


def test_rasterize_leaves_outside_empty():
    nodes, tets = _box_tets(BOX_LO, BOX_HI, (11, 4, 2))
    grid = grid_for_points(nodes, 0.5 * MM, pad_voxels=3)
    code = rasterize_tets(nodes, tets, np.ones(len(tets)), grid)
    assert code[:2].max() == 0 and code[:, :, :2].max() == 0  # padding stays outside every tet


def test_rasterize_encodes_per_tet_density():
    nodes, tets = _box_tets(BOX_LO, BOX_HI, (11, 4, 2))
    centroids = nodes[tets].mean(axis=1)
    rho = np.where(centroids[:, 0] < 20 * MM, 1.0, 0.2)
    grid = grid_for_points(nodes, 0.5 * MM)
    code = rasterize_tets(nodes, tets, rho, grid)
    solid_x = grid.points(np.argwhere(code >= 128))[:, 0]
    assert solid_x.max() <= 20 * MM + grid.pitch  # only the ρ=1 half reaches the solid code


def test_rasterize_small_batches_match_one_batch():
    nodes, tets = _box_tets(BOX_LO, BOX_HI, (11, 4, 2))
    grid = grid_for_points(nodes, 0.5 * MM)
    a = rasterize_tets(nodes, tets, np.ones(len(tets)), grid)
    b = rasterize_tets(nodes, tets, np.ones(len(tets)), grid, max_batch_points=500)
    assert np.array_equal(a > 0, b > 0)


def test_boundary_shell_has_the_requested_depth():
    dom = np.zeros((30, 30, 30), dtype=bool)
    dom[5:25, 5:25, 5:25] = True
    shell = boundary_shell(dom, 1.0, 3.0, slab=7)  # small slab exercises the halo stitching
    assert shell.sum() == 20**3 - 14**3


def test_keep_largest_component_drops_specks():
    s = np.zeros((10, 10, 10), dtype=bool)
    s[1:6, 1:6, 1:6] = True
    s[8, 8, 8] = True
    kept, removed = keep_largest_component(s)
    assert removed == 1 and kept.sum() == 125


def test_keep_largest_component_single_body_unchanged():
    s = np.zeros((5, 5, 5), dtype=bool)
    s[1:4, 1:4, 1:4] = True
    kept, removed = keep_largest_component(s)
    assert removed == 0 and np.array_equal(kept, s)


def _cube_solid(n=30, lo=5, hi=25):
    s = np.zeros((n, n, n), dtype=bool)
    s[lo:hi, lo:hi, lo:hi] = True
    return s, VoxelGrid(lo=np.zeros(3), pitch=1.0, shape=(n, n, n))


def _edge_use(faces):
    e = np.sort(np.vstack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
    _u, c = np.unique(e, axis=0, return_counts=True)
    return set(c.tolist())


def test_surface_mesh_is_closed_across_slab_seams():
    s, g = _cube_solid()
    _v, f = solid_surface_mesh(s, g, slab=7)
    assert _edge_use(f) == {2}


def test_surface_mesh_volume_matches_the_solid():
    s, g = _cube_solid()
    v, f = solid_surface_mesh(s, g, slab=7)
    assert mesh_volume(v, f) == pytest.approx(20.0**3, rel=0.03)


def test_surface_mesh_smoothing_stays_closed():
    s, g = _cube_solid()
    _v, f = solid_surface_mesh(s, g, slab=7, smooth_sigma_vox=0.6)
    assert _edge_use(f) == {2}


def test_surface_mesh_rejects_empty_solid():
    s, g = _cube_solid(lo=0, hi=0)
    with pytest.raises(ValueError):
        solid_surface_mesh(s, g)


def test_merge_vertices_welds_duplicates():
    v = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 0, 0]], dtype=float)
    uv, f = merge_vertices(v, np.array([[0, 1, 2], [0, 3, 2]]))
    assert len(uv) == 3 and np.array_equal(uv[f[0]], uv[f[1]])


def test_merge_vertices_drops_collapsed_faces():
    v = np.array([[0, 0, 0], [1, 0, 0], [1, 0, 0]], dtype=float)
    _uv, f = merge_vertices(v, np.array([[0, 1, 2]]))
    assert len(f) == 0


def test_mesh_volume_of_unit_tet():
    v = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
    f = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]])
    assert mesh_volume(v, f) == pytest.approx(1.0 / 6.0)


def test_thin_fraction_flags_a_sub_nozzle_wall():
    s = np.zeros((40, 40, 3), dtype=bool)
    s[5:35, 10:13, :] = True  # 3 px = 0.3 mm wall at 0.1 mm pitch
    assert layer_thin_fraction(s, 1e-4, 4e-4).min() == pytest.approx(1.0)


def test_thin_fraction_passes_a_thick_wall():
    s = np.zeros((40, 40, 3), dtype=bool)
    s[5:35, 10:20, :] = True  # 1.0 mm wall
    assert layer_thin_fraction(s, 1e-4, 4e-4).max() == pytest.approx(0.0)


def test_simplify_manifold_orients_outward_and_keeps_volume():
    s, g = _cube_solid()
    v, f = solid_surface_mesh(s, g)
    sv, sf = simplify_manifold(v, f[:, ::-1], 0.01)  # feed it inside-out
    t = sv[sf]
    signed = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0
    assert signed == pytest.approx(mesh_volume(v, f), rel=1e-3)


def test_simplify_manifold_rejects_an_open_mesh():
    v = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
    with pytest.raises(ValueError):
        simplify_manifold(v, np.array([[0, 2, 1], [0, 1, 3]]), 0.01)


def _shells():
    """A 10 mm cube with a sealed 4 mm void inside, plus a separate 0.01 mm sliver tetrahedron."""
    outer = manifold3d.Manifold.cube((10 * MM,) * 3, center=True)
    void = manifold3d.Manifold.cube((4 * MM,) * 3, center=True)
    m = (outer - void).to_mesh()
    v = np.asarray(m.vert_properties, dtype=float)[:, :3]
    f = np.asarray(m.tri_verts, dtype=np.int64)
    tv = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float) * 0.01 * MM + 20 * MM
    tf = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]]) + len(v)
    return np.vstack([v, tv]), np.vstack([f, tf])


def test_drop_sliver_shells_removes_the_speck():
    v, f = drop_sliver_shells(*_shells())
    assert v.max() < 6 * MM


def test_drop_sliver_shells_keeps_the_sealed_void():
    v, f = drop_sliver_shells(*_shells())
    assert mesh_volume(v, f) == pytest.approx((10 * MM) ** 3 - (4 * MM) ** 3, rel=1e-9)


def test_drop_sliver_shells_reindexes_faces():
    v, f = drop_sliver_shells(*_shells())
    assert f.max() == len(v) - 1 and _edge_use(f) == {2}


# --- New known-answer tests (ADR-0013 step 1). Expected values and tolerances:
# docs/research/v1_code_vetting_2026-12-18/4_geometry_print.md §3.5. ---

_PLATE_M = np.array([12.3, 8.17, 2.5]) * MM
# Faces off the grid planes: a face lying on a sample plane gains one voxel (boundary samples count).
_PLATE_LO_M = np.array([0.037, 0.037, 0.037]) * MM


@pytest.fixture(scope="module")
def rebuilt_plate():
    """A 2.5 mm plate through the build's own chain: 0.1 mm voxels, σ = 0.6 voxel, 30 µm simplify."""
    nodes, tets = _box_tets(_PLATE_LO_M, _PLATE_LO_M + _PLATE_M, (6, 4, 2))
    grid = VoxelGrid(lo=np.full(3, -0.3 * MM), pitch=0.1 * MM, shape=(135, 95, 34))
    solid = rasterize_tets(nodes, tets, np.ones(len(tets)), grid) >= 128
    v, f = solid_surface_mesh(solid, grid, smooth_sigma_vox=0.6)
    return simplify_manifold(v, f, 3.0e-5)


def test_rebuilt_plate_keeps_its_wall_to_one_voxel(rebuilt_plate):
    v, f = rebuilt_plate
    part = manifold3d.Manifold(
        manifold3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32))
    )
    half = _PLATE_M[:2] / 2.0
    centre = _PLATE_LO_M + _PLATE_M / 2.0
    core = manifold3d.Manifold.cube((half[0], half[1], 1.0), center=True).translate(tuple(centre))
    assert (part ^ core).volume() / (half[0] * half[1]) == pytest.approx(2.5 * MM, abs=0.1 * MM)


def test_rebuilt_plate_keeps_its_volume(rebuilt_plate):
    assert mesh_volume(*rebuilt_plate) == pytest.approx(np.prod(_PLATE_M), rel=0.012)


def test_boundary_shell_of_half_a_millimetre_is_five_voxels_per_side():
    dom = np.zeros((60, 60, 60), dtype=bool)
    dom[5:55, 5:55, 5:55] = True
    assert boundary_shell(dom, 0.1 * MM, 0.5 * MM)[30, 30, :].sum() == 2 * 5


def test_thin_fraction_flags_a_wall_exactly_at_the_limit():
    s = np.zeros((40, 40, 3), dtype=bool)
    s[5:35, 10:14, :] = True  # 4 px = 0.4 mm wall at 0.1 mm pitch
    assert layer_thin_fraction(s, 1e-4, 4e-4).min() == pytest.approx(1.0)


def test_thin_fraction_passes_a_wall_one_voxel_over_the_limit():
    s = np.zeros((40, 40, 3), dtype=bool)
    s[5:35, 10:15, :] = True  # 5 px = 0.5 mm wall
    assert layer_thin_fraction(s, 1e-4, 4e-4).max() == pytest.approx(0.0)
