"""Turn the tracks of track.py into stroke timing and heights (throwaway spike).

Usage: python3 analyse.py            (writes results/ next to this file)

What is measured is the tip mark's height above or below the line through the two arm bands.
Side-view clips: the scale (px per cm) comes from the bands and the mark is seen above the arm
line only. Second-view clips: the mark is seen above and below, but the scale is not trusted,
so heights are given as a share of the height at the top. Angles are a reading of those
heights under stated assumptions, not a measurement (see README).
"""

import csv
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
from scipy.signal import medfilt

matplotlib.use("Agg")
import itertools

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
REAL_FPS = 120.0
ARM_BAND_CM = 23.0
FOCAL_PX = 1500.0  # assumed; 1200 and 1900 are tried for the bracket

# fan: taped tip-to-pin cm, taped pin-to-wrist-band cm, side-view (clip, first, last frame), second-view (clip, first,
# last frame) or None where the second view failed its overlay check. Frame ranges are the
# steady swinging, chosen by eye from the track plots.
FANS = {
    "print": (22.5, 7.0, ("print_side", 1050, 1700), ("print_second", 150, 1120)),
    "large": (32.0, 9.5, ("large_side", 400, 1450), None),
    "small": (19.0, 8.5, ("small_side", 300, 1650), ("small_second", 200, 1000)),
}
EXTRA_SIDE = {"print_side_early": (22.5, 7.0, ("print_side", 180, 400))}


def load(key, first, last):
    """Track rows of one clip between two frames, in the arm's own axes."""
    d = np.genfromtxt(HERE / "tracks" / f"{key}.csv", delimiter=",", names=True)
    d = d[(d["frame"] >= first) & (d["frame"] <= last)]
    wrist = np.c_[medfilt(d["wrist_x"], 9), medfilt(d["wrist_y"], 9)]
    elbow = np.c_[medfilt(d["elbow_x"], 9), medfilt(d["elbow_y"], 9)]
    span = np.linalg.norm(wrist - elbow, axis=1)
    along_dir = (wrist - elbow) / span[:, None]
    up_dir = np.c_[along_dir[:, 1], -along_dir[:, 0]] * np.sign(along_dir[:, :1])
    rel = np.c_[d["tip_x"], d["tip_y"]] - wrist
    return {
        "frame": d["frame"].astype(int),
        "t": d["frame"] / REAL_FPS,
        "wrist": wrist,
        "scale": span / ARM_BAND_CM,
        "along_px": (rel * along_dir).sum(1),
        "perp_px": (rel * up_dir).sum(1),
        "seen": np.isfinite(d["tip_x"]),
        "sharp": d["tip_sharp_area"] >= 25,
    }


def not_alone(t, h, max_dh, max_dt=0.03):
    """True where a point has a neighbour close in time and height (drops stray picks)."""
    keep = np.zeros(len(t), bool)
    for i in range(len(t)):
        for j in (i - 1, i + 1):
            if 0 <= j < len(t) and abs(t[j] - t[i]) <= max_dt and abs(h[j] - h[i]) <= max_dh:
                keep[i] = True
    return keep


def extremes(t, h, kind, min_points=4, gap_s=0.1):
    """One (time, height, n) per run of points on one side: the top (kind=+1) or bottom."""
    out = []
    if len(t) == 0:
        return np.zeros((0, 3))
    breaks = np.where(np.diff(t) > gap_s)[0] + 1
    for st, sh in zip(np.split(t, breaks), np.split(h, breaks), strict=False):
        if len(st) < min_points:
            continue
        near = sh * kind >= np.max(sh * kind) - 0.2 * np.ptp(sh) - 1e-9
        tt, hh = st[near], sh[near]
        k = np.argmax(sh * kind)
        best = (st[k], sh[k])
        if len(tt) >= 4:
            c = np.polyfit(tt - tt.mean(), hh, 2)
            if c[0] * kind < 0:
                t0 = -c[1] / (2 * c[0])
                if tt[0] - tt.mean() <= t0 <= tt[-1] - tt.mean():
                    best = (tt.mean() + t0, np.polyval(c, t0))
        out.append((best[0], best[1], len(st)))
    return np.array(out)


def angle_from_height(share, kappa):
    """Roll angle (rad, -90..90) whose picture height is `share` of the radius.

    kappa is radius / camera distance, positive when the mark is nearer the camera at level
    (the picture is then larger there), negative when it is farther.
    """
    share = np.asarray(share, float)
    phi = np.arcsin(np.clip(share, -1, 1))
    for _ in range(30):
        phi = np.arcsin(np.clip(share * (1 - kappa * np.cos(phi)), -1, 1))
    return phi


def mean_sd(x, digits=3):
    x = np.asarray(x, float)
    return [round(float(np.mean(x)), digits), round(float(np.std(x)), digits), len(x)]


def pace(periods):
    """Median pace, the pace at the quartiles of the period, and the count."""
    q1, med, q3 = np.percentile(periods, [25, 50, 75])
    return [round(1 / med, 2), round(1 / q3, 2), round(1 / q1, 2), len(periods)]


def side_view(clip, radius_cm, pin_cm):
    """Scale, reach check, top heights, pace and hand travel from a side view."""
    d = load(*clip)
    scale = float(np.nanmedian(d["scale"]))
    ok = d["seen"] & d["sharp"]
    t, h, a = d["t"][ok], d["perp_px"][ok] / scale, d["along_px"][ok] / scale
    reach_all = np.hypot(h, a - pin_cm)
    keep = not_alone(t, h, max_dh=6.0) & (reach_all <= radius_cm + 6.0)
    t, h, a = t[keep], h[keep], a[keep]
    tops = extremes(t, h, +1, min_points=6)
    periods = np.diff(tops[:, 0])
    periods = periods[(periods > 0.15) & (periods < 0.6)]
    kappa = -radius_cm * scale / FOCAL_PX  # the mark is on the far side of the arm at level
    wrist_cm = -(d["wrist"][:, 1] - np.nanmedian(d["wrist"][:, 1])) / scale
    travel, wrist_at_top = [], []
    for t0, t1 in zip(tops[:-1, 0], tops[1:, 0], strict=False):
        m = (d["t"] >= t0) & (d["t"] < t1)
        if 0.15 < t1 - t0 < 0.6:
            travel.append(np.nanmax(wrist_cm[m]) - np.nanmin(wrist_cm[m]))
            start = wrist_cm[m][:3].mean()
            wrist_at_top.append((start - np.nanmin(wrist_cm[m])) / max(travel[-1], 1e-6))
    top_share = tops[:, 1] / radius_cm
    result = {
        "clip": clip[0],
        "frames": list(clip[1:]),
        "scale_px_per_cm": round(scale, 2),
        "tip_seen_sharp_share_of_frames": round(float(ok.mean()), 3),
        "points_dropped_as_stray": int((~keep).sum()),
        "points_dropped_beyond_taped_plus_6cm": int((reach_all > radius_cm + 6.0).sum()),
        "tops": len(tops),
        "top_height_cm": mean_sd(tops[:, 1], 1),
        "top_height_cm_min_max": [
            float(tops[:, 1].min().round(1)),
            float(tops[:, 1].max().round(1)),
        ],
        "tip_height_max_cm": round(float(h.max()), 1),
        "tip_from_pin_estimate_max_cm": round(float(np.hypot(h, a - pin_cm).max()), 1),
        "tip_along_arm_at_top_minus_pin_cm": mean_sd(
            [a[np.argmin(np.abs(t - t0))] - pin_cm for t0 in tops[:, 0]], 1
        ),
        "tip_height_within_taped_plus_4cm": bool(h.max() <= radius_cm + 4.0),
        "top_angle_reading_deg": mean_sd(np.degrees(angle_from_height(top_share, kappa)), 1),
        "pace_per_s": pace(periods),
        "wrist_band_travel_cm": mean_sd(travel, 1),
        "wrist_height_at_tip_top_0low_1high": mean_sd(wrist_at_top, 2),
    }
    return result, (d, t, h, tops, wrist_cm)


def harmonic_design(theta, n_harm=2):
    cols = [np.ones_like(theta)]
    for n in range(1, n_harm + 1):
        cols += [np.cos(2 * np.pi * n * theta), np.sin(2 * np.pi * n * theta)]
    return np.stack(cols, axis=1)


def second_view(clip, radius_cm):
    """Timing and height shares from a second view; angles as a reading with a bracket."""
    d = load(*clip)
    ok = d["seen"]
    t, h = d["t"][ok], d["perp_px"][ok]
    frames = d["frame"][ok]
    keep = not_alone(t, h, max_dh=70.0)
    rough_top = np.percentile(h[keep], 90)
    keep &= (h > 0.25 * rough_top) | (h < -0.45 * rough_top)
    t, h, frames = t[keep], h[keep], frames[keep]
    tops = extremes(t[h > 0], h[h > 0], +1, min_points=5)
    bots = extremes(t[h < 0], h[h < 0], -1, min_points=3)
    cycles = []
    for a, b in itertools.pairwise(tops):
        inside = bots[(bots[:, 0] > a[0]) & (bots[:, 0] < b[0])]
        period = b[0] - a[0]
        if 0.15 < period < 0.6 and len(inside) == 1:
            cycles.append((a[0], period, a[1], inside[0][1], (inside[0][0] - a[0]) / period))
    cycles = np.array(cycles)
    top_px = float(np.median(cycles[:, 2]))
    bot_px = float(np.median(cycles[:, 3]))
    scale_bands = float(np.nanmedian(d["scale"]))

    def read(heights, top_deg=90.0, axis_cm=0.0, focal=FOCAL_PX):
        """Angle reading: the top is at top_deg and the roll line axis_cm above the arm line."""
        v0 = axis_cm * scale_bands
        big = (top_px - v0) / np.sin(np.radians(top_deg))
        return angle_from_height((np.asarray(heights) - v0) / big, big / focal)

    phi = read(h)
    theta = np.full(len(t), np.nan)
    for t0, period, *_ in cycles:
        m = (t >= t0) & (t < t0 + period)
        theta[m] = (t[m] - t0) / period
    m = np.isfinite(theta)
    coef, *_ = np.linalg.lstsq(harmonic_design(theta[m]), phi[m], rcond=None)
    resid = phi[m] - harmonic_design(theta[m]) @ coef
    fine = np.linspace(0, 1, 2001)
    wave = harmonic_design(fine) @ coef
    rate = np.gradient(wave, fine) / cycles[:, 1].mean()
    hcoef, *_ = np.linalg.lstsq(harmonic_design(theta[m]), h[m] / top_px, rcond=None)

    gap_down, gap_up, gap_s = [], [], []
    for t0, period, _, _, share in cycles:
        tb = t0 + share * period
        for lo, hi, store in ((t0, tb, gap_down), (tb, t0 + period, gap_up)):
            seg = (t >= lo - 0.02) & (t <= hi + 0.02)
            ts, ps, hs = t[seg], phi[seg], h[seg]
            cross = np.where(np.sign(hs[:-1]) != np.sign(hs[1:]))[0]
            if len(cross) == 1 and ts[cross[0] + 1] - ts[cross[0]] < 0.15:
                k = cross[0]
                store.append(abs(ps[k + 1] - ps[k]) / (ts[k + 1] - ts[k]))
                gap_s.append(ts[k + 1] - ts[k])

    bracket = {}
    for top_deg in (70.0, 90.0):
        for axis_cm in (-2.0, 0.0, 2.0):
            for focal in (1200.0, 1900.0):
                v0 = axis_cm * scale_bands
                share = (bot_px - v0) * np.sin(np.radians(top_deg)) / (top_px - v0)
                val = float(np.degrees(read([bot_px], top_deg, axis_cm, focal)[0]))
                key = f"top{top_deg:.0f}_axis{axis_cm:+.0f}cm_f{focal:.0f}"
                bracket[key] = round(val, 1) if abs(share) < 1.0 else "not possible"
    a1 = float(np.hypot(coef[1], coef[2]))
    a2 = float(np.hypot(coef[3], coef[4]))
    result = {
        "clip": clip[0],
        "frames": list(clip[1:]),
        "tip_seen_share_of_frames": round(float(ok.mean()), 3),
        "points_kept": len(t),
        "points_dropped_as_stray": int(ok.sum() - len(t)),
        "cycles": len(cycles),
        "pace_per_s": pace(cycles[:, 1]),
        "down_share_of_cycle": mean_sd(cycles[:, 4]),
        "top_height_px": mean_sd(cycles[:, 2], 0),
        "bottom_height_px": mean_sd(cycles[:, 3], 0),
        "bottom_over_top": mean_sd(cycles[:, 3] / cycles[:, 2]),
        "scale_from_bands_px_per_cm": round(scale_bands, 2),
        "top_height_cm_at_band_scale": round(top_px / scale_bands, 1),
        "top_exceeds_taped_radius_by_cm": round(top_px / scale_bands - radius_cm, 1),
        "reading_bottom_deg": mean_sd(np.degrees(read(cycles[:, 3])), 1),
        "reading_bottom_bracket_deg": bracket,
        "reading_wave_mean_deg": round(float(np.degrees(coef[0])), 1),
        "reading_first_harmonic_deg": round(float(np.degrees(a1)), 1),
        "reading_second_harmonic_deg": round(float(np.degrees(a2)), 1),
        "reading_second_over_first": round(a2 / a1, 3),
        "reading_wave_rms_miss_deg": round(float(np.degrees(np.sqrt(np.mean(resid**2)))), 1),
        "reading_wave_peak_down_deg_per_s": round(float(np.degrees(-rate.min())), 0),
        "reading_wave_peak_up_deg_per_s": round(float(np.degrees(rate.max())), 0),
        "reading_speed_across_unseen_middle_down_deg_per_s": mean_sd(np.degrees(gap_down), 0),
        "reading_speed_across_unseen_middle_up_deg_per_s": mean_sd(np.degrees(gap_up), 0),
        "unseen_middle_s": mean_sd(gap_s),
        "height_wave_second_over_first": round(
            float(np.hypot(hcoef[3], hcoef[4]) / np.hypot(hcoef[1], hcoef[2])), 3
        ),
        "phase_bins_with_points_of_36": int(
            np.sum(np.histogram(theta[m], bins=36, range=(0, 1))[0] > 0)
        ),
    }
    return result, (d, t, h, frames, phi, theta, cycles, fine, wave, top_px)


def write_csv(name, pack):
    d, _t, h, frames, phi, _theta, cycles, fine, wave, top_px = pack
    seen = {int(f): (hh, pp) for f, hh, pp in zip(frames, h, phi, strict=False)}
    header = (
        "frame t_s tip_height_over_top_height phi_deg_reading near_top_not_resolved "
        "cycle_phase phi_deg_wave"
    )
    with (OUT / f"phi_{name}.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header.split())
        for fr in d["frame"]:
            row = [int(fr), f"{fr / REAL_FPS:.5f}", "", "", "", "", ""]
            if int(fr) in seen:
                hh, pp = seen[int(fr)]
                row[2] = f"{hh / top_px:.3f}"
                row[3] = f"{np.degrees(pp):.1f}"
                row[4] = int(hh / top_px > 0.94)
            for t0, period, *_ in cycles:
                if t0 <= fr / REAL_FPS < t0 + period:
                    th = (fr / REAL_FPS - t0) / period
                    row[5] = f"{th:.4f}"
                    row[6] = f"{np.degrees(np.interp(th, fine, wave)):.1f}"
            w.writerow(row)


def figure(name, radius_cm, side_pack, second_pack):
    fig, ax = plt.subplots(2, 2, figsize=(14, 9))
    d, t, h, tops, wrist_cm = side_pack
    ax[0, 0].plot(t, h, ".", ms=3, label="tip mark above the arm line (cm)")
    ax[0, 0].plot(tops[:, 0], tops[:, 1], "rv", ms=4, label="tops")
    ax[0, 0].plot(d["t"], wrist_cm, "-", lw=0.8, label="wrist band height (cm)")
    ax[0, 0].axhline(radius_cm, color="r", lw=0.7, label="taped tip to pin")
    ax[0, 0].set_title("side view (scale from the arm bands)")
    ax[0, 0].set_xlabel("real time (s)")
    ax[0, 0].legend(fontsize=7)
    if second_pack is None:
        for a in (ax[0, 1], ax[1, 0], ax[1, 1]):
            a.text(0.5, 0.5, "second view: not tracked reliably", ha="center")
    else:
        _, t2, h2, _, phi, theta, cycles, fine, wave, top_px = second_pack
        ax[0, 1].plot(t2, h2 / top_px, ".", ms=3)
        ax[0, 1].plot(cycles[:, 0], cycles[:, 2] / top_px, "rv", ms=4)
        ax[0, 1].plot(cycles[:, 0] + cycles[:, 4] * cycles[:, 1], cycles[:, 3] / top_px, "r^", ms=4)
        ax[0, 1].set_title("second view: tip height as a share of the height at the top")
        ax[0, 1].set_xlabel("real time (s)")
        m = np.isfinite(theta)
        ax[1, 0].plot(theta[m], h2[m] / top_px, ".", ms=3)
        ax[1, 0].set_title("second view: all cycles laid over one another (height share)")
        ax[1, 0].set_xlabel("share of the cycle since the top")
        ax[1, 1].plot(theta[m], np.degrees(phi[m]), ".", ms=3, label="reading of the height")
        ax[1, 1].plot(fine, np.degrees(wave), "k-", label="sine plus second harmonic")
        ax[1, 1].set_title("angle READING (top taken as upright, roll line on the arm line)")
        ax[1, 1].set_xlabel("share of the cycle since the top")
        ax[1, 1].set_ylabel("deg from level")
        ax[1, 1].legend(fontsize=7)
    for a in ax.flat:
        a.grid(alpha=0.4)
    fig.suptitle(f"{name} fan")
    fig.tight_layout()
    fig.savefig(OUT / f"stroke_{name}.png", dpi=70)
    plt.close(fig)


def main(argv=None):
    OUT.mkdir(exist_ok=True)
    results = {}
    for name, (radius_cm, pin_cm, side, second) in FANS.items():
        side_result, side_pack = side_view(side, radius_cm, pin_cm)
        results[name] = {"taped_tip_to_pin_cm": radius_cm, "side": side_result, "second": None}
        second_pack = None
        if second is not None:
            results[name]["second"], second_pack = second_view(second, radius_cm)
            write_csv(name, second_pack)
        figure(name, radius_cm, side_pack, second_pack)
    for name, (radius_cm, pin_cm, side) in EXTRA_SIDE.items():
        side_result = side_view(side, radius_cm, pin_cm)[0]
        results[name] = {"taped_tip_to_pin_cm": radius_cm, "side": side_result}
    text = json.dumps(results, indent=1)
    (OUT / "summary.json").write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
