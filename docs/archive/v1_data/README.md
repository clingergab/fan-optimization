# WITHDRAWN — V1 result files that recorded a pass and should not have

Moved here from `data/` on 2026-12-18 under [ADR-0013](../../adr/0013-v1-retirement.md) (decisions 11 and
21). Each of these files says a check of the V1 simulation **passed**. None of those passes stands. They
are kept so the record shows what was recorded, not as evidence of anything.

**Do not cite any file here as a result.** The V1 simulation is not trusted as wind data
([`../../direction.md`](../../direction.md) section 5; ADR-0014 row E1; review Finding 1 in
[`../../research/architecture_review_2026-12-18/README.md`](../../research/architecture_review_2026-12-18/README.md)).

The files are unchanged. Paths inside them (`docs/report-final.md`, `data/spike_0_6c/PASS`, `configs/su2/…`)
are as written at the time.

## `spike_0_6d/` — the added-mass check

The spike ran a flat plate pitching at two frequencies and compared the force it needs with the textbook
value (the "closed form"). `results.json` records, in its own field names:

| Field | Recorded value | Meaning |
|---|---|---|
| `closed_form_ia_nondim` | 0.0902 | The textbook value |
| `recovered_ia_nondim_f1` | 1.01e11 | What the simulation gave |
| `closed_form_factor_f1` | 1,111,220,505,635 (about 1.1e12) | Simulation ÷ textbook |
| `closed_form_factor_tol` | 2.0 | The allowed factor |
| `closed_form_advisory_ok` | `false` | The comparison failed |
| `freq_consistency_passed` | `true` | The two frequencies agreed with each other to 2.5 % |
| `overall_passed` | `true` | The spike was recorded as a pass |

So the simulation was wrong against the textbook by a factor of about a million million, the failure was
recorded as "advisory", and the overall result was a pass, because only the agreement between the two
frequencies counted (`gate_note` in the same file). Two runs that are wrong in the same way agree with
each other. The empty `PASS` and `sub_2.PASS` files were the markers that allowed the V1 campaign to start.

**Why withdrawn:** a check against a known answer failed by twelve orders of magnitude and was not allowed
to fail the spike.

## `spike_0_6c/` — the solver-settings check

`results.json` records `overall_passed: true` on the strength of one sub-check: the simulation's settings
file was read without error, contained `mach_value: 1e-09` and `ref_dimensionalization:
FREESTREAM_PRESS_EQ_ONE`, and the run completed 1,000 time steps. The second sub-check, a comparison
against a published pitching-wing case, was deferred and never run (`v1_scope_note` in the same file).

**Why withdrawn:** the check confirmed that two settings were present. Those two settings are the ones the
review found give the simulated fluid a wrong reference state (review Finding 1). It never checked that
the answers were right.

## `phase3_sweep/` — the 2D steady-against-unsteady comparison

`correlation.json` records `"passed": true` (`r2` 0.9638, `kendall_tau` 0.7333, six designs, threshold
0.4). The `unsteady_rms` values it compares are between 4.0e13 and 1.8e14, the same unphysical scale as
the 0.6d result above.

**Why withdrawn:** it is a recorded pass of the same simulation, for a 2D-slice score that the project had
already discarded (ADR-0004, now retired), and it was produced by a correlation routine that ADR-0013
decision 4 removes because a proxy that ranks designs in the *opposite* order also passes it.

## Where the rest is

Only the small result files were ever tracked in git. The code that wrote them is at the tag `v1-final`.
The protocols and logs for these spikes are in [`../`](../README.md) (`spike_0_6c_protocol.md`,
`spike_0_6d_protocol.md`, `phase_logs/spike_0_6c.md`, `phase_logs/spike_0_6d.md`).
