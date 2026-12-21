# Physical check of the three-blade result, with the printed flat blades

**Question:** the simulation says three flat blades with closed seams push more air forward *per blade*
than one blade alone (3.76 times the forward push of one blade, so 1.25 times per blade; `README.md`,
"Result: mesh, time step, several blades"). Does a measurement with the printed flat blades agree in
direction, and does opening the seams lose wind?

**Why it matters:** it is the first comparison of this solver set-up with a printed part, and it puts a
measured value on closing the seams, which the choice of a gap-closing method rests on
(`docs/research/gap_closing_methods_2026-12-20/`). It is close to evening test T7 (seal only), on the flat
blades in place of fan 00.

**Order with the other uses of these blades:** do the tail test first (`spikes/2026-12-tail-test/`), on
the whole fan as printed. This check needs tape on the seams, and tape may mark the blades. Keep one
blade untaped for the tip-deflection test (`spikes/2026-12-tip-deflection/`).

## What you need

The flat blades and their pin, the anemometer, clear tape, a metronome app, something to fix the
anemometer in place (a stand, or taped to a shelf edge), a ruler.

## Set-up

1. Fix the anemometer so it does not move, facing the fan. Mark where the pin is held: with the fan
   pointing at the anemometer, the blade tips are **150 mm** from it. Use the same spot every time.
2. One reading is **10 seconds of continuous up-and-down swinging towards the anemometer, at about 80–90 %
   effort** (the operator's choice, 2026-12-20). Keep the pace the same for every case: a metronome helps,
   and the beats per minute are noted. Note roughly how far the tips travel.
3. Write down **both the meter's average and its maximum** for the 10 seconds (the operator, 2026-12-20:
   "both measurement (done manualy) should be considered together"). The average is read by hand just
   after stopping, so it has dropped a little by the time it is read; the maximum does not have that
   problem but is one gust. The two are compared between cases side by side, never mixed.
4. "A reading" here means one such 10 seconds. (The simulation's "cycle" is something else: one swing up
   and down, half a second.)

## The cases

Run them in this order, then again in reverse order, then once more forward: three readings each.

| Case | What is on the pin |
|---|---|
| A | One blade |
| B | Three blades, opened as far as they go without a gap at the tip, **seams taped** on one face along their whole length |
| C | The same three blades, tape removed, opened to the same angle |
| D | The same three blades, opened a little further so that a slot of about 2 mm shows at the tips |
| E | All the flat blades, seams taped |
| F | All the flat blades, tape removed, opened to the same angle |
| G | All the flat blades, opened a little further so that slots of about 2 mm show at the tips |
| H | Each store-bought fan, opened as it is normally used |

A to D use few blades because that is what the simulation ran, so they are the like-for-like comparison.
E to G repeat the question on the whole fan, where eleven seams act at once. H is the number every later
fan is compared with (`docs/direction.md` row A7). For every fan the tips are 150 mm from the meter, even
though the fans differ in length; note each fan's length and weight. **Cases E to H are read a second
time with the tips 300 mm from the meter,** because wind at the face is what the fan is for and 300 mm is
nearer to where a face is; with one or three blades the stream is too weak to read there.

Before case B, measure and note the angle between the two outer blades' centre lines (or the distance
between the outer tips).

## Predictions (written 2026-12-20, before any reading)

- **B reads clearly higher than A.** The simulation gives 3.76 times the forward push for three joined
  blades. A meter reads speed at one spot, not push, and the simulation's air speed at a distance is not
  yet reliable, so no number is predicted for the reading; only that B is well above A.
- **C reads lower than B,** by less than the difference between B and A. By the review's calculation a
  seam whose gap is held small leaks little; untaped flat blades are expected to gap, so some loss.
- **D reads lower than C.**
- **On the whole fan, F reads lower than E and G lower than F,** and the loss from E to F is larger in
  proportion than from B to C, because every blade then has an open seam on both sides.
- No prediction is made for the store-bought fans against the flat fan.
- If B and C read the same within the scatter of the three readings, the seams of the flat blades are
  already close to sealed at that angle, and the tape is not what matters.

**Operator's own prediction (fill in before the first reading):** B against A: ______. C against B: ______.

## What the result is used for

- B well above A, C below B: agrees with the simulation in direction; the size of C against B is the first
  measured price of open seams.
- B not above A: the simulation's three-blade result is not supported; analyse before anything rests on it
  (the roadmap's rule for a mismatch: analysis and an attempt at a fix first).
- The same three cases are to be run in the simulation with the blades stacked in layers and with real
  slots, so that the two can be compared like for like.

## Results

Run by the operator on 2026-12-21. Readings, the comparison with the predictions above, and what they do
and do not show are in `docs/phase_logs/v2_w0_ground_truth.md`, section 6. In short: B well above A and C
below B, as predicted; D above C, against the prediction and in line with the later simulation; the
whole-fan comparison is not conclusive because the untaped fan needed two hands.
