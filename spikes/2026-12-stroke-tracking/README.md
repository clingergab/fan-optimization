# Spike: the operator's stroke, measured by tracking the tip mark (2026-12-22)

A throwaway experiment (CLAUDE.md §7.5). Nothing here is imported by `src/`, `scripts/` or `tests/`.

## The question

What is the operator's real fanning stroke, as a swing angle against time? Wanted, for each of the
three fans (printed flat fan, large store fan, small store fan):

1. the roll angle phi(t) of the fan about the forearm, from level, over at least 8 down-and-ups;
2. the angle at the top and at the bottom of the swing;
3. the pace in down-and-ups per real second;
4. how each cycle divides between the down stroke and the up stroke, and the peak angular speed of each;
5. whether the motion is close to a sine;
6. where the turning line is, relative to the pin.

The source is the slow-motion clips of `docs/phase_logs/v2_w0_ground_truth.md` section 8
(`spikes/stroke_videos/` in the main checkout, not in git). They are stored at 30 frames a second
and were filmed at a quarter speed, so one video frame is 1/120 s. The method is to track the red
tape mark on the fan's tip frame by frame, with the red bands on the wrist and near the elbow for
scale (23 cm apart) and for the hand's position. The fan's outline is not used: a first reading by
outline gave reaches larger than the fan (section 8).

## Prediction (written and committed before the tracker was run on any clip)

Written from section 8's by-eye readings only. No frame of these clips had been opened by this
spike when this was written.

| Quantity | Prediction |
|---|---|
| Top of the swing | 75° to 90° above level, all three fans |
| Bottom of the swing | 40° to 60° below level; the large fan nearer 40° |
| Whole swing | 120° to 150° |
| Pace, side-view clips | 2.6 to 3.0 down-and-ups a second |
| Pace, second-view clips | 3.2 to 3.5 a second (section 8's reading) |
| Share of the cycle spent going down | 42 % to 50 %: the down stroke a little quicker than the up stroke |
| Peak angular speed | 1000 to 1500 °/s; the down stroke's peak 10 % to 30 % above the up stroke's |
| Shape | Close to a sine: the second harmonic under 15 % of the fundamental |
| Turning line | Along the forearm, within 5 cm of the pin mark |
| Tracking | The tip mark is lost in 10 % to 30 % of frames, mostly where the fan passes level (edge-on to the side camera) and where it moves fastest (blur of 2 to 4 cm a frame). The side view alone cannot tell a roll past upright from one short of it; within about 20° of upright the angle is uncertain by 10° or more |

What would count as a surprise: a swing under 100°; a down share outside 35 % to 55 %; a turning
line more than 8 cm from the pin; a hand that travels more than 5 cm.

## How to run

From this folder, with the clips in `spikes/stroke_videos/` of the main checkout (path at the
top of `track.py`):

```
for k in print_side print_second large_side large_second small_side small_second; do
    python3 track.py $k --overlays /some/folder/outside/the/repo
done
python3 analyse.py
```

`track.py` writes `tracks/<clip>.csv` (wrist band, elbow band and tip mark per frame) and, with
`--overlays`, small pictures with the tracked points drawn. `analyse.py` reads the tracks and
writes `results/`: `summary.json` (every number below), `phi_<fan>.csv` and `stroke_<fan>.png`.
The tracks are committed, so `analyse.py` runs without the clips. Needs python3 with cv2,
numpy, scipy and matplotlib.

**How the tracker works.** Red pixels are grouped into blobs. The two arm bands are the pair of
tall red blobs the right distance apart. A blob can be the tip mark only if it is within the
taped tip-to-pin distance plus 8 cm of the hand, more than 3.5 cm off the line through the two
bands (this keeps out the red mark at the pin and the bands themselves), not on the forearm,
and not something that stays put (tape roll, meter buttons). One chain of blobs is then chosen
over the whole clip so that it never moves faster than a fan tip can; where the mark is hidden
the chain has a gap.

## Result

Run on 2026-12-22. Every number is in `results/summary.json`. "Reading" means an angle worked
out from a measured height under an assumption that is named; it is not a measurement.

### 1. What could be tracked

| Clip | Tip mark seen in | Overlay check (30 frames looked at) | Used for |
|---|---|---|---|
| Printed fan, side | 32 % of frames, only above the arm | 30 of 30 on the mark | scale, top height, pace, hand travel |
| Printed fan, second view | 58 % of frames, above and below the arm | 30 of 30 on the mark | timing, height shares |
| Large fan, side | 49 %, only above the arm | on the mark where the fan is up and sharp; about 10 of 30, all with the fan low and blurred, sit on the foil's pink sheen. Only sharp picks are used | top height, pace, hand travel |
| Large fan, second view | — | **Failed.** Below the arm the pick sits on the pin mark or the foil, the wrist band is hidden by the fan, and the camera moves | nothing |
| Small fan, side | 48 %, only above the arm | 27 of 30 on the mark; 3 strays at the hand, which the analysis drops | top height, pace, hand travel |
| Small fan, second view | 47 %, above and below | 26 of 30 on the mark; strays dropped | timing, height shares |
| Printed fan, from in front | — | **Not tracked.** The chain locked on the wrist band; the tip mark is a pink blur there | direction of the swing, by eye |

In every clip the mark is seen only near the top and the bottom of the swing, where the fan is
slow. Through the middle it is a blur: about 0.07 to 0.08 s of each half swing is unseen. In
the side views the mark is never seen below the arm: the tape does not show on that face.

### 2. Sanity checks

| Check | Printed | Large | Small |
|---|---|---|---|
| Side view: scale from the arm bands (px per cm) | 15.3 | 16.1 | 14.5 |
| Side view: greatest height of the mark above the arm line (cm) | 21.5 | 32.7 | 20.4 |
| Side view: greatest distance of the mark from where the pin should be (cm) | 22.4 | 33.0 | 22.2 |
| Taped tip to pin (cm) | 22.5 | 32 | 19 |
| Passes (within the taped distance plus 4 cm) | yes | yes | yes |
| Second view: height at the top at the arm-band scale, less the taped distance (cm) | +1.3 | not tracked | **+5.0** |

The side-view scale holds: the mark reaches the taped distance and does not pass it. The
second-view scale does **not** hold for the small fan (the mark would be 5 cm farther out than
the fan is long), so the arm is not square to that camera and no length in cm is taken from the
second views. They are used for timing and for heights as a share of the height at the top.

### 3. Measured

| Quantity | Printed | Large | Small | From |
|---|---|---|---|---|
| Pace, side-view clip (down-and-ups a second; median, quartiles) | 3.70 (3.54–3.87), 18 cycles | 2.96 (2.75–3.03), 23 cycles | 3.39 (3.32–3.53), 37 cycles | time from top to top |
| Pace, second-view clip | 3.24 (3.08–3.38), 25 cycles | not tracked | 3.65 (3.59–3.77), 14 cycles | time from top to top |
| Share of the cycle from top to bottom (the down stroke) | 0.48 ± 0.06 | not measured | 0.545 ± 0.03 | second view, times of the highest and lowest point of the mark |
| Height of the mark above the arm line at the top (cm; mean ± spread, range) | 19.0 ± 1.1 (17.3–21.4); 21.6 ± 0.7 in an earlier stretch of the same clip | 29.9 ± 2.0 (25.7–32.8) | 19.5 ± 0.5 (18.6–20.4) | side view |
| The same as a share of the taped distance | 0.84; 0.96 earlier | 0.93 | 1.03 | side view |
| Depth of the mark below the arm line at the bottom, as a share of its height at the top | 0.84 ± 0.10 (near 1.0 at the start of the clip, 0.75 at the end) | not measured | 0.67 ± 0.04 | second view |
| Up-and-down travel of the wrist band in one cycle (cm) | 4.8 ± 1.1 | 4.3 ± 0.9 | 5.4 ± 0.8 | side view |
| Where the wrist band is when the tip is at its top (0 lowest, 1 highest) | 0.69 | 0.57 | 0.79 | side view |

Spread is one standard deviation across cycles. The pace differs between the two clips of the
same fan by 7 % to 14 %, in opposite directions for the two fans.

### 4. Angles: a reading, with a wide bracket

The roll angle is not measured. What follows is what the heights mean **if** the fan turns
about the line through the two arm bands and the mark sits at the taped distance from it.

| Reading | Printed | Large | Small |
|---|---|---|---|
| Top, from the side view (degrees above level; each could equally be the same amount past upright) | 67 ± 5, or 75 ± 7 in the earlier stretch | 75 ± 11 | 87 ± 4 (the mark is at or above the taped distance in most cycles, so "upright or close") |
| Bottom, from the second view, if the top there is upright | 49 to 54 below level (55 ± 15 cycle by cycle: about 75 at the start of the clip, 45 at the end) | not measured | 33 to 36 below level (35 ± 3) |
| Bottom, whole bracket | 33 to 71 below level | — | 23 to 48 below level |
| Whole swing, nominal | about 140 (90 + 50) | — | about 125 (90 + 35) |
| Whole swing, bracket | 105 to 145 (single cycles at the start of the clip read up to 165) | — | 95 to 140 |

The bracket covers: the top of the swing in the second-view clip being upright or 20° short of
it; the turning line being on the arm line or 2 cm above or below it; and the lens (focal
length 1200 to 1900 px, which sets how much nearer things look larger).

**How the ambiguity at the top was handled: it was not resolved.** Near upright the mark's
height hardly changes with angle (the last 20° are worth 6 % of the height), and a view from
the side cannot tell 80° from 100°. The second view was meant to settle it, by fitting a
circle in space to the mark's path there. That fit failed (below). So the top is given as a
height, and as an angle only with "or the same amount past upright". In the CSV the points
within 6 % of the top height are flagged `near_top_not_resolved`.

### 5. Shape of the motion and speed: a reading too

From the second-view clips, with the nominal reading (top upright, turning line on the arm
line). The middle of each half swing is unseen, so the curve through it is a fit.

| Quantity | Printed | Small |
|---|---|---|
| Sine plus second harmonic fitted to the angle: mean, first, second (degrees) | 18, 65, 13 | 26, 52, 10 |
| Second harmonic over first | 0.20 | 0.19 |
| How far the points are from the fitted curve (degrees, rms) | 17.5 | 12.1 |
| Mean angular speed across the unseen middle, down stroke (°/s) | 1250 ± 160 | 1100 ± 130 |
| The same, up stroke (°/s) | 1140 ± 190 | 1020 ± 80 |
| Peak speed of the fitted curve, down and up (°/s) | 1590, 1590 | 1350, 1500 |

The speed across the unseen middle is the angle between the last point seen on one side and
the first seen on the other, over the time between them (about 0.07 s). It is a floor for the
peak speed, and it scales with the angle reading: if the swing is 105° and not 140°, every
speed here is a quarter lower. The height itself is far from a sine (second harmonic 0.28 to
0.30 of the first): the mark dwells at the top and turns sharply at the bottom. Most of that is
what a sine in angle looks like when its top is near upright, so it does not show that the
angle is far from a sine. The large fan has no second-view track and so no numbers here.

### 6. Where the turning line is

**Not measured.** The circle fit that would have given it failed. What the tracks do show:

- The wrist band itself moves up and down by 4 to 5.5 cm in every cycle, in all three side
  views, and is high when the tip is high. So the forearm is not still, and the motion is not
  a turn about one fixed line.
- In the side views the tip mark at the top is 4 to 6 cm farther along the arm than the taped
  pin position (printed and large fans). The small fan's mark is 6.5 cm behind it, because
  that fan's tape is not on its centreline.

### Against the prediction

| Quantity | Predicted | Found |
|---|---|---|
| Top of the swing | 75° to 90°, all three | reading 67° to 87°; varies between stretches of one clip. Lower than predicted for the printed fan in the side clip |
| Bottom | 40° to 60° below; large nearer 40° | reading 50° (printed), 35° (small); large not measured. Inside the bracket, not confirmed |
| Whole swing | 120° to 150° | reading 140° and 125°; bracket 95° to 145° |
| Pace, side clips | 2.6 to 3.0 | 3.7, 3.0, 3.4. **Wrong for two of three** |
| Pace, second-view clips | 3.2 to 3.5 | 3.24 and 3.65 |
| Down share | 42 % to 50 % | 48 % (printed), 54.5 % (small). **The small fan goes the other way** |
| Peak speed | 1000 to 1500 °/s, down 10 % to 30 % above up | floor 1000 to 1250 °/s; fitted peak 1350 to 1590. Down about 9 % above up across the middle; not resolved in the fitted peak |
| Shape | second harmonic under 15 % | 19 % to 20 % (reading) |
| Turning line | within 5 cm of the pin | not measured |
| Tracking | lost in 10 % to 30 % of frames | **lost in 42 % to 68 %.** Wrong |
| Surprises listed | hand travel over 5 cm | 4.3 to 5.4 cm: at the line |

## What failed

1. **A circle in space fitted to the mark's path in the second view** (five free numbers:
   centre, direction of the turning line, distance). Different starts and different assumed
   lenses gave tops from 84° to 127° and bottoms from −41° to −150°, all with the same misfit
   (12 to 17 px). Thrown away.
2. **An ellipse lined up with the arm** (three or four free numbers). Misfit 13 to 16 px and
   the three ways of tying down its size disagreed by 30° or more. Thrown away. The path is not
   a turn about one fixed line: the wrist moves 4 to 5 cm, and the tip is seen on two short
   arcs only.
3. **A second-view scale from the arm bands.** Fails the reach check for the small fan by 5 cm.
4. **A second-view scale from the height of the bands** (which a sideways turn of the camera
   does not shorten). The bands are partly hidden by the fan and the blob heights scatter by
   30 %; no use.
5. **The large fan's second view and the printed fan's front view**: not trackable with this
   method (table 1).
6. **Speed on the way up and down through 20° to 50°**, from the side views: too few sharp
   points on the flanks.

## What would fix it

Not done here; candidates for the next filming.

- A second mark near the pin that the hand does not cover, and tape on both faces at the tip.
  Then the line from pin mark to tip mark gives the angle with no assumption about the arm.
- The camera square to the forearm and level with it, on a stand, with a ruler held in the
  plane of the swing for the scale; or a view along the forearm, where the angle is seen
  directly.
- A shorter exposure (more light), so the mark is sharp through the middle of the swing.
