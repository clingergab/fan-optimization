"""Voxel rebuild of a tet mesh with per-tet density, and the surface-mesh core that follows it.

A per-tet density is rasterized exactly on the tet mesh (:func:`rasterize_tets`), so the domain boundary
is the mesh's own boundary. A boolean voxel solid becomes a closed surface by marching cubes
(:func:`solid_surface_mesh`), which is then simplified without losing manifoldness
(:func:`simplify_manifold`) and cleared of debris (:func:`drop_sliver_shells`).
numpy + scipy + scikit-image (marching cubes) + manifold3d (manifold-safe simplify).
"""

from __future__ import annotations

from dataclasses import dataclass

import manifold3d
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes

__all__ = [
    "VoxelGrid",
    "grid_for_points",
    "rasterize_tets",
    "boundary_shell",
    "keep_largest_component",
    "solid_surface_mesh",
    "merge_vertices",
    "mesh_volume",
    "layer_thin_fraction",
    "simplify_manifold",
    "drop_sliver_shells",
]

_CODE_SCALE = 254.0  # uint8 code: 0 = outside the domain, 1 + round(ρ·254) inside


@dataclass(frozen=True)
class VoxelGrid:
    """Regular grid of sample points ``lo + i·pitch`` (print frame, metres)."""

    lo: np.ndarray
    pitch: float
    shape: tuple[int, int, int]

    def points(self, idx: np.ndarray) -> np.ndarray:
        return self.lo + np.asarray(idx, dtype=float) * self.pitch


def grid_for_points(points: np.ndarray, pitch_m: float, pad_voxels: int = 2) -> VoxelGrid:
    """Grid covering ``points`` with ``pad_voxels`` of empty margin on every side (closes the surface)."""
    p = np.asarray(points, dtype=float)
    lo = p.min(axis=0) - pad_voxels * pitch_m
    hi = p.max(axis=0) + pad_voxels * pitch_m
    nx, ny, nz = (int(v) for v in np.ceil((hi - lo) / pitch_m).astype(int) + 1)
    return VoxelGrid(lo=lo, pitch=float(pitch_m), shape=(nx, ny, nz))


def rasterize_tets(
    nodes: np.ndarray,
    tets: np.ndarray,
    density: np.ndarray,
    grid: VoxelGrid,
    max_batch_points: int = 8_000_000,
) -> np.ndarray:
    """Sample a per-tet density on ``grid``: uint8 code 0 outside every tet, ``1 + round(ρ·254)`` inside.

    Each grid point takes the density of the tet that contains it (barycentric test), so the domain
    boundary is the tet mesh's own boundary — no nearest-neighbour tolerance, no inflation.
    """
    nodes = np.asarray(nodes, dtype=float)
    tets = np.asarray(tets, dtype=np.int64)
    code = np.zeros(grid.shape, dtype=np.uint8)
    values = (
        1.0 + np.round(np.clip(np.asarray(density, dtype=float), 0.0, 1.0) * _CODE_SCALE)
    ).astype(np.uint8)
    p = nodes[tets]  # (n, 4, 3)
    lo_idx = np.ceil((p.min(axis=1) - grid.lo) / grid.pitch - 1e-9).astype(np.int64)
    hi_idx = np.floor((p.max(axis=1) - grid.lo) / grid.pitch + 1e-9).astype(np.int64)
    span = hi_idx - lo_idx + 1
    keep = np.all(span > 0, axis=1)
    order = np.nonzero(keep)[0]
    order = order[np.argsort(np.prod(span[order], axis=1), kind="stable")]
    edges = p[:, 1:, :] - p[:, :1, :]  # (n, 3, 3) rows = edge vectors
    shape = np.array(grid.shape)
    start = 0
    while start < len(order):
        end = min(start + 65536, len(order))
        while (
            end - start > 1
            and (end - start) * int(np.prod(span[order[start:end]].max(axis=0))) > max_batch_points
        ):
            end = start + (end - start) // 2
        sel = order[start:end]
        k = span[sel].max(axis=0)
        start = end
        off = np.stack(np.meshgrid(*[np.arange(v) for v in k], indexing="ij"), axis=-1).reshape(
            -1, 3
        )
        idx = lo_idx[sel][:, None, :] + off[None, :, :]  # (m, K, 3)
        valid = np.all(off[None, :, :] < span[sel][:, None, :], axis=2)
        valid &= np.all((idx >= 0) & (idx < shape), axis=2)
        pts = grid.lo + idx * grid.pitch
        inv = np.linalg.inv(np.transpose(edges[sel], (0, 2, 1)))  # columns = edges
        lam = np.einsum("mij,mkj->mki", inv, pts - p[sel][:, None, 0, :])
        inside = valid & np.all(lam >= -1e-9, axis=2) & (lam.sum(axis=2) <= 1.0 + 1e-9)
        hit = idx[inside]
        code[hit[:, 0], hit[:, 1], hit[:, 2]] = np.broadcast_to(values[sel][:, None], inside.shape)[
            inside
        ]
    return code


def boundary_shell(
    domain: np.ndarray, pitch_m: float, depth_m: float, slab: int = 256
) -> np.ndarray:
    """Domain voxels within ``depth_m`` of the domain's outer surface (x-slabs with a halo, exact EDT).

    A voxel centre sits ``edt − pitch/2`` from the surface it faces, so the cut is ``edt ≤ depth + pitch/2``.
    The halo exceeds the depth, so the false surface at each slab cut never reaches a kept voxel.
    """
    halo = int(np.ceil(depth_m / pitch_m)) + 2
    out = np.zeros_like(domain, dtype=bool)
    nx = domain.shape[0]
    for s in range(0, nx, slab):
        a, b = max(s - halo, 0), min(s + slab + halo, nx)
        block = np.pad(domain[a:b], 1, constant_values=False)
        dist = ndimage.distance_transform_edt(block)[1:-1, 1:-1, 1:-1] * pitch_m
        shell = domain[a:b] & (dist <= depth_m + 0.5 * pitch_m)
        e = min(s + slab, nx)
        out[s:e] = shell[s - a : e - a]
    return out


def keep_largest_component(solid: np.ndarray) -> tuple[np.ndarray, int]:
    """Drop every face-connected (6-neighbour) piece except the largest — floating specks can't print.

    Returns ``(cleaned, voxels_removed)``.
    """
    labels, n = ndimage.label(solid)
    if n <= 1:
        return solid, 0
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    keep = labels == int(sizes.argmax())
    return keep, int(solid.sum() - keep.sum())


def merge_vertices(
    verts: np.ndarray, faces: np.ndarray, decimals: int = 9
) -> tuple[np.ndarray, np.ndarray]:
    """Weld coincident vertices (slab seams) and drop faces that collapse."""
    key = np.round(np.asarray(verts, dtype=float), decimals)
    uniq, inverse = np.unique(key, axis=0, return_inverse=True)
    f = inverse.reshape(-1)[np.asarray(faces)]
    good = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return uniq, f[good]


def solid_surface_mesh(
    solid: np.ndarray, grid: VoxelGrid, slab: int = 256, smooth_sigma_vox: float = 0.0
) -> tuple[np.ndarray, np.ndarray]:
    """Iso-surface of a boolean solid (print frame, metres), extracted in x-slabs and welded.

    Slabs share one sample plane, so seam vertices are computed identically and weld exactly. An optional
    Gaussian blur (``smooth_sigma_vox`` voxels, applied with a halo so seams still match) rounds the voxel
    staircase and resolves diagonal-only voxel contacts that would otherwise give non-manifold edges.
    """
    nx = solid.shape[0]
    halo = int(np.ceil(4 * smooth_sigma_vox)) if smooth_sigma_vox > 0 else 0
    verts_all, faces_all, n_verts = [], [], 0
    for s in range(0, nx - 1, slab):
        e = min(s + slab, nx - 1)
        a, b = max(s - halo, 0), min(e + 1 + halo, nx)
        block = solid[a:b].astype(np.float32)
        if not block.any():
            continue
        if smooth_sigma_vox > 0:
            block = ndimage.gaussian_filter(block, smooth_sigma_vox, mode="constant")
        block = block[s - a : e + 1 - a]
        if block.max() < 0.5 or block.min() > 0.5:
            continue
        v, f, _n, _val = marching_cubes(block, level=0.5, spacing=(grid.pitch,) * 3)
        v[:, 0] += s * grid.pitch
        verts_all.append(v + grid.lo)
        faces_all.append(f + n_verts)
        n_verts += len(v)
    if not verts_all:
        raise ValueError("solid is empty")
    return merge_vertices(np.vstack(verts_all), np.vstack(faces_all))


def mesh_volume(verts: np.ndarray, faces: np.ndarray) -> float:
    """Enclosed volume (absolute value of the signed divergence-theorem sum)."""
    t = np.asarray(verts, dtype=float)[np.asarray(faces)]
    return abs(float(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()) / 6.0)


def layer_thin_fraction(
    solid: np.ndarray, pitch_m: float, min_width_m: float, layer_axis: int = 2
) -> np.ndarray:
    """Per layer, the fraction of solid cross-section area thinner than ``min_width_m``.

    A pixel is "thin" when the local wall width — ``2·dt − pitch`` at the wall's ridge, spread over the
    wall by a max filter (``dt`` = in-layer distance to the nearest void pixel centre) — is under
    ``min_width_m``: the slicer would have to lay a wall narrower than the nozzle there. ``2·dt − pitch``
    is exact for odd pixel widths and one pixel low for even ones, so the check errs toward flagging.
    """
    out = np.zeros(solid.shape[layer_axis])
    radius_px = int(np.ceil(min_width_m / pitch_m))
    for k in range(solid.shape[layer_axis]):
        sl = np.take(solid, k, axis=layer_axis)
        n = int(sl.sum())
        if n == 0:
            continue
        dt = ndimage.distance_transform_edt(sl) * pitch_m
        width = 2.0 * ndimage.maximum_filter(dt, size=2 * radius_px + 1) - pitch_m
        out[k] = float((sl & (width < min_width_m)).sum()) / n
    return out


def simplify_manifold(
    verts: np.ndarray, faces: np.ndarray, tol: float
) -> tuple[np.ndarray, np.ndarray]:
    """Manifold-preserving simplification (surface moves ≤ ``tol``), returned with outward winding.

    Raises ``ValueError`` if the input is not a valid closed 2-manifold.
    """
    v = np.asarray(verts, dtype=np.float64)
    f = np.asarray(faces, dtype=np.int64)
    if _signed_volume(v, f) < 0:
        f = f[:, ::-1]
    mesh = manifold3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32))
    man = manifold3d.Manifold(mesh)
    if man.status() != manifold3d.Error.NoError:
        raise ValueError(f"mesh is not a closed 2-manifold: {man.status().name}")
    out = man.simplify(tol).to_mesh()
    return np.asarray(out.vert_properties, dtype=np.float64)[:, :3], np.asarray(
        out.tri_verts, dtype=np.int64
    )


def drop_sliver_shells(
    verts: np.ndarray, faces: np.ndarray, min_volume_m3: float = 1e-12
) -> tuple[np.ndarray, np.ndarray]:
    """Drop closed surface pieces enclosing less than ``min_volume_m3`` (simplification debris).

    Pieces are vertex-connected face sets; the blade and its sealed internal voids enclose real volume
    (a void counts negative) and are kept.
    """
    f = np.asarray(faces, dtype=np.int64)
    edges = np.vstack([f[:, [0, 1]], f[:, [1, 2]]])
    graph = coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(len(verts),) * 2)
    _n, label = connected_components(graph, directed=False)
    t = np.asarray(verts, dtype=np.float64)[f]
    per_face = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6.0
    vol = np.bincount(label[f[:, 0]], weights=per_face, minlength=_n)
    keep = np.abs(vol[label[f[:, 0]]]) >= min_volume_m3
    used = np.unique(f[keep])
    remap = np.full(len(verts), -1, dtype=np.int64)
    remap[used] = np.arange(len(used))
    return np.asarray(verts)[used], remap[f[keep]]


def _signed_volume(verts: np.ndarray, faces: np.ndarray) -> float:
    t = verts[faces]
    return float(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()) / 6.0
