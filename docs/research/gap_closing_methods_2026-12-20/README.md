# Ways to close the gaps between blades: a visual review (2026-12-20)

Asked for by the operator on 2026-12-20: "i suggest we do a proper investigation of our available methods
to close blade gaps".

**This is a research report. It decides nothing.** Which method the next fan uses is for the architecture
ADR, which only the operator accepts (`CLAUDE.md` §7.2). Every method below is compared against
[`docs/direction.md`](../../direction.md) and [ADR-0014](../../adr/0014-direction-baseline.md), and carries
the state its row has there: **Decided**, **Working assumption**, **Pending** or **Open**. Nothing marked
Pending, Working assumption or Open is treated as decided here.

**How to read the evidence labels.** *Measured* = someone measured it on a real fan or part. *Simulated* =
it came out of a flow simulation. *Calculated* = arithmetic or a formula applied to the design, not checked
on a part. *Argued* = reasoning only. *Judgement* = a reviewer's estimate. **No method in this report has
been built or tested.** Almost everything known about them is calculated or argued.

**Words used.** A *seam* is the line where one blade's edge lies on its neighbour. The *overlap* (or *lap*)
is how far one blade covers the next. The *pin* is the rod all blades turn on. The *hub* is the stack of
blade ends on the pin; each blade end is a *boss*. *Open stop* = something that stops the fan opening too
far. *Hold* = something that keeps neighbouring blades pressed together. *TPU* = a soft, rubbery printing
plastic. *PLA* and *PETG* = the two common rigid printing plastics. *Tier 1 / 2 / 3* = the project's
printing tiers (`CLAUDE.md` §1.1): one printed material / rigid plus soft plastic printed together with
nothing glued / non-printed parts, the last only if printing is found not to work.

The figures are made by [`make_figures.py`](make_figures.py) in this folder. They are sketches, not
drawings to scale.

---

## Summary

### The methods, in one list

Numbers match the sketches (figures 3 to 8) and the comparison table (section 4).

**Tier 1, one printed material**

1. Wider, constant overlap out to an arc-shaped tip
2. Designed twist (blades nest when shut and press on each other when open)
3. Zero-clearance stack: the blade as thick as the step between blades at the pin (what V1 already aims at)
4. Stiffer blades: fewer and thicker, or stiffened by the structure step (TO)
5. A printed open stop (a stud in a blind curved pocket, and its variants)
6. An undercut arc rail (holds the blades together at every angle, and stops)
7. Hook lips along the blade edges, on today's thick blade
8. "Z-seam": hook flanges on a thin single-skin blade
9. A hooked click (hooked detent, or feather-style catch) inside the overlap
10. A tip claw in a groove along the neighbour's tip
11. A printed strap with T-ends in blind pockets (Tier 1 in PETG, Tier 2 in TPU)
12. The hub: wider boss faces, a set clamp force, a spring cap
13. Ideas the reviews set aside: thin hard lips, combs, brush teeth, grooves, cross-wise camber,
    pressure-closed laps, print-in-place fans, other stacking orders

**Tier 2, rigid plus soft plastic printed together**

14. A co-printed soft lip along each blade's covered edge
15. Soft-hinged rigid panels, or a soft web on sticks (a different kind of fan)

**Tier 3, non-printed parts (last resort under row A1; mostly history)**

16. The glued film seam strip (ADR-0010; on hold for the fan, row D3), and its variants
17. Film flap seals on the blade edges
18. Magnets in the overlap
19. A felt or brush strip in the overlap
20. An elastic tie across the seam
21. Sticks carrying a pleated sheet of fabric or film (a leaf), over the whole fan or its outer band
22. Tape over the seams (a test tool only)

**From outside the project** (section 3): 23. ribbon threaded through slits (traditional brisé fan);
24. a peg in a through-slot (common in printed fans); 25. leaves held between two plates (camera iris);
26. a second layer of cover leaves over the seams (camera-iris patent). Plus four principles that map
onto methods above: profiled blind slats, damper blade seals, the thread of a palmette fan, shiplap boards.

### My reading (Claude's, not a decision)

1. **Three free tests come before any choice,** because they can reorder everything: the feeler-gauge and
   flatness check of the blades (evening test T8), the seal-only wind test (T7), and re-reading the open
   angle. They say which of the four causes in figure 1 is the real one on the printed fan, and whether
   sealing alone (without locking the blades together) is worth wind. None has been run.
2. **A gap is closed by three things together, not one:** enough overlap, something that stops the fan
   opening too far, and something that keeps the blades together. The review's calculation says a seam
   does not need the faces to touch: a gap *held* under about 0.3 mm over a few millimetres of overlap
   leaks under 1 % (figure 2; calculated, not measured). The hard part is the holding.
3. **The combination that survived the review's own attack** is: today's kind of blade, a constant
   8–10 mm overlap to an arc tip (1), one printed stop at mid-blade (5 or 6), and for the seal either a
   designed twist (2, Tier 1) or a co-printed soft lip (14, Tier 2). The reviewer's odds, which are
   judgement: Tier 1 on strict criteria 35 %, Tier 2 60 %, either about 70 %
   (`architecture_review_2026-12-18/15_challenge_printed_design.md` §8.3).
4. **On the "bulgy" worry:** none of 1, 2, 5, 6 or 14 adds any folded thickness at the pin (figure 9).
   The wider overlap makes the tip 7–10 mm wider, and the soft lip makes the folded fan 8–10 mm wider.
   The methods that do thicken the fold are hook lips on a blade kept at full thickness (30 → 36–42 mm),
   felt (36–41 mm) and straps or film (a few millimetres). The twist does not thicken the fold but makes
   the *open* fan a shallow staircase: the end blades sit 5–11 mm off at the tips (calculated). Most of
   V1's folded bulk came from its curve, not its seams: 71.8 mm folded over the S-shape against 30.4 mm
   for the same blade made flat (calculated from the print files, `docs/print_guide.md` lines 140 and 300).
5. **The cheapest thing that decides the most after the free tests** is print coupon C1 (20 minutes; files
   exist), because it says whether Tier 2 exists on this printer at all.
6. **A simulation can now price a gap, which no document has done.** The solver spike's three-blade run
   could be repeated with real gaps of a few widths and with the blades stacked in layers (section 5).
   It cannot say whether any method holds a gap closed; only printed parts can.

---

## 1. Where the gaps come from

![Figure 1](fig01_where_gaps_come_from.png)

### 1.1 The geometry (calculated and argued)

- **The blades stack in layers on the pin.** Each blade sits one blade-thickness higher than the one
  below (2.5 mm; 12 blades make about 30 mm). Opening only turns each blade about the pin. So the open
  fan, cut across, is a staircase (figure 1B), and each seam is one blade's edge lying on the next blade's
  face. Source: `seam_options_2026-11-29/1_prior_art.md` §1 (line 42);
  `architecture_review_2026-12-18/11_printed_seal_stop_hold.md` §1.1 (lines 56–69). *Argued.*
- **Nothing presses neighbours together except the blades' own stiffness** and whatever the hub
  provides. *Argued* (same sources).
- **The overlap runs out towards the tip.** On the V1 outline (12 mm wide at the pin, 51 mm at the tip,
  220 mm long) opened to 13.09° per seam, the overlap is 6.9 / 4.4 / 1.9 / 0.8 mm at 100 / 150 / 200 /
  220 mm from the pin (`11_printed_seal_stop_hold.md` §3.1, line 224; figure 1C). *Calculated.* The
  2026-11-29 check against the print file gave 4.2 / 2.7 / 1.6 / 0.70 mm at 150 / 180 / 200 / 218 mm
  (`seam_options_2026-11-29/3_challenge.md` §A1, lines 24–29). *Calculated from the print file.*
- **Any shape nests when shut; only the part of the shape that is not the same all round the pin matters
  when open.** This is the rule that sorts the printed methods
  (`11_printed_seal_stop_hold.md` §1.1; `docs/backlog.md` lines 115–117). *Calculated.*

### 1.2 What was seen and measured on the printed fan (fan 00, V1)

All from [`docs/phase_logs/v2_w0_ground_truth.md`](../../phase_logs/v2_w0_ground_truth.md) unless noted.

| Fact | Kind | Where |
|---|---|---|
| With each pair opened to its click, "neighbouring tips barely overlap, and a little light comes through the open seams". Pressing the blades together by hand closes the gap; the click bumps are not what props them | Observed | lines 55–57 |
| The fan read **about 146°** on the open-angle template, against the 144° the prints are built for. Whether at the click or pushed fully open was not recorded | Measured | lines 110–112 |
| 2° over 11 seams is about 0.18° per seam, which uses up the ~0.7 mm of tip overlap | Calculated | lines 113–114 |
| The click (detent) does not stop the fan opening past the design angle | Observed | line 61 |
| Fan open on the table, hub held down: lifting one blade opens **about 5 mm** at the tip. The screw and stack were tight, so the log reads it as blade bending, not looseness at the pin. The force was not recorded | Measured | lines 85–87 |
| The operator felt the blades wobble while swinging | Observed | line 86 |
| Wind, hand-swung, vane meter: untaped 3.0 m/s average; all seams duct-taped 3.8 m/s; tips only tied 3.5 m/s. Run counts and distance not recorded; run-to-run spread at least 0.2 m/s | Measured (weak: single or unrecorded runs) | lines 76, 88–97 |
| The tape both seals and locks the blades into one sheet, so the 0.8 m/s does not separate leaking from wobble | Stated limit | lines 90–91 |
| Folded fan about 30 mm thick at the hub; "the thickness and opening/closing feel awkward" | Observed (operator) | lines 60–61 |
| Fan 00 weighs 212 g; the shop fans 23.6 g and 126.4 g | Measured | lines 29–33 |

**No gap has been measured with a feeler gauge.** The size of the resting gap along a seam is not known.
Figures such as "2–3 mm near the tips" in the review (`15_challenge_printed_design.md` §2.3, line 109) are
not measurements.

### 1.3 The four ways a seam opens (figure 1D), and what supports each

| Cause | What supports it | Kind |
|---|---|---|
| **1. Opened too far: no hard open stop.** The overlap at the tip is under a millimetre, so a fraction of a degree too far leaves an open slot | The 146° reading; the click cannot act as a hard stop because the blade only has to lift 1 mm to ride out of it (ADR-0010, lines 14–27) | Measured angle; the cause of the over-opening is "not confirmed" (W0 line 115) |
| **2. The blade bends away: too soft.** | The 5 mm lift; a blade stiffness of about 0.026 N/mm at the tip, i.e. a few grams lift it millimetres | The lift is measured; the stiffness is an estimate (`15_…` §3.2, line 170: "Neither is measured"). The swing itself bends neighbours by different amounts: 0.4–1.7 mm of relative gap at the tips at 2 swings a second (`seam_options…/2_brainstorm.md` §0.1, line 18). *Calculated, from a model never checked against a part* |
| **3. Printed slightly bowed or twisted.** A blade printed standing on its edge is a tall thin wall, and may not come out flat | `11_…` §1.1 lines 73–77 | Argued. Not measured: this is what evening test T8 checks |
| **4. Tilt at the pin.** A tenth of a millimetre of slack between bosses of 6 mm face radius would be 3.7 mm at the tip | `11_…` §4.6 lines 465–472 | Calculated. The W0 log says the hub was tight, so its share is unknown (`15_…` §6 row 7: "Unresolved") |

Two more facts about V1 that matter here:

- **V1 was already built to touch.** The boss is as thick as the blade where they join, and the overlap
  strips were flattened so that open neighbours lie flat. On the files, 89 % of the open overlap touches
  and the rest is within 0.2 mm (`docs/print_guide.md` lines 81–84, 278–290, 302–306). *Calculated on the
  files, not measured on the print.* So the gaps on the printed fan are a difference between the file and
  the print, or bending, or over-opening; the design on paper has none.
- **Sealing is worth wind in simulation.** Three flat blades fused into one piece pushed 25 % more air
  forward per blade than one blade alone, for 9 % more power per blade (solver spike, "Result: mesh, time
  step, several blades", on the unmerged branch `spikes/solver-steps-2-4`, commit `8e9ddca`,
  `spikes/2026-12-solver-go-no-go/README.md` lines 255–268). *Simulated,* on an idealised single piece
  with closed seams, by a solver not yet checked against a measurement. It says nothing about how to
  close a seam, and it is not on `main`.

### 1.4 How small is small enough? (calculated)

![Figure 2](fig02_leak_vs_gap_calculated.png)

The review applied a published formula for air flowing through a thin crack to the 11 seams
(`11_…` §2, lines 147–208; re-run in `15_…` §2.1).

- Below about 0.3 mm the air barely gets through, and a longer overlap helps.
- Around 0.5 mm the leak is 1–3 %.
- Above about 1 mm the overlap stops helping: about 5 % of the air per millimetre of gap.
- The adversarial reviewer tightened the figure to 0.3 mm, "with 0.5 mm as the edge of acceptable"
  (`15_…` §2.1, lines 78–79), and warned that percentage of air swept is not the same as wind lost:
  "no wind evidence supports it either way" (lines 102–104).

**State in the direction:** the size of gap that counts as closed is **Open** (row C4). Claude proposed
0.3–0.5 mm and the operator did not reply to that figure (ADR-0014, row C3 line 96 and appendix Q12).

---

## 2. Every method the project has written down

For each: what it is, where it is written, and its state in `docs/direction.md`. "History" means the
source is under `docs/archive/` or `docs/adr/retired/`, or is the V1.1 seam study; history is not a plan
or a result.

Short names for the sources:

- **R11** = `docs/research/architecture_review_2026-12-18/11_printed_seal_stop_hold.md`
- **R12** = `…/12_printed_architectures.md`
- **R15** = `…/15_challenge_printed_design.md` (the adversarial review of R11 and R12; where they differ
  the review's README says to use R15's corrected values)
- **Review README** = `…/architecture_review_2026-12-18/README.md`
- **S1–S4** = `docs/research/seam_options_2026-11-29/1_prior_art.md`, `2_brainstorm.md`,
  `3_challenge.md`, `4_half_pitch_strip.md`. Written for the V1.1 fan before the direction was set; its
  README says where 3 disagrees with 1 or 2, 3 wins
- **Coupons** = `spikes/2026-12-print-coupons/README.md`

### What the direction document says about seams

| Row | What it says (shortened) | State |
|---|---|---|
| A1 | Ideally completely 3D printed. A non-printed part such as the seal is fine if it is found that printing alone cannot give a fan that folds and opens with no gaps, or cannot give an optimized fan | Decided |
| A9 | The pivot pin may be a non-printed part, such as a bought metal pin | Decided |
| C3 | Structural integrity includes staying stiff enough to keep the seams closed | Decided |
| C4 | The TO formulation, including the size of seam gap that counts as closed | Open |
| D1 | Rigid printed blades on a pin stay the main line, redesigned so that the seal, the open stop and the hold are printed features | Pending (coupons C1–C6) |
| D2 | The order in which to try seals if coupons fail. The review's order: designed twist; co-printed flexible lip; co-printed flexible hinges or webs; glued film strip last. Only "non-printed last" is the operator's | Open |
| D3 | The glued film strip is on hold for the fan; paper or film strips stay acceptable as a test tool | Decided |
| D4 | Blade length, blade count, overlap, tip outline, thickness | Open |
| D5 | A co-printed flexible part counts as printed, ranked after a single-material print | Working assumption (coupon C1, then C4) |
| G1 | No through-holes in the blade surface | Decided |
| G2 | Blades may touch with no gap | Decided |

The operator's own words that these rest on (ADR-0014 appendix):

- Q1: "if there is no way to 3d build a desing that can fold and open with no gaps, and adding something
  like the seal is the only way to go, then thats fine".
- Q19: "idealy the fan should be completely 3d printed as long as we can create a trully optimized 3d
  printed fan … or we do the research... but i think from your current findings that it should be
  possible...".
- Q7 (2), on whether a co-printed flexible lip counts as printed: "yes - maybe we should test this
  first?".
- Q26: "Integrity includes staying stiff enough to keep the seams closed - this also inlines with both
  preventing gaps and maximizing wind (since flex reduces wind as far as i understand)".
- Q36: "the Pin (thats inserted to hold the blades) can be non printed, like a metalic item i buy".

### Tier 1: one printed material

![Figure 3](fig03_methods_tier1_shape.png)

**1. Wider, constant overlap out to an arc-shaped tip.**
Keep 8–10 mm of overlap all the way out, in place of V1's 12 mm tapering to under 1 mm, and make the tip
an arc centred on the pin. On its own it closes nothing: "S1 is necessary and not sufficient" (R11 §3.1,
lines 217–239). Variants: a wider tip (S2 #9, line 126); a smaller open angle (S2 #8, lines 119–124; S3 §G
says a hard stop at the existing angle removes the slot with no loss of area); a thirteenth blade at 12°
(R11 line 230). Cost table: R15 §4.3 (lines 302–313). In the coupons as part of C3 ("8 mm constant lap",
a provisional outline, not a decision). **State:** overlap and tip outline are Open (D4).

**2. Designed twist.**
Each blade is printed with a slight twist that grows from nothing at the hub to 1–2 mm across the tip.
Shut, identical twisted blades nest with no stress. Open, each presses on its neighbour (R11 §3.2, lines
241–287; R15 §5). It is a hold by force, and seals together with method 1. **State:** first in the
review's order of seals, which is Open (D2); the working direction it belongs to is Pending (D1). The
secondary review noted that D2 lists the twist as a fallback while the review treats it as the first-choice
Tier-1 seal (`adr_0013_execution_2026-12-18/6_review_adrs_and_direction.md`, line 151).

**3. Zero-clearance stack (what V1 already aims at).**
Make the blade exactly as thick, measured along the pin, as the step between blades at the hub, so that
flat faces touch at every angle. V1 did this: boss flush with the blade, overlap strips flattened
(`docs/print_guide.md` lines 81–84, 302–306). The printed fan still gapped. R11's gap formula
(§1.1, line 66) says a blade thinner than the step leaves a gap everywhere, and a blade thicker than the
step presses even when shut. **State:** "Blades may touch with no gap" is Decided (G2). Whether touching
by itself is enough is what the printed fan answers: it was not.

**4. Stiffer blades.**
(a) By design rule: structural integrity includes staying stiff enough to keep the seams closed. **State:
Decided (C3);** the gap figure and the load cases are Open (C4).
(b) By blade count: eight blades of 3.75 mm take up the same 30 mm stack and are each about 5 times stiffer,
with 7 seams in place of 11 and a folded fan 85–90 mm wide (R11 §4.7, lines 482–491). R12's eight-blade
figures are for a smaller fan, 126° and not 144° (R15 §6 row 5). (c) By a dished shape on thin wide blades
(R12 P4). **State of (b) and (c):** blade count and thickness are Open (D4).

![Figure 4](fig04_methods_tier1_features.png)

**5. A printed open stop.** The variants written down:

| Variant | Where | What the reports say |
|---|---|---|
| A plain stud in a blind curved pocket at 100–110 mm from the pin | R15 §4.4, §8.1; R12 P1 (lines 120–126); coupon C2's "plain-stud control" | Survives, pending a coupon. A blind pocket is a recess with a floor, not a hole |
| The closed end of an arc rail's groove (method 6) | R11 §4.1 | The same stop, with a hold added |
| A steep "sawtooth" wall on the click recess | S2 #7 (line 115); S3 §J | For V1.1; history |
| Lip on lip (method 7) | R11 §3.3 | Stop along the whole seam |
| A stop ear on the tail | R11 §4.3 | "Fatal as drawn": neighbours' ears collide when shut. Fixable as a stud in a pocket, less accurate than mid-blade (R15 §5.3) |
| Teeth or a stud on the boss faces; a keyed pin; guard-blade end stops | R11 §4.4 | Rated low: at the hub the load is 22–67 N and 0.1 mm of print error is millimetres at the tip (R11 §1.4) |
| Shifting and tightening the V1 click | ADR-0010 decision 1 | Superseded by ADR-0012; history for V1.1 |
| The glued strip as the stop | ADR-0010 decision 2, ADR-0012 | Method 16 |

**State:** a printed open stop is part of D1, **Pending.** Where and what kind is not in the direction.

**6. Undercut arc rail.**
A short T-shaped shoe on one blade rides in a T-shaped groove on its neighbour; the groove follows a
circle about the pin, so it slides at every fold angle, adds no folded thickness, and stops the blades
lifting apart. The groove's closed end is the open stop (R11 §4.1, lines 366–418; S2 #5). An arc feature
"is a hold and a guide, not a seal" (R11 §1.2). R15 §4: the inner rail (about 105 mm from the pin)
"survives, needs a coupon"; the outer rail and the claim that two rails hold the gap under 0.5 mm are
"fixable, low odds" (eight problems listed, lines 267–300). Coupon C2. **State:** part of D1, Pending; not
named in the direction.

**7. Hook lips along the edges, on today's thick blade.**
A raised lip along each long edge, up on one and down on the other. Open, lip meets lip: a stop and two
lines of seal (R11 §3.3, lines 289–331; the precedent is a 1940s paper-fan patent, S1 §6). Each blade
rests on the lips when shut, so the fold grows unless the body is thinned. R15 §3.5: stop "fixable";
on a stiffer body it still needs "a second mechanism holding the blades together, at which point the lips
are a stop and little else". S2 #10 called edge hooks impossible; S3 §D corrected that to "edge-wrapping
hooks are impossible; interface hooks need a fold-length groove or a ride-over". **State:** part of D1,
Pending; not named.

**8. "Z-seam" on a thin single-skin blade.**
The same idea on a blade made of one thin printed wall (0.45–0.84 mm), where the flanges hang in the space
between skins (R12 P2, lines 142–186; R12's first choice). R15 §3: seal and tie "fatal as dimensioned";
the blade is 4–8 times softer than today's, the hook engages by under 1 mm while neighbouring tips move
1–8 mm relative to each other, and one flange is always an unsupported overhang; "under 10 %". The Review
README: "Thin flanged edges ('Z-seam') do not survive" (line 165). Coupon: demoted to R15's step 6; not
among C1–C6. **State:** not in the direction.

**9. A hooked click inside the overlap.**
The existing click bump made mushroom-shaped, slipping under a small ledge at the open position
(S1 §8; S3 §D, lines 166–173), or a small field of barbs copied from bird feathers (S1 §4.1). History,
written for V1.1. Shared weakness: it lets go if the seam drifts back by more than the hook's length.
**State:** not in the direction.

![Figure 5](fig05_methods_tier1_other.png)

**10. Tip claw.** A small claw on one blade's tip corner riding in a groove along the neighbour's tip end
face (S2 #6). S3 §F: not valid on the printed blade, whose tip is a straight line and not an arc;
"a V2 or late-V1.1-reprint item". History. **State:** not in the direction.

**11. Printed strap with T-ends in blind pockets.** The glued strip of ADR-0010 made printable: a thin
strap whose T-shaped ends slide into blind keyhole pockets, so nothing is glued (R11 §4.5 in PETG, a
"Tier 1 fallback"; R11 §5.2 in TPU). In PETG the fold is a wear item: the one published test gives about
860 folds for PETG hinges and 160 for PLA. In TPU it folds without trouble but is a soft stop. 22 small
parts. **State:** not in the direction. (Whether a separately printed strap that is slid in counts as
"printed" in the sense of row A1 has not been asked.)

**12. The hub.** Wider boss faces (12–15 mm radius in place of 6), the tails clamped flat, a stated clamp
force, a printed spring cap (R11 §4.6; R12 P1 line 118; R15 §10 item 2: the twist needs a clamp force of
10–20 N, "which neither report sizes"). R11: "necessary … and nowhere near sufficient", because the 5 mm
lift was read as bending. Soft pads on the boss faces as a friction hold are in R11 §5.3 (Tier 2). In
figure 5 the left panel is V1 and the right panel is the change. **State:** not in the direction. The pin
itself may be a bought metal part (A9, Decided); whether a bought spring or washer on it counts as part of
the pin has not been asked.

**13. Ideas the reviews set aside** (each with its reason):

| Idea | Where | Reason given |
|---|---|---|
| Thin springy lips, fins, comb or brush teeth in PLA or PETG | R11 §3.5, §1.3; S2 #13 | A printed hard lip is 100–2000 times stiffer than the blade, so it props the neighbour up and does not bend; made soft enough it breaks within hundreds of folds |
| Grooves cut in the overlap faces to slow the leak (a "labyrinth") | R11 §3.6 | Only matters above about 0.75 mm of gap, "where the design has already failed" |
| Blades curved across their width | R11 §3.6; S2 #15 | Nest shut, but must climb over each other's hump half-way through opening. "Parked" |
| A lap closed by air pressure | S2 #11 | 50–100 times too weak, and the push reverses each stroke |
| A fan printed already assembled (print-in-place) | R12 P3; R11 §4.5 | Prints with a 0.3 mm gap by construction; cannot be printed assembled on edge; tabs reported to break |
| Other stacking orders (two or three decks, alternating layers) | R11 §4.8; R12 P9 | No order reduces the stack or changes the seam; fewer levels make the shut fan wider |
| Telescoping or rolled blades | R12 P10 | Twice the seams; a rolled sheet takes a set |
| Meeting edge to edge with no overlap, with a bevelled edge and a click (the original V1 plan) | `docs/archive/plan_R11.md` (history) | Never tested as planned; the printed fan gapped |
| Changing the swing itself | S2 #17 | "operator technique, not a fix" |

### Tier 2: rigid plus soft plastic printed together

![Figure 6](fig06_methods_tier2.png)

**14. Co-printed soft lip.**
A strip of TPU 8–10 mm wide and 0.6–0.8 mm thick, printed as a continuation of each blade's covered edge,
leaning towards the neighbour that covers it and wiping its underside (R11 §5.1, lines 514–541; R12 Q3).
It follows a gap anywhere from 0 to about 2 mm. It does not stop or hold. R15 §7.3: "the only seal in
either report that tolerates the 1–2 mm of misfit the printed fan actually has"; the open point is that
closing drags the lip against its grain, so "stick-slip and squeal are likely". The joint to the rigid
plastic is weak when flat, so the lip is keyed in. Coupons C1 (files built 2026-12-18, not printed) and C4.
**State:** second in the review's order (D2, Open). That a co-printed flexible part counts as printed is a
Working assumption (D5), not a decision.

**15. Soft-hinged rigid panels, or a soft web on sticks.**
Not blades on a pin: stiff panels joined edge to edge by soft printed hinges, folding like a paper fan
(R12 Q2), or a soft web printed between sticks (R12 Q1). The surface is continuous, so there is no seam.
R15 §7.2 argues it was under-rated: "sealed, stopped and held by construction", about 91–102 g. What it
gives up: it prints flat, so the surface is flat or a cone, not a free shape; a weaker home for lights; it
shares the TPU risk. A web printed between *pinned* blades in one go is not possible (R11 §5.2, lines
554–556). Coupon C5. **State:** "co-printed flexible hinges or webs" is third in the review's order (D2,
Open). It would replace the Pending main line (D1), which is the architecture ADR's question.

### Tier 3: non-printed parts (last resort under row A1; mostly history)

![Figure 7](fig07_methods_tier3_history.png)

**16. The glued film seam strip.**
A strip of film through each seam, glued to both blades, pulled tight when the fan is open. Accepted for
the V1.1 fan in ADR-0010 (decision 2) and ADR-0012; worked out in S4 (glue lines just over half a seam
apart so the fan can still shut). Never built or tested. S3 §B and §J: it is a stop and a seal, but ties
the blades together only weakly, because the click's free play lets it go slack. Variants: glued to the
back faces and wrapped round the edge (S2 #2; S3 prefers it); one continuous outer band (S1 §3).
**State: Decided: on hold for the fan** (D3; "The glued strip is not part of any fan design",
`docs/direction.md` line 117). Paper or film strips stay acceptable as a test tool.

**17. Film flap seals.** A loose film flap on each blade edge, pushed shut by air pressure on one stroke
or the other (S2 #3). Seal only. Risks named: buzz, flaps rucking up when closing. History. **State:** not
in the direction; Tier 3.

**18. Magnets in the overlap.** A small magnet in each face, lined up only when the fan is open (S2 #4;
S3 §E, which found the retrofit as written props the seam open, and gave a fix). S3 ranked it first *for
V1.1* as "the one tie here that the seam play does not defeat". History. The seam study's README (note of
2026-12-18): "a last-tier option and is not planned"; `v2_plan_review_2026-12-19/README.md` lines 87 and
106 likewise. A magnetic catch is also in the archived V2 backlog (history). **State:** not in the
direction; Tier 3.

**19. Felt or brush strip.** S2 #12: "Reject" (adds 0.5–1 mm per seam; heavy to open; nothing at the tip).
History.

**20. Elastic tie.** S2 #14: pulls the fan shut as well as together; "Low". History.

![Figure 8](fig08_methods_tier3_outside.png)

**21. A pleated sheet on sticks (a leaf).** How shop fans are made: thin sticks carrying one continuous
sheet. Over the whole fan (round 1 of the review, `3_architecture_candidates.md` candidates B, F, L) or
over the outer band of rigid blades only (S2 #16; S1 §3). The Review README (Finding 3): "The leaf family
drops to last resort", because a printed airtight sheet weighs 6–13 times fabric and printed PLA or PETG
creases failed at about 160 and 860 folds in the cited study; a fabric or film sheet is Tier 3. **State:**
not in the direction; under A1 it would follow a finding that printing does not work.

**22. Tape over the seams.** The only seam-closing thing actually tried: duct tape over every seam
(3.0 → 3.8 m/s), tape across the tips (3.5 m/s), a holding tape that sealed nothing (W0 lines 58–59,
88–97). It locks the fan open. **State:** a test tool (D3, Decided).

---

## 3. Methods from outside the project

These are **additions made for this report**, from a web search on 2026-12-20. Some repeat what the
project's own prior-art study (S1) already found; those are marked. "Fetched" means the page was read;
"snippet" means only a search summary was seen and the wording should be re-checked before it is relied
on. No source was found that describes a printed fan claiming sealed or gap-free seams.

| # | Mechanism | How it closes its seams | What the source says | Fits this project? |
|---|---|---|---|---|
| 23 | **Traditional brisé fan** (all sticks, no sheet) | A ribbon near the top, threaded through slits in every stick or glued to each, links the sticks | "A folding fan comprised solely of sticks and guards, the sticks held by a ribbon at top and a pivot pin/rivet at the base" ([Fan Circle International](https://fancircleinternational.org/types-of-fan/), fetched). "held together by a ribbon glued to each stick or threaded through pierced openings" ([The Fan Museum](https://www.thefanmuseum.org.uk/?p=637), fetched). "threaded together with a narrow silk ribbon" ([V&A O457684](https://collections.vam.ac.uk/item/O457684), fetched). Also in S1 §2 | Slits are through-holes (G1) and a ribbon is not printed (Tier 3). The no-hole versions are methods 11 and 16. No source says the ribbon presses sticks face to face, or describes gaps while waving (S1 §9 found the same) |
| — | **Palmette fan** | "individual leaves attached to each stick, held with a thread" (Fan Circle International, same page, fetched) | The closest traditional match to separate rigid blades: again a thread link | As 23 |
| — | **Pleated folding fan** | One continuous pleated sheet spans all the sticks, so there are no seams; heavier guard sticks protect it | "a flexible pleated leaf mounted on sticks" ([New Bedford Whaling Museum glossary](https://www.whalingmuseum.org/online_exhibits/fans/glossary.html), fetched) | Method 21 |
| 24 | **Printed folding fans** | A peg on one blade travels in a slot or track in the next and stops at its end; print-in-place fans leave 0.3–0.4 mm between blades | [Thangs "Snap Fan"](https://thangs.com/m/1564709) (fetched for R11 §6.1); Printables 944878, blades "can't over extend or pass through their collapsed state", and the author's warning that tabs break if opened fast (snippet, in S1 §6 and R11 §6.1); MakerWorld 729562, versions with 0.3 and 0.4 mm blade gaps (snippet) | The stop transfers as a *blind* pocket (method 5). A through-slot breaks G1. R11 §6: "nobody reports solving tip separation" |
| 25 | **Camera iris** | Thin leaves overlap one another and are kept flat by the plates they sit between | "the diaphragm leaves will overlap each other at the center and completely close the aperture" ([US 3,136,236](https://patents.google.com/patent/US3136236A/en), fetched). R11 §6.3: irises "hold blades flat with plates, which a fan does not have" | Only at the hub (method 12): a fan's blades are not between plates further out |
| 26 | **Iris with a second set of blades** | A second layer of blades covers the gaps left by the first | The control blades "serve the additional function of closing, in a light-tight manner, spaces which form between the blades" ([US 3,055,282](https://patents.google.com/patent/US3055282A/en), fetched) | New to the project. On a fan each cover leaf would need its own level on the pin, so it adds its thickness for each of the 11 seams to the fold; it would itself need holding flat. No figures exist. *Argued (Claude)* |
| — | **Venetian blind with profiled slats** | Each slat's raised edge comes to rest against the next slat's flange; a soft coating on the edge improves it | "The sealing effect … very largely depends on the extent to which the adjacent slats overlap"; an elastic coating makes light exclusion "still more complete" ([US 3,971,427](https://patents.google.com/patent/US3971427A/en), fetched) | The same idea as hook lips (7) with a soft face (14) |
| — | **Ventilation dampers** (pivoting metal blades that shut an air duct) | Overlap alone leaks; low-leak dampers add soft seals along the blade edges, locked into the edge mechanically | "low-leakage dampers are normally supplied with blade and jamb seals"; "There can be a 10-to-1 difference in a damper supplied with mechanically locked seals … versus a damper supplied with no seals at all" (AMCA inMotion, Fall 2007, [PDF](https://www.ruskin.com/doc/id/3149), fetched). Also in S1 §5 | Supports method 14, and supports keying the lip into the blade over relying on a flat bond |
| — | **Shiplap boards** | A step cut along each board's edge lets neighbours overlap while the faces stay level | "The rabbet allows the boards to overlap in this area"; "relatively tight seal when lapped" ([Wikipedia, Shiplap](https://en.wikipedia.org/wiki/Shiplap), fetched) | On blades stacked on a pin a stepped edge behaves as a lip: R11 §1.1 treats an "edge joggle" as "same as a lip" (method 7) |
| — | **Bird wing feathers** | Tiny hooks lock overlapping feathers as they spread and release as they fold; the feathers separate on the upstroke | "The structures interlock when overlapping feathers … are extended for flight" ([Physics Today on Matloff et al. 2020](https://physicstoday.aip.org/news/barbs-of-a-feather-lock-together), fetched); "the primaries are separated and rotated" on the upstroke ([Wikipedia, Flight feather](https://en.wikipedia.org/wiki/Flight_feather), fetched). Also in S1 §4 | Method 9. A seam that seals on one stroke and vents on the other is listed in S1 §4.2 as a speculative idea needing simulation |
| — | **Labyrinth seal** | No contact: the air is made to follow a long winding path | "provides a tortuous path to help prevent leakage" ([Wikipedia, Labyrinth seal](https://en.wikipedia.org/wiki/Labyrinth_seal), fetched) | The long thin overlap of method 1 is this principle. Added grooves were set aside (method 13) |
| — | **Printed magnets** | A printed part cannot be a useful magnet; closures use bought magnets | Magnetic filament "cannot gain truly magnetic properties at home conditions" ([Prusa](https://www.prusa3d.com/product/prusament-petg-magnetite-40-grey-1kg), fetched) | Confirms method 18 is Tier 3 |

Not found: any source on how thick iris blades are or whether they are sprung; any source saying brisé
sticks overlap when open.

---

## 4. Comparison of all methods

Read with the evidence labels at the top. "Stack" = folded thickness at the pin for a 12-blade fan of
2.5 mm blades (V1: about 30 mm); figure 9 shows the same numbers. "Far from the pin" matters because
weight near the tips is what makes the fan hard to start and stop (swing effort).

![Figure 9](fig09_folded_thickness_by_method.png)

| # | Method | How it closes the gap | Tier | Folded thickness and folding | Weight far from the pin | What could make it fail | Test that confirms or kills it | Evidence today | State in the direction |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Wider, constant overlap + arc tip | Makes the leak path long and thin, and leaves room for a stop error. Seals only if something holds the gap small | 1 | +0 mm. Tip 7–10 mm wider (51 → 58.5–60.5 mm), so the shut fan is that much wider | +1.1 g per blade at 8 mm, +2.1 g at 10 mm; swing inertia +10–15 % (R15 §4.3) | Nothing holds the gap: "necessary and not sufficient" | C3 (three blades, 8 mm lap). Simulation can price the overlap (section 5) | Calculated | Open (D4) |
| 2 | Designed twist | Neighbours press on each other when open: 0.15–0.9 N per seam for 1–2 mm of twist | 1 | +0 mm; nests shut with no stress. Opening gets firmer over the last half. Open fan becomes a shallow staircase: end blades ±5.5–11 mm at the tips | None | End seams have the least force (1.8× margin, under 1× for a hard swing); printed lean error is as large as the twist; needs a firm hub (10–20 N); slowly relaxes if left open or warm; wrong-handed twist opens every seam | T8 first (is the misfit the same on every pair?). Then C3, flat set against twisted set | Calculated; reviewer's odds as a complete design about 45 % (R15 §5.4) | Open (D2: first in the review's order); D1 Pending |
| 3 | Zero-clearance stack | Faces touch at every angle if the blades are flat and stiff | 1 | +0 mm. A blade thicker than the step presses when shut and adds friction | None | It is V1's approach and the printed fan gapped | T8 feeler check, shut and open | Calculated on V1 files (89 % touching); **measured failure** on the print | Decided as permitted (G2) |
| 4 | Stiffer blades | Each blade bends away from its neighbour less | 1 | (b) Eight 3.75 mm blades: the same 30 mm, but 85–90 mm wide shut (V1 about 51 mm). 7 seams | Not worked out for a 144° eight-blade fan | Stiffness alone does not stop over-opening or cure a bowed print; wider shut fan may not be liked | Tip-deflection spike (`spikes/2026-12-tip-deflection/`) and T8 step 3 give real stiffness; R15 step 9 (parked) | Calculated (about 5× per blade) | (a) Decided (C3); gap figure Open (C4). (b) Open (D4) |
| 5 | Printed open stop (stud in blind pocket, mid-blade) | Stops the fan before the overlap runs out. At 100–110 mm from the pin the load is 2–4 N and 0.1 mm of error is about 0.05° | 1 | +0 mm; slides freely | About +4 g for the whole fan (R12 P1) | Stud snaps on a fast flick-open; binds; nothing keeps the fan against the stop while swinging (R15 §10 item 1) | C2 (plain-stud control), with 100 flick-opens | Calculated | Pending (D1) |
| 6 | Undercut arc rail | Holds neighbours together along the pin at every angle; groove end is the stop | 1 | +0 mm; slides freely if the fit is right | +0.5–1 g per blade; about 9 g for the fan | Fine sliding fit on a tall thin print; the rail's own clearance (0.2–0.25 mm) uses most of the gap budget; rattle; no retention on the shut side yet; outer rail sits on a slope in thin skin | C2 (three clearances, 1,000 cycles, flicks) | Calculated; inner rail "survives, needs a coupon"; two-rail design 30–35 % (R15) | Pending (D1) |
| 7 | Hook lips, thick blade | Lip meets lip: stop plus two lines of seal | 1 | **+1 mm per blade → 42 mm** (0.5 mm lips: 36 mm). 30 mm only if the body is thinned to 1.5 mm, at about half the stiffness. Lips rub the full travel | Small; less if thinned | Unhooks when knocked; top-edge lip is an unsupported overhang; needs a constant-overlap outline; needs a hold as well | R11's lip strip (folded into R15 step 6); not among C1–C6 | Calculated; R11 about 50 % | Pending (D1); not named |
| 8 | Z-seam, thin skin | Flange meets flange along the seam | 1 | 2.0–2.5 mm per blade → 24–30 mm | Much lighter (85–128 g fan, calculated; R15: not to be quoted as the mass of a sealed fan) | Blade 4–8× softer; hook under 1 mm against 1–8 mm of relative tip movement; overhang | R15 step 6 (demoted) | Calculated; "under 10 %" (R15) | Not in the direction |
| 9 | Hooked click / feather catch | A bump hooks under a ledge at open | 1 | +0 mm; rides over the face on blade flex | None | Lets go when the seam drifts back; small PLA hooks break | None planned | Argued | Not in the direction (history) |
| 10 | Tip claw | Ties the tips where overlap is least | 1 | +0 mm | About 0.1 g at the tip | Needs an arc tip and 3 mm of tip overlap; 0.8 mm teeth; near-zero clearance between neighbours' claws | None planned | Argued | Not in the direction (history) |
| 11 | Printed strap in blind pockets | Pulled tight when open: a stop and a cover | 1 (PETG) or 2 (TPU) | +0.2–0.3 mm per seam (PETG) → 32–33 mm; +0.4 mm (TPU) → 34.4 mm. The loop must not catch when folding | Small | PETG crease wears out (hundreds of folds); TPU stretches (soft stop); ties only weakly; 22 small parts | None planned; R11's "fallback" | Calculated | Not in the direction |
| 12 | Hub: wider faces, clamp, spring cap | Cuts the tilt share of the gap; gives the twist something to push against | 1 (2 with soft pads) | +0 mm in the stack; wider hub in the hand | At the pin: none that matters | The gap is mostly bending, not tilt (W0); a wider hub was already uncomfortable in the palm | T8 step 3 (tip drop clamped against on the pin) | Calculated | Not in the direction |
| 13 | Thin hard lips, combs, grooves, camber, etc. | — | 1 | Lips add their height; camber jams mid-travel | — | Set aside by the reviews (reasons in section 2) | — | Calculated | Not in the direction |
| 14 | Co-printed soft lip | A soft lip wipes the neighbour's underside and follows a gap of 0–2 mm with 0.25–0.35 N | 2 | +0 mm; shut fan 8–10 mm wider. Closing drags the lip against its grain | About 1.5 g per lip, along the whole edge | TPU will not print or bond on this printer; lip peels at its ends, flips, squeals or drags; does not stop or hold | **C1** (20 min, files built), then C4 (500 open-close cycles, shimmed gaps) | Calculated; reviewer's odds for the Tier-2 design 60 % | Open (D2); Working assumption (D5) |
| 15 | Soft-hinged panels / soft web | No seam: the surface is continuous | 2 | About 25 mm, folds like a paper fan | About 91–102 g fan (calculated) | TPU risk; hinges peel or take a set when stored folded; flat or cone shapes only | C5 (three hinged panels, 1,000 folds, a week folded) | Calculated; 55–65 % (R15) | Open (D2, third); replaces the Pending main line |
| 16 | Glued film strip | Stop and cover | 3 | +0.1–0.2 mm per seam → 31–32 mm | 1.5–2.5 g in all | Goes slack; glue peels; crease fatigue; non-printed | T7 is its mock-up as a seal | Calculated; never built | **Decided: on hold** (D3) |
| 17 | Film flaps | One flap pressed shut per stroke | 3 | +0.05 mm per face; flaps stick out 8–15 mm | About 1.5 g | Buzz; rucks up when closing; no stop or hold | T7 is close to it | Argued | Not in the direction (history) |
| 18 | Magnets | Hold neighbours together when open | 3 | +0 mm if flush | About 0.6 g, at 120–150 mm | Lets go once 2 mm apart; no seal at the tip; polarity; non-printed | None planned | Calculated (forces not from a maker's table) | Not planned (history) |
| 19 | Felt / brush | Fills small gaps | 3 | **+0.5–1 mm per seam → 36–41 mm;** heavy to open | — | Rejected in S2 | — | Argued | Not in the direction (history) |
| 20 | Elastic tie | Pulls blades together | 3 | — | — | Pulls the fan shut | — | Argued; "Low" | Not in the direction (history) |
| 21 | Pleated sheet on sticks | No seam | 3 (fabric/film) | As a shop fan | Shop fans: 23.6 g and 126.4 g (measured) | Non-printed; printed sheet too heavy and cracks | — | Shop fans measured at 3.4 and 3.8 m/s | Follows A1's fallback only |
| 22 | Tape | Seals and locks | test tool | Cannot fold | — | — | T6, T7 use it | **Measured:** 3.0 → 3.8 m/s (weak) | Test tool (D3) |
| 26 | Cover leaves (outside) | A second leaf lies over each seam | 1 | Adds one leaf thickness per seam (no figure) | Unknown | Leaves need holding flat too; doubles the parts | None | Argued (Claude) | Not in the direction |

---

## 5. What is not known, and what would settle it

### 5.1 What is not known

1. **How big the gaps on fan 00 are, and where along the seam.** Never measured with a gauge.
2. **Which cause dominates:** over-opening, bending, a bowed print, or hub tilt. The W0 log reads the 5 mm
   lift as bending; the force was not recorded and the blade's stiffness is an estimate.
3. **Why the fan opens to about 146°.** "Not confirmed" (W0 line 115). The original design angle was
   13.29° per seam, which is 146.2° over 11 seams; the prints were changed to 13.09° (`docs/print_guide.md`
   lines 307–310). That the measured angle matches the *old* design angle is not remarked on in any
   document. It may be a coincidence; it is worth a look.
4. **Whether sealing alone gains wind, or whether the taped gain came from locking the blades into one
   stiff sheet,** or from the operator swinging a stiffer fan harder. S3 §C could find a mechanism for only
   0.2–0.3 m/s of the 0.8.
5. **How much wind a gap of a given size costs.** The only figures are the crack-flow calculation (share
   of air, not wind) and the three-blade simulation (closed against a lone blade, no gap sizes).
6. **Whether TPU prints and bonds on this printer.** Unverified everywhere it is mentioned.
7. **Whether a blade printed on edge comes out flat** to a few tenths of a millimetre.
8. **Whether any of the printed features slides, holds and survives use.** None has been printed.
9. **How the open fan's shape changes with a twist** (the staircase), and whether that matters for wind.
10. **Which gap counts as closed** (row C4, Open), and whether "no gaps" is judged by eye or by wind.
    R15 §2.4 notes the two are different tests: an overlap of 4 mm with a working stop blocks the line of
    sight at any gap under about 2 mm.

### 5.2 Suggested order, cheapest and most decisive first

These are suggestions. The roadmap's order is not changed by this report.

| Step | What | Cost | What it settles | Kind |
|---|---|---|---|---|
| 1 | **T8, the blades themselves** (`spikes/2026-12-evening-facts/README.md`, lines 172–191): feeler gauge between two blades shut and open; flatness of four blades on a table; tip drop under 5 g with the boss clamped and then on the pin | Free, one evening | Unknowns 1, 2, 7. If the open gap is the same on every pair, a twist can cancel it; if blades differ at random, Tier 1 sealing is in doubt; clamped against on-pin separates bending from hub tilt | Hand measurement, already written |
| 2 | **Re-read the open angle,** at the click and pushed fully open, and compare two blades laid on the template at 13.09° and 13.29° | Free, minutes | Unknown 3: a missing stop, or a fan that clicks at the old angle | Hand measurement; a suggested addition |
| 3 | **T7, seal-only** (same file, lines 157–170): holding tape only, loose plastic strips over every seam, fully taped; blocks of five runs | Free, one evening | Unknown 4: whether a seal that lets the blades move is enough (favours lips and laps) or the blades must be held together (favours rails, twist, stiffness) | Hand wind test, already written |
| 4 | **Coupon C1,** the soft-lip material test (Coupons, lines 30–82) | 20 min of printing; files built | Unknown 6. If it fails twice, methods 14 and 15 drop out | Printed coupon, already written |
| 5 | **Simulation: three flat blades with real gaps** (below) | Roughly an hour of computing per case once meshed, from the spike's own timing | Unknown 5, as an indication | Simulation; a suggested addition |
| 6 | **Coupon C2,** rail stubs and the plain-stud control at 105 mm | About 4 h | Whether a printed stop and hold slide, repeat and survive flicks (methods 5, 6) | Printed coupon |
| 7 | **Coupon C3,** three full-length blades with an 8 mm constant overlap and inner rail, one set flat and one with a 1.5 mm twist | About 4–8 h | Methods 1 and 2 together: does a 0.5 mm feeler enter the open seam; does 5 g on a tip open it | Printed coupon |
| 8 | **Coupon C4,** the soft-lipped blade pair (needs C1) | About 2 h | Method 14: light-tight at 0, 1 and 2 mm of shimmed gap; 500 open-close cycles without flip, peel or squeal | Printed coupon |
| 9 | **Coupon C5,** three soft-hinged panels (needs C1) | 30 min | Method 15 | Printed coupon |
| 10 | **Coupon C6,** the full fan of whichever passes; then wind against taped fan 00 | About 8 h | Whether eleven seams work at once, which a three-blade coupon cannot show | Printed fan |

### 5.3 What a simulation could measure

The solver spike has a working three-blade case: three flat blades fanned 12° apart, in one plane, fused
where they overlap. Variations that would speak to this report:

1. **In-plane slots.** The same three blades with a slot between neighbours near the tip of, say, 0.5, 1,
   2 and 4 mm (the over-opened fan). Output: forward push and power per blade against the closed case.
   Caution from the spike itself: its first mesh at 13.3° "left a sliver gap between the tips and the run
   diverged on its first steps", so very thin slots need care in meshing.
2. **Blades stacked in layers,** as a real fan is: each blade one thickness higher, overlapping by 2 mm
   and by 8 mm, with a face-to-face gap of 0, 0.5, 1 and 2 mm. This tests the crack-flow calculation of
   figure 2 in terms of wind, and prices the overlap of method 1.
3. **The staircase by itself:** stacked with no gap against the fused single plane. This shows whether the
   one-blade-thickness steps matter, and whether the two stroke directions differ (the staircase is not
   the same from both sides).
4. **A twisted open fan** (method 2's staircase of 5–11 mm at the tips) against the flat one.
5. **A lip or flange standing 1 mm proud** on each seam (methods 7, 14), to see whether it matters to the
   flow.
6. Later, with a structural model: how far neighbouring tips move apart under the swing's own loads, to
   check the 0.4–1.7 mm figure. The structure code on `main` is frozen until the structure ADR
   (`CLAUDE.md` §7.6), so this waits.

Limits, stated plainly:

- **These would be indications, not design evidence, until the solver has reproduced measured differences
  between printed fans** (`CLAUDE.md` §7.4 item 6; row E5, a working assumption). The spike's own reading
  is "go for forces and effort; not yet shown for wind at a distance".
- All runs are 3D. Nothing here should be run in 2D as design evidence.
- Gaps under about 0.5 mm need cells far smaller than the spike's 2 mm; below that the crack-flow formula
  is likely the better tool, and it is exact for slow flow in a thin gap (R11 §2.1).
- A rigid simulation holds the gap fixed. Whether a real seam *stays* at that gap while swinging is the
  whole difficulty, and the simulation says nothing about it.

### 5.4 What only a printed part can show

- Whether a 220 mm blade printed on its edge is flat to a few tenths of a millimetre.
- Whether a sliding fit of 0.2–0.25 mm prints repeatably on this printer, and what it does after a
  thousand cycles.
- Whether TPU prints, bonds and stays bonded; whether a lip squeals, flips or drags.
- Friction when opening and closing, and how the fan feels in the hand.
- Whether a stud survives a fast flick-open.
- Creep: whether a twist's press, or anything under steady load, fades when the fan is left open or warm.
- Noise: rattle from parts with clearance, loaded one way then the other on every swing.
- Whether the fan folds "nicely" in the operator's judgement, which is the test that matters for the
  bulgy worry.

---

## 5.5 The operator's comments on this report (2026-12-20), verbatim

Added by Claude after the operator read the summary. Nothing here is a decision.

**On overlap:**

> i get your point abotu the overlap causing minimal leak, but more overlap also means wider blades to
> achieve this.. im not saying this is a bad idea, but worth doing proper research on...

**An idea** (the operator attached a picture of L-shaped angle strips, the kind sold as corner trim):

> what if we consider insted of indents, having some hook mechanism op and bottom that lock in the blades
> for opening limit and would clap the edges maybe something like having one of these on the top and one
> at the bottom, or smaller less rigid versions? i can see how this would be great to hold the blades are
> open and prevent gaps, but i can see how this could also make it hard to fold the blades once they are
> clamped at the opne positions... so maybe it can help find something more optimal...? unless we find
> better solutions...

Claude's note on where this sits among the methods above. An L-shaped lip along a blade's edge that
catches the neighbour's lip at full open is **method 7** (hook lips; **method 8** on a thin skin), and a
short hook at one or two places along the edge in place of a full-length lip is close to **method 10**
(tip claw) and **method 5** (a printed stop). What the documents say about them bears on both of the
operator's points:

- *Folding.* A plain hook does not clamp: the lips meet only at full open and slide apart as the fan
  shuts, so it does not make folding hard. It also does not hold the fan open; the review's objection is
  the reverse of the operator's worry, that it "unhooks when knocked" and needs a separate hold. A hook
  that snaps shut would hold, and would then have to be un-snapped at every seam to fold. No document has
  a design for that.
- *Bulk.* A full-length lip on a blade of today's thickness adds its own height to every layer of the
  folded stack (30 mm becomes 36 to 42 mm, calculated), unless the blade body is thinned to make room,
  which costs stiffness. Short hooks at the tip and near the pin avoid most of that, because they can sit
  where neighbours do not cover each other when folded; whether such places exist depends on the outline.
- *Overlap.* A hook needs the neighbours to still overlap where it sits, so it does not remove the need
  for more overlap at the tip than V1's 0.7 mm; it may reduce how much is needed.

None of this is tested. A coupon of two or three blade edges with short L-hooks at two stations would
show whether they catch, release and survive, in the same way coupon C2 does for the stud and rail.

**On a bought spring or washer on the pin** (section 7's second question):

> i thnk a bought spring or washer on the pin can count as part of the pin, or keep it for later sicne
> the pins ength and eight depend on the blades design...

Recorded as said: leaning yes, and left for later. It is not entered as a decision.

**On the rest:** "for the rest ill deffer to your considerations/reasearch".

## 6. Where the project's documents disagree on this topic

1. **The twist: first choice or fallback.** The review treats the designed twist as the Tier-1 seal to try
   first; row D2 lists it as the first step "if printed coupons fail". Already noted by the secondary
   review (`6_review_adrs_and_direction.md`, line 151). D2 is Open.
2. **R11 against R12 on the blade.** R11's three designs all need roughly today's thick hollow blade;
   R12's two leading designs need a thin skin that R15 finds cannot hold a seam. Their "top choices"
   differ 2–3 times in mass (245–270 g against 85–128 g). R15 §6 lists seven contradictions. The Review
   README follows R15.
3. **Does the seam need contact?** R11: no, a held 0.3–0.5 mm gap is a seal. R15: the arithmetic stands,
   the conclusion is overstated, and the threshold should read 0.3 mm. Row G2 allows contact; row C4
   leaves the figure Open.
4. **Is the V1 blade thinner than the step at the pin?** R11 §1.1 (line 75) suggests the "thin-20pct"
   build is 20 % thinner than the boss step in places, which would leave a built-in gap. The print guide
   (lines 81–84, 299) says the boss was thinned with the blade and made flush, and that on the files the
   blades press. S3 §A2 measured 2.5–2.77 mm on the print file. R11's suggestion looks mistaken; T8's
   shut-stack feeler check would settle it on the part.
5. **Overlap at the pin:** "12 mm" in the Review README (line 162) and S2; "about 11 mm" in the print
   guide (line 304). **At the tip:** 0.7 mm (ADR-0010, W0), 0.6 mm at 218 mm (print guide), 0.8 mm at
   220 mm (R11), "0.05 at 220" from an older formula (S2, corrected by S3).
6. **146°.** The print guide says the change to 13.09° takes the spread "from 146° to 144°"; the fan
   printed at 13.09° still read about 146° (unknown 3 above).
7. **Was the hub tilt ruled out?** W0: the stack was tight, so the 5 mm is bending. R15 §6 row 7:
   "Unresolved", since 0.1 mm of slack cannot be felt by hand and is 3.7 mm at the tip.
8. **Does the click hold?** ADR-0012: "the bumps hold firmly against nudging". ADR-0010: a dome "cannot
   hold that position under swing loads". W0: it does not stop over-opening.
9. **Folded thickness:** "about 30 mm" (W0, at the hub) and "71.8 mm" (print guide, over the curved
   shape). Both are right; they measure different things. R15 §1 points out R12 quoted hub figures as if
   they were the whole fold.
10. **The strip in accepted ADRs.** ADR-0010 and ADR-0012 (accepted, V1.1 only) make the glued strip the
    stop and seal; ADR-0014 and the direction put it on hold and outside any fan design. ADR-0014's
    "Relation to ADR-0009, ADR-0010 and ADR-0012" section sets this out; it is listed here for
    completeness.
11. **Seal or tie.** S2 concluded a tie problem was the better candidate; S3 showed the swing-driven gaps
    peak at the ends of the stroke, when little air is moving, so that does not follow. Unsettled; T7 is
    the test.

## 7. What could not be found or checked

- The three-blade simulation result is not on `main`. It was read on the branch `spikes/solver-steps-2-4`
  (commit `8e9ddca`); if that branch changes before it merges, the numbers quoted here should be
  re-checked.
- The print files and build records under `print_ready/` are not tracked in git, so figures quoted from
  them (71.8 mm, 13.09°, wall thicknesses) are taken from the documents that quote them, not from the
  files.
- No feeler-gauge, flatness or tip-stiffness measurement exists. No evening test (T1–T9), coupon or
  tip-deflection strip has a recorded result.
- The reviews' calculations (leak, twist forces, stiffness, stop accuracy) were done in throwaway scripts
  that are not in the repository. They were not re-derived for this report, except the overlap curve of
  figure 1C, which reproduces R11's table from the outline.
- Several of the reviews' own web sources were search summaries only (marked "snippet" in R11 and R15),
  among them everything on TPU and this printer.
- Outside sources marked "snippet" in section 3 were not read in full. Printables and MakerWorld pages
  refused to load.
- The archive (`docs/archive/`) was searched by keyword, not read in full.

## Sources

Repository (all paths from the repo root):

- `docs/direction.md`; `docs/adr/0014-direction-baseline.md` (rows and appendix); `docs/adr/0010-v1-1-open-stop-and-seam-seal.md`; `docs/adr/0012-v1-1-settled-tail-and-detent.md`
- `docs/research/architecture_review_2026-12-18/` (README; reports 3, 11, 12, 15)
- `docs/research/seam_options_2026-11-29/` (README; reports 1–4)
- `docs/research/adr_0013_execution_2026-12-18/6_review_adrs_and_direction.md`; `docs/research/v2_plan_review_2026-12-19/README.md`
- `docs/phase_logs/v2_w0_ground_truth.md`; `docs/print_guide.md`; `docs/backlog.md`; `docs/roadmap.md`
- `spikes/2026-12-print-coupons/README.md`; `spikes/2026-12-evening-facts/README.md`; `spikes/2026-12-tail-test/README.md`; `spikes/2026-12-tip-deflection/README.md`; `spikes/2026-12-solver-go-no-go/README.md` (on `main`, and on branch `spikes/solver-steps-2-4`)
- History only: `docs/archive/plan_R11.md`, `docs/archive/V2_backlog.md`, `docs/adr/retired/`

Outside sources are linked in section 3.
