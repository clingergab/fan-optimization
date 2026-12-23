# One-piece shapes — first results (December 2026)

The record of `spikes/2026-12-one-piece-shapes/` (`CLAUDE.md` §7.5). Numbers, pictures and scripts are in
that folder's `README.md`. The idea is the operator's (2026-12-21): simulate the open fan as one piece "to
see how shape alone can increase wind generation while reducing effort", whether or not the shape could
fold. Under ADR-0015 row S19 the results are candidates to print and measure, not designs.

**Question.** Which kinds of shape change the forward push and the effort of a rigid one-piece fan, and by
how much?

**Set-up.** A fan of 220 mm radius and 157° spread, 2.5 mm thick, its surface a height map built from 20
smooth modes plus pleats. Ten shapes: flat, a curl each way, a hooked tip, a cup, a twist, pleats, a
belly, a scoop, a pleated saddle; heights of 15 to 30 mm. Swung 40° each way about an axis 100 mm below
the pin, two down-and-ups a second; 4 mm cells; second down-and-up. Predictions were written first.

## Findings

| Finding | Evidence |
|---|---|
| Over a whole down-and-up, no shape in the set beats the flat fan | Push 87.0 to 91.9 mN (flat is the 91.9); power 448 to 461 mW; push at equal power from level with flat to 6 % below |
| Shape moves the push from one stroke to the other | Hooked tip: 131.7 mN on one stroke, 42.3 on the other. Even curl: 124.5 and 56.3 |
| The effort does not move with it | Hooked tip: its strong stroke takes 444 mW, its weak one 473 |
| Pleats (4 mm, twelve) and twist (25 mm) change nothing measurable | Within 1 % of flat |
| A start-up error of about 3 % remains after two down-and-ups | The mirror-image pair agree on push and differ by 3 % on power per stroke |

## What it means for the work

- With both strokes counted alike and swung alike, shape buys nothing here. **Whether shape is worth
  having turns on the strokes being unequal:** on how much harder a person swings down than up, and on
  how the objective weighs the two (rows B3, B5, B7, all open or working assumptions). That makes the
  stroke video and the down-against-up tests the measurements that matter most for shape.
- The operator's hypothesis of 2026-12-21 (put the wind on the down stroke and ease the up stroke) is
  shown to be physically available: shapes exist that do it at no cost in total effort.
- The mesh is not the limit: the flat fan at 2 mm cells gives the same push and power over a down-and-up
  as at 4 mm, within 0.5 %, for six times the running time. Per stroke the numbers are good to about 3 %.
- An estimate by argument (each stroke scaled on its own; not simulated): a lopsided shape starts to pay
  once one stroke is about 1.3 times faster than the other, and the hooked tip is worth about 12 % more
  push at equal power when one stroke is twice as fast. The test is a simulated uneven stroke.
- Not known: whether an uneven stroke changes which shape is best; anything about shapes outside this
  set.

## Second set: a swing nearer the operator's (2026-12-22)

Flat fan and hooked tip at 65° each way, the turning line at the pin and 50 mm below it (the stroke
videos' reading, `v2_stroke_tracking.md`). Predictions written first; all but one held, that one by a hair.

| Finding | Evidence |
|---|---|
| The first set's findings carry over | Hooked tip: 124 against 54 mN on the two strokes; 4 % below flat at equal power |
| 200 steps a down-and-up is enough for a whole fan | Flat fan at 400 steps: push and power within 0.1 % |
| The place of the turning line sets the effort | 50 mm lower: push 1.5 times, power 2.3 times |
| Where the swing is centred decides which stroke sends air forward | Centred 20° above level, the flat fan's push along level is 166 mN on the down stroke and 4 on the up stroke. Leans on the 20°, which is a reading with a wide bracket |

## Next

- Simulate an uneven stroke (fast down, slow up), once the solver can be given one.
- Print check pieces: flat against the hooked tip, at a size that fits the bed (radius 168 mm at the full
  spread). The measure would be the wind reading on down-only and up-only strokes (evening test T2).
