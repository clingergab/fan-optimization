# 4. Geometry and the print path — V1 code vetting

Date: 2026-12-18. Scope: every module in `src/fanopt/geometry/`, `src/fanopt/bo/blade_codec.py`,
`src/fanopt/bo/codec.py`, their tests, and the print scripts that drive them. Read-only on the repo;
all scratch scripts and generated geometry are outside it (list in §10).

Evidence tags: **[RUN]** I ran it and the numbers are below; **[READ]** established by reading the
code; **[SUSPECT]** not established.

Interpreter: `/usr/local/bin/python3` (CadQuery 2.7.0, trimesh 5.0.0, manifold3d, shapely 2.1.2).
Reference design throughout: fan 00 (`design_hash ffe19f9e3e7fa81ba847bbe8`, decoded from
`print_ready/drive_recovery/campaign_trapezoid/`), and its as-printed build
`print_ready/P2C_blade_00_2026-12-18_V1.1-tail-22_thin-20pct_open-13.09_flat-overlap_PLA-15pct.{stl,3mf,json}`.

---

## 1. Headline findings

1. **Two generations of geometry code live side by side.** 14 modules are the retired 200 mm
   plano-convex sector blade (pivot at x = 8 mm, flat print orientation, 2 mm ribs). 308 of the 674
   tests in `tests/test_geometry` (46 %) exercise only that retired architecture.
2. **The fold gate cannot fail.** `layer_spacing_m` is defined as the blade's own z-envelope plus the
   clearance, so `fold_penetration_m` returns `−clearance` or less for any `BladeParams` (24 random
   raw parameter sets, every one of them infeasible by the code's own containment or stack proxies:
   max penetration −0.52 mm, none positive). Its
   arithmetic is right (brute-force agreement, §3.3), but it discriminates nothing. The only test that
   shows it failing does so by monkeypatching an internal function.
3. **The gated blade is not the printed blade.** The print path thins the blade to 80 %, replaces the
   4.04 mm design spacing by a 2.50 mm boss, caps the overlap strips, and adds domes, recesses and a
   tail. None of that is re-gated. Brute-force on the printed mesh at the printed spacing: **546 mm³
   of interference per neighbouring pair when folded, 0.42 mm deep at the tip (4.7 mm summed over 11
   interfaces), and 9.5 mm³ at the open pose** (§3.4). The report field `max_blade_press_folded_mm`
   records 0.41 mm and accepts it.
4. **The print-prep step cut bending stiffness roughly in half without any stiffness check.**
   `--thickness-scale 0.8` scales z-thickness by 0.8 (`thickness_squeeze.py:67`); plate bending
   stiffness goes with t³, 0.8³ = 0.51. The build report has no stiffness figure. [READ]
5. **Nominal seam model: zero clearance, zero tolerance.** On the printed mesh the predicted open-pose
   z-gap in the overlap strips is median 0.01 mm (range −0.06 to +0.25 mm). The code predicted sealed
   seams; the fan gapped by millimetres. Nothing in the geometry code carries a print tolerance, a
   hub-tilt lever, or blade compliance (§8).
6. **Three inconsistent open pitches.** `schema.INTER_BLADE_ANGLE_DEG = 13.3` (146.3° over 11 seams)
   drives the pose model, the fold gate and the detent validation; the print was built with the
   command-line value 13.09 (144.0°); 13.09 appears nowhere in `src/` or `scripts/`. At 13.3° the V1
   planform has **no tip overlap at all** (−0.2 to −0.3 mm), contrary to the docstring at
   `blade.py:191-193`.
7. **Real defects found** (§4): a rounding-level feasibility failure that turned 29 of 838 campaign
   evaluations into NaN; an inverted overhang check; a void check that passes sealed voids; a
   manufacturability filter that passes any input; a legacy voxel-to-surface route that inflates thin
   parts by 28 %; a visualisation surface up to 0.9 mm off the CAD surface.
8. **What is sound and reusable:** tet rasterisation, voxel features, marching cubes, manifold
   simplify and CAD booleans (`print_blade.py`); the STL writer; the Bambu project writer and plate
   layout; mid-surface squeeze and overlap cap; the tail outline; pose rotation maths; the CadQuery
   volume, centroid and inertia calls. All checked against analytic shapes (§3).

Note on the "71.8 mm measured" figure: `15_challenge_printed_design.md:48-49` cites it from the build
JSON (`folded_stack_mm`). It is the code's prediction, not a caliper reading. I reproduced it from the
mesh (71.86 mm) but there is no physical measurement of the folded stack in the files I was given.

---

## 2. Verdict table

| Module | Verdict | Action |
|---|---|---|
| `geometry/print_blade.py` | CORRECT-BUT-V1-BOUND | Reuse the voxel/mesh core as is; rewrite the trapezoid-specific parts (planar side walls, flat tip cap, on-edge leveling) under an ADR |
| `geometry/to_stl.py` — `write_binary_stl` | VERIFIED | Reuse as is |
| `geometry/to_stl.py` — `carved_blade_mesh`, `laplacian_smooth` | DEFECT (inflates) | Delete, with `blade_cad.carved_blade_with_boss` / `inner_cap_trimesh`; superseded by `print_blade` |
| `geometry/bambu_3mf.py` | CORRECT-BUT-V1-BOUND | Reuse for Tier 1; extend under an ADR for multi-part / per-part extruder (Tier 2) and object rotation |
| `geometry/print_plate.py` | CORRECT-BUT-V1-BOUND | Reuse; add a bed-fit and part-overlap check, rotation, multi-object |
| `geometry/thickness_squeeze.py` | VERIFIED (as a mesh operation) | Reuse as is; any use must report the stiffness change (t³) |
| `geometry/meridian_flatten.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/` (tied to `RIB_TIP_RADIUS_M` and the meridian codec) |
| `geometry/blade_tail.py` | VERIFIED | Reuse as is (tail length is a parameter) |
| `geometry/blade_detent.py` | CORRECT-BUT-V1-BOUND | Keep `surface_z_range` (reused by `print_blade`); move the dome detent to `fanopt/v1/` (the detent is being replaced by a mid-span stop) |
| `geometry/rib_detent.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/` |
| `geometry/fan_pose.py` | CORRECT-BUT-V1-BOUND | Fix under an ADR: pitch and count must be arguments, not `schema` constants |
| `geometry/fan_seal.py` | CORRECT-BUT-V1-BOUND | Rewrite: a nominal design-envelope gap, no tolerance, no print geometry |
| `geometry/blade.py` | CORRECT-BUT-V1-BOUND, one DEFECT (`feasible`) | Fix the tolerance now if any V1 ledger row is reused; otherwise move to `fanopt/v1/` and rewrite for the new planform |
| `geometry/blade_cad.py` | CORRECT-BUT-V1-BOUND | Keep solid build / volume as reference; rewrite the fold gate as a mesh-level interference check on the print geometry |
| `geometry/blade_viz.py` | DEFECT (minor) | Delete or rebuild on `blade_cad.surface_top_bottom_m` |
| `geometry/schema.py` | CORRECT-BUT-V1-BOUND | Split under an ADR: materials and kinematics stay; V1 and pre-V1 geometry locks move to `fanopt/v1/` |
| `bo/blade_codec.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/`; new codec for the new blade |
| `bo/codec.py` | RETIRE | Move to `fanopt/v1/` or delete with the legacy BO path |
| `geometry/envelope.py`, `envelope_cad.py`, `fields.py`, `fields_cad.py`, `primitives.py`, `primitives_cad.py`, `generator.py`, `generator_cad.py`, `assembly_cad.py` | RETIRE | Move to `fanopt/v1/` (or delete) together with their callers (`bo/orchestration.py`, `bo/objective.py`, `bo/structural.py`, `bo/inertia.py`, `cfd/panel_slice.py`, `cfd/phase5.py`, `scripts/smoke_test.py`, `fan_addin.py`, `print_strategy.py`) |
| `geometry/fan_assembly.py` | RETIRE (inertia maths VERIFIED) | Lift the three `compute_*` functions into a shared module if wanted; retire `deploy_fan` |
| `geometry/manufacturability.py` | DEFECT (passes anything) | Delete |
| `geometry/manufacturability_cad.py` | DEFECT (overhang inverted, voids blind) | Delete; write real checks on the print mesh |
| `geometry/spike_0_7a.py` | RETIRE | Delete with `scripts/run_spike_0_7a.py` |

---

## 3. Independent checks

### 3.1 Blade dimensions, volume, mass [RUN]

Command: scratch `e1.py` (decode fan 00, `make_blade_solid`, section with trimesh, shapely planform).

| Quantity | Code | Hand calculation | Result |
|---|---|---|---|
| Length pin to tip | bbox x max 220.000 mm | 220 | match |
| Boss | bbox x min −6.000 mm | radius 6 | match |
| Width at x = 1 / 110 / 219.9 mm | 12.177 / 31.500 / 50.982 | 12 + 39·x/220 | match to 0.001 mm |
| Tip | straight chord at x = 220; corners at ρ = 221.47 mm | — | not an arc |
| Solid validity | `isValid()` True; tessellation watertight | — | ok |
| Volume, flat uniform 3 mm plate | CAD 20.991 cm³ | trapezoid 6930 mm² × 3 + boss − half-disc overlap − bore = 20.981 cm³ | +0.05 % |
| `estimate_mass_kg`, same plate | 322.70 g (12 blades, PETG) | same integral by hand: 322.70 g | exact; +0.9 % over CAD (double-counts root/boss, no bore) |
| Fan 00 design solid | CAD 23.103 cm³ → 352.1 g | — | proxy 372.6 g is +5.8 % |
| Fan 00 design envelope / spacing / bow / stack | 3.638 / 4.038 / 41.41 / 89.46 mm | `(N−1)(e+c)+bow+e` = 11×4.038+41.41+3.638 = 89.46 | match |

### 3.2 Tip overlap and seam angle [RUN]

Planform polygon `(0,±6) → (220,±25.5)` rotated about the pin; overlap measured as arc length at
radius ρ, and analytically as `2·[atan(19.5/220) + asin(5.977/ρ)] − pitch`.

| Pitch | Overlap at ρ = 20 / 60 / 100 / 110 / 150 / 200 / 220 mm |
|---|---|
| 13.09° (as printed) | 11.1 / 8.9 / 6.8 / 6.3 / 4.2 / 1.6 / **0.59** mm |
| 13.3° (`schema` lock) | 11.0 / 8.7 / 6.4 / 5.9 / 3.7 / 0.9 / **−0.22** mm (a gap; −0.30 at the corner) |

- The claimed "about 0.7 mm" tip overlap: I get 0.59 mm at ρ = 220 and 0.52 mm at the corner, at
  13.09°. Same order; `11_printed_seal_stop_hold.md` quotes 0.8.
- Overlap vanishes above 13.22°. The docstring at `blade.py:191-193` ("≈ flush-tile width at the 13.3°
  deploy pitch … adjacent deployed tips sit gapless") is false for the code's own constants.
- 11 × 13.09° = 143.99°; 11 × 13.3° = 146.3°.
- `grep -rn "13\.09" src scripts` returns nothing: the as-printed pitch is only a CLI argument
  (`build_print_blades.py:294-298`), a filename and a JSON field.

### 3.3 Fold gate against brute force [RUN]

Brute force: tessellate `make_blade_solid` (tol 0.2 mm), manifold3d intersection of the blade with a
copy lifted one spacing and rotated −13.3° … +13.3° (both directions, 15 or 9 angles). Scratch
`e2c.py`, `e2d.py`.

| Fan 00, clearance (spacing) | `fold_penetration_m` | `clear` | Brute-force ∩ volume outside r = 7 mm (max / folded / ±13.3°) |
|---|---|---|---|
| +0.40 mm (4.038) | −0.4000 mm | True | 0.00 / 0.00 / 0.00 mm³ |
| +0.20 mm | −0.2000 | True | 0.00 |
| +0.05 mm | −0.0500 | True | 0.57 (facet slivers at intermediate angles) |
| 0.00 mm | +0.0000 | True | 1.13 |
| −0.10 mm | +0.1000 | False | 24.7 / 24.7 / 1.2 |
| −0.50 mm | +0.5000 | False | 1120 / 1120 / 155–160 |
| −1.00 mm | +1.0000 | False | 4527 / 4527 / 756–761 |

Three random decoded designs at the default clearance (default grid / 120×60 grid with 24 swing
steps / brute-force max over 15 angles): uniform-linear −0.4374 / −0.4371 mm / 0.32 mm³;
uniform-smooth −0.4061 / −0.4061 mm / 0.00 mm³; ribbed-linear −0.4000 / −0.4000 mm / 0.26 mm³. The
sub-mm³ volumes are facet slivers of the 40-section solid, below the code's 5 mm³ CAD threshold. Fan 00
with the fine grid: −0.4000 mm, identical to the default grid.

Conclusions:

- The arithmetic is correct: penetration equals `−clearance`, and brute force agrees in sign and
  scale. No missed collision on the design solid, in either rotation direction, at intermediate
  angles, or for non-adjacent blades (two layers apart: 0.0 mm³ on the printed mesh).
- It is a tautology. For both facing points the surface height is `meridian(ρ)` plus a term bounded by
  half the envelope, and the spacing is `envelope + clearance` (`blade.py:522-536`), so
  `pen ≤ −clearance` for every input. 24 raw `BladeParams` drawn across the full validation ranges
  (all 24 with a negative containment or stack margin): max −0.519 mm, min −7.08 mm, no failure.
- What it does not cover [READ]: the boss ("nests by construction", `blade_cad.py:467-468`); detent
  domes, recesses and the tail (added after the gate, in `print_blade.apply_cad_solids`); any thickness
  scale, boss-junction spacing or overlap cap applied by `build_print_blades.py:120-137`; any angle
  beyond one pitch; tolerance or deflection.
- `make_blade_solid(p, clearance_m=-0.0005)` (boss shorter than the root) tessellates to a
  non-manifold mesh. Not a live path, but the `clearance_m` override is not safe for negative values.

### 3.4 The printed mesh: integrity, units, frame, interference, seam gap [RUN]

Scratch `e3.py`, `e4.py`, `e5.py`, `e7.py`, `e10.py`. Vertical-line sampling uses my own
barycentric sampler, not `surface_z_range`.

| Check | Result |
|---|---|
| 3MF mesh (indexed) | 356 497 vertices, 713 054 triangles; every directed edge once, every undirected edge twice; manifold3d `NoError` |
| Components | outer shell +18 419 mm³, genus 1 (the pin bore only); one sealed internal void −3 989 mm³ in x = 145–219 mm; net 14 430.7 mm³ = report `volume_cm3` |
| Through-holes | XY projection of the outer shell: one outline (7 179 mm²) and the bore (7.05 mm² vs π·1.5² = 7.07); no leak path |
| STL (same triangles, float32) | outward winding; stored normals match winding; after welding, one edge shared by 4 faces (3 vertices merged). The 3MF is the clean deliverable, as the `bambu_3mf` docstring says |
| Units | bbox 243.35 × 44.35 × 50.75; volume as mm³ gives 14.43 cm³; 3MF `unit="millimeter"` |
| Frame | `print_from_cad` det = 1.000, orthonormal to 1e-16; leveling angle 5.061° (hand: atan(19.5/220) = 5.065°); on-edge height 50.75 mm (hand for the sharp trapezoid 51·cos 5.065° = 50.80) |
| Back in the CAD frame | x −22.22 … 220.04, max ρ 221.49, boss faces z = ±1.2503 (2.5006 mm), bore min ρ 1.4968 mm; tail end exactly 22.000 mm from the pin in print x |
| Mass | 14.4307 cm³ × 1240 = 17.894 g = report `mass_g`; × 12 = 214.7 g |
| Hub stack | 12 × 2.5006 = 30.01 mm |
| Folded stack, nominal | z-extent 44.35 + 11 × 2.5006 = **71.86 mm** (report 71.83) |
| Thickness field (outer surface, 559 samples) | median 2.50 mm inboard, 2.57–2.63 mm for r ≥ 130 mm; max **2.924 mm at r ≈ 215 mm**; overlap strips 2.50 mm |
| Folded pair at the printed spacing | **545.9 mm³** intersection; max depth 2.924 − 2.501 = **0.42 mm**; × 11 interfaces = 4.7 mm at the tip |
| Intermediate angles (upper blade −θ) | 1°: 545; 2°: 497; 4°: 441; 6.5°: 377; 9°: 286; 11°: 161; 12°: 84 mm³ |
| Open pose | 13.09°: **9.5 mm³**; 13.3°: 10.6; 14°: 20.1; 16°: 12.7 mm³ |
| Non-adjacent (2 layers) | 0.0 mm³ at 0°, 13°, 26.2° |
| Open-pose z-gap in the overlap, 13.09° | 150 samples: min −0.064, median +0.012, max +0.247 mm |
| Same at 13.3° | min −0.270, median +0.010, max +0.557 mm |
| Flat control | mid-surface flat to −0.18 … +0.11 mm away from detent sites; thickness 2.10–2.60 mm; one sealed void, outer genus 1 |

Reading: the mesh is a valid, correctly scaled and oriented solid. As geometry, it is a press fit when
folded and line-to-line when open. The nominal folded stack of 71.8 mm assumes blades occupy the same
space over 546 mm³ per pair; a rigid stack would stand up to 4.7 mm taller at the tip, so the blades
must bend or the stack must splay. I have no physical measurement to compare with.

### 3.5 Voxel rebuild and marching cubes on analytic shapes [RUN]

Scratch `e6.py`, `e6b.py`. Box plates meshed into tets, rasterised at 0.1 mm with 12 random grid
offsets, then `solid_surface_mesh` and `simplify_manifold` (tol 30 µm) as in the build.

| True wall | Rebuilt wall (mean [min, max]) | Whole-part volume ratio |
|---|---|---|
| 2.50 mm | 2.500 [2.500, 2.500] | 0.996 [0.988, 1.000] |
| 0.84 mm | 0.867 [0.800, 0.900] | 1.020 [0.934, 1.065] |
| 0.50 mm | 0.500 [0.500, 0.500] | 0.987 |
| 0.45 mm | 0.442 [0.400, 0.500] | 0.965 [0.867, 1.100] |
| 0.30 mm | 0.300 | 0.981 |
| 0.20 mm | 0.200 | 0.965 |

- Stated tolerance: wall thickness is preserved to one voxel (±0.1 mm at the build pitch), with no
  systematic bias; that is ±20 % on a 0.5 mm skin and up to ±11 % on a 0.45 mm wall. The Gaussian
  smoothing (σ = 0.6 voxel) does not thin flat walls. Small-part volume loss of 1–4 % is edge rounding.
- A wall that starts exactly on a grid plane gains a full voxel (2.5 → 2.6 mm, 20 → 20.1 mm) because
  boundary samples are inclusive (`print_blade.py:186`). The build escapes this only because its grid
  origin is tied to the bed edge, not the faces.
- On the real blade the build report gives design domain 17.988 cm³ (exact tets) vs 17.967 (voxels),
  −0.12 %; TO-solid 11.844 vs 11.828, −0.13 %.
- `rasterize_tets` threshold: ρ = 0.499 encodes to 128 = the threshold, so it counts as solid while the
  TO's `ρ ≥ 0.5` says void. One-code quantisation (1/254); harmless for a 0/1 field, wrong at the edge.
- `boundary_shell(depth 0.5 mm, pitch 0.1)` gives 5 voxels per side. `layer_thin_fraction` flags 0.2,
  0.3 and 0.4 mm walls and passes 0.5 mm and wider (it flags a wall exactly at the limit: conservative,
  as documented). `mesh_volume` on an icosphere r = 10 mm: 4186.52 mm³, equal to trimesh (analytic
  sphere 4188.79). `write_binary_stl`: r = 10 mm sphere reads back 20 × 20 × 20, 4186.52 mm³,
  watertight, file size 84 + 50·F bytes.
- `side_wall_planes` + `edge_leveling_transform` on an exact trapezoid prism: normals (−0.0883,
  ∓0.9961, 0), offsets 5.9766 mm, det 1, the −y wall lands at one z to 1e-9 mm with everything else
  above it.
- **`carved_blade_mesh` (the older nearest-centroid route) inflates:** a 20 × 10 × 2.5 mm plate comes
  back 20.7 × 10.5 × 3.0 mm, volume × 1.28. Only `notebooks/colab_fan_review.ipynb` and
  `blade_cad.carved_blade_with_boss` call it.

### 3.6 Bambu project and plate [RUN]

Scratch `e4.py`, `e9b.py`.

- Project written by `write_bambu_project` (the as-printed 3MF): 7 members; object in millimetres;
  build item at (175, 160) with lift 25.375 mm, so the part sits at x 53.3–296.7, y 137.8–182.2,
  z 0–50.75 on a 330 × 320 bed, inside the 25–325 mm strip both nozzles reach
  (`extruder_printable_area` intersection, `bambu_3mf.py:103-110`).
- Settings found in the file: `Bambu Lab H2C`, `0.20mm Standard @BBL H2C`, `Bambu PLA Matte @BBL
  H2C`, infill 15 % grid, 2 wall loops, 5 top / 3 bottom layers, supports off, raft 0, brim
  `auto_brim` 5 mm, layer 0.2 mm. This matches the filename and the report flag
  `template_settings_only: true`.
- It does **not** match the script's own stated intent: `PROJECT_SETTINGS`
  (`build_print_blades.py:68-77`) says 100 % infill "because the TO sized the blade as solid", with an
  8 mm outer brim. The printed fan bypassed those overrides.
- **Density mismatch [RUN]:** the project's filament density is 1.32 g/cm³; the report mass uses
  `RHO_PLA_KG_PER_M3 = 1240` (`schema.py:319`, "Generic PLA"). The reported 17.89 g per blade is the
  enclosed mesh volume at 1.24, not the sliced mass of that filament at 15 % infill.
- Does Bambu Studio open and slice it? Not re-run. `print_ready/rebuild/slice00/result.json` from an
  earlier CLI slice has `return_code 0`, 21.8 g; that is existing evidence, not mine.
- `write_plate` on the as-printed project, 12 copies, 24 mm pitch: 12 build items with distinct UUIDs,
  12 instances, `brim_type = brim_ears`, ear file with 5 values per ear, XML parses, parts span
  y 5.8–314.2 mm. **Nothing checks that the rows fit the bed or clear each other**; 26 mm pitch would
  run off a 320 mm bed silently.
- The existing `H2C_plate12_…brim-ears.3mf` in `print_ready/` was re-saved by Bambu Studio (object
  path `object_2.model`), so `object_vertices_mm` cannot read it. The hard-coded
  `3D/Objects/object_1.model` (`print_plate.py:26`, `bambu_3mf.py:30`) only round-trips the project's
  own output.

### 3.7 Mass, centroid and inertia against analytic shapes [RUN]

- `fan_assembly.compute_mass_kg / compute_centre_of_mass / compute_i_wrist_kgm2` on a 200 × 30 × 4 mm
  box centred at (110, 0, 2) mm: mass 0.03048 kg (analytic 0.03048); centroid (0.110, 0, 0.002);
  I about the wrist axis 8.8205e-4 kg·m² (analytic `m(a²+c²)/12 + m·d²` = 8.8205e-4). Correct.
- `deploy_fan` rotates about (0, 0, 0) while the boss is at x = 8 mm (`fan_assembly.py:66`,
  `assembly_cad.py:153`): in the legacy assembly the bosses do not share an axis. [READ]
- The live mass/inertia model is `physical/print_effort.py` (outside this area).

### 3.8 Codec [RUN]

Scratch `e2ab.py` plus two inline runs.

- `blade_codec`: 600 random in-box vectors: 600 feasible, 600 exact `decode(encode(decode(v)))` round
  trips, all four family/interp combinations covered. Out-of-box vectors are clamped, never raise.
- **Bound corners:** with the thickness knobs at 1.0 and a smooth meridian the folded stack decodes to
  exactly 90.000 mm and `fold_margin_m` is −1.4e-17; `feasible()` returns False. 214 of 3000 vectors
  with 60 % of coordinates pinned to a bound decode infeasible, worst margin −2.8e-17 m. See §4.1.
- `bo/codec.py` (legacy 35-variable): read only; plain bijection with range clamps on the periodic
  variables; hard-wires the 3 × 6 thickness grid, flat orientation and `BLADE_COUNTS`.

---

## 4. Defects

### 4.1 `blade.feasible` rejects feasible-by-construction designs — 29 campaign rows lost [RUN]

`blade.py:655`: `fold_margin_m(params) >= 0.0 and containment_margin_m(params) >= 0.0`, no tolerance.
The codec maps knob = 1 to a stack of exactly the 90 mm cap, and rounding puts the margin at −1.4e-17.
`bo/blade_objective_3d.py:113-118` then writes `INFEASIBLE.txt` and returns NaN.

Evidence from the ledger: decoding all 838 rows of `data/campaign_trapezoid/*.jsonl`, 29 decode to
`feasible() == False`, with fold or containment margins of −1.4e-17 or −2.8e-17 m; all 29 are
`source = bo` and all 29 have `j_fan = NaN`. That is a third of the 87 NaN rows. The optimiser was
penalised at the maximum-thickness boundary by floating-point noise.

Reproduction:

```python
import numpy as np
from fanopt.bo import blade_codec as C
from fanopt.geometry import blade as B
lo, hi = C.bounds(); v = hi.copy()
v[C._IDX["rib_mode"]] = 0.5; v[C._IDX["rib_bow_interp"]] = 1.5
p = C.decode(C.clip_to_bounds(v))
B.fold_margin_m(p), B.feasible(p)      # (-1.3877787807814457e-17, False)
```

`test_decode_is_always_fold_and_containment_feasible` uses interior random vectors and never touches a
bound.

### 4.2 `manufacturability_cad._check_overhang_angle` is inverted [RUN]

`manufacturability_cad.py:109-121` flags a downward face when `−n.z < cos(45°)`, which is a wall
leaning *less* than 45°. Result on three shapes: a T with a 10 mm horizontal ledge (90° overhang)
**passed**; a wall leaning 20° **failed**; a wall leaning 60° **passed**. No test exercises the
failing branch.

### 4.3 `manufacturability_cad._check_internal_voids` passes a sealed void [RUN]

A 20 mm cube with a fully enclosed 10 mm cavity (1 solid, 2 shells) passes: the check is
`isValid()` only. `_check_bridging` fails a plain 30 mm cube on the bed (any horizontal edge over 8 mm
counts). `_check_z_thin_section` tests the global bounding box only.

### 4.4 `manufacturability.run_manufacturability_filter` passes anything [RUN]

`manufacturability.py:276`: `del geometry_description`. Ten checks return `PENDING_CADQUERY`, which
neither passes nor fails, so the score is always 1.0: `run_manufacturability_filter({"anything":
"ignored"})` → score 1.0, passed True.

### 4.5 `to_stl.carved_blade_mesh` inflates [RUN]

§3.5: +0.5 to +0.7 mm on each dimension of a 2.5 mm plate at 0.3 mm pitch, volume × 1.28. Its own test
(`test_carved_mesh_solid_is_pitch_invariant`) compares two pitches to each other within 15 % and never
to the true volume.

### 4.6 `blade_viz.blade_surface_xyz` is not the CAD surface [RUN]

It evaluates the height field at the x-station instead of the true radius and omits the rail window
and root taper (`blade_viz.py:58-59` vs `blade_cad.py:220-223`). Against
`blade_cad.surface_top_bottom_m`: fan 00 max 0.88 mm, mean 0.13 mm; a random ribbed design max
0.75 mm. Plots only (`notebooks/colab_phase4_aero_campaign.ipynb`).

### 4.7 Smaller items

- `fan_pose.fan_blade_poses` hard-codes `INTER_BLADE_ANGLE_DEG` (`fan_pose.py:35`): a fan built at
  13.09° is posed at 13.3° (146.3° total). No pitch argument. [RUN: span 146.3°]
- `rib_detent.rib_half_angle_deg` uses `atan(w(r)/r)` with r taken as both polar radius and x-station;
  the exact edge angle at ρ = 80 mm is 9.350° (hand calculation), the code gives 9.293° (0.08 mm).
  Negligible.
- `blade_detent.detent_geometry` computes `wall_under_recess` from the outer surfaces only
  (`blade_detent.py:140`); it cannot see a TO void under the recess. On fan 00 the seats (r = 80–120 mm)
  are inboard of the void (x ≥ 145 mm) and the outer shell has genus 1, so no breach occurred. [RUN]
- `tests/test_geometry/test_click_feature_preservation.py:31-45` mutates `sys.path` and imports after
  code, against CLAUDE.md §4.1.
- `spike_0_7a.py:81-85` re-declares `HUB_RADIUS_M`, `L_BLADE_M`, `RIB_TIP_TAPER_M`, against §4.3.

---

## 5. Per-module notes

Callers found with `grep -rlE` over `src/`, `scripts/`, `notebooks/`.

### Live print path

**`print_blade.py`** — TO tet mesh + density → voxel solid with print features → surface mesh → CAD
booleans (boss slab, tail, spheres). Callers: `scripts/build_print_blades.py`, `blade_tail.py`.
Checked in §3.4–3.5. V1-bound parts [READ]: `side_wall_planes` fits one plane to each long edge
(`:90-113`), so a curved edge or a constant-overlap strip breaks the leveling and the rib restore
(`:254-256`); the tip cap is `x ≥ tip_x − cap` (`:262`), a flat tip, so an arc tip is not capped
evenly; one print orientation (on-edge, `:116-127`); one body, one material; hub solid inside
`HUB_RADIUS_M`.

**`to_stl.py`** — `write_binary_stl` (caller: `build_print_blades.py`) verified. `carved_blade_mesh`
and `laplacian_smooth` are the pre-rebuild route (notebook only).

**`bambu_3mf.py`** — swaps one mesh into a template project. Callers: `build_print_blades.py`,
`calibrate_print_mass.py`, `make_bambu_template.py`, `make_print_plate.py`, `print_plate.py`. Checked
in §3.6. V1-bound [READ]: one object, `extruder` fixed to "1" (`:71`), identity rotation in the build
transform (`:122`), fixed UUID strings, object path fixed. Tier 2 needs two parts with different
extruders in one object; a 300 mm blade plus tail (about 322 mm) exceeds the 300 mm strip both nozzles
reach and needs a rotated or single-nozzle placement.

**`print_plate.py`** — N copies in parallel rows plus brim ears. Caller: `scripts/make_print_plate.py`
(default 12 copies, 16 mm pitch). No fit or overlap check (§3.6).

**`thickness_squeeze.py`** — scale z-thickness about the mid-surface; cap thickness in the open-fan
overlap. Caller: `build_print_blades.py`. Effect confirmed on the printed mesh (overlap strips 2.50 mm
= boss, §3.4). It is the operation that halved stiffness (§1.4).

**`meridian_flatten.py`** — builds the flat control. Caller: `build_print_blades.py`. Flat control
measured flat to about ±0.15 mm (§3.4).

**`blade_tail.py`** — tail outline. Callers: `print_blade.py`, `build_print_blades.py`. Tail end at
22.000 mm in print x, width 2 × 6.00 mm; the outline area test is an analytic check. The tail axis is
the bed edge, 5.06° off the blade centreline. [RUN]

**`rib_detent.py` / `blade_detent.py`** — seat placement and dome/recess sizing. Callers:
`build_print_blades.py`, `print_blade.py` (for `surface_z_range`). Seat angles reproduced by hand
(r = 80 mm: −8.093° bump, +4.997° open; difference 13.09°). Dual seats are accepted to r = 120 mm and
rejected from r = 130 mm at 13.09°. Lateral play of a seated dome: recess mouth radius 1.604 − dome base radius 1.483 =
0.12 mm. V1-bound: trapezoid half-width, `open_pitch ≤ 13.3°` validation (`rib_detent.py:94`, rejects
an 8-blade pitch), band 80–120 mm, dome sizes from the first print.

**`fan_pose.py`** — rigid rotation and z-offset per blade. Caller:
`notebooks/colab_fan_review.ipynb`. Rotation maths trivially right; the pitch is the wrong constant
for the built fan (§4.7); assumes a perfectly rigid, perfectly spaced stack.

**`fan_seal.py`** — nominal vertical slot between deployed neighbours from the design envelope.
Caller: same notebook. For fan 00 at design geometry it gives 0.40–1.02 mm, i.e. the code did predict
a slot of up to 1 mm before print prep; it has no notion of the printed geometry, tolerance or tilt.

### Design model

**`blade.py`** — the 33-knob parameter model, analytic fold/containment/mass proxies. Imported by
most of `bo/`, `cfd/`, `topopt/`, `physical/`. Formulas checked in §3.1; defect §4.1.

**`blade_cad.py`** — CadQuery solid, STEP, tessellation, CAD and analytic fold gates, inner-cap
fusion. Callers: `bo/blade_objective_3d.py`, `cfd/blade_verify.py`, `topopt/blade_fea_mesh.py`,
`physical/print_effort.py`, notebooks. Solid verified in §3.1, gates in §3.3.

**`blade_viz.py`** — defect §4.6.

**`schema.py`** — constants. Imported almost everywhere. Mixed bag: materials and kinematics; V1 pitch
and counts; and pre-V1 locks (`L_BLADE_M = 0.200`, `PIVOT_CENTER_X_M = 0.008`, click footprint,
2.2–3.8 mm panel range, `BLADE_COUNT_DEFAULT = 10`, `MAX_R_COM_WRIST_M` built on 0.20 m).
`L_WRIST_TO_TIP_M` hard-codes 0.220 (`:122`).

**`bo/blade_codec.py`** — vector ↔ `BladeParams`. Imported across `bo/`, `cfd/`, scripts, notebooks.
§3.8.

### Retired pre-redesign subsystem

`envelope`, `envelope_cad`, `fields`, `fields_cad`, `primitives`, `primitives_cad`, `generator`,
`generator_cad`, `assembly_cad`, `fan_assembly`, `manufacturability`, `manufacturability_cad`,
`spike_0_7a`, `bo/codec.py`. `schema.py:110-117` itself calls this "the superseded pre-redesign
subsystem". They do have importers, but only inside the same retired chain:
`bo/orchestration.py`, `bo/objective.py`, `bo/structural.py`, `bo/inertia.py`, `bo/architecture.py`,
`cfd/panel_slice.py`, `cfd/phase5.py`, `scripts/smoke_test.py`, `scripts/fan_addin.py`,
`scripts/print_strategy.py`, `scripts/run_spike_0_7a.py`, `notebooks/render_failed_blades.ipynb`. None
is reached from `build_print_blades.py`, `blade_objective_3d.py`, `blade_verify.py` or
`blade_topopt.py`. I did not run the legacy generators beyond the checks in §3.7 and §4.2–4.4.

---

## 6. V1 assumptions that the new direction changes

| Assumption | Where |
|---|---|
| 12 blades | `blade.py:181`; `blade_codec.py:214,292-296`; `build_print_blades.py:209` (`fan_mass_12_blades_g`); `make_print_plate.py:53`; bow range ±20 mm derived for 12 (`blade.py:92-104`) |
| Blade count ∈ {8, 10, 12} | `schema.py:236`, validated at `blade.py:221` |
| 220 mm length | `blade.py:159`; `schema.py:122`; `meridian_flatten.py:32`; codec stations |
| Trapezoid, 12 mm root, 51 mm tip, straight tip | `blade.py:187-191,313-322`; `blade_cad.py:212-228,426-431`; `rib_detent.py:67`; `print_blade.py:90-113,262` |
| Pivot at the root centre, boss Ø12, bore Ø3.0 with no clearance | `blade.py:166`; `schema.py:166-172`; `build_print_blades.py:151` |
| Surface of revolution, z-stack fold | `blade_cad.py:193-228`; `fan_pose.py`; `fan_seal.py:36` |
| Rib/panel thickness ranges, 3 mm panel floor | `blade.py:124-133` |
| Panel offsets contained in the rib envelope | `blade.py:575-596`; `blade_codec.py:257-275` |
| 90 mm folded-stack cap, 0.4 mm clearance | `blade.py:148-151` |
| Pitch 13.3° | `schema.py:239`; `blade_cad.py:411,479`; `fan_pose.py:35`; `rib_detent.py:78,94`; `fan_assembly.py:65` |
| Pitch 13.09° | CLI only |
| On-edge print, long edge planar on the bed | `print_blade.py:116-127,562-563`; `blade_tail.py`; `print_plate.py:41-63` |
| Single material, single object | `bambu_3mf.py:67-85`; `build_print_blades.py:63-66` |
| PLA at 1240 kg/m³, PETG for TO | `schema.py:304,319` |
| V1 dome detent, seats at 80–120 mm | `blade_detent.py:39-52`; `rib_detent.py:38-42` |
| Hub solid inside 20 mm | `schema.py:134`; `blade_cad.py:329`; `build_print_blades.py:151` |
| 300 g mass cap as a reference, not a gate | `schema.py:250`; `blade.py:637-655` |
| 256 mm bed | Not in `src/`. Only a test template (`test_bambu_3mf.py:140-141`). The writer reads the bed from the template |

---

## 7. Test assessment

Collected: `/usr/local/bin/python3 -m pytest tests/test_geometry --collect-only -q | tail -1` →
**674 tests collected**. With `tests/test_bo/test_blade_codec.py` (27) and `test_codec.py` (16):
715 passed, 2 skipped, 127 s.

### The two skipped tests

`test_no_rib_pivot_hole.py::test_no_pivot_hole_in_generate_rib_code_block` and
`…_generate_guard_stick_code_block`. Both functions exist in `docs/report-final.md` (lines 2496 and
2552). The body regex (`:49-55`) requires `\([^)]*\)` for the signature, and the signatures contain
comments with parentheses ("(C7 + Architectural A bands)"), so the match fails and the test calls
`pytest.skip`. They have never checked anything. The whole file scans plan text for a retired
architecture, not code.

### Per file

"Independent" = asserts against a value derived outside the code. "Pins" = asserts whatever the code
or a constant currently is.

| File (tests) | Character | Pins that the new direction changes |
|---|---|---|
| `test_print_blade.py` (66) | Mostly independent: synthetic boxes, counts, volumes, closed-mesh checks | On-edge orientation; planar side walls; flat tip cap. Volume tolerance 3 %; no thin-wall preservation test |
| `test_thickness_squeeze.py` (20) | Independent | None |
| `test_meridian_flatten.py` (9) | Independent (cosine rule on a ramp) | `RIB_TIP_RADIUS_M` |
| `test_blade_tail.py` (14) | Independent (analytic area, chamfer angle) | Default 22 mm |
| `test_blade_detent.py` (21) | Independent arithmetic on a synthetic plate | 1.0 mm dome, 1.6 mm sphere, 0.05 / 0.15 mm clearances |
| `test_to_stl.py` (10) | STL writer independent; carve tests compare the code with itself | — |
| `test_bambu_3mf.py` (25) | Structure and string checks on a synthetic template | Plate centre (128, 128) and (175, 160); single object |
| `test_print_plate.py` (15) | Structural | Single-object projects, rows along y |
| `test_fan_pose.py` (13) | Restates the formula | `INTER_BLADE_ANGLE_DEG × (i − 5.5)`, 12 blades |
| `test_fan_seal.py` (10) | Restates definitions | Envelope gap model |
| `test_rib_detent.py` (21) | Geometric properties | Half-angle ≈ half pitch at the tip (the V1 coincidence); direction −1 "matches the notebook"; band 80–120 mm; pitch ≤ 13.3° |
| `test_blade.py` (56) | About half restate code formulas (`fold_margin == cap − stack`, `layer_spacing == rib + clearance`); the rest are range/shape checks | 220 mm; 12 mm root; 51 mm tip; linear taper; ±20 mm bow; knot/grid counts; 90 mm cap. Mass proxy only tested `> 0` and monotone |
| `test_blade_cad.py` (42) | 24 assertions that a design folds clear, which cannot fail (§3.3); one positive control by monkeypatching `_panel_window` (against CLAUDE.md §5.2); mass vs proxy within 40 % | `N_RADIAL_SECTIONS == 40`; trapezoid bbox; hub cap at 20 mm |
| `test_blade_direction_lock.py` (2) | Fold-clear asserts | Grid index convention |
| `test_blade_viz.py` (4) | Shape and ordering only; never compared with the CAD surface | — |
| `test_schema.py` (38) | Pure golden constants | Every one: 200 mm, 13.3°, counts (8, 10, 12), default 10, 300 g, CoM cap, click footprint, pivot x = 8 mm, 2.2–3.8 mm panel, PETG, PLA 1240 |
| `test_bo/test_blade_codec.py` (27) | Property tests on interior random vectors | `N_DIMS == 33`; count fixed at 12; never tests a bound (§4.1) |
| `test_scripts/test_build_print_blades.py` (40) | End-to-end smoke; many "is recorded" / `> 0` | 100 % infill default; PETG default; 5 seats; 22 mm tail; × 12 mass |
| Legacy block: `test_envelope` 23, `test_envelope_cad` 39, `test_fields` 19, `test_fields_cad` 21, `test_primitives` 18, `test_primitives_cad` 16, `test_generator` 22, `test_generator_cad` 9, `test_manufacturability` 30, `test_manufacturability_cad` 19, `test_assembly_cad` 23, `test_fan_assembly` 15, `test_thickness_grid_field` 20, `test_spike_0_7a` 21, `test_click_feature_preservation` 4, `test_panel_mask` 4, `test_no_rib_pivot_hole` 5 = **308** | Consistent with their code; several volumes checked to 1–5 % | The whole retired architecture: 200 mm sector, plano-convex flat print, rib band 20–185 mm, click chamfer, pivot at 8 mm |
| `test_bo/test_codec.py` (16) | Round trips | 35-variable legacy layout |

### Behaviour with no test

- Interference of the printed mesh (folded, intermediate, open) at the printed spacing.
- Any effect of `thickness_scale` or the overlap cap on stiffness.
- Seam gap, hub tilt, open-angle stack-up, tolerance of any kind.
- Wall-thickness preservation through the voxel rebuild.
- Bed fit and part clearance on a plate; opening a written project in Bambu Studio.
- The failing branch of the overhang, bridging and void checks.
- Codec vectors on a bound.
- `blade_viz` against the CAD surface; `carved_blade_mesh` against a true volume.
- Reported mass against the project's filament density and infill.

---

## 8. Model versus reality

| Observed on the printed fan | Could the geometry code have predicted it? | What it computed | Check that would catch it |
|---|---|---|---|
| Seams gap by millimetres | Partly | Design level: `fan_seal` gave a 0.4–1.0 mm slot. After print prep: nominal gap 0.01 mm median, i.e. sealed | A seam-gap calculation on the print mesh with tolerances: thickness error per face, bow over the length, and hub tilt. Hub tilt alone: the only locating surface is a Ø12 mm boss, so axial play δ at the boss moves a tip at 220 mm by δ·220/12 ≈ 18δ; 0.1 mm of play or boss-face error is 1.8 mm at the tip, per interface |
| Tip liftable 5 mm | No | Nothing; no stiffness or play anywhere in `geometry/` | The same lever (5 mm ↔ 0.27 mm at the boss) plus an out-of-plane stiffness figure for the print mesh (tip deflection per newton, as in the 2026-11-29 beam model), recomputed after every thickness change. The 0.8 scale alone is × 0.51 on bending stiffness |
| Opens to about 146° against 144° | Partly | 144° only as 11 × the CLI pitch; the pose model says 146.3° | An open-angle stack-up: there is no hard stop, only a dome in a recess with 0.12 mm lateral play at r = 80–120 mm, about ±0.07° per seam, ±0.8° over 11 seams, before any dome ride-out. Plus one source of truth for the pitch. The measured 146° equals 11 × 13.3°; nothing in the built geometry sits at 13.3° (seats are 13.09° apart), so I cannot say that is the cause |
| Blades bend / stack does not sit flat | Yes, from numbers already in the build report | `max_blade_press_folded_mm = 0.41`, accepted | A mesh interference check at the printed spacing: 546 mm³ per folded pair, 0.42 mm deep, 4.7 mm accumulated at the tip. Folded stack should be reported as a range (nominal 71.8 mm; rigid-contact about 76.5 mm), not one number |
| Tip overlap of a fraction of a millimetre | Yes | Not computed anywhere | Overlap-versus-radius table for the chosen pitch (§3.2), with the angular tolerance from the stack-up subtracted: ±0.07° at ρ = 220 mm is ±0.27 mm against a 0.59 mm overlap |

What the code got right: length, widths, hub stack (30.0 mm), volume, on-edge height, plate fit, mesh
validity, no through-holes.

---

## 9. Not verified

- No physical measurement was available to me beyond the figures quoted in the brief. In particular
  the folded stack has no caliper value.
- I did not slice or open any project in Bambu Studio. TPU / multi-material output does not exist in
  the code, so there was nothing to check.
- The sliced mass (214.6 g for 12 blades in the operator's note) against the mesh-volume mass
  (214.7 g at 1.24 g/cm³): the agreement may be coincidence, since the project filament is
  1.32 g/cm³ at 15 % infill. Needs one slice of the as-printed project and its `result.json`.
- `build_print_blades.run` was not re-run end to end (it needs a 0.6 mm FEA mesh and a 0.1 mm voxel
  grid); I checked its outputs and its component functions separately. Whether a fresh run reproduces
  the stored STL bit for bit is unknown.
- The legacy generators (`envelope_cad`, `fields_cad`, `primitives_cad`, `generator_cad`,
  `assembly_cad`, `spike_0_7a`) were read, not independently measured.
- Brute-force fold checks cover fan 00 at seven clearances and three random decoded designs. That is
  a small sample; the argument that the gate cannot fail rests on the algebra in §3.3, not on it.
- `blade_cad.carved_blade_with_boss` and `inner_cap_trimesh` were read only.
- Blades 02 and 03 print files were not examined.

---

## 10. Scratch scripts

All under
`/private/tmp/claude-501/-Users-gclinger-Projects-fan-optimization/30658b6c-b719-4407-b793-a6805e2e67a3/scratchpad/geomvet/`
(session scratch; not kept): `e1.py` (dimensions, overlap, round trip), `e2ab.py` (codec and analytic
gate sweeps), `e2c.py` / `e2d.py` (brute-force fold), `e3.py` (STL), `e4.py` (3MF), `e5.py`
(interference and seam gap on the print mesh), `e6.py` / `e6b.py` (voxel rebuild on analytic shapes),
`e7.py` (components and through-holes), `e8.py` (legacy inertia and manufacturability), `e9b.py`
(plate), `e10.py` (flat control). Run from the repo root as
`/usr/local/bin/python3 <script> <scratch dir>`.
