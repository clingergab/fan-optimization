"""Tests for the V1.1 grip tail outline (fanopt.geometry.blade_tail)."""

from __future__ import annotations

import numpy as np
import pytest

from fanopt.geometry.blade_tail import DEFAULT_TAIL_SPEC, TailSpec, tail_profile_xz

MM = 1e-3
PIN_X, PIN_H = -100 * MM, 6 * MM


def _area(poly):
    x, z = poly[:, 0], poly[:, 1]
    return 0.5 * float(np.dot(x, np.roll(z, -1)) - np.dot(z, np.roll(x, -1)))


@pytest.fixture(scope="module")
def profile():
    return tail_profile_xz(PIN_X, PIN_H)


def test_default_tail_is_22_mm():
    assert DEFAULT_TAIL_SPEC.length_m == pytest.approx(22 * MM)


def test_outline_is_counter_clockwise(profile):
    assert _area(profile) > 0


def test_tail_sits_on_the_bed(profile):
    assert profile[:, 1].min() == pytest.approx(0.0)


def test_tail_is_centred_on_the_pin(profile):
    assert profile[:, 1].max() == pytest.approx(2 * PIN_H)


def test_tail_reaches_its_length_below_the_pin(profile):
    assert profile[:, 0].min() == pytest.approx(PIN_X - 22 * MM)


def test_tail_reaches_just_past_the_pin_into_the_blade(profile):
    assert profile[:, 0].max() == pytest.approx(PIN_X + DEFAULT_TAIL_SPEC.root_overlap_m)


def test_tail_area_is_the_rectangle_minus_chamfer_and_fillet(profile):
    s = DEFAULT_TAIL_SPEC
    rect = (s.length_m + s.root_overlap_m) * 2 * PIN_H
    fillet_cut = s.top_fillet_m**2 * (1 - np.pi / 4)
    assert _area(profile) == pytest.approx(rect - s.bed_chamfer_m**2 / 2 - fillet_cut, rel=2e-3)


def test_bed_corner_is_a_45_degree_chamfer(profile):
    s = DEFAULT_TAIL_SPEC
    x_end = PIN_X - s.length_m
    on_bed = profile[np.isclose(profile[:, 1], 0.0)]
    assert on_bed[:, 0].min() == pytest.approx(x_end + s.bed_chamfer_m)


def test_no_duplicate_vertices(profile):
    assert np.all(np.linalg.norm(np.diff(profile, axis=0), axis=1) > 0)


@pytest.mark.parametrize(
    "spec",
    [
        TailSpec(top_fillet_m=8 * MM, bed_chamfer_m=5 * MM),  # wider than the 12 mm tail
        TailSpec(length_m=3 * MM),  # fillet longer than the tail
        TailSpec(length_m=0.0),
        TailSpec(bed_chamfer_m=-1 * MM),
    ],
)
def test_impossible_tails_are_rejected(spec):
    with pytest.raises(ValueError):
        tail_profile_xz(PIN_X, PIN_H, spec)


def test_non_positive_pin_height_is_rejected():
    with pytest.raises(ValueError):
        tail_profile_xz(PIN_X, 0.0)
