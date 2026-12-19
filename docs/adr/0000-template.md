# ADR-NNNN — Title

**Status:** Proposed (YYYY-MM-DD)
**Supersedes:** none | ADR-NNNN (in full | in part: which part)
**Related:** other ADRs, rows of `docs/direction.md`, phase logs, research reports

<!--
Statuses: Proposed, Accepted, Rejected, Superseded, Retired.
- Proposed: a draft. It may be edited freely until the operator accepts or rejects it.
- Accepted: only the operator accepts, by saying so in words. The status line records the date and
  quotes the words, e.g. 'Accepted by the operator on YYYY-MM-DD ("<the words>")'. Merging a pull request
  is not acceptance. From then on the body is frozen; the only line that changes is Status, which is
  pointed forward when a later ADR supersedes this one, e.g. "Superseded by ADR-NNNN (YYYY-MM-DD)" or
  "Accepted ...; superseded in part by ADR-NNNN: <which part>".
- Rejected: kept for the record, body frozen.
- Superseded: replaced by a named later ADR on the same subject.
- Retired: was accepted and carried out, and what it governed has been taken off main without a
  replacement decision yet. Pointed forward if a replacement is later accepted.
Rejected, superseded and retired ADR files live in docs/adr/retired/.
A change of mind is a new ADR that supersedes this one, never an edit.
No code may depend on a decision until its ADR is Accepted. Spikes are the exception (see CLAUDE.md §7.5).
If the ADR marks rows as Working assumption, Pending or Open, no code or document depends on those rows
as if they were decided, even after the ADR is accepted.
A companion file (for example a lists file) is an execution record, not part of the frozen decision, and
says so at its top.
-->

## Context

What forces the decision: the problem, the constraints, what is known and what is not.

## Decision

What is decided, stated so that code and tests can be checked against it.

## Evidence

For each claim the decision rests on, say which kind it is and where it is recorded:

- **Measurement** — a physical test (phase log, date, conditions, number of runs).
- **Simulation** — which runs, and what the simulation has been checked against.
- **Argument** — reasoning or literature only.

For anything resting on argument alone, name the test that would confirm or refute it.

## Alternatives considered

Each alternative and why it was not chosen.

## Consequences

What changes in code, tests, documents and print files. List every existing test whose pinned
behaviour changes and what each one stops protecting (CLAUDE.md §5.4).

## Open

What is still undecided or provisional, and what settles it.
