# Rib fan test: flat ribs against ribs turned 45°, each with glued fabric (December 2026)

A throwaway test (`CLAUDE.md` §7.5), asked for by the operator on 2026-12-24: "im also open to doing a
quick basic print with something like [a rib turned along its length] at say about ~45 degree angle
(after the pin) and with glued fabric vs a basic flat with glued fabric". It belongs to the backlog entry
"Ribs and a membrane, with the ribs' shape optimized". Fabric and glue are used here as a test only; the
printing order of `docs/direction.md` stands until the operator changes it by an ADR (the operator,
2026-12-24: "the material rule can change if we change from the current pannel/blade like design to a
rib like design").

## Question

Does turning every rib 45° about its own length, the same way on each, change the wind a ribbed fabric
fan makes, against the same fan with flat ribs?

## Prediction (Claude, written before anything was printed)

- **Wind:** no difference that the meter can tell in continuous swinging (within 0.2 m/s on the average).
  Reason, by argument: a fixed turn pushes air to one side on the down stroke and to the other on the up
  stroke, and over a down-and-up the two cancel. A spinning propeller does not reverse, which is why the
  same turn works there.
- **One direction only (state A or B of the evening test):** the two sets may differ between down and up
  by more than they do in continuous swinging.
- **Stiffness:** the turned ribs bend less in the swing (they stand partly on edge to the load), so the
  turned fan may hold its shape better, and feel different, for the same material.
- **Folded:** the turned set stacks as a slanted pile, about 8 mm deeper than the flat set.

## The two sets

Both: twelve ribs, pin hole 4.4 mm for an M4 bolt, 225 mm from the pin to the tip (the printed flat fan
measures about 22.5 cm), a base 14 mm wide and 2.5 mm thick, and a slat that narrows from 10 mm to 6 mm
and is 1.6 mm thick. The only difference is that in the second set the slat is turned 45° about its own
length, the turn made between 30 and 60 mm from the pin.

## How to run

`python3 make_ribs.py <output_dir>` writes one rib and a plate of twelve for each set, in mm, and refuses
to overwrite. `python3 check_ribs.py` checks the solids.

## Result

Not printed yet.
