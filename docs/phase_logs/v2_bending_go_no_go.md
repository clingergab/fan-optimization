# Bending in the simulation: the go or no-go (spike, 2026-12-24 to 2026-12-25)

The spike is `spikes/2026-12-bending-go-no-go/`; its README has the predictions, written before each
run, and every number. This is the summary. It serves ADR-0015 row S16 (bending, open) and rows X7 and X8
of ADR-0016 (proposed). A comparison of numerical routes only; nothing is checked against a printed fan.

**Question.** A fan that bends cannot be simulated by turning the whole mesh as a rigid block. Can SU2
move the fan's surface and solve for the mesh instead, and get the same forces for the same stiff swing
(flat one-piece fan, 4 mm cells, 65° each way, turning line at the pin)?

| Route | Push, mN | Power, mW | Verdict |
|---|---|---|---|
| Rigid block (reference) | 91.0 | 401.2 | |
| Fan turned, far boundary still, stiffness by wall distance | 98.3 | 399.4 | push 8 % off |
| The same at half the time step | 98.2 | 399.0 | the time step is not the cause |
| Fan turned, far boundary still, stiffness by cell size | 94.4 | 395.3 | push 3.7 % off |
| Fan turned, far boundary still, stiff 100 mm layer | | | blew up at 58° |
| **Fan and far boundary turned together, even stiffness** | **91.0** | **401.9** | **agrees: push 0.02 %, power 0.16 %, 0.22 % of peak at worst step; same run time** |

**Predictions.** Mesh failure before 65° (given 60 %): did not happen. Push and power within 2 % with
the far boundary still: power held, push missed. Run time 1.3 to 3 times: held (1.5). Turning all
boundaries within 1 %: held.

**Outcome of the go or no-go.** A go for the mesh-movement route in the form of the last row.

## A prescribed bend (2026-12-25)

SU2 was rebuilt with its Python add-on (a separate install), and a driver moves every boundary point
each step: bent in the fan's frame, then turned. With no bend it matches the rigid block (0.02 % on
push). The bend is an **assumption**: a clamped beam's first shape, 20 mm at the tip, the same across
the fan's width, in four timings. No rib has been measured.

| Case (20 mm at the tip) | Push down / up / both, mN | Power, mW | Push | Power | Push at equal power |
|---|---|---|---|---|---|
| No bend | 91.3 / 90.7 / 91.0 | 401.9 | | | |
| Tip **trails** the motion | 93.2 / 93.2 / 93.2 | 425.1 | +2.4 % | +5.8 % | −1.4 % |
| Tip **leads** the motion | 92.4 / 91.6 / 92.0 | 390.8 | +1.1 % | −2.7 % | +3.0 % |
| Tip **overshoots** at the ends of the swing | 101.5 / 100.2 / 100.8 | 459.3 | +10.8 % | +14.3 % | +1.4 % |
| Tip **undershoots** at the ends | 81.6 / 81.4 / 81.5 | 350.4 | −10.5 % | −12.8 % | −1.9 % |

"Push at equal power" is push divided by power to the two-thirds, against the same for no bend (the
measure used in the one-piece shapes spike: for one shape swung faster or slower, push goes with the
square of the speed and power with its cube).

**Predictions.** A trailing tip would raise push by 10 to 40 %: missed (2.4 %, and worse at equal
power). An overshooting tip would change little: missed (11 % more push for 14 % more power; it acts as
a larger swing). The mesh would take a 20 mm bend and the runs converge: held. The first two bent runs
were made with the bend's sign reversed by a slip of Claude's; they are kept as the leading and
undershooting cases.

**What it says, as a lead.** Bending along the length by 20 mm moves push at equal power by −2 % to
+3 % in this simulation. It says nothing of cloth bellying between ribs. Next: the measurements of a
printed rib (ADR-0016 row X12, proposed) to replace the assumed bend, and a shape change across the fan.
