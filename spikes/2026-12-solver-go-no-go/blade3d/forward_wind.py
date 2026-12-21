"""Cycle-averaged air velocity at fixed points in the room, from SU2 snapshots of a swinging blade.

Usage: python3 forward_wind.py <run_dir> [first_step last_step]
Reads every restart_*.csv in the run directory, or those whose step number lies in first_step..last_step
(give one whole cycle of evenly spaced snapshots). The mesh turns
with the blade, so each snapshot's node coordinates are different; the velocity at each fixed point is
taken from the four nearest nodes (inverse-distance weights) and then averaged over the snapshots.
The blade's mean position is along +x with the pin at the origin, so +x is "forward".
Also prints the local mesh spacing at each point, because far from the blade the mesh is coarse.
"""

import glob
import sys

import numpy as np
from scipy.spatial import cKDTree

X_LINE = [0.23, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60, 0.80]
Z_PROFILE = [-0.30, -0.20, -0.10, -0.05, 0.0, 0.05, 0.10, 0.20, 0.30]
Y_PROFILE = [-0.20, -0.10, -0.05, 0.0, 0.05, 0.10, 0.20]
PROFILE_X = [0.30, 0.50]


def probes():
    pts = [(x, 0.0, 0.0) for x in X_LINE]
    for px in PROFILE_X:
        pts += [(px, 0.0, z) for z in Z_PROFILE]
        pts += [(px, y, 0.0) for y in Y_PROFILE]
    return np.array(pts)


def main(argv):
    files = sorted(glob.glob(f"{argv[1]}/restart_*.csv"))
    if len(argv) > 3:
        lo, hi = int(argv[2]), int(argv[3])
        files = [f for f in files if lo <= int(f[-9:-4]) <= hi]
    pts = probes()
    vel = np.zeros((len(files), len(pts), 3))
    spacing = np.zeros((len(files), len(pts)))
    for i, path in enumerate(files):
        data = np.loadtxt(path, delimiter=",", skiprows=1, usecols=(1, 2, 3, 5, 6, 7))
        dist, idx = cKDTree(data[:, :3]).query(pts, k=4)
        w = 1.0 / np.maximum(dist, 1e-9)
        w /= w.sum(axis=1, keepdims=True)
        vel[i] = np.einsum("pk,pkc->pc", w, data[idx][:, :, 3:])
        spacing[i] = dist[:, 1:].mean(axis=1)
    mean, speed = vel.mean(axis=0), np.linalg.norm(vel, axis=2)
    print(f"{len(files)} snapshots from {argv[1]}")
    print(
        "    x      y      z   | mean u_x  mean u_y  mean u_z | mean speed  peak speed | node spacing"
    )
    for p, m, s, h in zip(pts, mean, speed.T, spacing.mean(axis=0), strict=True):
        print(
            f"{p[0]:6.2f} {p[1]:6.2f} {p[2]:6.2f} | {m[0]:8.3f} {m[1]:9.3f} {m[2]:9.3f} |"
            f" {s.mean():9.3f} {s.max():11.3f} | {h * 1e3:6.1f} mm"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
