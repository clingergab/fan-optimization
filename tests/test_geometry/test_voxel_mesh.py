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


# --- Added by the kept-code work, 2026-12-19 (plan section 2.8). Expected values are hand arithmetic or
# closed forms, stated above each test; none was taken from the code's output. ---

# A 2 × 2 × 2 box with twelve outward triangles; vertex index = 4·ix + 2·iy + iz.
_CUBE_V = np.array([[x, y, z] for x in (0.0, 2.0) for y in (0.0, 2.0) for z in (0.0, 2.0)])
_CUBE_F = np.array(
    [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
     [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]
)  # fmt: skip


# Hand count: 2 pitches of margin put the first sample at 0 − 2·0.5 = −1; samples every 0.5 from −1 to
# (1, 2, 3) + 1 are 3/0.5 + 1 = 7, 4/0.5 + 1 = 9 and 5/0.5 + 1 = 11.
def test_grid_for_points_origin_and_shape():
    grid = grid_for_points(np.array([[0.0, 0.0, 0.0], [1.0, 2.0, 3.0]]), 0.5, pad_voxels=2)
    assert (grid.lo.tolist(), grid.shape, grid.pitch) == ([-1.0, -1.0, -1.0], (7, 9, 11), 0.5)


# The class's own definition, lo + i·pitch: −1 + (1, 2, 4)·0.5 = (−0.5, 0, 1).
def test_grid_points_are_origin_plus_index_times_pitch():
    grid = VoxelGrid(lo=np.full(3, -1.0), pitch=0.5, shape=(7, 9, 11))
    assert grid.points(np.array([[1, 2, 4]])).tolist() == [[-0.5, 0.0, 1.0]]


# The stated encoding, 1 + round(ρ·254): 0 → 1, 0.5 → 1 + 127 = 128, 1 → 255. Known quantisation
# (4_geometry_print.md §3.5): 0.499·254 = 126.746 rounds to 127, so 0.499 shares the code of 0.5.
@pytest.mark.parametrize(("rho", "code"), [(0.0, 1), (0.5, 128), (1.0, 255), (0.499, 128)])
def test_density_code_is_one_plus_round_of_rho_times_254(rho, code):
    nodes = np.array([[0, 0, 0], [4, 0, 0], [0, 4, 0], [0, 0, 4]], dtype=float)
    grid = VoxelGrid(lo=np.zeros(3), pitch=1.0, shape=(5, 5, 5))
    out = rasterize_tets(nodes, np.array([[0, 1, 2, 3]]), np.array([rho]), grid)
    assert out[1, 1, 1] == code  # (1, 1, 1) is inside the tetrahedron: 1 + 1 + 1 < 4


# A layer with no solid has no thin area: 0. Its 0.3 mm-wall neighbours are all thin (1), as the
# existing sub-nozzle test establishes.
def test_thin_fraction_of_an_empty_layer_is_zero():
    s = np.zeros((40, 40, 3), dtype=bool)
    s[5:35, 10:13, 0] = True
    s[5:35, 10:13, 2] = True
    assert layer_thin_fraction(s, 1e-4, 4e-4).tolist() == [1.0, 0.0, 1.0]


def _blurred_box_and_stray_voxel():
    """A 7 × 20 × 20 voxel box (x samples 5…11) and one stray voxel alone in the x-slab 16…32."""
    s = np.zeros((40, 30, 30), dtype=bool)
    s[5:12, 5:25, 5:25] = True
    s[26, 15, 15] = True
    grid = VoxelGrid(lo=np.zeros(3), pitch=1.0, shape=s.shape)
    return solid_surface_mesh(s, grid, slab=16, smooth_sigma_vox=0.6)


# Gaussian σ = 0.6: centre weight 1 / (1 + 2·e^(−1/0.72) + 2·e^(−4/0.72)) = 0.664, so a lone voxel
# blurs to 0.664³ = 0.29 < 0.5 and leaves no surface. A flat face blurs to 0.5 ± 0.332 on the two
# samples either side of it, so the box's faces stay half a pitch outside its end samples: 4.5 and 11.5.
def test_blurred_single_voxel_slab_is_skipped():
    v, _f = _blurred_box_and_stray_voxel()
    assert (v[:, 0].min(), v[:, 0].max()) == pytest.approx((4.5, 11.5), abs=1e-3)


# Volume 7·20·20 = 2800. The blur rounds the 4·(7 + 20 + 20) = 188 voxels of edge by about 0.34 voxel²
# each (hand estimate from the blurred corner values 0.69, 0.14, 0.03): about 2.3 %, hence 3 %.
def test_blurred_box_keeps_its_volume_beside_a_skipped_slab():
    v, f = _blurred_box_and_stray_voxel()
    assert mesh_volume(v, f) == pytest.approx(2800.0, rel=0.03)


def _box_on_sample_planes():
    """A 20 × 10 × 2.5 mm box with every face on a sample plane of a 0.1 mm grid, rasterized and meshed."""
    nodes, tets = _box_tets(np.zeros(3), np.array([20.0, 10.0, 2.5]) * MM, (4, 2, 1))
    grid = grid_for_points(nodes, 0.1 * MM)
    solid = rasterize_tets(nodes, tets, np.ones(len(tets)), grid) >= 128
    return solid_surface_mesh(solid, grid)


# Known limitation (4_geometry_print.md §3.5): samples on a face count as inside, and the 0.5 surface
# of a 0/1 field lies half a pitch beyond the last inside sample, so each dimension gains one pitch.
def test_face_on_a_sample_plane_gains_one_voxel_known_limitation():
    v, _f = _box_on_sample_planes()
    assert np.ptp(v, axis=0) == pytest.approx(np.array([20.1, 10.1, 2.6]) * MM, abs=1e-3 * MM)


# By hand, for sides a, b, c and pitch p: abc + (ab + bc + ca)·p (half-pitch face slabs)
# + 4(a + b + c)·p²/8 (edge prisms) + 8·p³/48 (corner tetrahedra) = 500 + 27.5 + 0.1625 + 0.0002
# = 527.6627 mm³, 1.0553 of the true 500.
def test_box_on_sample_planes_encloses_the_one_voxel_larger_volume():
    v, f = _box_on_sample_planes()
    assert mesh_volume(v, f) == pytest.approx(527.6627 * MM**3, rel=1e-4)


# 2³ = 8, from twelve hand-wound outward triangles.
def test_mesh_volume_of_a_two_unit_cube():
    assert mesh_volume(_CUBE_V, _CUBE_F) == pytest.approx(8.0)
