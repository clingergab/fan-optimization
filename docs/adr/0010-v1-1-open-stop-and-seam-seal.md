# ADR-0010 — V1.1: open stop at the design angle, and seam sealing

**Status:** ✅ Accepted (operator, 2026-12-18): the direction (fix the open angle in V1.1, and stop and
seal the seams). The numbers marked *provisional* are set by the tests listed under Open. Superseded in
part by [ADR-0012](0012-v1-1-settled-tail-and-detent.md): decision 1 (shifting and tightening the detent)
no longer holds; the detent stays as in V1 and the seam strip sets the open angle. Decisions 2–3 stand.
Superseded in part by [ADR-0014](0014-direction-baseline.md) (2026-12-19): decisions 2–3 apply to the V1.1
fan only, and the glued strip is not part of any fan design (rows A1, D3).
**Related:** ADR-0009 (tail), ADR-0011 (reference fan),
`docs/research/seam_options_2026-11-29/` (options, reviews and the half-pitch strip).

## Context

- **The fan opens past its design angle.**
  - The prints are built to open at 13.09° per seam, 144° in total. That is 0.2° less per blade than
    the design pitch, an earlier deliberate choice (`print_guide.md` §1).
  - Fan 00 reads about **146°** on the open-angle template (operator, 2026-11-30).
    - Whether that was at the click or pushed fully open was not recorded.
    - The operator suspects the pins are the cause, about 75 % sure. Not confirmed.
  - At 146° the outer few centimetres of every seam have no overlap: about 0 at the tip, against
    ~0.7 mm at 144°.
- **The dome detent cannot be a hard stop.**
  - Each bump stands 1.0 mm proud, so the blade above has to lift 1 mm to ride out of its recess.
  - The blades lift easily, so a dome only sets where the fan rests. It cannot hold that position under
    swing loads.
  - The open recess also has about ±0.1° of free play per seam: an opening about 3.2 mm across against
    a 2.97 mm bump.
- **Seams cost wind** (W0 §4, same day):

  | Condition | Average (m/s) |
  |---|---|
  | Untaped | 3.0 |
  | All seams taped | 3.8 |
  | Tips only tied | 3.5 |

  Taping also stiffens the fan, so how much of the gain comes from sealing is still open.

## Decision

1. **Detent:** the click lands at 13.09° per seam.
   - **Provisional changes:**
     - shift each open recess about 0.1° toward closed, about 0.2 mm at the seats;
     - reduce the recess's radial clearance from 0.15 mm to about 0.05 mm;
     - make the recess wall steeper on the over-open side.
   - The final shift is set by the wiggle check: read the template at both ends of the free play at the
     click.
   - If the pins turn out to be the cause, fix the pin and bore fit instead.
2. **An in-plane open stop: the half-pitch seam strip** (`research/.../4_half_pitch_strip.md`).
   - Glued with the fan set to 144°.
   - It stops the fan by tension in the plane of the blades, which a dome cannot do.
   - It also covers the seam.
   - It is fitted after printing, so it does not change the printed geometry.
3. **Sealing is a V1.1 requirement if the sealed-only test supports it.**
   - The test: strips on all 11 seams of V1.1, wind runs on the same day as untaped and fully taped.
   - **Close to fully taped:** the strip stays.
   - **Close to untaped:** the gain came from stiffening or tying the blades. The strip is replaced by a
     tie (options in the research folder), and sealing is not required.

## Consequences

- **Detent code:** `blade_detent.py` gets the new placement and clearance, plus an asymmetric recess.
  Tests cover it. Prints get new versioned file names.
- **The strip is tested on V1.1, not on fan 00.** Since it does not change the print, V1.1 can be printed
  first. The fold test and the wind test then run on the fan the strip is meant for.
- **The flat control is rebuilt with the same detent** (ADR-0011).

## Open

- **Wiggle check on fan 00** (cheap): sets the size of the recess shift.
- **Tip stiffness:** 5 g at the tip of fan 00; the model predicts about 3 mm. Informs the tie options and
  the V2 flex model.
- **Strip material and adhesive** for the real build. The mock-up uses plain paper and light tape.
