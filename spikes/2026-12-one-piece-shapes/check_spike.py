"""Checks of this spike's tools against answers known some other way. Prints one line per check.

Usage: python3 check_spike.py [--runs <folder holding the solver spike's g_blade runs>]
The reader checks need the solver spike's saved runs; without them they are reported as skipped.
"""

import argparse
import math
import pathlib
import sys

import numpy as np
from make_case import case_text
from one_piece import MODE_KEYS, R_IN, R_OUT, SPREAD_DEG, THICK, height, shape_report, surface
from read_run import motion_from_cfg, read_run, scale_force, scale_power
from shape_set import SHAPES

RUNS = "/Users/gclinger/Projects/fan-optimization-worktrees/solver-spike/spikes/2026-12-solver-go-no-go/runs/g_blade"
KNOWN = {
    "inc_h2.0": {
        "peak_force_across_face_N": 17.20e-3,
        "forward_push_N": 2.098e-3,
        "power_W": 11.235e-3,
    },
    "inc_h2.0_pivot100": {
        "peak_force_across_face_N": 41.45e-3,
        "forward_push_N": 4.245e-3,
        "power_W": 41.797e-3,
    },
}
RESULTS = []


def check(name, ok, detail):
    RESULTS.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'}  {name}: {detail}")


def geometry_checks():
    half = math.radians(SPREAD_DEG) / 2
    sector = 0.5 * (R_OUT**2 - R_IN**2) * 2 * half * 1e4
    flat = shape_report({})
    check(
        "flat area is the ring sector's",
        abs(flat["surface_area_cm2"] - sector) < 1e-6,
        f"{flat['surface_area_cm2']:.4f} cm2",
    )
    edge_on = 2 * R_OUT * math.sin(half) * THICK * 1e4
    check(
        "flat fan seen from the front is its width times its thickness",
        abs(flat["area_seen_from_front_x_cm2"] - edge_on) < 0.01,
        f"{flat['area_seen_from_front_x_cm2']:.3f} against {edge_on:.3f} cm2",
    )
    cone = shape_report({"r1_s0": 50.0})
    exact = sector * math.sqrt(1 + (0.05 / (R_OUT - R_IN)) ** 2)
    check(
        "a cone's area is the textbook one",
        abs(cone["surface_area_cm2"] - exact) < 1e-3,
        f"{cone['surface_area_cm2']:.3f} against {exact:.3f} cm2",
    )
    check(
        "a cone's slope is rise over run",
        abs(cone["max_slope"] - 0.25) < 1e-9,
        f"{cone['max_slope']:.4f}",
    )
    check(
        "mass is area x thickness x 1240 kg/m3",
        abs(flat["mass_pla_g"] - sector * 1e-4 * THICK * 1240e3) < 1e-6,
        f"{flat['mass_pla_g']:.1f} g",
    )
    everything = {k: 7.0 for k in MODE_KEYS} | {
        "pleat_mm": 5.0,
        "pleat_count": 9.0,
        "pleat_phase_deg": 30.0,
        "pleat_power": 1.5,
    }
    phi = np.linspace(-half, half, 50)
    at_grip = np.abs(height(everything, R_IN, phi)[0]).max()
    check(
        "every mode is zero at the inner radius",
        at_grip < 1e-15,
        f"largest height there {at_grip:.1e} m",
    )
    rng = np.random.default_rng(1)
    r, p, step = (
        rng.uniform(R_IN + 0.01, R_OUT - 0.01, 500),
        rng.uniform(-half * 0.95, half * 0.95, 500),
        1e-6,
    )
    _, h_r, h_phi = height(everything, r, p)
    num_r = (height(everything, r + step, p)[0] - height(everything, r - step, p)[0]) / (2 * step)
    num_phi = (height(everything, r, p + step)[0] - height(everything, r, p - step)[0]) / (2 * step)
    worst = max(np.abs(h_r - num_r).max(), np.abs(h_phi - num_phi).max() / R_OUT)
    check(
        "the slopes in the code match slopes measured from the heights",
        worst < 1e-6,
        f"largest difference {worst:.1e}",
    )
    normal = surface(everything, r, p)[3]
    check(
        "normals have length one and point to +z",
        bool(
            (np.abs(np.linalg.norm(normal, axis=1) - 1) < 1e-12).all() and (normal[:, 2] > 0).all()
        ),
        "500 random points",
    )
    mirror = (
        shape_report(SHAPES["curl_down25"]["params"])["surface_area_cm2"]
        - shape_report(SHAPES["curl_up25"]["params"])["surface_area_cm2"]
    )
    check(
        "mirror-image shapes have the same area", abs(mirror) < 1e-9, f"difference {mirror:.1e} cm2"
    )


def reader_checks(runs):
    runs = pathlib.Path(runs)
    if not (runs / "inc_h2.0" / "history.csv").exists():
        print(f"skip  reader checks: no saved runs under {runs}")
        return
    for run, known in KNOWN.items():
        numbers, _ = read_run(runs / run)
        for key, value in known.items():
            got = numbers["both"][key]
            check(
                f"{run} {key}",
                abs(got - value) <= 0.0006 * value,
                f"{got * 1e3:.3f} against {value * 1e3:g} (m units)",
            )
    base, _ = read_run(runs / "inc_h2.0")
    fast, _ = read_run(runs / "inc_h2.0_f3")
    for key, scale in (
        ("peak_force_across_face_N", scale_force),
        ("forward_push_N", scale_force),
        ("power_W", scale_power),
    ):
        predicted, got = scale(base["both"][key], 2.0, 3.0), fast["both"][key]
        check(
            f"pace scaling of {key}, 2 to 3 a second",
            abs(predicted / got - 1) < 0.005,
            f"predicted {predicted * 1e3:.3f}, run {got * 1e3:.3f}",
        )
    flat = base["both"]
    check(
        "a flat blade's sideways force averages to nothing",
        abs(flat["sideways_force_N"]) < 0.01 * flat["peak_force_across_face_N"],
        f"{flat['sideways_force_N'] * 1e3:.4f} mN",
    )
    check(
        "a flat blade's two strokes take the same power",
        abs(base["down"]["power_W"] / base["up"]["power_W"] - 1) < 0.01,
        f"{base['down']['power_W'] * 1e3:.3f} and {base['up']['power_W'] * 1e3:.3f} mW",
    )


def case_checks():
    text = case_text(
        "../m.su2",
        axis_below_pin_mm=100.0,
        angle_deg=40.0,
        pace=2.0,
        steps_per_cycle=200,
        cycles=2,
        inner_iter=150,
    )
    cfg = {}
    for line in text.splitlines():
        line = line.split("%")[0]
        if "=" in line:
            key, value = line.split("=", 1)
            cfg[key.strip()] = value.strip()
    motion = motion_from_cfg(cfg)
    ok = (
        abs(motion["axis_below_pin_m"] - 0.1) < 1e-12
        and abs(math.degrees(motion["amplitude_rad"]) - 40) < 1e-9
        and abs(motion["pace_per_s"] - 2) < 1e-12
        and motion["rate_rad_s"] > 0
        and motion["steps_per_cycle"] == 200
        and motion["inner_iter_cap"] == 150
        and cfg["TIME_ITER"] == "400"
        and cfg["MOTION_ORIGIN"] == "-0.1 0.0 0.0"
        and cfg["INC_DENSITY_INIT"] == "1.177"
        and cfg["SOLVER"] == "INC_NAVIER_STOKES"
    )
    check(
        "the case writer's settings read back as given",
        ok,
        f"origin {cfg['MOTION_ORIGIN']}, {cfg['TIME_ITER']} steps of {cfg['TIME_STEP']} s, air density {cfg['INC_DENSITY_INIT']}",
    )


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=RUNS)
    a = ap.parse_args(argv)
    geometry_checks()
    case_checks()
    reader_checks(a.runs)
    print(f"{sum(RESULTS)} of {len(RESULTS)} checks passed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
