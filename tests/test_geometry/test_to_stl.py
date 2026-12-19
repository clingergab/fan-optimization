"""Tests for the TO density-field -> printable STL conversion (fanopt.geometry.to_stl)."""

from __future__ import annotations

import struct

import numpy as np
import pytest

from fanopt.geometry import to_stl
from fanopt.geometry.to_stl import write_binary_stl


def test_write_binary_stl_size_and_count(tmp_path):
    v, f = _BOX_V, _BOX_F  # the hand-made box of twelve triangles defined below
    p = write_binary_stl(v, f, tmp_path / "blade.stl")
    raw = p.read_bytes()
    assert len(raw) == 84 + 50 * len(f)  # 80-byte header + uint32 count + 50 bytes/triangle
    (count,) = struct.unpack("<I", raw[80:84])
    assert count == len(f)


def test_write_binary_stl_scales_metres_to_mm(tmp_path):
    # SI metres in -> millimetres in the STL (default scale 1000), so slicers read the true size.
    v = np.array([[0.0, 0, 0], [0.220, 0, 0], [0.0, 0.05, 0]])  # 0.22 m blade-scale triangle
    f = np.array([[0, 1, 2]])
    p = write_binary_stl(v, f, tmp_path / "mm.stl")
    coords = np.frombuffer(p.read_bytes()[96:132], dtype="<f4").reshape(3, 3)  # 3 verts after the normal
    assert coords[:, 0].max() == pytest.approx(220.0, rel=1e-4)  # 0.22 m -> 220 mm, not 0.22


def test_write_binary_stl_scale_one_keeps_units(tmp_path):
    v = np.array([[0.0, 0, 0], [2.0, 0, 0], [0.0, 3.0, 0]])
    f = np.array([[0, 1, 2]])
    p = write_binary_stl(v, f, tmp_path / "raw.stl", scale=1.0)
    coords = np.frombuffer(p.read_bytes()[96:132], dtype="<f4").reshape(3, 3)
    assert coords[:, 0].max() == pytest.approx(2.0)  # scale=1 leaves coordinates untouched


def test_write_binary_stl_normals_are_unit(tmp_path):
    # A single triangle in the xy-plane -> facet normal must be +/- z, unit length.
    v = np.array([[0.0, 0, 0], [1.0, 0, 0], [0.0, 1, 0]])
    f = np.array([[0, 1, 2]])
    p = write_binary_stl(v, f, tmp_path / "tri.stl")
    n = np.frombuffer(p.read_bytes()[84:96], dtype="<f4")
    assert np.allclose(np.abs(n), [0.0, 0.0, 1.0])


# --- Added by the kept-code work, 2026-12-19 (plan section 2.8). The mesh is made by hand, and the file
# is read back with the binary STL layout itself: an 80-byte header, a uint32 facet count, then 50 bytes
# per facet (normal 3 × float32, three vertices 9 × float32, a uint16 attribute), little-endian. ---

# A 10 × 20 × 30 mm box given in metres, twelve outward triangles; vertex index = 4·ix + 2·iy + iz.
_BOX_M = np.array([0.010, 0.020, 0.030])
_BOX_V = np.array([[x, y, z] for x in (0.0, 0.010) for y in (0.0, 0.020) for z in (0.0, 0.030)])
_BOX_F = np.array(
    [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
     [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]
)  # fmt: skip


def _read_facets(raw):
    """(normals (F, 3), vertices (F, 3, 3), attributes (F,)) unpacked facet by facet."""
    (count,) = struct.unpack_from("<I", raw, 80)
    rows = [struct.unpack_from("<12fH", raw, 84 + 50 * i) for i in range(count)]
    a = np.array(rows, dtype=float)
    return a[:, :3], a[:, 3:12].reshape(count, 3, 3), a[:, 12]


@pytest.fixture
def box_stl(tmp_path):
    return write_binary_stl(_BOX_V, _BOX_F, tmp_path / "box.stl").read_bytes()


# File layout: 80 + 4 + 50·12 = 684 bytes, and the count field holds 12.
def test_stl_of_a_hand_box_has_80_byte_header_and_twelve_facets(box_stl):
    assert (len(box_stl), struct.unpack_from("<I", box_stl, 80)) == (684, (12,))


# Format convention: a binary STL must not open with "solid", the first word of the text form.
def test_stl_header_does_not_start_like_a_text_stl(box_stl):
    assert not box_stl[:80].lstrip().lower().startswith(b"solid")


# What was put in: the eight corners, 1000 × the metre values, i.e. 0 or 10, 0 or 20, 0 or 30 mm.
def test_stl_read_back_holds_the_box_corners_in_millimetres(box_stl):
    _n, tris, _attr = _read_facets(box_stl)
    corners = {(x, y, z) for x in (0.0, 10.0) for y in (0.0, 20.0) for z in (0.0, 30.0)}
    assert {tuple(p) for p in tris.reshape(-1, 3).round(4).tolist()} == corners


# 10 · 20 · 30 = 6000 mm³ by the divergence theorem over the facets as stored; positive = outward.
def test_stl_read_back_encloses_the_volume_in_cubic_millimetres(box_stl):
    _n, tris, _attr = _read_facets(box_stl)
    signed = np.einsum("ij,ij->i", tris[:, 0], np.cross(tris[:, 1], tris[:, 2])).sum() / 6.0
    assert signed == pytest.approx(6000.0, rel=1e-6)


# Geometry, not the cross product: a facet lying in the box face x = 0 must carry (−1, 0, 0), in
# x = 10 mm (+1, 0, 0), and so on for y and z.
def test_stl_normals_of_a_box_point_out_of_each_face(box_stl):
    normals, tris, _attr = _read_facets(box_stl)
    on_face = np.ptp(tris, axis=1) == 0.0  # the one coordinate all three vertices share
    side = np.where(tris[:, 0, :] > 0.5 * _BOX_M * 1000.0, 1.0, -1.0)
    assert normals.tolist() == np.where(on_face, side, 0.0).tolist()


# Right-hand rule: (1, 0, 0) × (0, 1, 0) = (0, 0, +1); the sign is part of the answer.
def test_stl_normal_follows_the_right_hand_rule(tmp_path):
    v = np.array([[0.0, 0, 0], [1.0, 0, 0], [0.0, 1, 0]])
    p = write_binary_stl(v, np.array([[0, 1, 2]]), tmp_path / "tri.stl")
    assert _read_facets(p.read_bytes())[0].tolist() == [[0.0, 0.0, 1.0]]


# The attribute byte count is zero in the standard format (slicers may read anything else as colour).
def test_stl_attribute_words_are_zero(box_stl):
    assert _read_facets(box_stl)[2].tolist() == [0.0] * 12


# --- Added with the removal of carved_blade_mesh and laplacian_smooth, 2026-12-19 (plan section 3.6). ---


# ADR-0013 decision 4: "Remove carved_blade_mesh and laplacian_smooth ...; keep write_binary_stl".
def test_module_exports_only_the_writer():
    gone = [n for n in ("carved_blade_mesh", "laplacian_smooth") if hasattr(to_stl, n)]
    assert (to_stl.__all__, gone) == (["write_binary_stl"], [])


# --- Added with the overwrite-guard follow-ups, 2026-12-19 (plan section 3.9). ---


# Requirement: "print builds are never overwritten" (ADR-0013 decision 4). The second write raises and
# the file still holds the bytes of the first (the box), not the single triangle.
def test_write_binary_stl_refuses_to_overwrite(tmp_path):
    first = write_binary_stl(_BOX_V, _BOX_F, tmp_path / "part.stl").read_bytes()
    with pytest.raises(FileExistsError):
        write_binary_stl(_BOX_V[:3], np.array([[0, 1, 2]]), tmp_path / "part.stl")
    assert (tmp_path / "part.stl").read_bytes() == first
