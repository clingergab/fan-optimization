"""fanopt — the vetted modules kept after the V1 retirement (ADR-0013).

What the project builds: docs/direction.md and docs/adr/.
Each module's standing:  docs/research/v1_code_vetting_2026-12-18/README.md (the vetting ledger).

Subpackages:
    bo        GP fit, hypervolume and Pareto helpers, candidate proposal, design selection
    cfd       Gmsh meshers (2D outline in a far field, 3D body in a box), an airfoil outline, rank statistics
    geometry  Voxel rebuild, STL and Bambu project writers, plate layout, thickness squeeze
    physical  As-printed mass and inertia, coefficient of variation
    topopt    Tetrahedral FEA, SIMP helpers, a plate element, a material model
    utils     JSONL ledger, design hash
"""

from __future__ import annotations

__version__ = "1.0.0"
__all__ = ["__version__"]
