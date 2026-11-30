# Seam options for fan 00: open stop, seal, tie (2026-11-29)

Question: is the V1.1 seam strip the best way to stop, seal and tie the 11 seams of fan 00, or is
there something better? Three agent reports and a follow-up note, written in this order:

1. [1_prior_art.md](1_prior_art.md): how other fans, feathers and deployable structures solve it.
2. [2_brainstorm.md](2_brainstorm.md): 18 concepts with rough beam-model numbers.
3. [3_challenge.md](3_challenge.md): adversarial review of 1 and 2, checked against the printed STL,
   its build JSON and `blade_detent.py`. **Where it disagrees with 1 or 2, it wins.**
4. [4_half_pitch_strip.md](4_half_pitch_strip.md): the refined seam strip, with glue lines just over
   half a pitch apart. It includes mock-up positions, preload and its cautions, and the current test
   order, which **replaces the list below**.

Data: `docs/phase_logs/v2_w0_ground_truth.md` §3–4. None of this is a decision.

## Corrections the challenge made to reports 1 and 2

- The printed fan opens at **13.09° per seam (144°)**, not 13.3° (`open_pitch_deg: 13.09` in the
  `print_ready` build JSONs). Tip overlap at that angle is about 0.7 mm at r = 218, 1.6 mm at r = 200
  and 4.2 mm at r = 150.
- The tip end face is a straight chord, not an arc about the pin, so the tip claw (2, #3) does not
  work on the printed blade.
- The detent recess has 0.15 mm radial clearance, about ±0.25 mm free slide at r = 200. A taut seam
  strip (1) goes slack by that much in use, which gives about 3–4 mm of tip play. So the strip ties
  only if it is preloaded against the detent.
- The magnet retrofit in 2 props the seam about 0.8 mm open as written. The fix is to flatten the
  recess floor (3, §4).

## Not yet validated

- The beam model (about 61 mm/N tip compliance, first mode about 9 Hz) has not been checked against
  a measured tip deflection.
- The magnet forces are a calculation (N52, Br = 1.43 T), not a vendor table.
- The 0.8 m/s gain from taping comes from a few runs at an unrecorded distance. It needs replicated,
  alternating runs before V1.1 is designed around it.

## Suggested test order (from 3; superseded by 4)

1. Untaped vs fully taped: at least 5 alternating runs each, fixed distance, metronome at 2 Hz,
   marked stroke, 240 fps video of the stroke.
2. Tip deflection under a known weight (the model predicts about 3 mm for 5 g).
3. Measured open angle of the fan (144° or 146°).
4. Test D (slack seal-only strips) vs fully taped.
5. Magnet pair on one seam, then all 11.
