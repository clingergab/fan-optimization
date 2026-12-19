# Prior art for the seam problem on a 3D-printed brisé fan: stop, seal and tie

Date: 2026-11-29. Scope: the 12-blade printed PLA fan (fan 00). The data are from W0 (`docs/phase_logs/v2_w0_ground_truth.md` §3–4) and the geometry from ADR-0005.

**Evidence tags:**
- **[V]**: verified against a source cited below.
- **[T]**: from training knowledge; not checked against a current source in this session.
- **[S]**: my own speculation or engineering analysis. These are untested design ideas.

---

## 0. Executive summary

1. **Membrane fans tie their sticks through pretension, not geometry.** This covers leaf fans (sensu/ogi, European leaf fans, abanicos, cockades), brisé ribbons, umbrellas, the UltraFlex fan-fold solar array and bat wings. A flat membrane between two neighbours resists out-of-plane separation only to second order (the user's Δ²/2L). The exception is when it carries tension T. Then the restoring force is T·Δ/L, which is first order. UltraFlex states this outright: its gores end up as "a preloaded membrane with very high stiffness for its size" [V]. Traditional brisé ribbons also lie in the interface between overlapping sticks, so they have the same second-order geometry as the seam strip [S, from the cited construction]. They work because they are set taut at full open.

2. **A stiff film strip ties better than "barely", as long as it has no slack.** With zero pretension, a strip of axial stiffness EA and free span L gives F ≈ EA·Δ³/(2L³) [S, analysis]. Take a 0.1 mm × 15 mm PET strip with L ≈ 23 mm at r = 200 mm:
   - about 0.25 N at Δ = 1 mm;
   - about 2 N at Δ = 2 mm;
   - about 30 N at Δ = 5 mm.

   So it behaves as "1–2 mm of free play, then locked". That is much better than the 5 mm tip lift measured now. The real weakness is slack: slack s adds Δ ≈ √(2·L·s) of free play, so 0.5 mm of slack gives about 4.8 mm of play. The strip must be glued taut with the fan held at its open seat. The fan-repair practice for brisé ribbons is to glue stick by stick, leaving only "enough ribbon for the fan to open" [V].

3. **For a strip that must fold, the free span has a geometric minimum.** The strip lies in the interface and has to survive the full 0.232·r relative slide, so its free span must satisfy L ≥ 0.116·r. That is about 12 mm at r = 100 and about 23 mm at r = 200 [S, analysis]. Ties that cross the thickness step on the outer faces would be first order, like test C's tape. They cannot fold without a slot, because the path around the moving edge grows as the fan closes [S, analysis]. This explains why every traditional brisé either threads its ribbon through slots or keeps it in the interface.

4. **The true first-order folding ties in the prior art are all sliding interlocks.** All three engage only near full open and release on closing:
   - feather "directional Velcro": hooked rami on one feather catch lobate cilia on the overlapped feather during extension, and release on flexion [V];
   - US 2,425,789: inturned side margins nested inside the neighbour's margin, "slidably interlocked" to limit separation and to stop opening [V];
   - a 3D-printed "Snap Fan": a stud riding in an arc track on the next blade [V].

   On rigid blades without holes, the transfer would be a blind undercut pocket or arc track centred on the pin, or a hooked version of the existing rib detent. All of these need open-position overlap of at least ~3 mm. The current planform has that only inboard of r ≈ 165 mm, which is a V2 planform question [S].

5. **Recommendation for V1.1** [S]: keep the seam strip and treat slack as the design variable.
   - Use stiff, low-creep film (PET or polyimide). Glue it taut at the clicked-open position.
   - Keep the free span as short as the 0.116·r fold limit allows.
   - Let the detent hold the strip loaded. Test with the existing W0 protocol (tip-lift at a known force, then wind).
   - Options to add: magnets at about r = 150–170 mm for a first-order tip tie. For V2: a hooked detent or arc-track interlock, plus a planform with at least 3–5 mm of tip overlap.

---

## 1. Problem restated (geometry the analysis uses)

- **Overlap and relative slide.** Adjacent blades are stacked on the pin in fixed z-layers; opening only rotates each blade one pitch (13.3° = 0.232 rad). This is the layered model in `src/fanopt/geometry/blade_detent.py`. Open overlap is o(r) ≈ 12 − 0.0548·r mm. Closing slides a neighbour 0.232·r relative (51 mm at r = 220).
- **Coordinates.** Take a section across one seam. B is the lower blade, occupying x < 0, with its edge e_B at x = 0. A is the upper blade, occupying x > −o, with its edge e_A at x = −o lying on B's front. Closing moves A towards −x; opening moves it towards +x.
- **The three jobs:**
  - (a) **Open stop**: resist +x beyond the open angle.
  - (b) **Seal**: block flow through the A-back/B-front interface.
  - (c) **Tie**: resist A lifting off B (+z) with stiffness that is first order in Δ.
- **W0 data (n = 1 each, spread ≥ 0.2 m/s):**

  | Condition | Average / max wind (m/s) |
  |---|---|
  | Untaped | 3.0 / 3.4 |
  | Tips tied (test C) | 3.5 / 3.7 |
  | Fully taped | 3.8 / 4.0 |

  Test C is not a pure tie, because the tape also sealed the tip band. Still, up to ~60 % of the taped gain is available from the outer band alone. That is where the 5 mm play is.

---

## 2. Traditional brisé fans

**Construction [V].**
- Brisé fans have no leaf. The sticks are joined by a ribbon either "glued to each stick" or "passed through openings cut in them" (Fan Museum; RCT; Cooper Hewitt).
- Cooper Hewitt describes one fan held "at the edge by narrow leather ribbon threaded through small slits", which looks like a repair after the original string broke. It cites a V&A example whose original string runs through a double row of small holes.
- A London Museum record says the sticks "are usually tied together with a silk cord". Another record notes that "the ribbon has perished and the sticks are loose". So the ribbon is the only thing binding the upper sticks.

**Re-ribboning practice (hobby guide, Homes & Antiques) [V].**
- Thread "down through the first hole, up through the second and down through the third".
- Glue the ribbon to the back of each stick between holes 1 and 2.
- Leave "enough ribbon for the fan to open" before gluing the next stick, and let each dry.
- Finish on the guards.

In other words, the opening angle is set by the ribbon length per stick, glued one stick at a time.

**Hiōgi (Japanese cypress brisé) [V].**
- Thin hinoki slats, about 25 in the plain form, bound by one white cord.
- Each slat has two or more holes at the top and one at the bottom for the pivot.
- The slats are tied at the pivot, and the tops are "reinforced by cords so they can fold". Court versions carry long multicoloured cords.
- I found no detailed account of the weave.

**Gap behaviour when waving.** I did not find any source on this [gap]. [S] By the construction above, the ribbon segment between two sticks lies in the overlap interface. Out-of-plane separation is therefore resisted only by ribbon tension, exactly like the seam strip. Silk also stretches more than PET. Brisé sticks are thin (ivory or wood, about 1 mm [T]) and light, so their aero and inertial loads are small. They probably tolerate the same mechanism at much lower load.

| Mechanism | (a) stop | (b) seal | (c) first-order tie | Transfer without holes |
|---|---|---|---|---|
| Ribbon through slots plus glue | Yes (taut at open) | Partial (narrow band) | Only via tension; the inter-stick span lies in the interface | Slots are excluded. The glued-in-interface variant is the seam strip itself |
| Ribbon glued only | Yes | Partial | Tension only | Same as above |
| Hiōgi cord through top holes | Yes | No | Tension only | Excluded (holes) |

---

## 3. Leaf fans (sensu/ogi, European leaf fans, abanico, cockade)

**Anatomy [V].**
- Guards are the two heavier outer sticks. The sticks carry the leaf on their narrow upper part (ribs or "slips").
- The gorge is the bare lower part, and the shoulder is where gorge meets leaf. "The pleating allows the leaf to open or close."
- This is already the hybrid the brief asks about: rigid separate sticks inboard, a membrane only on the outer part. That is standard on European and Japanese leaf fans and on Spanish abanicos (varillaje plus país, with the same layout [T]).
- Cockade fans open 360°, with the guards extended into a double handle that "locks with a loop" (Whaling Museum glossary, collectors' sources) [V].

**How the leaf does the three jobs [S, with [T] mechanics].**
- **(a) Stop.** The leaf reaches its developed length along the outer arc. Further opening would stretch paper or silk, which is stiff in-plane, so it is a hard stop. In cockades, the stop is the full circle.
- **(b) Seal.** The leaf is continuous.
- **(c) Tie.** A radial pleat pattern is single-vertex origami with n creases, which has n−3 rigid-folding degrees of freedom [T]. So the crease kinematics alone do not tie neighbouring ribs. The coupling comes from:
  - leaf tension at the stop (first order, T/s);
  - the residual pleat corrugation, which gives the open fan bending stiffness;
  - the panel's own bending.

  Store fans also hold the rib inside the leaf (the rib is laminated between paper layers or glued along the leaf). So each rib-to-leaf joint is a line bond, not a point bond [T].

**Relevance.**
- The store fans' 3.4 m/s at 23.6 g and 3.8 m/s at 126 g show that a tensioned leaf is an efficient stop, seal and tie.
- A V2 option is a printed-rib-plus-film-leaf hybrid: rigid printed inner blades with a film leaf on the outer ~5–8 cm only, pleated between blades. This changes the product, so it is the owner's call [S].
- For V1.1, the seam strip is effectively a leaf cut into 11 separate pieces. A continuous outer band glued to every blade (a "leaf ribbon") would share tension along the whole arc. One stop would then set all 11 seams at once, instead of 11 strips each needing zero slack [S].

---

## 4. Biology

### 4.1 Bird wing feathers: directional fasteners plus elastic distribution [V]

- **Directional Velcro (Matloff et al., Science 367:293, 2020).** Overlapping flight feathers carry hooked microstructures. Thousands of lobate cilia on the underlapping feather lock probabilistically with hooked rami on the overlapping feather as the two slide apart during extension. They unlock automatically during flexion.
- **Where the hooks sit (SICB abstract).** The hooks are likely hooked rami tips on the ventral side of the proximal feather's leading edge, plus friction barbules and lobate cilia on the dorsal side of the distal feather's trailing edge.
- **Sliding test.** Force first rose slightly, then rose abruptly and the pair locked, which friction alone cannot explain (Physics Today).
- **Elastic distribution.** Feather spacing comes from elastic underactuation via compliant connective tissue at the feather bases. The fasteners prevent gaps, which elastic distribution alone does not (SICB abstract).
- **Breadth.** The mechanism was found in 12 of 15 further species. It is absent in silent fliers such as owls, and it is noisy.
- **PigeonBot.** The Chang et al. robot used 40 real feathers on synthetic elastic ligaments. Without the fasteners, gaps opened and "coherent feather coordination" was lost (EurekAlert).
- **Function.** The fasteners give an open stop (maximum spread) and a tie that holds the feathers in contact. The seal follows from the contact. Release is directional, so folding is free.
- **Transfer [S].** This is the closest biological match to the brief, because it is face-to-face, inside the overlap, and engages only near full extension. A printed equivalent is a short field of directional ratchet or barb features on A's back and B's front, inside the open-position overlap. Smooth faces would slide past each other until the last degree of opening, where the barbs catch. The catch must have undercuts in z to give a tie; plain sawteeth give only a stop. FDM resolution (about 0.4 mm) limits this to a few macroscopic hooks, not thousands. Each hook needs overlap at open, so it works only inboard of about r = 165 mm on the current planform.

### 4.2 Bird wing slotting and the "venetian blind" effect [V, partly]

- Primaries can separate and rotate on the upstroke and close into a continuous surface on the downstroke (Prum lab; Wikipedia "Flight feather").
- A flapping-device patent (US 7,255,305) describes the wide vane resting on the narrow vane of the neighbour, so pressure closes the overlap on the power stroke.
- I found no source that measures pressure-induced sealing mechanically [gap].
- **Lesson [S].** In a shingled overlap, pressure seals in one direction only. The fan's stroke is symmetric (±40°), so any pressure-energized flap seals at most half the stroke. A speculative V2 idea follows: a deliberately one-way seam (sealed on the forward stroke, venting on the return) might raise directional wind per unit effort. It would need CFD before any belief.

### 4.3 Bird tail [V, partly]

- Rectrices are fanned by the bulbi rectricium, fat-and-muscle bulbs at the pygostyle. Only the central pair attaches to bone directly; the others are embedded in the bulbs (Gatesy and Dial; Wikipedia).
- The overlap is described as "much like a folding hand fan" (popular source).
- I found no study of interlocking hooks on rectrices [gap]. Tail spreading appears to rely on the soft-tissue bulb. It is a distributed elastic root, analogous to a compliant pivot, not to a seam tie.

### 4.4 Bat wings [V]

- The armwing membrane is compliant and anisotropic, with elastin bundles that keep it in tension through the wingbeat.
- The plagiopatagiales proprii muscles, which attach only to skin, stiffen the membrane on the downstroke. Paralysing them increased camber, drag and flight power (Cheney et al., J Exp Biol 2022).
- **Lesson.** This is again pretension as the stiffness source. Bats actively tune it, and losing it costs power.

### 4.5 Insect wing folding [V]

- Earwig hindwings fan-fold at a 1:10 ratio and are bistable: they snap open or folded with no muscles in the wing. Stretchable resilin creases create two energy minima (Faber, Arrieta and Studart, Science 2018; Binder et al. 2025).
- **Lesson [S].** An elastic over-centre element gives a positive open state that the user cannot "push past". It is a better stop than the current one-sided bump detent. It does not tie the panels out of plane.
- Beetle hindwing folding is similar (elastic veins plus creases). I did not research it further.

| Mechanism | (a) stop | (b) seal | (c) first-order tie | Transfer to printed blades without holes |
|---|---|---|---|---|
| Feather directional fasteners | Yes | Yes (by contact) | Yes, near open only | Barbed or undercut catch in the overlap. Needs ≥ 3 mm overlap; low hook count |
| Feather elastic base tissue | Distributes spacing | No | No | Analogue of an elastic band at the root |
| Pressure-closed slotting | No | One stroke only | No | One-way seam (V2 CFD question) |
| Bat membrane pretension | No | Yes | Yes, through T | Pretensioned strip or leaf |
| Earwig bistable crease | Yes (snap) | No | No | Over-centre elastic stop |

---

## 5. Engineering analogs

| Analog | (a) stop | (b) seal | (c) tie | Notes and transfer |
|---|---|---|---|---|
| **UltraFlex fan-fold solar array** [V] | Yes (lanyard and spars) | Yes (continuous gores) | Yes, through preload | Ten triangular Vectran gores between radial spars, fanned open. At the end of deployment the spars flex and the blanket tensions, forming "a preloaded membrane with very high stiffness for its size". Polyimide foam interleaves between folds damp the stowed stack. The closest engineering twin to a leaf on rigid ribs. The transfer is to pretension the seam film, and possibly thin foam interleaves for seal and damping |
| **Umbrella** [T] | Yes (runner latch) | Yes | Yes, through canopy tension | The same principle. The stop is a latch that holds the membrane under load |
| **Bellows** [T] | Yes, if designed to bottom out | Yes | Partial (pleat geometry) | Same family as a pleated leaf |
| **HVAC damper and louver blade-edge seals** [V] | No (frame stops) | Yes | No | Flexible polymer seals on one blade edge wipe the neighbour, allowing twist and overshoot. Seal type changes leakage about 10×, and mechanically locked blades are best (Ruskin; damper patents). Transfer: a soft wiper lip on the seam is a seal only |
| **Aircraft flap and slat seals** [V] | No | Yes | No | Bulb seals are compressed into place. Flat elastomer seals "peel away … under airstream loads and flutter" (US 8,360,438). Rubbing seals wear (US 4,042,191). Lesson: a free film lip on the seam will flutter on the adverse stroke; bond both edges |
| **Brush seals** [T] | No | Partial | No | Tolerate sliding and gap changes, but cannot cover a 5 mm gap without long bristles |
| **Standing-seam and hook-seam panels** [T] | Partial | Yes | Yes | Linear interlocks slide only along their own axis. On a fan the relative motion is rotation about the pin, so any sliding interlock must be an arc concentric with the pin |
| **Iris diaphragm** [T] | Yes (cam slot) | Partial (overlap) | Yes, by confinement between two plates | Blades are held flat by the housing, not by each other. Transfer is limited to the root, where the guards could act as a sandwich |
| **Magnetic closures** [T, approximate] | Soft (snap at alignment) | No | Yes (attraction is strongest at contact) | A 1/4"×1/8" N42 disc weighs about 0.75 g and pulls roughly 1–2 lb against steel; the exact value is unverified (K&J page blocked). Needs overlap at the magnet radius and pause-and-insert printing into the hollow shell. Watch for stacked magnets sticking when folded |
| **Hook-and-loop or mushroom fasteners** [T] | No | No | Yes, while engaged | 1.5–3 mm thick, catches during sliding, noisy. Poor fit for a sliding interface |

---

## 6. Patents and maker projects

- **US 2,425,789, "Fan"** [V]. Paper sections with inturned (folded-back) side margins. Each margin is "arranged within and embraced by" the neighbour's margin, "slidably interlocked" to limit separation and to limit pivoting.
  - Provides: stop yes, tie yes (out of plane), seal not claimed.
  - This is exactly the hook-seam topology: A's toe sits under B's lip at full open and slides out when closing. On printed blades it becomes a lip on B near e_B plus a hook toe on A's underside. Inside the interface this costs a standoff (lip plus toe height) unless both are recessed [S].
- **US 2,435,446, "Folding fan" (1948)** [V, abstract level]. Tongues cut inside the section edges are bent into engagement with the adjacent section's edge when open. This is a locking stop, and a tie if the tongue wraps the edge. Bent sheet tabs do not transfer to rigid PLA, but a printed flexure tab might [S].
- **US 2,828,068, "Folding fan" (1958)** [V]. Each blade has an ear that engages a stop. Provides a stop only.
- **"Snap Fan" (Thangs)** [V]. Alternating blade types. A circular protrusion enters a circular opening at the end of the next blade's slot, then rides in that track. No hardware.
  - The track is concentric with the pivot, which is the correct kinematics for a sliding tie. The page does not say whether the track goes through the blade.
  - On a no-hole blade this must be a blind T-slot or dovetail arc in the face [S].
- **Printables "Collapsible Hand Fan (print in place)"** [V]. The blades interlock so they "can't over extend or pass through their collapsed state". The author warns that the tabs break if the fan is opened fast or used roughly, especially in brittle filaments. This is a direct warning for any PLA hook.
- **MakerWorld designs** [V, snippets].
  - Stopper pins that enter the next blade's cutout to stop at the correct position.
  - Alternating tall and short ribs as an opening limit.
  - A commenter's complaint that blades "open a little farther than they should", which is the same overshoot fan 00 has.

---

## 7. Analysis specific to fan 00 [S, all]

### 7.1 Why the strip must live in the interface

- A tie that crosses the thickness step on an outer face is first order with coefficient t/√(b²+t²). Examples are test C's tape, or a ribbon glued to the backs that steps over e_B. With t = 2.5 mm and b = 5 mm, the coefficient is 0.45.
- On closing, though, the anchor on the sliding blade moves past the edge the strip wraps. The path length then grows and exceeds the strip within a relative slide of 2× the anchor offset, far short of 0.232·r.
- So an outer-face tie cannot fold without a slot. This is why brisé fans use slots, and why the owner's strip is (correctly) glued back-of-upper to front-of-lower.

### 7.2 Minimum free span

- If the strip is taut at open with glue-line separation L, closing first shortens the separation and then reverses it. The maximum is 0.232·r − L, and that must be ≤ L. So L_min = 0.116·r.

| r (mm) | L_min (mm) | Open overlap (mm) |
|---|---|---|
| 50 | 5.8 | 9.3 |
| 100 | 11.6 | 6.6 |
| 150 | 17.4 | 3.8 |
| 200 | 23.2 | 1.0 |

- Outboard of about r = 70 mm, L_min exceeds the overlap. Part of the strip therefore lies on an exposed face at open, which is fine.
- Use the minimum, not more. Tie stiffness falls as 1/L (pretensioned) or 1/L³ (stiff film, cubic regime).

### 7.3 Tie law for a taut strip

- F(Δ) ≈ T·Δ/L + EA·Δ³/(2L³).
- **Worked example** (my figures): PET, E ≈ 4 GPa; 0.1 mm × 15 mm, so EA ≈ 6 kN; L = 23 mm (r = 200).
  - At T = 0: Δ = 1 mm gives 0.25 N; Δ = 2 mm gives 2 N; Δ = 5 mm gives about 30 N.
  - At T = 5 N, the linear term adds 0.22 N/mm.
- **Slack dominates.** Δ_play ≈ √(2·L·s): s = 0.1 mm gives 2.1 mm of play, and s = 0.5 mm gives 4.8 mm, which is the current 5 mm.
- The elastic stretch of PET at 5 N is only about 0.02 mm. Pretension therefore cannot be set by positioning glue lines. It comes from gluing taut at the clicked-open position, plus series compliance (glue, blade in-plane flex, pin).
- **Peel.** Under separation the glue line at each end loads in peel. Use a wide bond (≥ 5 mm), a peel-resistant adhesive, and a primed or abraded PLA surface.
- **Not measured.** The force that produced the 5 mm lift was not measured, so the required tie force is unknown. The W0 tip-deflection test should record it.

### 7.4 Overshoot ("pushed past")

- A taut stiff strip is a hard stop, so overshoot then loads the glue in shear.
- A one-sided bump detent cannot prevent overshoot. The earwig and over-centre lesson is to make the open state an energy minimum with a hard wall beyond it.
- In V1.1 the strip provides that wall. Check that 11 strips in series do not let the error accumulate at the guards. Each strip only limits its own seam, so this should be fine.

---

## 8. Recommendations [S]

**V1.1 retrofit**

1. Use stiff, low-creep film strips: PET (Mylar) or polyimide (Kapton), 75–125 µm. Avoid stretchy tape.
2. Choose free span L ≈ 0.116·r + 1–2 mm. Bonds should be wide and continuous radially, so each one also seals.
3. Glue with the fan clicked open and each strip pulled taut. This follows brisé re-ribboning practice.
4. Consider one continuous outer "leaf ribbon" over the outer 5 cm. It would share tension, but it changes the fold stack.
5. Measure:
   - tip lift at a fixed force, before and after;
   - wind over 3–5 alternating runs against untaped and fully taped.

   Target: close most of the 0.8 m/s gap.

**Optional first-order tip tie**

- 2–3 mm magnet pairs at about r = 150–170 mm, where the overlap is still about 3–4 mm.
- Cost: about 0.1–0.3 g per pair × 11 [T, approximate].

**V2**

- Planform with ≥ 3–5 mm overlap at the tip. This adds mass, so trade it in the BO.
- Then one of:
  - an arc-track or hook-seam interlock concentric with the pin (Snap Fan, US 2,425,789, feather fasteners);
  - the existing detent made hooked: a bump that slides under an undercut lip at the open seat.
- Optionally, the rigid-gorge plus film-leaf hybrid of real leaf fans.
- Test any printed hook in PLA for fatigue (see the Printables breakage warning).

---

## 9. Gaps and uncertainties

- No source found on brisé gap behaviour while waving, on the exact hiōgi weave, or on the hook geometry and forces in Matloff (full paper not retrieved).
- Magnet figures and PET modulus are from training knowledge.
- Every number in §7 is my analysis. None of it is measured.
- The W0 wind data are single runs (spread ≥ 0.2 m/s).
- The force behind the 5 mm tip lift is unknown.

## Sources

- [Fan Museum: brisé fan](https://thefanmuseum.org.uk/shop/brise-fan)
- [Cooper Hewitt brisé fan 18299843](https://www-6.collection.cooperhewitt.org/objects/18299843)
- [RCT: Unfolding Pictures, structure](https://www.rct.uk/collection/themes/exhibitions/unfolding-pictures/the-queens-gallery-buckingham-palace/structure)
- [London Museum brisé fan c.1790](https://londonmuseum.org.uk/collections/v/object-78792/fan-brise-fan)
- [Homes & Antiques: repairing antique fans](https://www.homesandantiques.com/antiques/how-to-clean-and-repair-antique-fans)
- [Hiogi wooden fan](https://japanese-wiki-corpus.github.io/emperor/Hiogi%20wooden%20fan.html)
- [Kyō-sensu (Google Arts & Culture)](https://artsandculture.google.com/story/igXRBsv1UYOrIA)
- [Fan Circle International: Parts of a Folding Fan](https://fancircleinternational.org/?p=1037)
- [Whaling Museum fan glossary](https://whalingmuseum.org/online_exhibits/fans/glossary.html)
- [Fan Circle: Types of Fan](https://fancircleinternational.org/types-of-fan/)
- [Physics Today: microstructures of a feather lock together](https://physicstoday.aip.org/news/microstructures-of-a-feather-lock-together)
- [SICB: overlapping feathers maintain contact](https://sicb.org/?p=6309)
- [EurekAlert: feather Velcro and PigeonBot](https://www.eurekalert.org/news-releases/513703)
- [Feo & Prum 2014](https://prumlab.yale.edu/sites/default/files/feo_prum_2014.pdf)
- [Wikipedia: Flight feather](https://en.wikipedia.org/wiki/Flight_feather)
- [US 7,255,305 flying device](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7255305)
- [Tail fanning: bulbi rectricium](https://searchworks.jioinstitute.edu.in/articles/cmedm__28565606)
- [Cheney et al. 2022, JEB](https://eprints.soton.ac.uk/470621)
- [Brown: tiny muscles stiffen bat wings](https://engineering.brown.edu/news/2014-05-24/tiny-muscles-help-bats-fine-tune-flight)
- [Science News: earwig folding](https://www.sciencenews.org/article/earwigs-take-origami-extremes-fold-their-wings)
- [Binder et al. 2025, earwig bistability](https://pmc.ncbi.nlm.nih.gov/articles/PMC12838769)
- [JPL ST8 UltraFlex](https://jpl.nasa.gov/nmp/st8/tech/solar_array3.html)
- [UltraFlex ST8 IEEE paper](https://www.jpl.nasa.gov/nmp/st8/tech_papers/2005%20IEEE%20Aerospace%20Conference%20_Big%20Sky_%20Paper-%20NGU%20ST8.pdf)
- [US 4,193,605 damper blade seal](https://patents.google.com/patent/US4193605)
- [Ruskin damper leakage doc](https://www.ruskin.com/doc/id/3149)
- [US 8,360,438 flap seal](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8360438)
- [US 4,042,191 slot seal](https://patents.google.com/patent/US4042191)
- [US 9,618,118 flap bulb seal](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9618118)
- [US 2,425,789 Fan](https://patents.google.com/patent/US2425789)
- [US 2,435,446 Folding fan](https://patents.google.com/patent/US2435446)
- [US 2,828,068 Folding fan](https://patents.google.com/patent/US2828068)
- [Thangs Snap Fan](https://thangs.com/m/1564709)
- [Printables collapsible hand fan](https://www.printables.com/model/944878-collapsible-hand-fan-print-in-place)
- [MakerWorld fan 1406861](https://makerworld.com/models/1406861)
