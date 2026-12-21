# Tail test — does a tail below the pivot fix the palm pain?

**Question:** fan 00 hurts the palm after a short time of swinging. Its pivot is at the very bottom of the
blades, with nothing below it. Store fans have the pivot a few centimetres up, so the stick ends rest in the
palm. Does adding a 22 mm tail below the pivot make the fan comfortable to hold and swing?

**Why now:** the new blade's grip depends on the answer (`docs/adr/0014-direction-baseline.md`, row A3), and
the new blade is weeks away.

**What is printed:** twelve **flat** blades with a 22 mm **tapered** tail, one plate:

`print_ready/H2C_plate12_00-FLAT_2026-12-19_tail-22-tapered_brim-ears.3mf`

(single blade: `print_ready/P2C_blade_00-FLAT_2026-12-19_tail-22-tapered_thin-20pct_open-13.09_flat-overlap_PLA-15pct.3mf`;
picture of both tail shapes: `print_ready/tail_shape_comparison_2026-12-19.png`)

Same material and settings as fan 00 (PLA, 15 % infill). **No glued strip.** Check in the slicer preview
that the plate fits the bed before printing: the layout tool has no bed-fit check, and the file has not been
sliced. By arithmetic the blades span about 53–297 mm across the bed and 72–248 mm front to back.

**The tail's shape.** The first V1.1 tail (ADR-0012) kept its top edge parallel to its bottom edge, so the
blade's outline had a kink at the pin. The operator did not think that version works ("the tail should maybe
somewhat continue the angle of the blade, or be adjusted so its not just a continuation of the bottom while
ignoring the top", ADR-0014 Q37). In this build both of the blade's edge lines carry on through the pin, so
the tail narrows away from the pin: 12 mm wide at the pin, about 8 mm at its end, with the same rounded top
corner and the same 45° corner on the bed side so it still prints without supports. The earlier
parallel-tail files are kept (`…FLAT-CONTROL_2026-12-18_V1.1-tail-22…` and its plate of
2026-12-19) and are not the ones to print.

**How it was built.** The blade builder was removed from `main` (ADR-0013), so this was built from the code
at tag `v1-final` in a scratch checkout, with `tapered_tail.patch` (in this folder) applied to
`src/fanopt/geometry/blade_tail.py`. The patch adds a slope to the tail's top edge equal to the blade's own
taper (39 mm of width over 220 mm of length). Command, at `v1-final` with the patch:
`scripts/build_print_blades.py --name 00_ffe19f9e3e7fa81ba847bbe8 --rib-width-mm 2.0 --thickness-scale 0.8
--open-pitch-deg 13.09 --flatten-overlap --material pla --flat-meridian --template-settings-only
--tail-mm 22`, with the shards, TO folder and template as in `docs/print_guide.md`. Checked: the mesh is
closed, 243.4 × 4.0 × 50.8 mm, 16.86 g at the report's density; identical to the parallel-tail blade from
the pin to the tip.

**Why the flat one** (chosen by Claude under the operator's delegation, 2026-12-19, ADR-0014 row H1): the part
held in the hand is the same on the flat and the curved V1.1 blades, so either tests the tail. The flat one
also gives two rough comparisons from the same print: flat against curved (fan 00), and a printed flat fan
against the store fans.

**How much to trust each result**
- **Comfort (test 1):** the result this print is for. Fan 00 and the flat V1.1 fan have the same hub, the
  same weight and the same settings; in the hand the only difference is the tail.
- **Wind (tests 2 and 3):** indications only. Hand-swung, on the V1 hub and overlap, with the gaps the V1
  fan has. Do not draw design conclusions from them.

Fill in each **Prediction** before testing (`CLAUDE.md` §7.4).

## Test 1 — comfort

1. Assemble the flat V1.1 fan on the same pin as fan 00, tightened the same way.
2. Use your natural stroke, the one filmed in the evening tests (T1). A metronome helps keep it the same.
3. Swing fan 00 until it starts to hurt or 3 minutes pass. Note the time and where it presses on the hand.
4. Rest two minutes. Do the same with the flat V1.1 fan.
5. Repeat both once more in the opposite order, on the same day.
6. If you have them, do the same with the two store fans as a reference.

**Prediction:** fan 00 hurts after ______ s; flat V1.1 after ______ s; it presses ______ on fan 00 and
______ on V1.1.

**Pass:** the V1.1 fan can be swung for at least twice as long as fan 00 before it hurts, in both orders,
or for the full 3 minutes. **Fail:** no clear difference. Either way, note what still presses and where;
that is what the new grip has to fix.

## Test 2 — wind forward, flat against curved (indication only)

**Dropped on 2026-12-20** with fan 00 as a comparison fan (`docs/roadmap.md`, "Changes the operator has
made since acceptance"). The steps are kept below as written; they are not to be run.

Meter ahead of the tip, on the line from base to tip at the middle of the swing, 25–30 cm from the tip
(`spikes/2026-12-evening-facts/README.md`, "Where the meter goes"). Same stroke for both. Runs of 20 s in
the order flat, curved, curved, flat, five times. Note both fans' seams as they are; do not tape.

**Prediction:** flat reads ______ m/s; curved (fan 00) reads ______ m/s.

## Test 3 — against the store fans (indication only)

**Replaced on 2026-12-20** by cases E to H of
`spikes/2026-12-solver-go-no-go/physical_check_three_blades.md`, which measure the flat fan and the store
fans in one session with one way of reading the meter. The steps below are not to be run separately.

Same set-up, one block of five runs each: flat V1.1, small store fan, large store fan.

**Prediction:** flat V1.1 ______ m/s; small ______ m/s; large ______ m/s.

## Results

Record the numbers, the predictions and any video file names in `docs/phase_logs/v2_w0_ground_truth.md`.

**2026-12-21:** the operator reported on feel (not timed): the tail is a clear improvement and is needed;
the flat fan still presses on the palm more than the store fans. Recorded in that log, section 6.
