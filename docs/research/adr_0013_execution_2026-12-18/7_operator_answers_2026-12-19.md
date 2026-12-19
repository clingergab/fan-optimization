# Operator's answers to the secondary review — 2026-12-19

The secondary review (`4_review_code_execution.md`, `5_review_docs_execution.md`,
`6_review_adrs_and_direction.md`) found that the direction documents overstated the operator in places.
Claude put seven questions to the operator. This file records the questions as asked and the answers
verbatim (spelling is the operator's), so that the corrections can cite a written source.

## Opening remarks

On the rule that "accepted" must mean the operator said so in words, and on the overall aim:

> agreed on the broad rule - the main thing we want is more in line with a clean state we create now, that
> still lets us build as we decide moving forward. i think we can treat it as starting from scratch but
> with some preexisting items...

On what comes before building anything new:

> on the new test findings: i feel like before we start building again we should get back to our testing
> requirements on our old code that we keep such as 80+% covarage, and ensuring that code logic passes our
> tests rather than bending tests to pass code...

## Question 1 — "wind forward"

Asked: which did you mean — (a) air travelling along the fan's length and leaving past the tip; (b) air
going toward whatever the fan is aimed at, whichever part of the fan sends it; (c) leave it open until
the stroke video.

> forward should be pretty clear - forward is the direction from base or a blade to its tip. when open, if
> im aiming the fan towards my face then forward is the direction from my hand to my face... forwards is
> towards my face, away from the base...  not sure if this needs more clearing...

## Question 2 — the swing rig

Asked: build it before the first batch of printed fans, or decide after the evening tests show how
repeatable hand measurements can be? (Claude's recommendation: decide after.)

> how much work is building the rig? my feeling is the rig is not a high priority and can come later.

(The measurement report's estimate: about 75–100 USD of parts and two weekends.)

## Question 3 — which items are firm

Asked which of five items are firm and which are working assumptions: a weight cap of 300 g; effort
weighted by direction, with gravity included; a co-printed flexible part counts as printed; optimization
starts on printed fans, then moves to the simulator once it matches measurements; integrity includes
staying stiff enough to keep the seams closed.

> firm:
> - lets start with a total cap (sum of blades) of 300g. i think more will hinder longer usage... and the
>   large fan from the store was around 250 or less from what i can recall...
> - Integrity includes staying stiff enough to keep the seams closed - this also inlines with both
>   preventing gaps and maximizing wind (since flex reduces wind as far as i understand)
>
> for the rest of the items i reffer to your judgment (also not sure what 'Effort weighted by direction'
> means) so go with whatever you suggest is inline with what we are aiming for...

Notes for whoever uses this:
- The large store fan was weighed at 126.4 g (`docs/phase_logs/v2_w0_ground_truth.md`), not about 250 g.
- The other three items are delegated to Claude's judgement. They are therefore **working assumptions
  chosen by Claude under delegation**, not operator decisions, and each names the test that confirms it.
- "Effort weighted by direction" has to be explained in plain words wherever it appears: pulling the fan
  down is easier for a person than pushing it up, so a newton-metre of effort on the up stroke should
  count for more than one on the down stroke.

## Question 4 — the V1.1 comfort-test fan

Asked: is it printed and tested without the glued strip? (Claude's recommendation: without, and retire
that part of ADR-0010.)

> not done. not even printed yet. is there any point in printing the v1.1 with the patching, given the
> failures we discovered? or just move forward with our new vision?

This is a question back to Claude, not a decision.

## Question 5 — the five deleted optimizer tests

Asked: accept the deletion, with new known-answer tests required when that module is fixed?

> go with your recommendation

## Question 6 — ADR-0013's amendments

Asked: do you accept the version with the sweep additions (two scripts kept, the extra deletions, the
frozen-module group, the retired status)?

> accept the revision

## Question 7 — three standing rules

Asked: three standing rules of yours exist only in Claude's notes — no through-holes in the blade
surface; blades may touch with no gap; the blade's hollow is never filled in. Should they be recorded in
the direction document?

> yes, with the exception that the hollow is not filled in unless filling it improves our goal and main
> objectives...

## Earlier statements the review found missing from ADR-0014's appendix

Quoted from `6_review_adrs_and_direction.md`, which took them from the conversation transcript:

- On the rig (2026-12-18, in the message quoted as Q8): "altough im not sure about this: it doesnt
  actually mimmic or test my own effort over time, and not sure the effor to build this is worth its
  findings... you can weigh in..."
- On the old token and old print builds (2026-12-18): "not worried about the old print_ready builds. and
  if we need a new token we can create one, the old one will expire..."
- On ADR-0013 as first drafted (2026-12-18): "yep im ok with both ADRs, then i would want a secondary
  review and comparisons of the ADRs and the execution..."
- The sentence "the simulator is the main line if it passes validation" in ADR-0014's Q8 is NOT the
  operator's; it is text from another Claude session that the operator pasted for comment. The operator's
  own words in that message are the ones beginning "i would take this even further".
