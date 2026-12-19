# spikes/

Throwaway experiments that produce the evidence a decision needs. The rules are in `CLAUDE.md` §7.5.

- One folder per spike: `spikes/<yyyy-mm>-<slug>/`, with a short `README.md` giving the question, the
  prediction written before running, how to run it, and the result.
- A spike needs no ADR and is exempt from the layout, coverage and notebook rules.
- A spike never edits `src/`, `scripts/`, `configs/` or `tests/`. It may copy what it needs into its own
  folder and change the copy.
- Nothing in `src/`, `scripts/` or `tests/` imports from `spikes/`.
- The result is recorded in a phase log under `docs/phase_logs/`.
- Promoting a result into `src/` needs an accepted ADR, and any test change follows `CLAUDE.md` §5.4.
