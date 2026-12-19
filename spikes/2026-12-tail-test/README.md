# Tail test — does a tail below the pivot fix the palm pain?

**Question:** fan 00 hurts the palm after a short time of swinging. Its pivot is at the very bottom of the
blades, with nothing below it. Store fans have the pivot a few centimetres up, so the stick ends rest in the
palm. Does adding a 22 mm tail below the pivot make the fan comfortable to hold and swing?

**Why now:** the new blade's grip depends on the answer (`docs/adr/0014-direction-baseline.md`, row A3), and
the new blade is weeks away.

**What is printed:** twelve **flat** blades with the 22 mm tail, one plate:

`print_ready/H2C_plate12_00-FLAT-CONTROL_2026-12-19_V1.1-tail-22_brim-ears.3mf`

Same material and settings as fan 00 (PLA, 15 % infill). **No glued strip.** Check in the slicer preview
that the plate fits the bed before printing: the layout tool has no bed-fit check, and the file has not been
sliced. By arithmetic the blades span about 53–297 mm across the bed and 72–248 mm front to back.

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

Meter ahead of the tip, on the line from base to tip at the middle of the swing, 25–30 cm from the tip
(`spikes/2026-12-evening-facts/README.md`, "Where the meter goes"). Same stroke for both. Runs of 20 s in
the order flat, curved, curved, flat, five times. Note both fans' seams as they are; do not tape.

**Prediction:** flat reads ______ m/s; curved (fan 00) reads ______ m/s.

## Test 3 — against the store fans (indication only)

Same set-up, one block of five runs each: flat V1.1, small store fan, large store fan.

**Prediction:** flat V1.1 ______ m/s; small ______ m/s; large ______ m/s.

## Results

Record the numbers, the predictions and any video file names in `docs/phase_logs/v2_w0_ground_truth.md`.
