"""Mesh every shape of shape_set.py at the given wall sizes and write the table of results.

Usage: python3 build_shapes.py [--walls 2 4] [--names flat cup25 ...] [--threads 4] [--compare a.su2 b.su2]
Meshes go to runs/meshes/<name>_h<wall>.su2 (not committed), each with a .json of its numbers beside it.
The table is written to mesh_table.md. --compare adds the cell quality of meshes made elsewhere.
"""

import argparse
import json
import pathlib
import sys
import time

from one_piece import build_mesh, shape_report, tet_quality
from shape_set import SHAPES

HERE = pathlib.Path(__file__).resolve().parent


def table(rows, compare):
    lines = [
        "| Shape | Wall cell | Cells | Wall triangles | Worst quality | 1st-percentile quality |"
        " Thickness error | Volume from the mesh skin | Time to mesh |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for name, wall, m, shape in rows:
        lines.append(
            f"| `{name}` | {wall:g} mm | {m['cells']:,} | {m['wall_triangles']:,} | {m['quality_worst']:.3f} |"
            f" {m['quality_p1']:.3f} | {m['thickness_error_max_um']:.1f} µm |"
            f" {m['skin_volume_cm3']:.1f} cm³ (formula {shape['volume_cm3']:.1f}) | {m['seconds']:.0f} s |"
        )
    if compare:
        lines += [
            "",
            "| Mesh made by the solver spike | Cells | Worst quality | 1st-percentile quality |",
            "|---|---|---|---|",
        ]
        for path, q in compare:
            lines.append(
                f"| `{path}` | {q['cells']:,} | {q['quality_worst']:.3f} | {q['quality_p1']:.3f} |"
            )
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--walls", type=float, nargs="+", default=[2.0, 4.0], help="wall cell sizes, mm"
    )
    ap.add_argument("--names", nargs="+", default=list(SHAPES))
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--compare", nargs="*", default=[])
    a = ap.parse_args(argv)
    out_dir = HERE / "runs" / "meshes"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in a.names:
        params = SHAPES[name]["params"]
        shape = shape_report(params)
        for wall in a.walls:
            out = out_dir / f"{name}_h{wall:.1f}.su2"
            start = time.time()
            mesh = build_mesh(params, str(out), wall=wall * 1e-3, threads=a.threads)
            mesh["seconds"] = time.time() - start
            with open(f"{out}.json", "w") as fh:
                json.dump(
                    {"name": name, "params": params, "shape": shape, "mesh": mesh}, fh, indent=1
                )
            rows.append((name, wall, mesh, shape))
            print(
                f"{name} {wall:g} mm: {mesh['cells']} cells, worst {mesh['quality_worst']:.3f},"
                f" 1st percentile {mesh['quality_p1']:.3f}, {mesh['seconds']:.0f} s",
                flush=True,
            )
    compare = [(pathlib.Path(p).name, tet_quality(p)) for p in a.compare]
    (HERE / "mesh_table.md").write_text(table(rows, compare))
    return 0


if __name__ == "__main__":
    sys.exit(main())
