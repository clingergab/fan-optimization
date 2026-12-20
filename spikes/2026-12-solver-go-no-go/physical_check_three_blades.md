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
2. Swing to the metronome, the way you normally fan, the same for every case. Note the beats per minute
   and roughly how far the tips travel.
3. Each reading is 20 seconds of swinging; write down the meter's average (or its steady reading).

## The cases

Run them in this order, then again in reverse order, then once more forward: three readings each.

| Case | What is on the pin |
|---|---|
| A | One blade |
| B | Three blades, opened as far as they go without a gap at the tip, **seams taped** on one face along their whole length |
| C | The same three blades, tape removed, opened to the same angle |
| D | The same three blades, opened a little further so that a slot of about 2 mm shows at the tips |
| E (optional) | The whole fan, seams taped; then untaped |

Before case B, measure and note the angle between the two outer blades' centre lines (or the distance
between the outer tips).

## Predictions (written 2026-12-20, before any reading)

- **B reads clearly higher than A.** The simulation gives 3.76 times the forward push for three joined
  blades. A meter reads speed at one spot, not push, and the simulation's air speed at a distance is not
  yet reliable, so no number is predicted for the reading; only that B is well above A.
- **C reads lower than B,** by less than the difference between B and A. By the review's calculation a
  seam whose gap is held small leaks little; untaped flat blades are expected to gap, so some loss.
- **D reads lower than C.**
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

*(not run yet)* Record the readings in `docs/phase_logs/v2_w0_ground_truth.md`.
