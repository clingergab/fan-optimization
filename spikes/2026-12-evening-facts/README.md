# Evening facts — physical spikes with no printing

**Question:** what are the real stroke, the real meter behaviour and the real effect of fan 00's shape,
before any design or simulation work builds on assumptions about them?

**Source:** `docs/research/architecture_review_2026-12-18/README.md` (spikes S1–S7, S10, which are T1–T8
here). T9, the tuft test, is defined here: the review and ADR-0014 row B6 refer to a "tuft survey" that
no document had written down.
**Time:** one evening, about 2–3 hours. **Cost:** none, or a luggage scale (about 10 USD).
**Record results in:** `docs/phase_logs/v2_w0_ground_truth.md`.

Fill in every **Prediction** line before running that test (`CLAUDE.md` §7.4). A prediction that turns
out wrong is the useful result.

Fans: **00** (212 g, printed), **small** (23.6 g store fan), **party** (126 g store fan).

**Where the meter goes.** The wind that counts is wind forward, and the operator has defined forward
(2026-12-19; ADR-0014 row B2, quote Q24): "forward is the direction from base or a blade to its tip. when
open, if im aiming the fan towards my face then forward is the direction from my hand to my face...". So
for wind forward the meter sits **ahead of the tip, on the base-to-tip line at the middle of the swing,
facing the fan**. That is position 1 in every wind test below.

- **Position 2, a comparison:** the meter facing the flat of the fan, at the same distance. It shows how
  much air goes off the faces instead of forward. T6 uses both positions.
- **How far from the fan, and over how large a zone, forward wind is counted is open** (ADR-0014 row B6).
  The distances in the steps below are choices made for these tests, not decisions. Mark the distance and
  write it down with every reading. Earlier readings were taken "a few cm away" without recording the
  position.

---

## T1 — The real stroke (do this first)

**Why:** every calculation so far assumes a ±40°, 2 Hz swing about the wrist. The meter read more than
that stroke's tip speed, so the assumption is probably wrong.

**Steps**
1. Prop the phone side-on to your swing, in slow motion (240 fps), far enough to see elbow to fan tip.
   Put a ruler or the open-angle template in the plane of the swing for scale.
2. Fan yourself naturally for 20 s with each fan (00, small, party). Do not think about the stroke.
3. Take one front-on clip of the same, showing where your face is relative to the fan.

**Read off the video, per fan**
- swings per second (count 10 full cycles, divide by the time);
- swing angle, end to end, in degrees;
- what moves: wrist only, forearm about the elbow, or both;
- the plane of the swing (up-and-down, side-to-side, or tilted) and which way the flat of the fan faces;
- time for the down half and for the up half of one cycle;
- which way the tip points at the middle of the swing (at you, away from you, up), the distance from the
  tip to your face, and whether your face is in front of the flat or beyond the tip.

**Prediction (write before filming):** frequency ______ Hz; angle ______°; pivot ______; down half is
faster / slower / same: ______.

**Decides:** the stroke a simulation must use (and a rig, if one is ever built: it is deferred, ADR-0014
row E4). With T9, it informs how far from the fan forward wind is counted (row B6); it does not decide
it.

## T2 — Up against down

**Why:** people pull down harder than up, and gravity helps one way. If one stroke is cheaper, effort
must be weighted by direction.

**Steps**
1. From the T1 video: down-half time ÷ up-half time, for each fan.
2. Strength: hook a luggage scale (or press a kitchen scale) at the grip. With the same wrist motion as
   your fanning, pull **down** as hard as is comfortable for 3 s, three times; then **up**, three times.
3. Hold: hold fan 00 open and still in your fanning position for 60 s. Note where it tires or hurts.
   Repeat with the blade pointing up, level, and hanging down.

4. **Wind from each stroke** (added 2026-12-21 at the operator's request). The flat fan with its seams
   taped, tips about 65 mm from the meter as on 2026-12-21, ten seconds each, twice each, average and
   maximum:
   - (a) normal swinging, both strokes at 80–90 % effort;
   - (b) **down only:** each down stroke at 80–90 % effort, each return up slow and gentle;
   - (c) **up only:** each up stroke at 80–90 % effort, each return down slow and gentle.
   Count the strokes in each ten seconds (or film it), because (b) and (c) will have fewer hard strokes
   than (a). Say which of (b) and (c) tired the arm more.
   What it cannot show: the meter does not know which way the air is going, and a slow return still moves
   some air. So it compares the strokes; it does not measure either exactly.

   **Revised 2026-12-22 with the operator**, who found in a quick check that the meter's maximum depends on
   whether its wheel is still or already turning when the stroke comes. Two tests, both in maximum mode,
   the taped flat fan first and the large store fan if time allows:
   - **State A (the main comparison):** single strokes, the meter's wheel fully stopped before each. Ten
     down, then ten up; the maximum noted after each stroke where that is bearable (five each if not).
     The cleanest test. It reads low, because the wheel cannot spin up within one short gust, but equally
     so for both directions.
   - **State B (the supporting test):** ten strokes in one direction with a quick reset that adds no real
     wind, the wheel still turning from the stroke before. The operator: "a test that is more similar to a
     regular 'wind over time' test but using only one direction"; the reset is taken as no added wind,
     since the reading is a maximum. It adds one variable, how the reset is made.
   - One normal continuous ten-second run the same day at the same spot, to tie both to section 6 of the
     log.
   **Down** is the operator's (2026-12-22): "swinging from a higher position ending at a lower position -
   closer to the floor".

   **Claude's prediction, written before the test (2026-12-22):** state A, taped flat fan: the down stroke
   reads higher than the up stroke by 10 to 30 %. State B reads higher than state A in both directions and
   keeps the same order. If A and B disagree on which direction is stronger, the test has not settled it.
   A flat fan swung evenly gives equal push on both strokes in simulation, so any difference found is the
   arm's, not the fan's.

**Prediction:** wind reading, down only ______ m/s against up only ______ m/s; down ÷ up strength ______; down stroke is ______ % faster with fan 00; ______ % with the
small fan.

**Decides:** the direction weights in the effort measure; whether the stroke should be asymmetric in the
simulation. This is the test of the working assumption that effort is weighted by direction (ADR-0014 row
B3: pulling down is easier for a person than pushing up, so effort on the up stroke counts for more). If
down and up come out the same, the two strokes are weighted equally.

## T3 — What the meter measures

**Why:** a vane meter may read the same whichever way the air goes, and may over-read to-and-fro air.

**Steps**
1. Blow through the front, then through the back. Does it read both ways? Does the display show a sign?
2. In still air, move the meter itself back and forth about 10 cm each way at 2 Hz for 10 s (use a
   metronome app at 240 beats per minute). Note the average.

**Prediction:** reads both directions: yes / no; moving the meter reads ______ m/s.

**Decides:** whether past readings are net wind or to-and-fro air speed. A reading near 0 in step 2 means
it measures net flow; near 0.8 m/s means it measures average speed regardless of direction.

## T4 — Inertia by pendulum

**Why:** swing inertia is the main effort term and has only been calculated.

**Which way it must swing:** when you fan, the fan flaps: it turns about a line that lies in the fan's
own plane and crosses the hub. The pendulum has to swing the same way, **face-on, like a door on its
hinge**, not edge-on in its own plane. (Edge-on gives a different, larger number: the model predicts
about 4.6e-3 kg·m² edge-on against about 2.7e-3 flap-wise for fan 00.)

**Steps**
1. Tape a thin straight rod (a skewer or knitting needle) across the hub of the open fan, at right
   angles to the middle blade and flat against the fan. This is the hinge line.
2. Rest the two ends of the rod on two level supports (two glasses or stacks of books) so the fan hangs
   straight down between them and can swing face-on. Check it swings freely and the rod does not roll.
3. Pull the tip about 10° aside, release, time 10 full swings. Repeat three times.
4. Balance the open fan across a ruler edge held parallel to the rod; measure the distance from the rod
   to the balance line.
5. Weigh the rod and tape, and note where the rod sits relative to the pin (on it, or how far below).

**Prediction:** fan 00: ______ s for 10 swings; small: ______; party: ______; fan 00 balance line is
______ mm from the rod.

**Decides:** measured flap-wise inertia of each fan about the hinge line: I = m·g·d·T²/(4π²), with m the
mass, d the rod-to-balance distance and T the time of one swing. Shifting it to the wrist uses the
parallel-axis rule and the wrist distance from T1.

## T5 — What weight costs

**Why:** isolates the effect of inertia on wind and feel, with everything else the same.

**Steps**
1. Tape coins to the small store fan's sticks, about two-thirds of the way out, until its T4 swing time
   matches fan 00's. Note the added weight.
2. Fan yourself with it, bare and loaded: 5 runs of 20 s each way, alternating. Meter at a marked spot.
3. Note the reading, and film one run of each to read the stroke as in T1.

**Prediction:** loaded reading is ______ % of bare; loaded stroke is ______ % slower.

**Decides:** how much of the store fan's advantage is its low inertia.

## T6 — Does fan 00's shape do anything (flip test)

**Dropped on 2026-12-20** by the operator, with fan 00 as a whole (`docs/roadmap.md`, "Changes the
operator has made since acceptance"). The steps are kept below as written; they are not to be run.

**Why:** the simulation scored fan 00 on pushing air more to one side than the other. Same fan, same
weight, same seams; only the direction the shape faces changes.

**Steps**
1. Tape every seam of fan 00, as in the earlier sealed test.
2. Mark the two faces A and B. Fix the meter on its tripod at position 1, ahead of the tip (see "Where
   the meter goes"), 25–30 cm from the tip (a distance chosen for this test; row B6 is open). After
   steps 3 and 4, repeat them with the meter at position 2, facing the flat of the fan at the same
   distance, as the comparison: how much of the air goes forward and how much goes off the faces.
3. Metronome at your T1 frequency. Runs of 20 s in the order A, B, B, A, repeated five times
   (20 runs). Swap faces by turning the fan over in your hand, not by moving yourself.
4. Do the same A, B, B, A pattern with the small store fan (it is symmetric, so A and B should match;
   this shows how big a difference appears by chance).
5. If someone can help: they fan you with eyes closed, face A and face B in random order, 10 trials. Say
   which felt stronger each time.

**Prediction:** A ÷ B reading for fan 00: ______; for the store fan: ______; you pick the same face
______ of 10 times.

**Decides:** whether the V1 shape has any real directional effect. A difference under 10 % with the
store fan showing the same scatter means it does not.

## T7 — Sealing against locking (seal-only test)

**Why:** duct tape both sealed the seams and locked the blades into one sheet. This separates the two.

**Steps**
1. Hold fan 00 open with the small holding tape used before (holds the angle, seals nothing).
2. Cover every seam with a loose strip of thin plastic bag, about 10–15 mm wider than the seam, taped
   continuously along both edges so the middle stays slack.
3. Blocks of 5 runs of 20 s, metronome on, meter at the marked spot: holding tape only; loose strips;
   fully taped. One party-fan run at the start of each block as a reference.

**Prediction:** holding tape ______ m/s; loose strips ______ m/s; fully taped ______ m/s.

**Decides:** whether a seal that lets the blades move is enough, or the blades must be held together.

## T8 — The blades themselves

**Why:** whether the seam gaps come from the blade's shape, from bending, or from tilt at the hub decides
which printed fix can work.

**Steps**
1. **Feeler check.** Take two blades off the pin. Stack them closed on a flat table: slide paper or a
   feeler gauge between them at the pin, mid-blade and tip. Then offset them to the open position (one
   seam apart) and repeat. Note the gap at each spot in both positions.
2. **Flatness.** Lay four separate blades on a flat table, each face down then face up. Note any rocking
   and the gap under the tip.
3. **Tip stiffness.** Clamp one blade by its boss in a vice (or under a heavy book at the table edge).
   Hang a 5 g weight (a nickel) from the tip; measure the drop with a ruler. Repeat with the blade on the
   pin in the assembled, tightened fan.

**Prediction:** closed gap at tip ______ mm; open gap at tip ______ mm; tip drop under 5 g: ______ mm
clamped, ______ mm on the pin.

**Decides:** if the open gap is the same on every pair, a designed twist can cancel it; the clamped
versus on-pin difference separates blade bending from hub tilt.

## T9 — Where the air goes (tuft test)

**Why:** how far from the fan forward wind should be counted, and over how large a zone, is open (ADR-0014
row B6). A meter gives one number at one spot. Tufts show which way the air moves all around the fan.

**What a tuft is:** a short thread or a strip of tissue that hangs loose and points the way the air
pushes it.

**Steps**
1. Tape three or four tufts, each about 5 cm long, along a thin stick (a skewer or a ruler), spaced so
   they cannot touch each other.
2. Fan naturally at your T1 frequency with fan 00, standing still. A helper holds the stick still at each
   position below for about 10 s while the phone films it. (Alone: clamp the stick to the tripod.)
3. Positions. Write down each distance; these are choices for this test, not decisions:
   - ahead of the tip, on the base-to-tip line at the middle of the swing, at three distances (for
     example 10, 30 and 60 cm from the tip);
   - at the same three distances, one hand-width to each side of that line, and one hand-width above
     and below it;
   - in front of each flat face, at mid-blade, one hand-width away;
   - behind the hand.
4. Repeat with the party fan.

**Read off the video, per position:** which way the tufts point on average (away from the fan, toward
it, sideways); whether they hold steady or flap back and forth; and the farthest distance at which they
still move.

**Prediction (write before testing):** at 30 cm ahead of the tip the tufts point ______ and are steady /
flapping; in front of the flat they point ______; they stop moving at about ______ cm ahead of the tip.

**Decides:** nothing on its own. It is the evidence row B6 waits on, with the T1 video: how far ahead
the forward wind reaches, how wide it is, and how much air goes off the faces instead.

---

## Results

Add a dated section to `docs/phase_logs/v2_w0_ground_truth.md` with the numbers, the predictions beside
them, and the video filenames.
