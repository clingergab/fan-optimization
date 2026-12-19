"""The V1.1 grip tail below the pin (ADR-0009): its outline in the print frame.

The tail is a flat plate in the boss slab, running from the pin away from the blade. Drawn in the print
frame's x–z plane (the blade stands on its −y edge, so print z is height above the bed):

- the bottom edge lies on the bed (z = 0), continuing the blade's bed edge;
- the top edge sits at twice the pin's height, so the tail is centred on the pin and as wide as the boss;
- the far end is square to the bed, with a 45° chamfer at the bed corner (self-supporting) and a
  fillet at the top corner (no overhang).

The plate is extruded through the slab and the pin bore is re-cut by
:func:`fanopt.geometry.print_blade.apply_cad_solids`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

__all__ = ["TailSpec", "DEFAULT_TAIL_SPEC", "tail_profile_xz"]


@dataclass(frozen=True)
class TailSpec:
    """Tail sizing (metres). ``length_m`` runs from the pin centre to the tail's far end."""

    length_m: float = 0.022
    top_fillet_m: float = 0.005
    bed_chamfer_m: float = 0.0025
    # Reaches this far past the pin into the blade, so the union is one body.
    root_overlap_m: float = 0.0005
    arc_segments: int = 16


DEFAULT_TAIL_SPEC = TailSpec()


def tail_profile_xz(
    pin_x_m: float, pin_height_m: float, spec: TailSpec = DEFAULT_TAIL_SPEC
) -> np.ndarray:
    """Counter-clockwise ``(N, 2)`` outline ``(x, z)`` of the tail in the print frame.

    The pin is at ``x = pin_x_m``, ``pin_height_m`` above the bed; the tail extends toward −x.
    """
    width = 2.0 * pin_height_m
    c, r = spec.bed_chamfer_m, spec.top_fillet_m
    if pin_height_m <= 0.0 or spec.length_m <= 0.0:
        raise ValueError("pin height and tail length must be positive")
    if c < 0.0 or r < 0.0 or c + r > width:
        raise ValueError("chamfer + fillet must fit within the tail width")
    if max(c, r) > spec.length_m:
        raise ValueError("chamfer and fillet must fit within the tail length")
    x_end, x_root = pin_x_m - spec.length_m, pin_x_m + spec.root_overlap_m
    arc = np.linspace(np.pi, np.pi / 2.0, spec.arc_segments + 1)
    fillet = np.column_stack([x_end + r + r * np.cos(arc), width - r + r * np.sin(arc)])
    pts = [
        (x_root, 0.0),
        (x_end + c, 0.0),
        (x_end, c),
        *(map(tuple, fillet)),
        (x_root, width),
    ]
    poly = np.array(pts, dtype=float)
    poly = poly[np.r_[True, np.any(np.abs(np.diff(poly, axis=0)) > 1e-12, axis=1)]]
    x, z = poly[:, 0], poly[:, 1]
    if 0.5 * float(np.dot(x, np.roll(z, -1)) - np.dot(z, np.roll(x, -1))) < 0.0:
        poly = poly[::-1]
    return poly
