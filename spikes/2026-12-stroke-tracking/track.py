"""Track the red tip mark and the two arm bands in the stroke clips (throwaway spike).

Usage: python3 track.py <clip-key> [--overlays DIR]
Writes tracks/<clip-key>.csv next to this file. Clip keys are in CLIPS below.
"""

import argparse
import csv
import math
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
VIDEO_DIR = Path("/Users/gclinger/Projects/fan-optimization/spikes/stroke_videos")
REAL_FPS = 120.0
ARM_BAND_CM = 23.0
AXIS_CLEARANCE_CM = 3.5
BLURRED_CLEARANCE_CM = 6.5

# Each entry: file, taped tip-to-pin distance (cm), taped pin-to-wrist distance (cm), and
# on which side of the elbow band the wrist band is in the picture (+1 right, -1 left,
# 0 where the elbow band is out of frame).
CLIPS = {
    "print_side": ("print_fan/PXL_20261222_223418813.mp4", 22.5, 7.0, +1),
    "print_second": ("print_fan/PXL_20261222_230946515.mp4", 22.5, 7.0, -1),
    "print_front": ("print_fan/PXL_20261222_232752977.mp4", 22.5, 7.0, 0),
    "large_side": ("large_fan/PXL_20261222_223135063.mp4", 32.0, 9.5, +1),
    "large_second": ("large_fan/PXL_20261222_233148099.mp4", 32.0, 9.5, -1),
    "small_side": ("small_fan/PXL_20261222_223301301.mp4", 19.0, 8.5, +1),
    "small_second": ("small_fan/PXL_20261222_233041654.mp4", 19.0, 8.5, -1),
}

MAX_CANDIDATES = 8
MAX_GAP_FRAMES = 45
MAX_SPEED_PX = 90.0
GAP_COST = 0.35


def red_masks(frame):
    """Saturated red (the tape, sharp) and a looser pink-red (the tape, motion-blurred)."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    strict = ((hue <= 7) | (hue >= 170)) & (sat >= 135) & (val >= 70)
    loose = ((hue <= 4) | (hue >= 172)) & (sat >= 75) & (val >= 70)
    return strict.astype(np.uint8), (strict | loose).astype(np.uint8)


def blobs(mask, min_area, strict=None):
    """Connected red regions as (cx, cy, area, w, h, strict_area) rows."""
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, labels, stats, cent = cv2.connectedComponentsWithStats(mask, connectivity=8)
    sharp = np.bincount(labels[strict > 0], minlength=n) if strict is not None else stats[:, 4]
    out = []
    for i in range(1, n):
        area = stats[i, cv2.CC_STAT_AREA]
        if area >= min_area:
            out.append(
                (
                    cent[i, 0],
                    cent[i, 1],
                    float(area),
                    float(stats[i, cv2.CC_STAT_WIDTH]),
                    float(stats[i, cv2.CC_STAT_HEIGHT]),
                    float(sharp[i]),
                )
            )
    return out


def pick_bands(found, wrist_side):
    """Choose the wrist and elbow bands among red blobs; return (wrist, elbow) or None."""
    big = [b for b in found if b[2] >= 150]
    best = None
    for a in big:
        for b in big:
            if a is b or (a[0] - b[0]) * wrist_side <= 0:
                continue
            dx, dy = a[0] - b[0], a[1] - b[1]
            dist = math.hypot(dx, dy)
            tall = a[4] > 1.1 * a[3] and b[4] > 1.1 * b[3]
            if 180 < dist < 480 and abs(dy) < 0.45 * dist and tall:
                score = min(a[2], b[2])
                if best is None or score > best[0]:
                    best = (score, a, b)
    if best is None:
        return None
    return best[1], best[2]


def detect(path, has_bands, reach_cm, pin_cm):
    """Per frame: the bands and the red blobs that could be the tip mark."""
    cap = cv2.VideoCapture(str(path))
    rows = []
    bands = None
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        strict, loose = red_masks(frame)
        found = blobs(strict, 25)
        blurred = blobs(loose, 40, strict)
        row = {"wrist": None, "elbow": None, "cands": [], "bands_seen": False}
        if has_bands:
            new = pick_bands(found, has_bands)
            row["bands_seen"] = new is not None
            if new is None:
                new = bands
            if new is not None:
                bands = new
                wrist, elbow = np.array(new[0][:2]), np.array(new[1][:2])
                row["wrist"], row["elbow"] = wrist, elbow
                row["band_size"] = (new[0][3], new[0][4], new[1][3], new[1][4])
                span = np.linalg.norm(wrist - elbow)
                scale = span / ARM_BAND_CM
                hand = wrist + (wrist - elbow) / span * pin_cm * scale
                for b in blurred:
                    p = np.array(b[:2])
                    r_hand = np.linalg.norm(p - hand)
                    near_band = (
                        np.linalg.norm(p - wrist) < 4.5 * scale
                        or np.linalg.norm(p - elbow) < 6.0 * scale
                    )
                    if near_band or r_hand > (reach_cm + 8.0) * scale:
                        continue
                    above = (wrist[0] - elbow[0]) * (p[1] - wrist[1]) - (wrist[1] - elbow[1]) * (
                        p[0] - wrist[0]
                    )
                    if has_bands > 0 and above > 0:
                        continue
                    clearance = AXIS_CLEARANCE_CM if b[5] >= 25 else BLURRED_CLEARANCE_CM
                    if abs(above) / span < clearance * scale:
                        continue
                    if np.dot(p - wrist, wrist - elbow) / span < -4.0 * scale:
                        continue
                    row["cands"].append(b)
        else:
            row["cands"] = [b for b in found if b[2] >= 60]
        row["all"] = list(row["cands"])
        rows.append(row)
    drop_static(rows)
    return rows


def drop_static(rows, half_window=150, tol_px=6.0, min_share=0.3):
    """Remove red things that stay put (tape roll, meter buttons): the tip mark never does."""
    for i, row in enumerate(rows):
        keep = []
        for c in row["cands"]:
            hits = 0
            span = range(max(0, i - half_window), min(len(rows), i + half_window + 1))
            for j in span:
                if any(math.hypot(c[0] - o[0], c[1] - o[1]) < tol_px for o in rows[j]["all"]):
                    hits += 1
            if hits < min_share * len(span):
                keep.append(c)
        row["kept"] = keep
    for row in rows:
        row["cands"] = sorted(row.pop("kept"), key=lambda b: -b[2])[:MAX_CANDIDATES]


def link(rows):
    """Best chain of candidates over time (dynamic programming, gaps allowed)."""
    nodes = [(i, c) for i, row in enumerate(rows) for c in row["cands"]]
    if not nodes:
        return {}
    gain = [min(1.0, n[1][2] / 300.0) + 0.3 for n in nodes]
    best = list(gain)
    back = [-1] * len(nodes)
    start_of_frame = {}
    for k, (i, _) in enumerate(nodes):
        start_of_frame.setdefault(i, k)
    for k, (i, c) in enumerate(nodes):
        j = k - 1
        while j >= 0 and i - nodes[j][0] <= MAX_GAP_FRAMES:
            pi, pc = nodes[j]
            gap = i - pi
            if gap > 0:
                dist = math.hypot(c[0] - pc[0], c[1] - pc[1])
                if dist <= MAX_SPEED_PX * min(gap, 8) + 15:
                    size = abs(math.log(c[2] / pc[2]))
                    cost = (
                        GAP_COST * (gap - 1) + 0.5 * (dist / gap / MAX_SPEED_PX) ** 2 + 0.15 * size
                    )
                    total = best[j] + gain[k] - cost
                    if total > best[k]:
                        best[k], back[k] = total, j
            j -= 1
    k = int(np.argmax(best))
    chain = {}
    while k >= 0:
        chain[nodes[k][0]] = nodes[k][1]
        k = back[k]
    return chain


def link_all(rows, min_points=6):
    """Chains over the whole clip: the best one, then the best of what is left, and so on."""
    rows = [dict(r) for r in rows]
    merged = {}
    while True:
        chain = link(rows)
        if len(chain) < min_points:
            return merged
        merged.update(chain)
        for i in range(min(chain), max(chain) + 1):
            rows[i]["cands"] = []


def write_csv(key, rows, chain):
    out = HERE / "tracks" / f"{key}.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(
            [
                "frame",
                "t_s",
                "bands_seen",
                "wrist_x",
                "wrist_y",
                "elbow_x",
                "elbow_y",
                "wrist_w",
                "wrist_h",
                "elbow_w",
                "elbow_h",
                "tip_x",
                "tip_y",
                "tip_area",
                "tip_w",
                "tip_h",
                "tip_sharp_area",
            ]
        )
        for i, row in enumerate(rows):
            line = [i, f"{i / REAL_FPS:.5f}", int(row.get("bands_seen", False))]
            for name in ("wrist", "elbow"):
                p = row[name]
                line += ["", ""] if p is None else [f"{p[0]:.1f}", f"{p[1]:.1f}"]
            size = row.get("band_size")
            line += [""] * 4 if size is None else [f"{v:.0f}" for v in size]
            c = chain.get(i)
            line += [""] * 6 if c is None else [f"{v:.1f}" for v in c]
            w.writerow(line)
    return out


def save_overlays(path, rows, chain, folder, count=30):
    """Small JPEGs with the tracked points drawn, for checking by eye."""
    folder.mkdir(parents=True, exist_ok=True)
    frames = sorted(chain)
    lo, hi = frames[0], frames[-1]
    want = set(np.linspace(lo, hi, count).astype(int).tolist())
    cap = cv2.VideoCapture(str(path))
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if i in want:
            row = rows[i]
            for name, colour in (("wrist", (255, 0, 0)), ("elbow", (255, 128, 0))):
                if row[name] is not None:
                    p = tuple(int(v) for v in row[name])
                    cv2.circle(frame, p, 14, colour, 3)
            for c in row["cands"]:
                cv2.circle(frame, (int(c[0]), int(c[1])), 10, (0, 255, 255), 1)
            if i in chain:
                c = chain[i]
                cv2.circle(frame, (int(c[0]), int(c[1])), 18, (0, 255, 0), 3)
            cv2.putText(frame, str(i), (20, 60), 0, 2, (0, 255, 255), 3)
            small = cv2.resize(frame, None, fx=0.4, fy=0.4)
            cv2.imwrite(str(folder / f"{i:05d}.jpg"), small, [cv2.IMWRITE_JPEG_QUALITY, 80])
        i += 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", choices=sorted(CLIPS))
    ap.add_argument("--overlays", type=Path)
    args = ap.parse_args(argv)
    rel, reach_cm, pin_cm, has_bands = CLIPS[args.clip]
    path = VIDEO_DIR / rel
    rows = detect(path, has_bands, reach_cm, pin_cm)
    chain = link_all(rows)
    out = write_csv(args.clip, rows, chain)
    banded = sum(r["wrist"] is not None for r in rows)
    print(f"{args.clip}: {len(rows)} frames, bands in {banded}, tip in {len(chain)} -> {out}")
    if args.overlays:
        save_overlays(path, rows, chain, args.overlays / args.clip)
    return 0


if __name__ == "__main__":
    sys.exit(main())
