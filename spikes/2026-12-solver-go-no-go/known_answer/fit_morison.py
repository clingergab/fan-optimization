"""Fit drag and added-mass coefficients to the x-force history of the oscillating plate.

Usage: python3 fit_morison.py <history.csv> <KC> <steps_per_cycle> [first_cycle_to_use]
Body moving in still fluid, x = -A sin(wt):  F = -0.5 rho D Cd |U| U  -  Ca rho (pi D^2 / 4) dU/dt.
Ca is on the area of the circle that encloses the plate; for a thin plate it is what Keulegan and
Carpenter (1958) tabulate as Cm.
"""

import csv
import math
import sys

import numpy as np

WIDTH, PERIOD, RHO = 0.04, 0.5, 1.177


def main(argv):
    path, kc, spc = argv[1], float(argv[2]), int(argv[3])
    first = int(argv[4]) if len(argv) > 4 else 2
    with open(path) as handle:
        rows = list(csv.reader(handle))
    head = [c.strip().strip('"') for c in rows[0]]
    fx = np.array([float(r[head.index("CFx")]) for r in rows[1:]])
    inner = np.array([int(r[head.index("Inner_Iter")]) for r in rows[1:]])
    ampl, w = kc * WIDTH / (2 * math.pi), 2 * math.pi / PERIOD
    t = (np.arange(len(fx)) + 1) * PERIOD / spc
    # SU2's plunging motion runs the opposite way to x = A sin(wt): found from the sign of the fitted
    # drag, which has to oppose the motion.
    u, a = -ampl * w * np.cos(w * t), ampl * w * w * np.sin(w * t)
    n_cyc = len(fx) // spc
    out = []
    for c in range(first, n_cyc):
        s = slice(c * spc, (c + 1) * spc)
        basis = np.column_stack(
            [-0.5 * RHO * WIDTH * np.abs(u[s]) * u[s], -RHO * math.pi * WIDTH**2 / 4 * a[s]]
        )
        (cd, ca), *_ = np.linalg.lstsq(basis, fx[s], rcond=None)
        resid = fx[s] - basis @ np.array([cd, ca])
        out.append((cd, ca, 1 - resid.var() / fx[s].var()))
        print(
            f"cycle {c}: Cd {cd:.3f}  Ca {ca:.3f}  fit R2 {out[-1][2]:.3f}  peak |F| {np.abs(fx[s]).max() * 1e3:.2f} mN/m"
        )
    if out:
        arr = np.array(out)
        print(
            f"mean over cycles {first}..{n_cyc - 1}: Cd {arr[:, 0].mean():.3f} (sd {arr[:, 0].std():.3f})  Ca {arr[:, 1].mean():.3f} (sd {arr[:, 1].std():.3f})"
        )
    print(f"steps {len(fx)}, inner iterations: median {int(np.median(inner))}, max {inner.max()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
