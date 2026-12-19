# V1 code vetting 5 — physical measurement, effort and mass model, utilities (2026-12-18)

Scope: `src/fanopt/physical/*`, `src/fanopt/utils/*`, their tests, and `data/campaign_trapezoid/`.
Read-only review of `main` at 48999f9. Scratch scripts were run from `/tmp/vet/` (`pe.py`, `syn.py`,
`ut.py`, `t4.py`) and `/tmp/ledger_chk.py` with `/usr/local/bin/python3`; nothing in the repo was changed.

Marks used below: **[RUN]** checked by running something independent of the existing tests; **[READ]**
checked by reading the code; **[SUSPECT]** not checked.

## 1. Verdicts

| Module | Verdict | Action |
|---|---|---|
| `physical/print_effort.py` | CORRECT-BUT-V1-BOUND | Reuse the mass and inertia kernels as is; replace the effort function under the objective ADR |
| `physical/inertia.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/`; write a gravity-pendulum reduction for T4 |
| `physical/imu.py` | CORRECT-BUT-V1-BOUND | Rewrite as a stroke extractor (keep the integration helpers) |
| `physical/anemometer.py` | DEFECT | Rewrite; do not reuse `J_fan_proxy_N` |
| `physical/acoustic.py` | DEFECT (tonal-peak finder only) | Move to `fanopt/v1/`; fix the peak finder if it is ever reused |
| `physical/calibration.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/`; the rank-versus-CFD comparison has no role until a solver passes S13 |
| `physical/click_rig.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/` (feature it tests no longer exists) |
| `physical/fab_noise.py` | CORRECT-BUT-V1-BOUND | Reuse `coefficient_of_variation_pct` only; new run-statistics module |
| `utils/ledger.py` | DEFECT (three small ones) | Fix under an ADR; `design_hash` reusable now; a measurement ledger needs a new schema |
| `utils/drive_io.py` | RETIRE | Delete or move to `fanopt/v1/` (no live caller) |
| `utils/slicing.py` | RETIRE | Delete or move to `fanopt/v1/` (no live caller) |
| `utils/logging.py` | RETIRE | Delete (empty) |
| `utils/colab.py` | RETIRE | Delete (empty) |
| `utils/compute_probe.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/` |
| `data/campaign_trapezoid/` | Counts VERIFIED; README has two inaccuracies | Fix the README; keep the data as V1 history, not wind data |

Tests: **238 collected, 238 pass** (`pytest tests/test_physical tests/test_utils --collect-only -q | tail -1`
→ `238 tests collected`; full run 12 s).

## 2. Module by module

### 2.1 `physical/print_effort.py`

**Does:** samples a blade's height field into cells (planform position, mid-surface z, true wall, surface
area), prices each cell with a fitted "solid shell + sparse core" areal density, and returns blade mass, fan
mass, inertia about a wrist axis, centre of mass, and "inertial work per cycle".
**Callers:** `scripts/rerank_v1_effort.py`, `scripts/calibrate_print_mass.py`.

**Inertia and centre of mass [RUN, `/tmp/vet/pe.py`].** Synthetic sheets with a solid model:

| Case | Code | Analytic | Relative error |
|---|---|---|---|
| Uniform rod 20–220 mm, axis at pin | 7.093333e-6 | m(L²/12 + x̄²) = 7.093333e-6 | 1e-8 |
| Same rod, axis 50 mm behind (parallel-axis shift) | 1.289333e-5 | 1.289333e-5 | 6e-9 |
| Uniform trapezoid plate, d = 0 / 50 mm | 3.321598e-4 / 5.729598e-4 | quad integral 3.321600e-4 / 5.729600e-4 | 6e-7 |
| 12 trapezoids fanned at 13.3°, d = 50 mm | 4.428932e-3 | Σ(cos²φ·Ixx + sin²φ·Iyy + 2d·cosφ·m·x̄ + m·d²) = 4.428937e-3 | 1e-6 |
| Centre of mass of that fan | 0.1507266 m | 0.1507266 m | 2e-7 |
| Plate lifted 10 mm in z | +1.4400e-6 | m·z² = 1.44e-6 | exact |
| Base mass 3 g per blade at the pin | +9.0000e-5 | N·m_b·d² = 9.0e-5 | exact |

The inertia, centre-of-mass and areal-density functions are correct.

**Mass model against the slicer [RUN].** Using `data/v2_w1/print_mass_calibration.json` (wall 2.011 mm,
core 10.2 %, base 0, 1320 kg/m³) and blade 00's sheet scaled to the built mean walls:

| Mean wall | 1.6 mm | 2.0 mm | 2.5 mm | 3.0 mm |
|---|---|---|---|---|
| Slicer (phase log) | 15.6 | 19.1 | 20.0 | 20.7 |
| Code | 15.59 | 19.13 | 20.12 | 20.62 |
| My re-derivation from the sheet arrays | 15.59 | 19.13 | 20.12 | 20.62 |

All 23 calibration samples: RMSE 0.113 g, max 0.27 g, bias −0.005 g (matches the phase log).
Independent cross-checks on the real slicer output in
`print_ready/mass_calibration/ffe19f9e3e7fa81ba847bbe8_2.00mm/`: `plate_1.gcode` says 14.494 cm³ and
19.13 g (ratio 1.32 g/cm³); `result.json` says 19.1319 g; the calibration JSON stores 19.1319 g. The built
STL's volume, integrated from its triangles, is 14.849 cm³ = 19.60 g solid, against the sheet's full-solid
19.49 g (0.6 % apart), so the sheet's area × wall reproduces the built geometry.

**Against the weighed fan [RUN].** For design 00 on the W1 recipe the code gives 20.10 g per blade,
241.2 g per fan, I = 5.915e-3 kg·m², centre of mass 145.4 mm from the wrist (identical to the CSV row).
The weighed fan is 212 g (slicer 214.6 g). **The model is 13.8 % heavier than the printed fan**: it prices
a solid-inside blade, and the printed blade has the TO hollow, flat overlap strips and detent. The phase log
says this; anything quoting "the mass model agrees with the scale to 1.2 %" is quoting the slicer, not this
model.

**Inertia of the 212 g fan about a wrist 50 mm behind the pin [RUN].**

| Estimate | I (kg·m²) | Push-only work at ±40°, 2 Hz |
|---|---|---|
| Code, design 00, scaled 241.2 → 212 g | 5.20e-3 | 0.400 J |
| Blade 00's curved sheet, uniform areal density, 212 g | 5.21e-3 | 0.401 J |
| My flat uniform trapezoids, 12 discrete blades, 13.3° | 5.06e-3 | 0.389 J |
| Same at the printed 13.09° | 5.12e-3 | 0.394 J |
| `8_verification.md` §2.1 | 5.42e-3 | 0.417 J |

The review's 5.42e-3 uses ⟨cos φ⟩ = 0.757, a uniform spread over ±72°. Twelve discrete blades with centre
lines out to ±72–73° give ⟨cos φ⟩ = 0.708 (13.3°) or 0.717 (13.09°); putting those into the review's own
formula gives 5.05–5.11e-3. So the model value is **5.1–5.2e-3 kg·m², and 0.39–0.40 J, not 0.42 J**. The
5.42 figure is about 5 % high. None of these is a measurement; the real mass distribution (hollow, infill)
is unknown until T4.

**The "0.42 J per cycle" figure [RUN].** `inertial_work_per_cycle_j` returns `(I·θ₀²·ω², 2·I·θ₀²·ω²)`.
Numerical integration of I·α·ω over one 2 Hz, ±40° cycle with I = 5.42e-3: positive part +0.41715 J,
negative part −0.41715 J, net 2.8e-17 J, integral of the absolute value 0.83430 J. So the code, its
docstring and `8_verification.md` agree. In plain words: the number is the kinetic energy put into the fan
during the two speeding-up quarters of a sinusoidal cycle, assuming none of the energy taken out during the
two slowing-down quarters is recovered or costs anything. Net inertial work per cycle is zero. It is not
metabolic effort, it contains no air resistance, and it is a model output for an assumed stroke.

**V1 assumptions encoded.**
- Stroke is a pure sinusoid; the formula takes one amplitude and one ω, so a faster down stroke cannot be
  expressed (`print_effort.py:203-208`).
- No gravity (the model's own numbers give m·g·d = 0.30 N·m at the wrist, a third to a half of the peak
  inertial torque), no hand or forearm inertia, no direction weights, no aero torque.
- Wrist axis is fixed as +y through (−offset, 0, 0); the 50 mm value comes from the caller
  (`D_HANDLE_M`). An elbow pivot is a larger offset and works with the same function; a different swing
  plane does not.
- Blade starts at the pin (`BLADE_ROOT_RADIUS_M = 0`). The V1.1 22 mm tail is not in the sheet. From the
  build JSONs the tail adds 0.50 cm³ per blade (about 0.6–0.7 g, 7–8 g per fan); its inertia about the
  wrist is about 1e-5 kg·m² (0.2 %), but the grip position it creates changes the wrist offset.
- All blades are placed at the same z; the real fan stacks them 2.5 mm apart. Effect on inertia is under
  1 % [SUSPECT, estimated not computed].
- The fit is to Bambu slicer estimates for PLA Matte, 15 % grid, solid-inside blades of one planform, walls
  1.6–3.0 mm. The fitted base mass sits on its lower bound (0). Outside that range it is an extrapolation.
- `rerank_summary` ranks by `score / effort`. For a negative score, more effort raises the ratio
  (−1/4 > −2/1) [RUN]. The V1 ledger has negative `j_fan` values, so the published Spearman 0.999 includes
  this effect; it is immaterial there because effort varies by 4 %, but the function must not be reused
  with signed scores.

**Verdict: CORRECT-BUT-V1-BOUND.** Reuse `blade_sheet`, `areal_density_kg_m2`, `blade_mass_kg`,
`fit_print_mass_model`, `fan_inertia_wrist_kgm2`, `fan_com_wrist_m` as is (TO can minimise the last two
directly). Replace `inertial_work_per_cycle_j`, `design_effort` and `rerank_summary` when the objective ADR
defines effort. Recalibrate the mass model against weighed parts once a hollow or thin-skin blade is the
design.

### 2.2 `physical/inertia.py`

**Does:** torsional-pendulum reduction, I = κ(T/2π)², with a rod calibration, repeatability (3 %) and
cross-check (10 %) gates. **Caller:** `scripts/spike_0_2_analyze.py`. Spike 0.2 was never run (no
`data/spike_0_2/`).

**Check [RUN].** Rod 0.1 kg × 0.3 m → 7.5e-4 (= mL²/12); κ from it at T = 1.5 s → 0.0131595 (hand value
identical); round trip returns 7.5e-4; five trial periods reproduce numpy's mean, ddof-1 std and the two
percentages.

**V1 assumption.** It needs a torsion wire and a calibrated κ. T4 hangs the fan from its pivot hole and
lets gravity swing it; that is a compound pendulum (I_pivot = m·g·d·T²/4π²) and nothing here computes it.

**Verdict: CORRECT-BUT-V1-BOUND.** Move to `fanopt/v1/`.

### 2.3 `physical/imu.py`

**Does:** loads `t_s, omega_rad_per_s[, theta_rad]`, finds the dominant frequency by FFT, peak |ω|, peak
|θ|, and the rectified work ∫|I·ω·ω̇|dt per cycle; flags departure from 2 Hz / 8.8 rad/s / 40°.
**Callers:** `physical/calibration.py`, `scripts/run_spike_0_3_baseline.py`.

**Synthetic traces [RUN, `/tmp/vet/syn.py`], I = 5.2e-3:**

| Input | f (Hz) | θ_max | W (J) | Expected W | Note |
|---|---|---|---|---|---|
| 2 Hz, 40°, 10 s, 100 Hz | 2.000 | 39.92° | 0.7981 | 0.8004 | correct to 0.3 % |
| 2 Hz, 10.2 s | 1.961 | 39.92° | 0.8135 | 0.8004 | +1.6 % |
| 2 Hz, 3.3 s | 2.121 | — | 0.7492 | 0.8004 | −6.4 % |
| 1.7 Hz, 5 s | **1.800** | 40.0° | 0.5462 | 0.5783 | −5.5 % |
| 1.7 Hz, 20 s | 1.700 | 40.0° | 0.5775 | 0.5783 | fine |
| 2 Hz, gyro noise 0.2 rad/s | 2.000 | — | 0.8169 | 0.8004 | +2 %; ω_max 9.28 vs 8.77 |
| ω supplied in deg/s | 2.000 | — | 2618 | 0.80 | only the sanity flag catches it |
| θ rebuilt from ω, gyro bias 0.02 rad/s | 2.000 | **50.9°** | 0.7977 | 0.8004 | amplitude wrong by 27 % |
| θ rebuilt, bias 0.1 rad/s | 2.000 | **95.1°** | — | — | |
| Stroke centred 15° off zero | 2.000 | **54.9°** | — | — | reports offset + amplitude |
| 0.2 s down, 0.3 s up, ±40° | 2.000 | 40.0° | 0.9012 | 0.9033 | truth: down 0.625 J, up 0.278 J; one number returned |

Findings:
- The work integral is right for any waveform, and robust to realistic noise and timestamp jitter.
- **Frequency resolution is 1/duration** (no interpolation, no zero-crossing estimate). A 5 s clip can only
  report multiples of 0.2 Hz; a 20 s clip 0.05 Hz. T1 needs better than that to compare fans.
- **`theta_max_rad` is max|θ|, not the stroke amplitude.** It is wrong when the stroke is not centred and
  when θ is integrated from a gyro with any bias (a phone gyro always has some). T1 asks for the
  end-to-end swing angle; this field will not give it.
- No per-direction output: no down-half and up-half durations, peak speeds or work.
- `W_cycle` is the rectified integral (= push + brake, 2·I·ω_max²). The "0.42 J" figure is push-only. The
  two headline effort numbers in the repo differ by exactly 2× by definition.
- The loader needs columns named `t_s` and `omega_rad_per_s`. A Phyphox export is `t, gyro_x, gyro_y,
  gyro_z` (per `docs/spike_0_3_protocol.md` appendix B); there is no converter and no axis selection.

**V1 assumptions.** Targets `F_WAVE_TARGET_HZ = 2.0`, `OMEGA_MAX_TARGET = 8.8`, `THETA_MAX_TARGET = 0.6981`
are re-declared here (`imu.py:51-53`, against CLAUDE.md §4.3) and drive `sanity_ok`; one rotation axis
(+y wrist); inertia supplied from a prediction; no gravity or hand.

**Verdict: CORRECT-BUT-V1-BOUND.** Rewrite as a stroke extractor; keep `_cumulative_trapezoid` and the
rectified-power integral.

### 2.4 `physical/anemometer.py`

**Does:** loads nine hand-entered point speeds on a fixed 3 × 3 grid (200 mm pitch, 600 mm plane, 300 mm
from the pivot) and returns ρ·⟨v⟩·A as `J_fan_proxy_N`. **Callers:** `physical/calibration.py`,
`scripts/run_spike_0_3_baseline.py`.

**DEFECT — the quantity is not a force [RUN].** ρ·v·A is kg/s (mass flow). Momentum flux is ρ·v²·A.
Reproduction:

```
>>> from fanopt.physical.anemometer import j_fan_proxy_from_grid
>>> j_fan_proxy_from_grid(1.0), j_fan_proxy_from_grid(2.0)
(0.441, 0.882)        # doubling v doubles "newtons"; momentum flux would be 0.441 → 1.764
```

The field name (`J_fan_proxy_N`), the docstring ("Plane-integrated J_fan_proxy") and
`docs/spike_0_3_protocol.md:31,168` all call it newtons. For a non-uniform grid the two also rank
differently: for my test grid ρ·mean(v²)·A = 0.171 against ρ·mean(v)²·A = 0.115.

Other behaviour [RUN]:
- A NaN reading is accepted and gives `J_fan_proxy_N = nan` with no error.
- Signed readings are averaged as given (alternating ±1 → 0); there is no notion of an unsigned
  instrument. A to-and-fro flow v = 1.26·sin(2π·2t) has net mean 0 and unsigned mean 0.80 m/s (the figure
  in T3); the module cannot tell the two apart and takes no time series.
- Exactly nine points on the locked grid are required. A single fixed meter position (T5–T7) or repeated
  readings at one point are rejected.

**V1 assumptions.** `J_fan` as the wind quantity; plane and grid from the V1 plan; "vane or hotwire"
treated as the same instrument; operator-averaged readings; one run, no repeats.

**Verdict: DEFECT.** Rewrite for the new measurement definition. Until then nothing downstream should be
labelled newtons.

### 2.5 `physical/acoustic.py`

**Does:** SPL, Hann amplitude spectrum, centroid, tonal peaks, level at a "blade-pass" frequency.
**Caller:** `physical/calibration.py` only.

**Check [RUN].** 1 Pa, 1 kHz tone: SPL 90.969 dB (hand value 90.969); spectrum peak 1000 Hz, amplitude
1.0000 with both windows. Tone half a bin off (1000.5 Hz): Hann reads 0.849 (−1.42 dB, the known
scalloping loss), rectangular 0.637. Two tones + noise: 440 Hz at 84.95 dB (expected 84.95), 24 Hz at
70.98 dB (expected 70.97), overall 85.12 dB (expected 85.12).

**DEFECT — false tonal peaks [RUN].** White noise with no tone returns 8 "tonal peaks" (the cap), each
9–10 dB "prominent":

```
>>> r = analyze_acoustic_trace(AcousticTrace(8000, np.random.default_rng(0).normal(0, 0.01, 8000)))
>>> len(r.tonal_peaks)
8
```

Cause: the floor is the median bin and the test is 6 dB above it; noise bins are Rayleigh-distributed and
many exceed that. The existing tests only use clean tones.

**V1 assumptions.** Pressure in pascals needs a calibrated microphone (a phone gives arbitrary units);
"blade-pass frequency = blade_count × f_wave" (24 Hz) is a rotor concept with no clear meaning for a
waved fan [SUSPECT]; the blade-pass level reads the nearest bin only (24.3 Hz probe read 2.6 dB low).

**Verdict: DEFECT** (peak finder). Not needed by the new direction; move to `fanopt/v1/`.

### 2.6 `physical/calibration.py`

**Does:** reduces per-design IMU, anemometer and microphone files and reports Kendall τ between CFD
`J_fan` and the anemometer proxy. **Callers:** `scripts/run_phase6_physical.py`,
`notebooks/physical_results.ipynb`.

**Check [RUN].** `kendall_tau` and `spearman_rho` (from `fanopt.cfd.correlation`) match scipy to all
printed digits, with and without ties. Two designs with proxies 0.40 and 0.41 → `rank_preserved: True`.

**V1 assumptions.** Compares against CFD `J_fan`, which Finding 1 says is not a wind ranking; "rank
preserved" is τ > 0 with no significance test and no repeat measurements (two designs is a coin toss); the
blade-pass probe uses the constant 2 Hz, not the measured frequency (`calibration.py:109`); effort is
`W_cycle` computed with the predicted inertia, so the "measured" effort is the prediction times a measured
ω² integral.

**Verdict: CORRECT-BUT-V1-BOUND.** Move to `fanopt/v1/`.

### 2.7 `physical/click_rig.py`

**Does:** force balance F = I·α/L for a tip click, clearance and force bands, cycle-life bookkeeping.
**Caller:** `scripts/run_spike_0_4.py`. `data/spike_0_4/` holds templates only.

**Check [RUN].** F(5.2e-3) = 2.1185 N = 5.2e-3 × 110 / 0.27; α = 0.6981 × (4π)² = 110.24; band edges,
means, ddof-1 std all match hand values. `analyze_cycle_life` uses `bool(row["fracture"])`, so the string
`"False"` counts as a fracture; the script parses booleans first, so this is latent [RUN].

**V1 assumptions.** α from ±40° at 2 Hz; lever 0.27 m (wrist 50 mm + tip 220 mm); "9 inter-blade pairs"
(a 10-blade fan); a click at the blade tip. The tip click was abandoned, the current hold is a rib detent
at 80 mm radius, and the fan has 12 blades. Whether wrist inertial torque divided by the tip lever is the
right load on an inter-blade lock is [SUSPECT].

**Verdict: CORRECT-BUT-V1-BOUND.** Move to `fanopt/v1/`.

### 2.8 `physical/fab_noise.py`

**Does:** coefficient of variation across three printed copies, 5 % gate on four metrics.
**Caller:** `scripts/run_spike_0_5.py`. Only a template exists in `data/spike_0_5/`.

**Check [RUN].** CV of [10.0, 10.5, 9.8] = 3.5699 % (numpy identical); masses 17.7/17.9/17.5 → 1.130 %.

**V1 assumptions.** "10-blade fan", `j_fan_proxy` as the wind metric, three copies, 5 % gate. CV raises
for mean ≤ 0 [READ], so it cannot summarise a signed quantity such as an A − B difference.

**Verdict: CORRECT-BUT-V1-BOUND.** Reuse `coefficient_of_variation_pct`; the rest is a V1 gate.

### 2.9 `utils/ledger.py`

**Does:** `design_hash` (blake2b of rounded canonical JSON), `LedgerRow`, JSONL append and read, dedupe.
**Callers:** `design_hash` is used across `bo/` and `cfd/`; `LedgerRow`/`append_row` only by
`bo/orchestration.py` (the 2D-era campaign); `read_rows` by `bo/results.py`.

**Checks [RUN, `/tmp/vet/ut.py`].**
- **Real data:** `design_hash(decode(vector).to_dict())` recomputed for all 838 campaign rows: 0 mismatches.
- Round trip of rows with finite, NaN and inf `J_fan`: values and status preserved. The file contains bare
  `NaN` / `Infinity` tokens, which a strict JSON parser rejects.
- Six processes appending 300 rows each on local disk: 1800 intact, unique rows. Not tested on Drive.
- A truncated last line makes `read_rows` raise for the whole file.
- Rows with `schema_version` 1 or none are returned unchanged; nothing checks or migrates the version.

**DEFECTS.**
1. **Hash is not stable across the sign of zero.** `design_hash({'a': -0.0}) != design_hash({'a': 0.0})`,
   and `design_hash({'a': -1e-9}) != design_hash({'a': 0.0})`, because −1e-9 rounds to −0.0 and JSON
   writes "-0.0". The docstring promises that rounding removes such noise. Also `1` and `1.0` hash
   differently. A knob sitting at zero with a negative rounding residue would get a second identity.
2. **`dedupe_by_design_hash` lets a later failed row replace an earlier good one** (later NaN wins), and
   orders by string comparison of timestamps, so `12:00+02:00` beats `11:00+00:00` although it is earlier.
   In the real ledger every retry happened to be NaN first, finite second, so the result is right there
   (805 kept, 750 finite) by luck of ordering.
3. **`append_row` raises `TypeError` when `params` holds a numpy integer** (`design_hash` handles it;
   `to_dict` does not).

**V1 assumptions.** `Tier` is the three CFD fidelities; fields are `J_fan`, CFD hashes, FEA failure codes;
one row per design is the model (dedupe keeps one). A campaign on printed fans with repeated noisy
measurements needs many rows per design and must never dedupe them. The Stage-3 shards in
`data/campaign_trapezoid/` do not use this schema at all (see §3).

**Verdict: DEFECT.** `design_hash` is safe to reuse after normalising −0.0; a physical-measurement ledger
is a new schema.

### 2.10 `utils/drive_io.py`

**Does:** done markers, heartbeats, exclusive-create claims. **Callers:** none in `src/`, `scripts/` or
`notebooks/` (`grep -rn "drive_io" src scripts notebooks` finds only docstring mentions in
`utils/slicing.py` and the egg-info). The Stage-3 campaign has its own markers in
`bo/distributed_campaign.py:259`.

**Check [RUN].** Eight processes racing `try_claim` locally: exactly one wins; release returns True then
False; heartbeat stale logic correct for missing, fresh and old files. `write_done_marker` says "Atomically
write" but uses `Path.write_text` [READ].

**Verdict: RETIRE.**

### 2.11 `utils/slicing.py`

**Does:** round-robin assignment of design hashes to Colab sessions. It is not a slicer wrapper; slicer
weight parsing is `fanopt.geometry.bambu_3mf.sliced_filament_g` (outside this area; numbers cross-checked
in §2.1). **Callers:** tests only.

**Check [RUN].** Write/read round trip equal; pointer round trip; rebalance keeps every unfinished hash
exactly once. Duplicate input hashes are dealt to two sessions.

**Verdict: RETIRE.**

### 2.12 `utils/logging.py`, `utils/colab.py`

Thirteen lines each, `__all__ = []`, no functions, no importers. The docstrings say a "package-level guard"
raises `NotImplementedError`; `utils/__init__.py` is empty, so there is none [RUN]. **Verdict: RETIRE**,
delete.

### 2.13 `utils/compute_probe.py`

**Does:** cantilever formula P·L³/3EI and pass/fail gates for the M3 timing spike.
**Caller:** `scripts/run_spike_0_6.py`.

**Check [RUN].** 5 N, 0.2 m, 2.1 GPa, 4 × 6 mm section → 0.088183 m (hand value identical); 4 % off
passes, NaN `J_fan` fails, 900 s passes and 901 s fails.

**Verdict: CORRECT-BUT-V1-BOUND** (gates are about V1 SU2 timing). Move to `fanopt/v1/`.

## 3. The campaign ledger, `data/campaign_trapezoid/`

[RUN, `/tmp/ledger_chk.py`]

| Claim in README | Found |
|---|---|
| 838 rows | 838 (295 + 243 + 300); every line parses; files end with a newline |
| 805 designs | 805 unique `design_hash` |
| 751 finite `j_fan`, 87 NaN | 751 and 87 |
| 179 sobol, 610 bo, 49 explore | exact |
| 33 codec values per vector, 12 blades | all 838 |

Detail the README does not give:
- 33 designs appear twice. 32 are a failed run followed by a successful retry; one
  (`sobol`, shards 1 and 2) was evaluated twice with an identical `j_fan` of 5.148e12. So **751 finite
  rows are 750 distinct designs**, and **55 designs never produced a value**. `load_campaign_rows` returns
  750.
- Failed rows have NaN in `j_fan`, `mass_kg` and `deflection_m` (bare `NaN` tokens).
- Rows carry no `schema_version` and are not `LedgerRow`s.

README inaccuracies:
1. `mass_kg` is described as "solid blade". Values are 0.349–0.598 kg; it is `estimate_mass_kg`, the
   solid **12-blade assembly** in PETG (`geometry/blade.py:599`).
2. "Read with `load_campaign_rows`" silently drops the 87 failed rows and the duplicate; anyone wanting
   failure locations must read the files directly.

`j_fan` ranges from −8.2e12 to +9.7e12; per the architecture review it is not a wind quantity.

## 4. Tests

| File | Tests | Independent expectation or pin? |
|---|---|---|
| `test_print_effort.py` | 25 | Mostly independent on one-cell sheets (m·r², base at pin, bow keeps volume). No whole-blade analytic case, no comparison with the slicer table or the weighed fan |
| `test_inertia.py` | 18 | Independent (rod formula, round trips) but only for the torsional rig |
| `test_imu_known_waveform.py` | 20 | Independent for clean 2 Hz SHM at whole cycles; nothing else |
| `test_anemometer.py` | 13 | Pins ρ·v·A; does not test units or scaling |
| `test_acoustic.py` | 19 | Independent for clean, bin-aligned tones; no noise-only case |
| `test_calibration.py` | 10 | Pins wiring and τ > 0 |
| `test_click_rig.py` | 29 | Pins constants and band edges |
| `test_fab_noise.py` | 18 | CV independent; the rest pins gates |
| `test_ledger.py` | 29 | Round-trip and hash properties; pins schema 2 and one-row-per-design dedupe |
| `test_drive_io.py` | 19 | Single-process file behaviour |
| `test_slicing.py` | 22 | Independent but for dead code |
| `test_compute_probe.py` | 16 | Formula independent; gates pinned |

**Tests that pin behaviour the new direction changes:**
- `test_imu_known_waveform.py`: `test_sanity_flags_pass_on_clean_locked_trace`,
  `test_sanity_flag_fires_when_amplitude_too_low`, `test_sanity_flag_fires_when_frequency_drifts` pin
  2 Hz / 40° / 8.8 rad/s as "correct"; `test_w_cycle_matches_analytic_2_I_omega_max_squared` pins
  unweighted push + brake as the effort.
- `test_print_effort.py`: `test_push_only_work_is_i_theta_squared_omega_squared`,
  `test_push_and_brake_is_twice_push_only`, `test_design_effort_work_matches_its_inertia` pin the sinusoid
  inertial-only effort; `test_equal_effort_keeps_the_ranking`, `test_effort_can_change_the_best_design` pin
  score ÷ effort ranking.
- `test_anemometer.py`: `test_uniform_flow_gives_rho_v_A`, `test_peak_proxy_separate_from_mean_proxy`,
  `test_scalar_proxy_defaults_match_locked_constants`, `test_load_anemometer_csv_rejects_wrong_grid`,
  `test_load_anemometer_csv_rejects_wrong_count` pin ρ·v·A in "newtons" on the 3 × 3 plane.
- `test_calibration.py`: `test_reduce_acoustic_uses_blade_pass_tone` (blade count × 2 Hz);
  `test_calibrate_rank_preserved_when_measured_tracks_predicted` and
  `test_calibrate_rank_broken_when_measured_inverts_predicted` (rank against CFD `J_fan`).
- `test_click_rig.py`: `test_module_constants_match_h8_h6_locks` (110 rad/s², 0.27 m),
  `test_inertial_force_at_click_uses_h8_lever_arm`, the band and cycle-target constant tests.
- `test_fab_noise.py`: `test_constants_match_spec`, `test_fab_noise_requires_at_least_3_blades`.
- `test_inertia.py`: every test assumes the torsional rig; the 3 % and 10 % gates.
- `test_ledger.py`: `test_schema_version_is_2`, `test_dedupe_keeps_most_recent_per_hash` (one row per
  design).
- `test_compute_probe.py`: `test_gates_locked_at_spec_values`.
- `test_drive_io.py`: `test_claim_reap_age_15_min`, `test_heartbeat_stale_age_15_min`.

**Behaviour with no test:** short or non-integer-cycle IMU traces; gyro bias and off-centre strokes;
asymmetric strokes; wrong gyro units; NaN anemometer readings; unsigned or pulsating flow; noise-only
audio and off-bin tones; negative scores in `rerank_summary`; the mass model against real slicer output
(the fit test recovers a model from its own output); −0.0 and int-versus-float in `design_hash`; later-NaN
and mixed-timezone dedupe; truncated ledger lines; mixed schema versions; concurrent appends; numpy
integers in `LedgerRow.params`; claim races.

Other tests touching this area, not assessed here: `tests/test_scripts/test_calibrate_print_mass.py`,
`test_rerank_v1_effort.py`, `test_run_phase6_physical.py`, `test_run_spike_0_3_baseline.py`.

## 5. What is missing for the evening tests

| Test | Needed | Exists? |
|---|---|---|
| T1 stroke | Frequency to about 0.02 Hz from a 20 s gyro trace (zero crossings or interpolated peak); end-to-end angle that survives gyro bias and an off-centre stroke (per-cycle integration between zero crossings); down-half and up-half durations and peak speeds; a Phyphox CSV reader with axis choice and unit check; a reducer for frame counts from video | No. `imu.py` gives f at 1/duration resolution and a θ_max that fails on bias and offset |
| T2 up versus down | Down ÷ up time ratio per cycle with spread; strength ratio from 3 + 3 pulls with an interval; an effort function with direction weights, gravity (needs stroke plane and m·g·d) and hand inertia | No |
| T3 meter | A written rule for interpreting a reading as net flow or unsigned speed, applied to all later reductions | No; `anemometer.py` has no sign concept |
| T4 pendulum | I_pivot = m·g·d·T²/4π² from period, mass and balance distance; parallel-axis shift to the grip; uncertainty from timing and from d | No; `inertia.py` is torsional |
| T5–T7 runs | Mean, standard deviation, standard error and interval for repeated 20 s readings; paired A − B differences for ABBA blocks; a null-scatter comparison with the store fan; block effects | No; only `coefficient_of_variation_pct` |
| T8 blades | Tip stiffness from drop under a known load | No (arithmetic only) |

**T4 measures a different axis from the one effort uses.** As written, the fan swings "in its own plane",
which is rotation about the pin axis (normal to the fan). Waving rotates the fan about an axis lying in
its plane. For a flat fan these differ: the model gives, for fan 00 at 212 g [RUN, `/tmp/vet/t4.py`],

- about the pin axis (what T4 times): 4.62e-3 kg·m²;
- about the in-plane flap axis through the pin: 2.65–2.69e-3 kg·m² (57–58 % of the above);
- balance point 95–97 mm from the pin; predicted T4 time 9.5–9.6 s for 10 swings;
- flap axis moved 50 mm to the wrist: 5.20–5.26e-3 kg·m².

So T4 checks the model's mass distribution along the blade (through I about the pin and the balance point),
and the flap-axis inertia then follows from the model's 0.57–0.58 ratio, or from a second pendulum timing
with the fan hung so it swings about the handle-perpendicular in-plane axis (air drag will be larger that
way). The reduction code should state which it does.

## 6. Not verified

- The real printed fan's mass distribution and inertia. Every inertia here is a model value scaled to
  212 g. The print STLs are in the print-bed frame, so I did not compute a solid-body inertia from them.
- `fanopt.geometry.bambu_3mf.sliced_filament_g` itself (outside this area); only its stored numbers were
  cross-checked against the gcode header.
- Ledger appends, claims and heartbeats on Google Drive's file system; local-disk results do not transfer.
- The Phyphox export format and gyro units, taken from the protocol text, not from a file.
- `acoustic.py` on a real recording; whether "blade-pass tone" means anything for a waved fan.
- Whether `click_rig`'s force-balance model is the right physics for an inter-blade lock.
- The z-stacking effect on inertia (estimated under 1 %, not computed).
- Test files were assessed from their test names and the bodies of the tests listed in §4, not read line
  by line in full.
