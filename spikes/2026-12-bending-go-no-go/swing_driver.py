"""Swings the fan through SU2's Python add-on, moving every boundary point each step.

Usage (inside the add-on's Python, under mpirun):
  swing_driver.py case.cfg [--bend-mm B] [--bend-kind none|inertial|trailing]

The swing is the rigid-block run's: angle = AMPL * sin(OMEGA * t) about the y axis through the origin.
A bend moves each fan point along the fan's own normal by B * shape(xi) * g(t), where xi runs from 0 at
the inner radius to 1 at the tip, shape is a clamped beam's first bending shape, and g(t) is
  inertial: angle / AMPL                 (the tip overshoots at the ends of the swing)
  trailing: -(angular speed) / its peak  (the tip lags behind the motion)
"""

import argparse
import math
import sys

import numpy as np
import pysu2
from mpi4py import MPI

AMPL_DEG = 65.0
OMEGA = 4.0 * math.pi
R_IN, R_OUT = 0.020, 0.220
FAN, FAR = "fan_surface", "farfield"


def shape(xi):
    xi = np.clip(xi, 0.0, 1.0)
    return 0.5 * xi**2 * (3.0 - xi)


def bend_factor(kind, t):
    if kind == "inertial":
        return math.sin(OMEGA * t)
    if kind == "trailing":
        return -math.cos(OMEGA * t)
    return 0.0


def displaced(x0, t, bend_m, kind):
    """Positions at time t of points that start at x0 (n by 3), bent in the fan's frame and then turned."""
    local = x0.copy()
    if bend_m:
        xi = (np.hypot(x0[:, 0], x0[:, 1]) - R_IN) / (R_OUT - R_IN)
        local[:, 2] += bend_m * shape(xi) * bend_factor(kind, t)
    th = math.radians(AMPL_DEG) * math.sin(OMEGA * t)
    c, s = math.cos(th), math.sin(th)
    out = local.copy()
    out[:, 0] = c * local[:, 0] + s * local[:, 2]
    out[:, 2] = -s * local[:, 0] + c * local[:, 2]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg")
    ap.add_argument("--bend-mm", type=float, default=0.0)
    ap.add_argument("--bend-kind", choices=("none", "inertial", "trailing"), default="none")
    a = ap.parse_args(argv)
    comm = MPI.COMM_WORLD
    driver = pysu2.CSinglezoneDriver(a.cfg, 1, comm)
    ids = driver.GetMarkerIndices()
    start = {}
    for tag in (FAN, FAR):
        if tag in ids:
            n = driver.GetNumberMarkerNodes(ids[tag])
            coords = driver.MarkerInitialCoordinates(ids[tag])
            start[tag] = np.array([coords.Get(i) for i in range(n)]).reshape(n, 3)
    dt = driver.GetUnsteadyTimeStep()
    it, n_it = driver.GetTimeIter(), driver.GetNumberTimeIter()
    while it < n_it:
        t = it * dt
        for tag, x0 in start.items():
            bend = a.bend_mm * 1e-3 if tag == FAN else 0.0
            disp = displaced(x0, t, bend, a.bend_kind) - x0
            for i in range(len(x0)):
                driver.SetMarkerCustomDisplacement(ids[tag], i, tuple(disp[i]))
        driver.Preprocess(it)
        driver.Run()
        driver.Postprocess()
        driver.Update()
        stop = driver.Monitor(it)
        driver.Output(it)
        if stop:
            break
        it += 1
    driver.Finalize()
    return 0


if __name__ == "__main__":
    sys.exit(main())
