"""Read a finished run: peak force across the face, forward push, sideways force and power, by stroke.

Usage: python3 read_run.py <run folder> [--cycle 2] [--to-pace 3.0] [--json]
The folder holds history.csv and the case.cfg the run was made with (the motion is read from it).

Conventions, all fixed here:
- SU2 reports forces in the room's frame, in newtons (reference values of one), and the moment CMy in
  newton-metres about the pin, which travels with the mesh.
- The fan's angle is theta(t) = -PITCHING_AMPL * sin(PITCHING_OMEGA * t) about +y (SU2's own sign). With
  the case writer's negative PITCHING_OMEGA this is A sin(2 pi pace t): it starts flat and the tip first
  moves towards -z. Row k of history.csv is the state at time k * TIME_STEP (SU2 places the mesh at iter * dt).
- DOWN stroke: d(theta)/dt > 0, the tip moving towards -z (the -z face meets the air).
  UP stroke: d(theta)/dt < 0, the tip moving towards +z (the +z face meets the air).
  There is no gravity in the simulation, so "down" is only this label: -z is taken as the floor side.
- Force across the face: N = Fx sin(theta) + Fz cos(theta) (along the fan's own +z).
- Forward push: minus the mean of Fx (the air is pushed towards +x, from grip to tip at mid-stroke).
- Sideways force: the mean of Fz in the room's frame.
- Power into the air: minus the mean of M * d(theta)/dt, with M the moment about the turning axis,
  M = CMy - d * N for an axis a distance d below the pin (MOTION_ORIGIN = -d 0 0).
- The second down-and-up is rows 200 to 399 at 200 steps each. It holds the end of one down stroke, a
  whole up stroke and the start of the next down stroke; the two down pieces are counted together.
"""

import argparse
import json
import math
import pathlib
import sys

import numpy as np

CAP_FRACTION_LIMIT = 0.05


def load_history(path):
    with open(path) as fh:
        names = [c.strip().strip('"') for c in fh.readline().split(",")]
    data = np.atleast_2d(np.loadtxt(path, delimiter=",", skiprows=1))
    return {name: data[:, i] for i, name in enumerate(names)}


def read_cfg(path):
    cfg = {}
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.split("%")[0]
        if "=" in line:
            key, value = line.split("=", 1)
            cfg[key.strip()] = value.strip()
    return cfg


def motion_from_cfg(cfg):
    """The swing as SU2 was told it: angle amplitude (rad), signed rate (rad/s), time step, axis offset."""
    ampl = [float(v) for v in cfg["PITCHING_AMPL"].split()]
    omega = [float(v) for v in cfg["PITCHING_OMEGA"].split()]
    origin = [float(v) for v in cfg["MOTION_ORIGIN"].split()]
    if any(abs(v) > 0 for v in (ampl[0], ampl[2], omega[0], omega[2], origin[1], origin[2])):
        raise ValueError("this reader handles a swing about y with the axis on the x axis only")
    rate = -omega[1]
    dt = float(cfg["TIME_STEP"])
    return {
        "amplitude_rad": math.radians(ampl[1]),
        "rate_rad_s": rate,
        "pace_per_s": abs(rate) / (2 * math.pi),
        "time_step_s": dt,
        "steps_per_cycle": round(2 * math.pi / (abs(rate) * dt)),
        "axis_below_pin_m": -origin[0],
        "inner_iter_cap": int(cfg["INNER_ITER"]),
        "conv_start_iter": int(cfg.get("CONV_STARTITER", "0")),
    }


def angle(motion, rows):
    """theta and d(theta)/dt at the given history rows."""
    t = np.asarray(rows) * motion["time_step_s"]
    a, w = motion["amplitude_rad"], motion["rate_rad_s"]
    return a * np.sin(w * t), a * w * np.cos(w * t)


def convergence(history, motion, rows):
    """ADR-0015 row S3: how many inner iterations each step used, and whether the run is usable."""
    used = history["Inner_Iter"][rows] + 1
    at_cap = float(np.mean(used >= motion["inner_iter_cap"]))
    median = float(np.median(used))
    at_minimum = median <= motion["conv_start_iter"] + 2
    return {
        "median_inner_iterations": median,
        "fraction_of_steps_at_cap": at_cap,
        "typical_step_at_minimum": bool(at_minimum),
        "passes_S3": bool(at_cap <= CAP_FRACTION_LIMIT and not at_minimum),
    }


def weighted_mean(values, weight):
    return float((weight * values).sum() / weight.sum())


def run_numbers(history, motion, cycle=2):
    """The numbers of ADR-0015 row S21 for one down-and-up (counted from 1), in newtons and watts."""
    n = motion["steps_per_cycle"]
    rows = np.arange((cycle - 1) * n, cycle * n)
    if len(history["CFx"]) < cycle * n:
        raise ValueError(
            f"history has {len(history['CFx'])} steps; down-and-up {cycle} needs {cycle * n}"
        )
    theta, rate = angle(motion, rows)
    fx, fy, fz, my = (history[k][rows] for k in ("CFx", "CFy", "CFz", "CMy"))
    across = fx * np.sin(theta) + fz * np.cos(theta)
    power = -(my - motion["axis_below_pin_m"] * across) * rate
    tiny = 1e-9 * motion["amplitude_rad"] * abs(motion["rate_rad_s"])
    down = np.where(rate > tiny, 1.0, np.where(rate < -tiny, 0.0, 0.5))
    period = n * motion["time_step_s"]
    out = {}
    for label, weight in (("down", down), ("up", 1 - down), ("both", np.ones(n))):
        part = across[weight > 0]
        out[label] = {
            "peak_force_across_face_N": float(np.abs(part).max()),
            "peak_force_across_face_signed_N": float(part[np.abs(part).argmax()]),
            "forward_push_N": -weighted_mean(fx, weight),
            "sideways_force_N": weighted_mean(fz, weight),
            "force_along_axis_y_N": weighted_mean(fy, weight),
            "power_W": weighted_mean(power, weight),
            "work_J": weighted_mean(power, weight) * period * (1.0 if label == "both" else 0.5),
        }
    out["cycle"] = cycle
    out["pace_per_s"] = motion["pace_per_s"]
    out["convergence"] = convergence(history, motion, rows)
    return out


def scale_force(value, pace_from, pace_to):
    """A force at another pace: forces go with the square of the pace."""
    return value * (pace_to / pace_from) ** 2


def scale_power(value, pace_from, pace_to):
    """A power at another pace: power goes with the cube of the pace."""
    return value * (pace_to / pace_from) ** 3


def pace_for_power(power, pace, target_power):
    """The pace at which this shape would take target_power, given its power at one pace."""
    return pace * (target_power / power) ** (1 / 3)


def scale_numbers(numbers, pace_to):
    """A run's numbers worked out for another pace (same swing angle and turning axis)."""
    pace = numbers["pace_per_s"]
    out = {"cycle": numbers["cycle"], "pace_per_s": pace_to, "convergence": numbers["convergence"]}
    for label in ("down", "up", "both"):
        out[label] = {}
        for key, value in numbers[label].items():
            if key == "power_W":
                out[label][key] = scale_power(value, pace, pace_to)
            else:
                out[label][key] = scale_force(value, pace, pace_to)
    return out


def text_table(numbers):
    rows = (
        ("Peak force across the face, mN", "peak_force_across_face_N"),
        ("Forward push, mN", "forward_push_N"),
        ("Sideways force (room z), mN", "sideways_force_N"),
        ("Power into the air, mW", "power_W"),
        ("Work on the air, mJ", "work_J"),
    )
    lines = [
        f"Down-and-up {numbers['cycle']}, at {numbers['pace_per_s']:.3g} down-and-ups a second"
    ]
    lines.append(f"{'':34s}{'down':>10s}{'up':>10s}{'both':>10s}")
    for title, key in rows:
        cells = "".join(f"{numbers[s][key] * 1e3:10.3f}" for s in ("down", "up", "both"))
        lines.append(f"{title:34s}{cells}")
    c = numbers["convergence"]
    lines.append(
        f"Inner iterations: median {c['median_inner_iterations']:.0f}; {c['fraction_of_steps_at_cap'] * 100:.0f} %"
        f" of steps stopped at the cap. Row S3: {'passes' if c['passes_S3'] else 'FAILS - do not use the numbers'}"
    )
    return "\n".join(lines)


def read_run(folder, cycle=2):
    folder = pathlib.Path(folder)
    motion = motion_from_cfg(read_cfg(folder / "case.cfg"))
    return run_numbers(load_history(folder / "history.csv"), motion, cycle), motion


def partial_text(folder):
    """What can be said of a run that has not reached the down-and-up asked for."""
    folder = pathlib.Path(folder)
    motion = motion_from_cfg(read_cfg(folder / "case.cfg"))
    history = load_history(folder / "history.csv")
    rows = np.arange(len(history["CFx"]))
    theta, _ = angle(motion, rows)
    across = history["CFx"] * np.sin(theta) + history["CFz"] * np.cos(theta)
    c = convergence(history, motion, rows)
    return (
        f"{len(rows)} time steps read ({len(rows) / motion['steps_per_cycle']:.3f} of a down-and-up)."
        f" At the last step: angle {math.degrees(theta[-1]):.2f} degrees,"
        f" force across the face {across[-1] * 1e3:.2f} mN, Fx {history['CFx'][-1] * 1e3:.2f} mN.\n"
        f"Inner iterations: median {c['median_inner_iterations']:.0f};"
        f" {c['fraction_of_steps_at_cap'] * 100:.0f} % of steps stopped at the cap of {motion['inner_iter_cap']}."
    )


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("folder")
    ap.add_argument(
        "--cycle", type=int, default=2, help="which down-and-up to read, counted from 1"
    )
    ap.add_argument("--to-pace", type=float, help="also give the numbers worked out for this pace")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        numbers, motion = read_run(a.folder, a.cycle)
    except ValueError as short:
        print(f"Not enough of the run to report: {short}\n{partial_text(a.folder)}")
        return 2
    results = [numbers] + ([scale_numbers(numbers, a.to_pace)] if a.to_pace else [])
    if a.json:
        print(json.dumps({"motion": motion, "results": results}, indent=1))
    else:
        print(
            f"Swing: {math.degrees(motion['amplitude_rad']):.2f} degrees each way,"
            f" axis {motion['axis_below_pin_m'] * 1e3 + 0.0:.0f} mm below the pin"
        )
        for r in results:
            print(text_table(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
