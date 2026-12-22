"""Write a run folder (case.cfg and run.json) for a one-piece fan mesh.

Usage: python3 make_case.py <mesh.su2> --out runs/<name> [--axis-below-pin-mm 100] [--angle-deg 40]
           [--pace 2] [--steps-per-cycle 200] [--cycles 2] [--inner-iter 150] [--only-steps N]

--axis-below-pin-mm  the turning axis is parallel to y, on the fan's centre line, this far towards the
                     hand from the pin (100 gives MOTION_ORIGIN = -0.1 0 0)
--angle-deg          the swing angle each way from flat
--pace               down-and-ups per second
--only-steps         stop after this many time steps (a smoke test); the motion is unchanged
Then, in the run folder:
  /opt/homebrew/bin/mpirun -n 5 /Users/gclinger/su2-local/v8.0.1-mpi/install-mpi/bin/SU2_CFD case.cfg > log.txt
"""

import argparse
import json
import math
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SOLVER = "/Users/gclinger/su2-local/v8.0.1-mpi/install-mpi/bin/SU2_CFD"


def case_text(
    mesh, axis_below_pin_mm, angle_deg, pace, steps_per_cycle, cycles, inner_iter, only_steps=None
):
    template = (HERE / "case_template.cfg").read_text()
    return template.format(
        mesh=mesh,
        axis_below_pin_mm=f"{axis_below_pin_mm:g}",
        origin_x=repr(-axis_below_pin_mm / 1000 + 0.0),
        omega=repr(-2 * math.pi * pace),
        angle_deg=repr(float(angle_deg)),
        pace=f"{pace:g}",
        steps_per_cycle=steps_per_cycle,
        cycles=cycles,
        time_step=repr(1 / (pace * steps_per_cycle)),
        max_time=repr(cycles / pace),
        time_iter=only_steps or cycles * steps_per_cycle,
        inner_iter=inner_iter,
    )


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("mesh")
    ap.add_argument("--out", required=True)
    ap.add_argument("--axis-below-pin-mm", type=float, default=100.0)
    ap.add_argument("--angle-deg", type=float, default=40.0)
    ap.add_argument("--pace", type=float, default=2.0)
    ap.add_argument("--steps-per-cycle", type=int, default=200)
    ap.add_argument("--cycles", type=int, default=2)
    ap.add_argument("--inner-iter", type=int, default=150)
    ap.add_argument("--only-steps", type=int)
    a = ap.parse_args(argv)
    mesh = pathlib.Path(a.mesh).resolve()
    if not mesh.exists():
        raise SystemExit(f"no mesh at {mesh}")
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if (out / "history.csv").exists():
        raise SystemExit(f"{out} already holds a run; choose a new folder")
    inputs = {
        "axis_below_pin_mm": a.axis_below_pin_mm,
        "angle_deg": a.angle_deg,
        "pace": a.pace,
        "steps_per_cycle": a.steps_per_cycle,
        "cycles": a.cycles,
        "inner_iter": a.inner_iter,
        "only_steps": a.only_steps,
    }
    (out / "case.cfg").write_text(case_text(os.path.relpath(mesh, out), **inputs))
    record = {"mesh": str(mesh), "inputs": inputs}
    mesh_record = pathlib.Path(f"{mesh}.json")
    if mesh_record.exists():
        record["mesh_record"] = json.loads(mesh_record.read_text())
    (out / "run.json").write_text(json.dumps(record, indent=1))
    print(
        f"wrote {out / 'case.cfg'}\nrun it with:\n  cd {out} && /opt/homebrew/bin/mpirun -n 5 {SOLVER} case.cfg > log.txt"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
