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

To be filled in with the code.

## Result

To be filled in after the run.
