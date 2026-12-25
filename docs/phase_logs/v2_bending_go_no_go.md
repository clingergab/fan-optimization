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

**Outcome.** A go for the mesh-movement route in the form of the last row. Bending itself is not yet
done: it needs each surface point moved by its own amount, which SU2 takes through its Python add-on or
a source change. That is the next step.
