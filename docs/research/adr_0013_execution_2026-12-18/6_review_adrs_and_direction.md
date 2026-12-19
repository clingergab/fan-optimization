# Review 6 — the ADRs and the direction documents themselves

Date: 2026-12-18 (local). Branch reviewed: `adr-0013/step2` at `10bc86c`. Read-only review; nothing was
edited apart from adding this file.

**Scope.** Not the execution (two other reviewers have that). This review asks whether the governing
documents are faithful to what the operator said, agree with each other, are complete, and can serve as
"the thing reviews are compared against".

**Sources used.**

- The documents listed in the brief, read in full on this branch.
- The session transcript (JSONL). I could read it. I extracted only the operator's own typed messages
  (records of type `user` with typed text, plus one mid-turn queued message), and, where needed to see
  what a "yes" was answering, the assistant's message immediately before it. All times below are local
  (PST); the transcript stores UTC.
- `git log --follow -p` on the two ADR files and the lists file.
- `pytest --collect-only -q` on this branch (315 tests collected in this environment).

**How to read the verdicts.** "Operator" below is the project owner. Quotes of the operator are verbatim
from the transcript, spelling included. Where I say a row "hardens" a statement, I mean the document
states as a rule what the operator said with a hedge, as a question, or not at all.

---

## 0. Summary

The set is a large improvement on what it replaces: one overview, one baseline ADR with a verbatim
appendix, an explicit Decided / Pending / Open split, and a clause that the quote wins over the paraphrase.
Most quotes in the appendix are accurate to the character.

It is **not yet fit** to be the fixed reference for reviews, for five reasons, in priority order:

1. **Row E4 and appendix Q8 misstate the operator on the swing rig.** The operator expressed doubt; the
   ADR records agreement.
2. **Row B2 ("wind forward" = air moving along the fan from base to tip) is one unconfirmed reading of a
   hedged sentence.** The assistant itself asked the operator to confirm the reading and got no answer.
   B8, B6, `direction.md` §5 and the evening-test protocol then build on that reading, including where
   the meter is placed.
3. **"Accepted (operator)" on ADR-0014 is inferred** from a merge of a pull request titled "proposed" and
   from "the rest is good i think...", said before the corrections were written. The assistant asked the
   operator to confirm that inference; the reply did not address it. The acceptance of ADR-0013's
   *amendments* is also inferred.
4. **Three ADRs that are "Accepted, in force" (0009, 0010, 0012) contradict ADR-0014 rows A1, D1, D3 and
   E1,** and the contradiction is resolved by a note in the index, not in any status line, which is the
   mechanism `CLAUDE.md` §7.2 forbids. ADR-0014 says "Supersedes: none".
5. **`CLAUDE.md` §1.1 states the objective as a ratio** ("per unit of effort") while ADR-0014 B5 says how
   wind and effort are combined is Open; and it drops the store-bought-fan condition from the tier rule.

Beyond those: a run of rows mark as "Decided" things the operator hedged or asked as a question (A4, B3,
C1, C2, D5, E2, E3, F8); ADR-0014's Evidence section claims every Decided row rests on an appendix
statement, which is false for seven rows; there is no roadmap in force, and the stand-in roadmap disagrees
with E4; and coupon C3 and the architecture ADR each wait on the other.

---

## 1. Fidelity to the operator

Legend for the finding type: (a) decided from a musing or a question; (b) hedge hardened; (c) content the
operator never said; (d) a condition dropped; (e) rests on "did not object".

### 1.1 Section A — the product

| Row | Document text | Operator's words | Verdict |
|---|---|---|---|
| A1 | "Preference order: single-material print plus the pivot pin; then a multi-material print (rigid plus flexible), nothing glued; then non-printed parts, **when printed tests have shown** the first two cannot give a fan that folds and opens without gaps, or cannot reach A7" | Q1: "if we find that there is no way around it; if there is no way to 3d build a desing that can fold and open with no gaps ... then thats fine". Q19: "...as i said ... **or we do the research**..." | Same core, **more** in three places. (c) The three-tier ladder is the review's, not the operator's; the operator only answered "yes" to whether a flexible lip counts. (b) "if we find" became "when printed tests have shown"; the operator's own alternative, "or we do the research", is dropped (d). (c) "plus the pivot pin": the operator said "build this entire thing with 3d printing"; nobody asked whether the pin may be a non-printed part. |
| A1, last sentence | "The findings so far suggest printing alone should be enough" | Q19: "i think from your current findings that it should be possible" | (b) "i think ... possible" became "should be enough", in a Decided row. The review itself puts the odds at "Tier 1 on strict criteria 35 %; ... either tier about 70 %" (Finding 3). |
| A2 | Source column: "Q8, Q11" | "Comfort and the fold should be taken into acount to set limits" is Q7 answer 5 | **Wrong citation.** Q8 is about the simulator. Content is faithful. |
| A3 | "the pivot sits above a tail that rests in the palm" [Q11] | Q11: "i think moving the pin and reprinting makes more sense" | The quote is cut from "i dont agree with the cardboard tail - it will be frail and useless, i think moving the pin and reprinting makes more sense": the operator was rejecting a cardboard mock-up, not choosing between a tail and a moved pin. The quote does not support the row; ADR-0009 and the operator's "for tail length i say we go somewhere between like 22mm" (pasted into the 2026-12-18 conversation) do. Pending is the right state. |
| A4 | "Total weight is a cap, not a goal. The cap is 300 g until an ADR changes it" — Decided | Q3: "(with **maybe** a cap on total weight)". Q10 (November): "we know and want the blades to be **thinner** and bellow 300g" | (b) "maybe a cap" became "is a cap"; "not a goal" is the assistant's gloss. Q10 is a statement about wanting V1 blades thinner and lighter, made three weeks before the new direction; it is the only source of the number 300. The operator has not been asked whether 300 g is the cap for the new fan. |
| A5 | "must not compromise the optimized fan"; source "`V2_plan.md` §0" | — | **Wrong citation, and a superseded source.** `V2_plan.md` §0 says only "Out (later): lights in the blades (V2.5 ...)". The "must not compromise" wording is in `V2_backlog.md` line 629. Both files carry a banner saying "Do not plan or build from it". No operator quote is in the appendix. |
| A6 | "two nozzle positions, about 330 × 320 × 325 mm" — Fact | Q4: "which **i think** has 2 nozzles" | The build volume is not from the operator and has no cited source. Harmless, but "Fact" needs one. |
| A7 | "The fan **must** be at least as good as a store-bought fan" — Decided | Q19: "...we cannot build an optimized plan (it **should** at least be as good as a store bought fan)..." | Mostly faithful. In the operator's sentence this is a parenthesis defining "optimized" for the purpose of the printed-only test; the documents lift it to a standalone requirement and "The benchmark" (`direction.md` §2). Reasonable, slightly more than said. |

### 1.2 Section B — the objective

| Row | Document text | Operator's words | Verdict |
|---|---|---|---|
| B1 | "Maximize wind and minimize swing effort over continuous up-and-down swinging for some time, not one stroke only" | Q2, same | Faithful. |
| **B2** | "The wind that matters is **wind forward**: air moving in the direction from the fan's base to its tip." — Decided | Q20: "wind that matters is wing that goes in the direction of base to tip... not 'everything leaving the fan'... **the main point is something more along the lines of** 'wind forward'..." | **(b) and (e). See 1.2.1.** |
| B3 | "Effort is taken over the same cycles, **is** weighted by direction, and includes gravity. The stroke may be faster down than up" — Decided | Q7.1: "**i guess** effort **can be** weighted by direction and includes gravity, and the stroke is allowed to be faster down than up" | (b) "i guess ... can be" became "is". The sentence the operator wrote repeats, almost word for word, the assistant's proposal made 24 minutes earlier ("Effort: counted over both strokes, weighted by direction, with gravity included. Stroke: allowed to be faster down than up"). It is an "i guess" to the assistant's own draft. |
| B3 in `direction.md` §5 | "Effort is **half the objective**, direction-weighted, with gravity" | — | (c) "Half" is nowhere in the operator's words and pre-judges B5, which is Open. |
| B4 | "The optimizer decides whether a cup or any other shape is worth it. Designs that are counter-intuitive are welcome if they are physically verified" | Q7.1, Q6: "...might be completely counter intuitive to humans, but/yet physicaly verified or whatever..." | Faithful. Q6's ellipsis hides "but your asymmetric gain is noted...", which is not a qualification. |
| B5 | Open: "a ratio, a Pareto front, or wind at fixed effort" | Q7.1: "divided(or such)" | Correctly Open. The three options are the assistant's list, not the operator's. |
| B6 | "how far **ahead of the tip**, and over how large a zone" — Open (stroke video, tuft survey) | — | The Open row already assumes B2's reading (the zone is ahead of the tip). **No tuft survey exists in any spike README.** |
| B7 | Open | Q5 | Faithful. |
| B8 | "The V1 score is not the objective: it was ... measured across the blade's face (**not forward**) ..." — Decided; source "B1, B2" | — | Not an operator decision but a statement of fact about V1 code, sourced to two other rows of the same table. Its evidence is the review's Finding 2. "Not forward" depends entirely on B2's reading. |

#### 1.2.1 B2 in detail

What happened, from the transcript:

1. 23:30 — the operator, correcting the draft: the Q20 sentence above, ending "something more along the
   lines of 'wind forward'...".
2. 23:31 — the assistant: "**This one is a real change, and I want to check I've read you correctly.** I've
   written it as wind forward: air moving in the direction from the fan's base to its tip ... That is, the
   useful air leaves ahead of the tip, along the length of the fan, not out from its flat faces. If that
   reading is right, two consequences follow ... V1 measured the wrong direction ... The meter belongs
   ahead of the tip."
3. The operator's remaining messages that night are about pull-request merges. **The reading was never
   confirmed.**

The document's reading is a reasonable one, but it is not the only one, and the operator's sentence is
hedged twice ("something more along the lines of"). Other readings a careful person could take:

- **"Forward" as a side, not an axis.** Base-to-tip tells you which way is the front (the way the fan is
  pointed, at whoever is being fanned) as opposed to back toward the holder, or scattered in all
  directions. On this reading air that leaves the faces obliquely toward the front counts; the document's
  "not out from its flat faces" (assistant, 23:31) and B8's "across the blade's face (not forward)" would
  be wrong.
- **Which base-to-tip line.** The fan swings through about 80°. The instantaneous base-to-tip direction
  sweeps with it. The row does not say whether "forward" follows the blade or is fixed (for example the
  line at mid-stroke, or the holder's forearm). The evening-test README silently picks "the line from base
  to tip at the middle of the swing".
- **Net against to-and-fro.** The operator was rejecting the draft's phrase "everything leaving the fan".
  The point may be net delivered wind in a useful direction against air merely stirred, which is the
  distinction T3 is designed to test.
- **It depends on how the fan is held, which is unmeasured.** The review's Finding 4 says the stroke plane
  "has never been recorded", and evening test T1 exists to find "whether your face is in front of the flat
  or beyond the tip". If the video shows the person being fanned is in front of the flat, a strict
  base-to-tip axis counts wind that reaches nobody.

What the documents then commit to on the strength of this reading:

| Where | Text | Problem |
|---|---|---|
| ADR-0014 B8; `direction.md` §2 and §5 | "measured across the blade's face (not forward)"; "Wind = net push across the blade's face ... → Wind forward, base to tip" | States as decided that the face-normal direction is not the wind direction. For a blade pitching about its pin, face-normal is always at right angles to base-to-tip, so this makes the whole V1 force direction irrelevant on one unconfirmed sentence. |
| `spikes/2026-12-evening-facts/README.md` | "So in every wind test below the meter sits **ahead of the tip, on the line from base to tip at the middle of the swing, facing the fan**" and cites "`docs/direction.md` §2" | `direction.md` §2 says only that how far ahead and how large a zone is **open** (B6). The spike fixes an instrument position the direction does not contain. It does add an optional repeat "facing the flat of the fan", which is the right hedge, but as an option "if time allows". |
| ADR-0014 B6 | "how far ahead of the tip" | The Open question is framed inside the unconfirmed reading. |

**Required:** put the reading to the operator in one plain question with a sketch (out past the tip
only / anything toward the front / fixed line or moving with the blade), and until answered mark B2's
second clause Pending or Open. The first clause that is safe to call Decided is the operator's negative:
*not* "everything leaving the fan", and *not* necessarily at the holder's face.

### 1.3 Section C — structure (TO)

| Row | Document text | Operator's words | Verdict |
|---|---|---|---|
| C intro | "'TO' is the operator's term and is used here in its broad sense ... the project's TO step does all three. [Q21]" | Q21: "'structure optimization' is synonimous with TO (topology optimization)? **is there a difference?**" | (a) Q21 is a question. The broad-sense definition is the assistant's answer to it; the operator has not replied. Citing Q21 as the source of the definition presents the answer as the operator's. |
| C1 | "TO minimizes swing inertia and the weight held, under the weight cap" — Decided | Q7.3: "**i think yes - i think** the structure step should minimize ..." (and Q2: "TO for minimal mass/weight") | (b) mild. The answer restates the assistant's question 3 almost verbatim. Acceptable as Decided if the hedge is kept in view; note it replaces the operator's own earlier "minimal mass/weight". |
| C2 | "**wall count, infill pattern** and infill density are its variables" — Decided | Q9: "an example of what **i was hoping** TO in an ML model would actually do properly (like finding how/where/amount of infill is needed ...)" | (c) "Wall count" and "infill pattern" come from the assistant's reply ("the new structure step should treat wall count, infill pattern and infill density as things it chooses"), to which the operator did not respond. (b) "was hoping ... like" became "decides". |
| C3 | "Decided (proposed by Claude, **agreed** 2026-12-18)" | Q12, as disclosed | (e) Honest disclosure, wrong label. The operator's next message after the proposal began "ok before we start all of this" and was about repository structure. "im good with your proposes and suggestions" came 2.5 hours later, answering a different message (the proposal to write `direction.md`, which did list this item as one of the things "only in this chat"). The assistant's own pull-request note says "my proposal that you agreed to **in general terms**". Suggest "Pending the operator's explicit yes" or "Decided by non-objection" in so many words. |
| C4 | Open | — | Fine. |

### 1.4 Section D — architecture

| Row | Document text | Operator's words | Verdict |
|---|---|---|---|
| D1 | Pending (print coupons) | Q13: "agree with you" to writing it as pending | Faithful. Source label "Q13 (answer 2)" is confusing: Q13 *is* answer 2. |
| D2 | Fallback order: "a designed twist (single material); a co-printed flexible lip; co-printed flexible hinges or webs; a glued film strip last" — Pending | — | (c) Entirely the review's ladder. Pending is the right state, but the source column "A1" hides that the operator never saw this order as a question. Also unclear to a reader: D1 says the seal is "a printed feature" and D2 lists "a designed twist" as the *first fallback*; in the review the twist is the first-choice seal, not a fallback. What D1's seal is, if not the twist, is nowhere stated. |
| D3 | "The glued film strip of ADR-0010 is on hold for the fan itself. Paper or film strips remain acceptable as a test tool" — Decided; source "A1" | Not in the appendix | The real source is text from another assistant session that the operator pasted with "i thik this is all good": "The new rule ... puts the ADR-0010 film strip on hold for the fan. Using paper strips as a test tool is still fine." That is acceptance of a pasted paragraph, not a derivation from A1. It should be quoted in the appendix. See 3.2 for the conflict with ADR-0010. |
| D4 | Open | Q7.5 | Faithful. |
| D5 | "Decided: yes, as the second tier; **test it first**" | Q7.2: "yes - **maybe we should test this first?**" | (a) The second half is a question. "As the second tier" is added (c). |

### 1.5 Section E — simulation, optimization, ML

| Row | Document text | Operator's words | Verdict |
|---|---|---|---|
| E1 | Decided; source "review Finding 1, ADR-0013" | (pasted, earlier session) "my gut fealling is that our findings in V1 optimization is that it might be no where near our final ML optimization" | No operator statement is cited. The basis is the operator's acceptance of ADR-0013 and of rejecting ADR-0011. Fine in substance; cite it. |
| E2 | "The ML-driven version **is the real objective**" — Decided | Q8: "**ideally** the ML would use AO+TO in tandum ..." | (b) "ideally" became "is the real objective". The phrase "the real objective" is the review's paraphrase ("The ML-optimized version is the real objective"), not a quote. |
| E3 | "Both routes are used ... The simulator is the main line if it passes" — Decided | Q7.4: "**maybe both?** start on printed fans with the rig, then switch to the simulator once it reproduces measured differences. **what do you think?**" | (a) A question to the assistant. The assistant answered "both, in that order, is what I'd do"; the operator did not come back to it. "The simulator is the main line if it passes validation" is not the operator's sentence: it is from a block the operator pasted from another session with "also consider and see if you agree with this pushback". The operator did extend that point ("i would take this even further ..."), which is fair evidence of agreement with point 3 only. |
| **E4** | "The swing rig is built before the first batch of printed fans, after the evening tests set its stroke." — **Decided**, source Q8 | "Build the swing rig early, not as a fallback ..." is the pasted pushback. The operator's own words directly under it: "**altough im not sure about this: it doesnt actually mimmic or test my own effort over time, and not sure the effor to build this is worth its findings... you can weigh in...**" | **Misstatement. See 1.5.1.** |
| E5 | Decided; source "`CLAUDE.md` §7.4" | Q7.4: "switch to the simulator once it reproduces measured differences" | Substance is supported by Q7.4. The cited source is a rule the assistant wrote, which is circular. |
| E6 | Open | — | Fine. |

#### 1.5.1 E4 and appendix Q8

Appendix Q8 reads: "**agreeing that the rig is built early**, that the solver test runs alongside, and
that 'the simulator is the main line if it passes validation', then: 'i would take this even further
...'".

The operator's message (20:33) has three parts: five numbered answers; then "also consider and see if you
agree with this pushback:" followed by three numbered points that are another session's text; and the
operator's own comments attached to points 1 and 3. On point 1 (the rig) the operator's comment is doubt,
quoted above. The assistant then argued for the rig ("agree on timing, but it won't measure what the
pushback says ... about 75–100 USD and two weekends"). The operator's next message opens "ok before we
start all of this:" and moves to repository structure. The rig is not mentioned by the operator again.

So:

- Q8 attributes agreement where the transcript shows doubt and a request for the assistant's opinion.
- Q8 puts "the simulator is the main line if it passes validation" in quotation marks in an appendix
  headed "the operator's statements, verbatim". The operator pasted that sentence; they did not write it.
- E4 is at most "proposed by Claude, not objected to", the same footing as C3, and unlike C3 it is not
  disclosed.
- The operator's objection is substantive and still unanswered in the documents: a motor rig does not
  measure the operator's effort. The review's own answer (effort is a calculation from pendulum timing and
  the recorded stroke; the rig is for repeatable wind) is recorded only in chat.
- The doubt quote is **absent from the appendix**.

### 1.6 Section F — how the work is done

| Row | Document text | Operator's words | Verdict |
|---|---|---|---|
| F1 | "archived or removed" | Q14: "i lean towards option one **but deffer to your suggestion**..." | Faithful. The appendix's ellipsis after "i lean towards option one" hides "but deffer to your suggestion", which is a qualifying phrase. |
| F2 | Five statuses; "accepted by the operator before code depends on them" | Q15 (three statuses: "proposed, accepted, superseded"); Q17 is a question | Q15 and the operator's message say "something maybe like" and "feel free ... push back". "Rejected" and "retired" were added by the assistant and the operator merged them. Fine; say so. |
| F3 | "the four points now in `CLAUDE.md` §5.4" | Four pasted points | `CLAUDE.md` §5.4 has **seven** points. Point 3 has an added sentence ("'Shown otherwise' is the operator's call, not Claude's"). Points 5 and 6 are the assistant's; point 7 came from pasted text the operator agreed with. The appendix should not imply §5.4 is the operator's text. |
| F4 | Vetting | Q16 | Faithful. |
| F5, F6 | Source: `CLAUDE.md` §7.5, §7.4 only | None cited | (c)/(e) No operator statement. F6 comes from the review's "Rules to stop another pivot", which the operator never ruled on item by item. Spikes came from pasted text the operator agreed with ("i think i agree with this"). |
| F6, as written | "No plan or decision changes without a new measurement" | — | Taken literally this binds the operator too. ADR-0014 itself changes the wind definition (B2) on a statement, with no measurement, and its Evidence section says so ("Argument (the operator's decisions)"). The rule needs "except by the operator's decision" or it is already broken by the baseline. |
| F7 | CI | Q14: "im ok with adding test runs on github, CI and so..." | Faithful. |
| F8 | "One overall document ... plus ADRs" — Decided | Q18: "**maybe both?** a single general file plus ADRs?" | (a) mild: a question, though the operator then read and corrected the result, which is confirmation by conduct. |

### 1.7 The appendix headings and framing

- **"Q7 ..., answers to five questions"** — accurate.
- **Q8 heading and prose** — spin; see 1.5.1.
- **Q12** — not a quote of the operator at all; it is a description of non-objection. It is honest about
  that, but it sits in a list introduced as "the operator's statements, verbatim".
- **Q13, Q21** — the operative content is the assistant's (the proposal; the answer). Fine as records of
  an exchange; not "statements of the operator".
- **Q19 heading, "on how strict 'entirely printed' is"** — fair.
- **The Evidence section:** "**every Decided row rests on a dated statement in the appendix**". Not true
  of A5, B8, D3, E1, E5, F5 and F6, whose source column names a document or another row, and not true in
  substance of C3 and E4.
- **`CLAUDE.md` §1.1 is headed "Vision (operator, 2026-12-18)"** and contains the three-tier ladder, "FDM",
  "per unit of effort" and "surrogates and GPUs", none of which are the operator's words that day.

---

## 2. Verbatim check of Q1–Q21

Checked against the transcript character by character where the message exists.

| Quote | Result |
|---|---|
| Q1, Q2, Q3, Q4, Q5 | Exact. |
| Q6 | Exact; the "..." between "right?" and "and this is" replaces "but your asymmetric gain is noted...". Harmless. |
| Q7.1–Q7.5 | Exact. |
| **Q8** | The quoted "the simulator is the main line if it passes validation" is in the operator's message but is **pasted text from another session**, not the operator's sentence. "Agreeing that the rig is built early" is **contradicted** by the operator's own words in the same message. The final quote ("i would take this even further ...") is exact. |
| Q9 | Exact. Begins mid-sentence; the omitted start ("the mass model reads 241 g for fan 00 against the 212 g since the V1 optimizer had a filled interior, and the TO didnt remove anything, and yet") is not a qualification. |
| Q10 | Exact. **Date:** sent 2026-11-25 17:00 local (2026-11-26 01:00 UTC). The appendix dates the December quotes in local time, so by its own convention this is 2026-11-25. |
| Q11 | All three fragments exact. **Dates:** all three were sent on 2026-11-29 local; "2026-11-30" is the UTC date. The third fragment is cut from a sentence about a cardboard mock-up (see A3). |
| Q12 | The quoted assistant sentence and the quoted "im good with your proposes and suggestions" are exact. |
| Q13 | "agree with you" exact (answer 2 of three). |
| **Q14** | Exact as far as it goes; the ellipsis after "i lean towards option one" hides "**but deffer to your suggestion**". |
| Q15 | Exact. The operator introduced the test rule with "something maybe like:" and closed with "feel free to take this into consideration and suggest or push back if you see fit...". |
| Q16 | Exact. |
| Q17 | Exact (a message sent mid-turn at 22:26). |
| Q18 | Exact; drops the closing "let me know before you act". |
| Q19 | Exact; drops the closing "still worth adding a sentence to that section in the doc...". |
| Q20 | Exact. |
| Q21 | Exact. |

**Operator statements from 2026-12-18 that bear on the direction and are not in the appendix:**

| Statement (verbatim) | Why it matters |
|---|---|
| "altough im not sure about this: it doesnt actually mimmic or test my own effort over time, and not sure the effor to build this is worth its findings... you can weigh in..." | Contradicts E4 as Decided. |
| "yep im ok with both ADRs, then i would want a secondary review and comparisons of the ADRs and the execution..." | This is the acceptance of ADR-0013. The status line says "Accepted (operator, 2026-12-18)" but the words are recorded nowhere. Only one ADR was on offer; the assistant read "both" as "both of its choices". |
| "the rest is good i think..." (about "the direction file", before the three corrections were made) | The only words behind "ADR-0014 Accepted (operator)". |
| "for the code/tests that cant survive im thinking we capture it all in an ADR or something, and we decide what can be easily fixed vs what should be removed (in which case we do the same as we did before) so we can code it from scratch properly..." | The mandate for ADR-0013. "The same as we did before" is ambiguous (the earlier agreed plan was to archive or move, and the ADR chose deletion from `main`); the operator then accepted deletion, so no conflict, but the statement belongs on record. |
| "not worried about the old print_ready builds. and if we need a new token we can create one, the old one will expire..." | ADR-0013 decision 9 and the vetting ledger still say, in bold, "that secret should be revoked by the operator". The operator answered that; the documents still carry an open action against them. |
| "considier some edits/updates to the structure of this repo ... adding clear V2 folders ... (for example src/fanoptV2/ and similarly all over)" | The operator's own first suggestion was a parallel V2 package. `CLAUDE.md` §4.2 now says "There is one package ... not in a parallel package". The operator agreed to the alternative ("i think i agree with this"), but the reversal of the operator's own suggestion is unrecorded. |
| "ok i agree with running the review and fresh reseach, but i dont want it to cut corners. make it thorough, use adversarial agents, and so on..." | A standing preference about how reviews are run. Not in §7.7 or anywhere else. |
| "lets make sure we really capture the old context, the current context and data found, as well as our true vision and goals..." | Context for F8. |
| "so again focus on optimization/maximization rules (with maybe a cap on total weight)" | The full Q3 sentence; the appendix has it. Listed here only because "maybe" is the operative word for A4. |
| "lets not add that if possible..." (about the "Generated with Claude Code" footer) | `CLAUDE.md` §7.8 cites "(operator, 2026-12-18)" for "No self-attribution, anywhere". Faithful in spirit; the operator's words were narrower and softer. |
| (pasted from the earlier session, operator's words) "v1 is basically becoming obsolete..."; "if V2 ML runs its own simulation then why do we even need the V1 data to start with V2?" | The operator's own basis for E1. |

**Standing operator rulings that exist only in the assistant's private memory index, not in any
repository document:** "never solidify the blade", "holes forbidden (leak airflow)", "blades may press (no
clearance)". `CLAUDE.md` §9 now says V1 design constraints do not carry over. Whether these three are V1
constraints or lasting preferences of the operator is not recorded, and all three bear directly on the TO
formulation and the architecture ADR. A new contributor cannot see them at all.

---

## 3. Consistency between documents

### 3.1 Claims that appear in more than one place

| Claim | ADR-0014 | `direction.md` | `CLAUDE.md` | Elsewhere | Agree? |
|---|---|---|---|---|---|
| How wind and effort combine | B5: **Open** (ratio, Pareto front, or wind at fixed effort) | §2: open | §1.1: "wind forward ... **per unit of effort** over the same time" | `V2_plan.md` title "wind-per-effort" (superseded) | **No.** `CLAUDE.md` states a ratio as the vision. |
| Wind definition | B2: forward, base to tip | §2 same | §1.1 "wind forward (base to tip)"; §1.2 open item "where delivered wind is counted" | Review note: same. Solver spike step 5: "Velocity output **where the user would be**". Evening T1: "the distance from the tip to **your face**" | Solver and T1 wording predates Q20 and is face-centred; B2 says "not defined as air at the holder's face". |
| Where the meter goes | B6: Open | §2: open | — | Evening-facts: fixed "ahead of the tip, on the line from base to tip at the middle of the swing", T6 "25–30 cm from the tip"; cites `direction.md` §2 for it | **No.** The spike cites the direction for something the direction leaves open. |
| What B6 waits on | "stroke video, tuft survey" | "evening tests" (for B7) | — | No tuft test in `spikes/2026-12-evening-facts/README.md` or anywhere | **Missing test.** |
| Tier-3 condition | A1: cannot fold without gaps, **or cannot reach A7** | §1: same | §1.1: "Only when printed tests have shown Tiers 1–2 cannot give a fan that folds and opens without gaps"; §9: "Don't add a non-printed part to the fan while a printed alternative is untested" | Index: "not fitted before the printed alternatives (print coupons C1–C6) have been tried" | **No.** `CLAUDE.md` drops the store-bought-fan branch the operator added in Q19. |
| Tier names | no "Tier" word; "second tier" once in D5 | unnumbered list | "Tier 1/2/3" | Spikes and review: "Tier 1/2/3" | Different terms for the same thing; "T1" also means evening test 1. |
| Weight cap | A4: 300 g | §1: 300 g | §1.1: "held under a cap" (no number) | Review: "inside the 300 g cap" | Consistent; number absent from `CLAUDE.md`. |
| What TO covers | C intro: broad (layout, sizing, infill) | §3: broad | §1.1: "TO **removes material**" (narrow) | — | `CLAUDE.md` uses the narrow sense the ADR says is not meant. |
| The glued strip | D3: "on hold for the fan itself" | §4 same; §5 "Printed first; glue last" | §9 rule | ADR-0010 (Accepted, in force) decision 2: the strip "Glued with the fan set to 144°"; decision 3: "Sealing is a V1.1 requirement if the sealed-only test supports it". ADR-0012 (Accepted, in force): "The seam strip sets the open angle, not the detent." Index: "is on hold for the fan itself ... not fitted before the printed alternatives ... have been tried" | **No. See 3.2.** |
| Tail size | A3: "settled by the V1.1 comfort test" (Pending) | §1 pending | — | ADR-0012 title: "V1.1 **settled**: a 22 mm tail" | Same word, two meanings (settled for V1.1; not settled for the next fan). |
| V1 simulation validity | E1: not trusted | §5 | §1.2 | ADR-0009 (in force) has a section "**Why the V1 optimization results still apply**" | Contradiction, patched by an index note (3.2). |
| What is open | "Open" section: B5, B6, B7, C4, D4, E6 + pending A3, D1, D2 | §§2–4 | §1.2 lists three items only: objective, architecture, simulation | Index: six subjects | `CLAUDE.md` §1.2 omits the TO formulation (C4), the optimizer and parameterization (E6), the combination (B5) and the A7 measure. §3 then says "The items listed as open in §1.2 are not locked", which makes the short list the operative one. ADR-0014's own Open section omits A7's measure. |
| Who settles the A7 measure | A7: "set **with the objective**" | §2: "how it is measured is open" | — | Index: its own subject, "**Measurement**", waits on nothing | Two different homes. |
| Rig | E4: before the first batch (Decided) | not mentioned as a decision; §3 "measured on a rig" | — | Review roadmap (the stand-in roadmap): no rig stage; kill criterion "duplicate-build spread larger than the contrasts → build the swing rig first", i.e. the rig is a **fallback**. Review "Also agreed in discussion": rig before the first batch | The stand-in roadmap and E4 disagree, inside one file. |
| Statuses of ADRs | F2: five | — | §7.2: five | Template: five. ADR-0009/0010/0012 status lines use "✅ Accepted", "Superseded in part", and a non-template header "**Settles:**". Index adds a sixth state in practice: "Accepted, for the V1.1 comfort-test fan only" | Vocabulary drift on the three old ADRs. |
| State words inside ADR-0014 | Defines three: Decided, Pending, Open | — | — | Uses also "Fact" (A6), "Decided (carried from 2026-11-24)", "Decided; the measure is Open", "Decided (proposed by Claude, agreed ...)", "Decided: yes, as the second tier; test it first" | Undefined variants. |
| Module counts | — | log: 74 removed | §2 consistent | ADR-0013: 94 = 5+5+6+4+74. Index: 16 stay, 3 new. Lists file: 19 on `main`. Branch: 19 non-`__init__` modules | **Agree.** |
| Tests before | — | "About 2,000" | "about 2,000" | Ledger 2,011; lists file 2,064 after step 1 (2,011 + 53) | Agree. |
| Tests after | — | — | — | ADR-0013 Consequences (frozen): "**roughly 450–550 tests**". Decision 7 (frozen): "Split: 9 test files, 253 tests. Tests of kept code stay as they are". Lists file: 319, and one split file, eight removed whole. This branch collects **315** | **No.** The accepted ADR's numbers are off by about a third and its "9 split files" became 1. The lists file discloses both. The lists file's own 319 is 4 above what the branch collects (it says the audit tests are "still in place"; they have since moved to `docs/archive/audit_gate/`). |
| Which rows may be built on | — | — | §7.6: verified yes; frozen and with-fix not until changed/fixed. §9: "Don't build on a module that the vetting ledger does not mark '**kept — verified**'" | Ledger intro: "until its row here says `verified`" | After a named fix lands, the row is still "kept with fix"; §9 and the ledger intro would still forbid building on it. Say what the row becomes. |
| The stored secret | — | — | — | ADR-0013 d.9 and ledger: "should be revoked by the operator" | Operator answered ("the old one will expire"); documents still show an open action. |
| Commit cited | — | — | — | ADR-0013 d.5 and lists file: "step 1, commit 8158e1a" | That commit is not an ancestor of `main` or of this branch (the PR was squash-merged; it survives only on branch `adr-0013/execute`). The reference dangles if that branch is deleted. |
| Row labels | Rows C1–C4 are structure rows | — | — | Coupons are also C1–C6; ADR-0014 D1 says "Pending (print coupons C1–C6)" two lines below row C3 | Label collision inside one table. `V2_plan.md` also has decisions D1–D9. |

### 3.2 ADR-0009, ADR-0010 and ADR-0012 against ADR-0014

All four are "Accepted" and listed under "Decisions in force". They disagree:

- ADR-0010 decisions 2–3 and ADR-0012 make a **glued strip** the open stop and seal of the V1.1 fan.
  ADR-0014 D3 puts that strip "on hold for the fan itself", and A1 makes non-printed parts last.
- ADR-0009 contains "Why the V1 optimization results still apply". ADR-0014 E1 says they are not trusted.
- ADR-0009, ADR-0010 and ADR-0012 all name ADR-0011 as related; ADR-0010 relies on it ("The flat control
  is rebuilt with the same detent (ADR-0011)"). ADR-0011 is rejected.
- All three name code that is no longer on `main`.

How the set resolves this: a **note in `docs/adr/README.md`** ("They apply to the V1.1 comfort-test fan
only ... Where a body says the V1 simulation results still apply ... ADR-0013 and ADR-0014 (row E1)
govern") and a scope column in the index table.

Why that does not hold together:

- `CLAUDE.md` §7.2: "Accepted ADRs are never edited, but for the status line, which is pointed forward when
  a later ADR changes them. **The forward pointer lives in the status line only, not in a banner in the
  body.**" Here a later ADR changes three accepted ADRs and the pointer lives in neither place; it lives
  in the index, which calls itself "an index" and says "The ADR files are the authority".
- ADR-0014 says "**Supersedes:** none". It supersedes ADR-0010 decisions 2–3 in part (for anything but
  V1.1) and ADR-0009's validity section in full.
- The status lines of 0009, 0010 and 0012 on this branch are unchanged and carry no scope.
- It is still unclear whether **the V1.1 comfort-test fan itself gets the strip.** The index says the three
  ADRs "apply to the V1.1 comfort-test fan only" and, in the next bullet, that the strip "is not fitted
  before the printed alternatives (print coupons C1–C6) have been tried". ADR-0012 keeps the detent
  unchanged *because* "the seam strip sets the open angle"; without the strip V1.1 opens to about 146°
  again, with no stop. A reader cannot tell what the comfort test is run on.
- "They are retired when the V1.1 comfort test is logged" (index; ADR-0013 d.18 and Open). **No document
  defines the V1.1 comfort test**: no protocol, no spike README, no pass criterion, beyond ADR-0009's
  "waving V1.1 against fan 00". ADR-0014 A3 is "Pending (V1.1 comfort test)".

### 3.3 Smaller disagreements

- `direction.md` header: "every statement cites an accepted ADR or a dated statement of the operator's".
  §5's "Why" column cites "The operator's statement of the goal" (no date, no Q number) twice and gives
  uncited reasons elsewhere.
- `direction.md` §3: "optimization starts on printed fans measured on a rig" cites E3; the rig decision is
  E4, which the page never cites.
- `CLAUDE.md` §7.4 items 3–5 (a standing control set; the best design always exists as a printed fan;
  every architecture claim gets a coupon) are in no ADR row and not in `direction.md`. F6 covers items 1–2
  and E5 covers item 6.
- `CLAUDE.md` §1.1 "the stroke may be faster **one way than the other**"; ADR-0014 B3 and the operator:
  "faster down than up".
- `CLAUDE.md` §1.2 and §7.6 say "V2" ("the V2 blade architecture", "V2 work"); ADR-0014 and `direction.md`
  never use "V2" for the new work, and `V2_plan.md` is superseded. What the new work is called is not
  fixed.
- Evening tests are T1–T8 in the spike, S1–S7 and S10 in the review, and "the evening tests" or "T1, T2"
  in ADR-0014. The solver spike is "S13" in the review and "the solver spike" elsewhere.
- Solver spike README: status "in progress", results "first 40 steps". The session reports a 600-step run
  near completion the same night. Its go/no-go criteria are all about the force **normal** to the blade;
  under B2 as written the quantity that matters is along the blade. The criteria predate Q20 and were not
  revisited.
- Print-coupon README: "C3 ... not started; **needs the architecture ADR's outline**". Index: the
  architecture ADR "waits on the print coupons". Each waits on the other.
- The review's dated note lists what in it is superseded, but not "Also agreed in discussion: build the
  swing rig before the first batch", which is the only written trace of E4 and overstates the operator
  the same way.

---

## 4. The ADR system itself

### 4.1 What `git log --follow -p` shows

**ADR-0013 (`docs/adr/0013-v1-retirement.md`)**

| Commit | Time (local) | Status line | Body |
|---|---|---|---|
| `d386fa6` (#94) | 22:29 | Proposed (2026-12-18) | First text: 9 kept, 7 with fix, 4 scripts kept, 18 decisions |
| `2b7dfae` (#98) | 23:39 | Accepted (operator, 2026-12-18), "including the completeness-sweep amendments the operator asked for the same day (decisions 3, 4, 8 and 19–22 ...)" | **92 lines added, 16 removed in the same commit:** decision 3 rewritten (5 + 5), decision 4 (6), decision 8 (2 scripts), the "As carried out (step 1, commit 8158e1a)" note added to decision 5, decisions 19–22 added, the test estimate changed to 450–550, the Open section changed |
| later | — | unchanged | **No change after `2b7dfae`.** |

**ADR-0014 (`docs/adr/0014-direction-baseline.md`)**

| Commit | Time (local) | Status line | Body |
|---|---|---|---|
| `ffeddc1` (#97, squash of `f1af0ee` + `9591477` "three corrections from the operator") | 23:34 | Proposed (2026-12-18) | Full text |
| `259e71e` (this branch) | 23:42 | Accepted (operator, 2026-12-18) | **Status line only.** |
| later | — | unchanged | **No change after `259e71e`.** |

**`docs/adr/0013-v1-retirement-lists.md`** (named in ADR-0013 as "every file, by name"): unchanged in the
acceptance commit `2b7dfae`, so at the moment of acceptance it still listed 9 / 7 / 4 scripts and
contradicted the amended ADR. Rewritten in `51379e6` on this branch (378 lines added, 154 removed),
"regenerated after the removal (step 2) so that they state what was done".

### 4.2 Are those edits consistent with "a proposed ADR may be edited until accepted; accepted ADRs are frozen"?

- **Letter of the rule: yes for both main files.** Every body edit is in or before the commit that set
  "Accepted". Nothing in either body changed afterwards.
- **Spirit: three problems.**
  1. **ADR-0013 was amended and accepted in one commit.** The operator's "yep im ok with both ADRs"
     (22:38) was said about the 22:29 text. The assistant then wrote: "It is still marked 'proposed' ...
     I'll fold anything the sweeps add into it first ... then set it to accepted ... If you'd rather
     accept it exactly as you read it and put additions in a follow-up ADR, say so", and at 22:50 listed
     the changes "so you can object to any of it". The operator's next message was on another subject. So
     the accepted text differs from the text the operator said yes to, by seven decisions, and its
     acceptance rests on non-objection plus the merge of #98. The status line's phrase "amendments **the
     operator asked for**" overstates: the operator asked for a sweep of `docs/`, `notebooks/` and
     `scripts/`, not for these specific changes (for example reclassifying five modules as frozen, or
     deleting `configs/` and `environment.yml`).
  2. **An ADR's decision text records its own execution.** "As carried out (step 1, commit 8158e1a),
     where it fell short of 'move-only, unchanged'" is a report of work done under the ADR, written into
     the ADR before it was marked accepted. That means code carrying out ADR-0013 existed while the
     repository still said "Proposed" (the verbal yes came first, so the rule "accepted before code depends
     on it" is met only if a chat message counts as acceptance; see 4.3). It also sets the precedent that
     an ADR is adjusted to what was done.
  3. **The lists file is the same precedent after acceptance.** It is in `docs/adr/`, it is the named
     authority for decisions 6–8 ("by name in the lists file"), and it was rewritten after acceptance "so
     that they state what was done". Its last section is candid about the differences (one split file not
     nine; 319 tests not 450–550). But the rules do not say whether a companion file of an accepted ADR is
     frozen. As it stands, the frozen ADR says one thing (decision 7; the Consequences estimate) and its
     own companion says another, and the companion was edited to follow the execution. A reviewer comparing
     "the ADR against the execution" is comparing the execution with a list derived from the execution.

### 4.3 Is "Accepted" backed by an explicit operator statement?

| ADR | What the file says | What the operator said | Backed? |
|---|---|---|---|
| 0013, text of 22:29 | Accepted (operator) | "yep im ok with both ADRs" | Yes, reasonably explicit (one oddity: only one ADR was on offer). |
| 0013, amendments | "including the ... amendments the operator asked for" | Nothing specific. Later, on another message: "im good with your proposes and suggestions". Merged #98 | **Inferred** from non-objection and a merge. |
| 0014 | Accepted (operator, 2026-12-18) | 23:30 "the rest is good i think..." (before the corrections existed). Merged #97, titled "ADR-0014 (**proposed**) ...". 23:35 assistant: "**One thing to confirm: I'm reading your merge of #97, together with 'the rest is good', as accepting ADR-0014. If so, I'll mark it accepted**". Operator's reply: "you are right, 98 failed. also why do open PRs show ... 98 is merged" | **Inferred from a merge.** The confirmation was asked for and not given. The assistant's next message: "I've taken the direction document as accepted". |
| 0011 rejected | "Rejected (operator, 2026-12-18)" | Agreed to a pasted list that included "ADR-0011 ... I'd mark it rejected" ("i think i agree with this"; "i thik this is all good") | Acceptable; indirect. |

Two further points:

- **On `main`, ADR-0014 is still "Proposed".** The "Accepted" line exists only on this unmerged branch
  (`259e71e` is its first commit). Everything else on the branch (the index, `direction.md`, `CLAUDE.md`
  §1, the review note, the ledger note) cites ADR-0014 as accepted.
- **`CLAUDE.md` §7.2 does not say what counts as acceptance.** "Only the operator accepts or rejects an
  ADR" is the whole rule. Merging a pull request whose title says "proposed" has been treated as
  acceptance twice in one evening. The rule needs one sentence: acceptance is the operator saying so in
  words, about a named ADR at a named commit; a merge is not acceptance. The words should be quoted in the
  status line or the change that sets it.

### 4.4 Do §7.2 and the template hang together?

Mostly. Gaps:

- **No rule for an Accepted ADR that contains Pending and Open rows.** ADR-0014 is frozen, but A3, D1, D2
  and six Open rows will change state. "Points this ADR's status line forward for any row it changes" will
  work, but the body will then show states that are no longer true, and `direction.md` (living) becomes
  the only place with the current state. That is workable if said out loud: *ADR-0014's state column is a
  snapshot of 2026-12-18; the current state of every row is in `direction.md`.*
- **May code depend on a Pending row?** §9: "Don't write code that depends on a decision whose ADR is not
  accepted." D1 is in an accepted ADR and is Pending. `direction.md` §4 says "Nothing here is decided as a
  design yet". ADR-0014 defines Open as "no code may assume an answer" and says nothing for Pending.
- **No rule for companion files** (4.2, point 3).
- **Scope notes in the index** act as amendments to accepted ADRs (3.2), which the rule on status lines
  was written to prevent.
- **The path-only exception** (ADR-0013 d.16) is in the index and §7.3, but not in §7.2's sentence
  "Accepted ADRs are never edited, but for the status line" or in §9 ("Don't edit an accepted ADR beyond
  its status line"). §9 mentions it only for `retired/`.
- **§7.4 item 1** ("No plan or ADR change without a new measurement or a new check of saved data") against
  §7.2 ("A change of mind is a new ADR"): a change of mind by the operator with no new measurement is
  allowed by one and forbidden by the other.
- **Template "Related:"** offers "plan sections, phase logs". Plans are archived.

### 4.5 Decisions already depended on that have no accepted ADR

- **Meter position ahead of the tip** (evening-facts README). It is a spike, so no ADR is required, but it
  cites `direction.md` for a position the direction leaves open.
- **The review's roadmap "stands in"** (`CLAUDE.md` preamble, `direction.md` §8, both READMEs). The review
  says of itself "It records a review, not a decision", and ADR-0013 d.15 requires the operator to accept
  the roadmap. So an unaccepted stage plan is being given planning authority by `CLAUDE.md`.
- **`CLAUDE.md` §7.4 items 3–5** (control set; printed best design; coupon per claim): rules in force with
  no ADR row and no operator statement.
- **ADR-0014 itself, on `main`** (4.3).
- **The scope of ADR-0009/0010/0012** ("V1.1 comfort-test fan only"): ADR-0013 d.22 authorises the index to
  "carry the scope", so there is an ADR behind it; the defect is the mechanism (3.2).

### 4.6 Recorded only in the living page that should be frozen, and the reverse

Only in `direction.md` (or the index), should be in an ADR:

- "Effort is half the objective" (§5). Either remove it or decide it.
- The list and order of ADRs still to come, and what each waits on (§7 last paragraph; the index table).
  This is the nearest thing to a roadmap in force and it is in two living files.
- "The benchmark" as a named concept (§2).

Only in the frozen ADR, missing from `direction.md`:

- E4 (the rig and its timing).
- B8's detail and F5.
- The definition of the three state words.

In neither, only in `CLAUDE.md`: the Tier 1/2/3 names; §7.4 items 3–5; "V2" as the name of the new work.

---

## 5. Completeness as a single source

### 5.1 Is there a roadmap in force?

**No.** `docs/roadmap.md` does not exist. What tells a reader the order of work today:

| Source | What it says | Authority |
|---|---|---|
| Review README, stages R0–R5 | R0 facts, coupons, solver spike → R1 objective and architecture ADRs → R2 five printed fans → R3 optimization on printed fans → Track S simulator → R4 → R5. Rig only as a kill-criterion fallback | "Stands in" per `CLAUDE.md`; unaccepted; its own note calls it "the basis for the new roadmap" |
| Review README, "Also agreed in discussion" | Rig before the first batch; solver spike now | Paraphrase; overstates the operator on the rig |
| ADR-0014 E3, E4 | Printed fans first, then simulator; rig before first batch | Accepted (on this branch); E4 disputed above |
| `direction.md` §7; index "Decisions still to come" | Objective after evening tests; simulation after solver spike; architecture after coupons; structure, optimization, measurement (no trigger) | Living |
| ADR-0013 "Order of carrying it out" | Steps 1–4 of the retirement only | Accepted |
| `V2_plan.md`, `V2_backlog.md` | Workstreams W0–W9 | Still in `docs/`, bannered "Do not plan or build from it" |
| Assistant's chat message of 20:33 | "Order from here" 1–5, including "Rig build, once step 1 has set its stroke" | Chat only |

They do not fully agree: on the rig (fallback against planned), and on whether the first batch precedes or
follows the architecture ADR while coupon C3 needs that ADR's outline. `V2_plan.md` remaining in `docs/`
until a roadmap that does not exist is accepted is a second-order risk: the A5 row cites it as a source.

### 5.2 What a new contributor would still have to ask

State: **O** = genuinely open and listed as open; **S** = silently missing; **R** = recorded only in a
research report, a spike README, chat or the assistant's memory.

**Before the objective ADR**

| Missing fact | State |
|---|---|
| How wind and effort combine (B5) | O |
| Zone and distance (B6); weights and stroke (B7) | O |
| Whether "forward" means out past the tip only, and whether it follows the blade or is a fixed line | S (decided by reading; 1.2.1) |
| What physical quantity "wind" is (speed at a point, momentum flux through an area, mass flow, force on a plate) | S; discussed in review report 13 (R) |
| What "effort" physically is (work per cycle, peak torque, a strength-weighted torque; does braking count) | S in the ADR; review Finding 4 and report 13/14 (R) |
| "Over ... some time": how long, and whether fatigue enters | S (`V2_plan.md` said "about a minute"; superseded) |
| Whether the up/down terms mean anything before the swing plane is known | O via T1, but B1–B3 are written as if up/down is the plane |
| How "at least as good as a store-bought fan" is measured; which store fans | O (A7), with two different homes (3.1). The two store fans (23.6 g, 126 g) are identified only in the evening-facts README (R) |
| The tuft survey B6 names | S (no such test exists) |
| Whether the 300 g cap is confirmed for the new fan, and what it includes | S |

**Before the simulation rebuild**

| Missing fact | State |
|---|---|
| Regime (E6) | O |
| What "reproduces measured differences between printed fans" means: how many fans, which quantity, what agreement, who judges | S in the ADR and `CLAUDE.md`; a "contrast set" is in review report 16 (R) |
| Go/no-go criteria for the solver | R (spike README); written for face-normal force, before B2 |
| Whether the rig is agreed at all, its design and cost | Disputed (1.5.1); design in review report 5 and chat (R) |
| One blade or the whole fan; pin or wrist pivot; domain large enough to hold the wind zone | R (ADR-0013 d.3 row for `cfd/mesh.py`; solver README step 5) |
| The current result of the solver spike | R and stale (README says 40 steps) |

**Before the blade redesign**

| Missing fact | State |
|---|---|
| Length, count, overlap, outline, thickness (D4) | O |
| What the printed seal, stop and hold actually are in the working direction (constant 8–10 mm lap to an arc tip; rail or stud at about 100–110 mm; twist or lip) | R (review Finding 3 only; D1 names none of it) |
| The seam-gap target (about 0.3–0.5 mm) | R (appendix Q12 as the assistant's sentence; review) |
| Coupon pass/fail criteria for C2–C6 | R (`15_challenge_printed_design.md`) |
| The outline coupon C3 needs, given the architecture ADR waits on the coupons | S (circular; 3.3) |
| Whether the pin is printed | S |
| Rigid material (PLA or PETG) and flexible material | R (TPU 95A in the coupon README) |
| What the V1.1 comfort test is, what passes, and whether V1.1 carries the strip | S (3.2) |
| Comfort and fold limits as numbers | S |
| Whether "holes forbidden", "never solidify", "blades may press" still bind | S in the repository; assistant memory only (R) |
| Whether code may be written on a Pending row | S (4.4) |

**Before the TO formulation**

| Missing fact | State |
|---|---|
| Constraints, element, material model (C4) | O |
| The load cases "structural integrity" is checked under | S |
| The stiffness criterion as a number | R (as above) |
| That `fea.py` and `simp.py` are frozen and what must change first | In ADR-0013 d.3 and the ledger: found, if the reader knows to look |
| The 15 % infill print as a calibration point | R (appendix Q9 as an anecdote; chat) |
| Whether wall count and infill pattern are really the operator's variables (C2) | Decided by addition (1.3) |
| Minimum printable wall, on-edge print orientation | S / R |
| How TO and AO are coupled, and when | S (E2 says "in tandem"; the "only after each works alone" condition is chat only) |

**Before the first printed-fan optimization**

| Missing fact | State |
|---|---|
| Batch size and composition (five fans: a centre, a duplicate, three contrasts) | R (review roadmap) |
| The standing control set | Rule in `CLAUDE.md` §7.4; contents S |
| The optimizer and how many variables a dozen builds can tune (3–5) | O (E6) / R (chat) |
| What is measured on each fan and with what | S; depends on the rig question |
| Kill criteria | R (review) |
| Which `bo/backbone.py` fix must land first | ADR-0013 d.4: found |

---

## 6. Plain language and structure

The operator is not a specialist. Flagged:

**Undefined terms in the governing pages**

- ADR-0014 / `direction.md`: "Pareto front" (B5); "surrogate models", "design parameterization",
  "simulation regime" (E6); "element type", "material model" (C4); "tuft survey" (B6); "coupons" (never
  defined in `direction.md`; first use is "pending print coupons"); "swing inertia" (C1; "how hard it is
  to start and stop the swing" would do); "kernels" (ADR-0013 and the decision log: "verified kernels
  extracted" means "the checked core functions were moved out").
- `CLAUDE.md` §1.1–§2: "FDM", "surrogates", "SIMP", "GP", "qLogNEHVI", "trust region", "tet FEA".
- ADR-0013: "known-answer test", "move-only", "linear tetrahedra read 0.26–0.85 of beam theory",
  "trust region", "rank statistics", "marching cubes".
- Solver spike README: "Keulegan–Carpenter number", "CFL", "drag-phased".
- ADR-0009/0010/0012 (in force): "boss", "detent", "half-pitch strip", "W1 effort re-rank", `D_HANDLE_M`.

**Internal labels a newcomer cannot decode from the page they are on**

- "review Finding 1 / Finding 3" in ADR-0014 source columns (the review is named in the header but the
  rows do not link).
- "evening tests T1, T2" (B7) with no link to the spike README; the same tests are S1–S7, S10 in the
  review.
- "print coupons C1–C6" against structure rows C1–C4 in the same document.
- "Q7 (answer 3)", "Q13 (answer 2)".
- "V1.1", "fan 00", "the party fan", "`v2_w0_ground_truth.md`" ("W0" is a workstream label from the
  superseded plan), "R0–R5", "S13", "Track S", "Tier 1–3" (not used in ADR-0014).
- "the V1.1 comfort test" (A3; undefined anywhere).

**Rows whose meaning depends on a document the reader is not pointed to**

- A5 → `V2_backlog.md` (cited as `V2_plan.md` §0).
- D2 → review Finding 3 and report 15 (what a "designed twist" is).
- E5, F5, F6 → `CLAUDE.md` sections, which in turn cite nothing.
- B8 → B1, B2 (circular); the evidence is review Finding 2.
- E4 → the rig design (review report 5).

**Structure**

- ADR-0014's tables are dense; several cells hold three sentences and two conditions (A1). A1 would be
  clearer as three rows.
- The state column mixes five or six wordings (3.1).
- The appendix mixes four kinds of entry under "the operator's statements, verbatim": true quotes;
  quotes with the assistant's framing sentence (Q8); the assistant's own proposals (Q12, Q13); and a
  question with the assistant's answer (Q21). Splitting it into "operator's words" and "proposals the
  operator accepted or did not object to" would remove most of the fidelity problems above at a stroke.

---

## 7. Verdict

**Not yet fit to be the reference that reviews are compared against.** The structure is right and most of
the content is right. But the purpose of ADR-0014, in the operator's words, is that reviews are "compared
against something and not just your memory from this chat". In at least two rows (E4, B2) the "something"
now says more than, or the opposite of, what the operator said, and the acceptance stamp on the document
is itself an inference. Until those are corrected, a reviewer who follows `CLAUDE.md` §7.7 faithfully will
mark work wrong for not building a rig the operator doubted, or for measuring wind anywhere but ahead of
the tip.

The clause "Where this ADR's wording and a quote differ, the quote wins" is a good safeguard, but it does
not save E4 (the "quote" is not the operator's), B2 (the quote is ambiguous, and the row picks), or the
rows with no quote.

### Corrections required first, in priority order

Because ADR-0014 and ADR-0013 are marked Accepted, these are corrections by a short superseding or
amending ADR (or, for ADR-0014, by treating it as still Proposed, which it is on `main`, and correcting it
before the operator accepts it in words). I have not made any of them.

1. **E4 and Q8 (rig).** Object to: E4 "The swing rig is built before the first batch of printed fans ...
   Decided | Q8"; Q8 "agreeing that the rig is built early ... 'the simulator is the main line if it passes
   validation'". Conflicts with: "altough im not sure about this: it doesnt actually mimmic or test my own
   effort over time, and not sure the effor to build this is worth its findings... you can weigh in...".
   Fix: quote the doubt; mark E4 Pending the operator's decision; attribute the pasted sentence as pasted;
   fix the same claim in the review's "Also agreed in discussion".
2. **B2, B6, B8 and the meter position.** Object to: "air moving in the direction from the fan's base to
   its tip" as Decided; B8 "measured across the blade's face (not forward)"; evening-facts "the meter sits
   ahead of the tip, on the line from base to tip at the middle of the swing, facing the fan"
   (citing `direction.md` §2). Conflicts with: "...the main point is something more along the lines of
   'wind forward'..." and the assistant's unanswered "I want to check I've read you correctly". Fix: ask;
   until then keep only the operator's two negatives as Decided, and make the face-on meter position in T6
   a required run, not an optional one.
3. **Acceptance.** Object to: "**Status:** Accepted (operator, 2026-12-18)" on ADR-0014, and "including
   the completeness-sweep amendments the operator asked for" on ADR-0013. Conflicts with: the unanswered
   "One thing to confirm: I'm reading your merge of #97 ... as accepting ADR-0014", and `CLAUDE.md` §7.2
   "Only the operator accepts". Fix: obtain the operator's acceptance in words for ADR-0014 after
   corrections 1–2, and for the ADR-0013 amendments; add to §7.2 what counts as acceptance.
4. **ADR-0009/0010/0012 against ADR-0014.** Object to: ADR-0014 "**Supersedes:** none"; the index note
   that overrides three accepted bodies. Conflicts with: `CLAUDE.md` §7.2 "The forward pointer lives in
   the status line only". Fix: point the three status lines forward (scope, and "superseded in part by
   ADR-0014: ..."), state in ADR-0014 what it supersedes, and say in one sentence whether the V1.1
   comfort-test fan carries the strip and what the comfort test is.
5. **`CLAUDE.md` §1.1.** Object to: "wind forward (base to tip) ... **per unit of effort** over the same
   time"; Tier 3 "Only when printed tests have shown Tiers 1–2 cannot give a fan that folds and opens
   without gaps"; "TO removes material"; the heading "Vision (operator, 2026-12-18)" over text that is
   partly the assistant's. Conflicts with: ADR-0014 B5 (Open), A1 and Q19 ("it should at least be as good
   as a store bought fan"), and the C intro. Also complete the §1.2 open list (C4, E6, B5, A7).
6. **Hardened hedges.** Re-label, or put to the operator as yes/no: A4 ("maybe a cap"; 300 g from a
   November remark), B3 ("i guess ... can be"), C2 (wall count and infill pattern), C3 and D3 (source and
   footing), D5 ("maybe we should test this first?"), E2 ("ideally"), E3 ("maybe both? ... what do you
   think?"). Remove "Effort is half the objective" from `direction.md` §5.
7. **ADR-0014 Evidence and citations.** Object to: "every Decided row rests on a dated statement in the
   appendix". Fix the claim or the rows (A5, B8, D3, E1, E5, F5, F6); fix A2's source (Q7.5, not Q8), A5's
   source (`V2_backlog.md` line 629, and not a superseded file as authority), the Q10 and Q11 dates, the
   Q14 ellipsis, and "the four points now in §5.4".
8. **The frozen ADR-0013 text against what was done.** Object to: decision 7 "Split: 9 test files, 253
   tests. Tests of kept code stay as they are" and "roughly 450–550 tests". Conflicts with: its own lists
   file (1 split file; 319) and the branch (315). Fix: a dated "as carried out" record outside the frozen
   ADR (a phase log or the execution folder), a rule for companion files, and the lists file's count.
9. **Roadmap and circular waits.** Write `docs/roadmap.md` for acceptance, or state plainly that there is
   no roadmap in force; resolve the rig disagreement inside the stand-in; break the C3 / architecture-ADR
   cycle; add or delete the tuft survey; give the A7 measure one home.
10. **Operator statements to add to the record:** the items in section 2's second table, and a decision on
    the three rulings that live only in the assistant's memory.
11. **Plain language:** section 6.

---

## Findings table

| # | Severity | What | Where | The operator's words, or the conflicting text |
|---|---|---|---|---|
| 1 | BLOCKER | Rig recorded as Decided and as "agreed"; the operator expressed doubt; the doubt is not in the appendix | ADR-0014 E4, appendix Q8; review README "Also agreed in discussion" | "altough im not sure about this: it doesnt actually mimmic or test my own effort over time, and not sure the effor to build this is worth its findings... you can weigh in..." |
| 2 | BLOCKER | A sentence the operator pasted from another session is quoted as the operator's statement | ADR-0014 appendix Q8: "the simulator is the main line if it passes validation" | Operator's message: "also consider and see if you agree with this pushback:" followed by the pasted text |
| 3 | BLOCKER | "Wind forward = along the fan, base to tip" is Decided on an unconfirmed reading of a hedged sentence; other readings are reasonable | ADR-0014 B2, B6, B8; `direction.md` §2, §5; `CLAUDE.md` §1.1 | "...the main point is something more along the lines of 'wind forward'..."; assistant: "I want to check I've read you correctly" (no reply) |
| 4 | BLOCKER | A spike fixes the instrument position and cites the direction, which leaves it open | `spikes/2026-12-evening-facts/README.md` "Where the meter goes" | `direction.md` §2 / B6: "How far ahead of the tip it is counted, and over how large a zone" — Still open |
| 5 | BLOCKER | "Accepted (operator)" on ADR-0014 is inferred from a merge of a PR titled "proposed"; confirmation was requested and not given; on `main` it is still Proposed | ADR-0014 status line (`259e71e`); index; `direction.md` log | Assistant 23:35: "One thing to confirm: I'm reading your merge of #97, together with 'the rest is good', as accepting ADR-0014". Operator: "you are right, 98 failed. ... 98 is merged" |
| 6 | BLOCKER | Three in-force Accepted ADRs contradict ADR-0014 (glued strip; V1 results valid); resolved by an index note, not a status line; ADR-0014 says "Supersedes: none" | ADR-0009 "Why the V1 optimization results still apply"; ADR-0010 decisions 2–3; ADR-0012; index note; ADR-0014 A1, D3, E1 | `CLAUDE.md` §7.2: "The forward pointer lives in the status line only, not in a banner in the body" |
| 7 | BLOCKER | `CLAUDE.md` states the objective as a ratio; ADR-0014 leaves the combination open | `CLAUDE.md` §1.1 "per unit of effort over the same time" | ADR-0014 B5: Open; operator: "divided(or such)" |
| 8 | BLOCKER | `CLAUDE.md` tier rule drops the operator's store-bought-fan condition | `CLAUDE.md` §1.1 Tier 3; §9 | Q19: "if we find that with 3d printing only we cannot build an optimized plan (it should at least be as good as a store bought fan)"; ADR-0014 A1 "or cannot reach A7" |
| 9 | SHOULD-FIX | ADR-0013 amendments accepted by non-objection; status line says the operator "asked for" them | ADR-0013 status line | Operator asked for a sweep; assistant: "so you can object to any of it"; no reply on the subject |
| 10 | SHOULD-FIX | Evidence section claims every Decided row rests on an appendix statement | ADR-0014 Evidence | A5, B8, D3, E1, E5, F5, F6 cite documents or other rows; C3, E4 rest on non-objection |
| 11 | SHOULD-FIX | Hedge hardened: weight cap | ADR-0014 A4 | "(with maybe a cap on total weight)"; 300 from "want the blades to be thinner and bellow 300g" (November) |
| 12 | SHOULD-FIX | Hedge hardened: effort weighting, gravity, asymmetric stroke; "half the objective" added | ADR-0014 B3; `direction.md` §5 | "i guess effort can be weighted by direction and includes gravity, and the stroke is allowed to be faster down than up" |
| 13 | SHOULD-FIX | Content added: wall count and infill pattern as TO variables; "hoping" → "decides" | ADR-0014 C2 | "what i was hoping TO in an ML model would actually do properly (like finding how/where/amount of infill is needed ...)" |
| 14 | SHOULD-FIX | C3 labelled "agreed"; it is non-objection | ADR-0014 C3 | Q12 as disclosed; assistant's PR note: "agreed to in general terms" |
| 15 | SHOULD-FIX | Questions recorded as decisions | ADR-0014 D5, E3, F8; C intro citing Q21 | "yes - maybe we should test this first?"; "maybe both? ... what do you think?"; "maybe both? a single general file plus ADRs?"; "is there a difference?" |
| 16 | SHOULD-FIX | "ideally" → "the real objective" | ADR-0014 E2; `CLAUDE.md` §1.1 | "ideally the ML would use AO+TO in tandum ..." |
| 17 | SHOULD-FIX | D3's real source (pasted text the operator approved) is not in the appendix; cited as "A1" | ADR-0014 D3 | Pasted: "puts the ADR-0010 film strip on hold for the fan. Using paper strips as a test tool is still fine"; operator: "i thik this is all good" |
| 18 | SHOULD-FIX | Wrong or superseded citations | ADR-0014 A2 (Q8), A5 (`V2_plan.md` §0), B8 (B1, B2) | A2 → Q7.5; A5 text is in `V2_backlog.md` l.629, a file bannered "Do not plan or build from it" |
| 19 | SHOULD-FIX | Ellipsis hides a qualifying phrase | Appendix Q14 | "i lean towards option one **but deffer to your suggestion**..." |
| 20 | SHOULD-FIX | Q11 fragment cut from a sentence about something else | Appendix Q11; row A3 | "i dont agree with the cardboard tail - it will be frail and useless, i think moving the pin and reprinting makes more sense" |
| 21 | SHOULD-FIX | Frozen ADR-0013 text disagrees with what was done; companion lists file rewritten after acceptance to match the execution | ADR-0013 d.7, Consequences; lists file (`51379e6`) | "Split: 9 test files, 253 tests"; "roughly 450–550 tests" against lists file "319" and 315 collected |
| 22 | SHOULD-FIX | No roadmap in force; the stand-in is unaccepted and disagrees with E4 | `CLAUDE.md` preamble; `direction.md` §8; review roadmap | ADR-0013 d.15: "accepted by the operator"; review kill criterion "→ build the swing rig first" |
| 23 | SHOULD-FIX | Circular wait | Coupon README C3; index "Architecture ... Waits on: the print coupons" | "C3 ... needs the architecture ADR's outline" |
| 24 | SHOULD-FIX | B6 waits on a test that does not exist | ADR-0014 B6 | "Open (stroke video, tuft survey)"; no tuft test in any spike |
| 25 | SHOULD-FIX | V1.1 comfort test is undefined; unclear whether V1.1 carries the strip | ADR-0014 A3; index note; ADR-0013 d.18 | Index: "apply to the V1.1 comfort-test fan only" and "not fitted before the printed alternatives ... have been tried"; ADR-0012: "The seam strip sets the open angle" |
| 26 | SHOULD-FIX | Open list incomplete where it is operative | `CLAUDE.md` §1.2, §3 | ADR-0014 Open: B5, B6, B7, C4, D4, E6 (and A7's measure, omitted from ADR-0014's own Open section) |
| 27 | SHOULD-FIX | A7 measure has two homes | ADR-0014 A7 "set with the objective"; index "Measurement" | — |
| 28 | SHOULD-FIX | Operator's answer on the stored token not reflected | ADR-0013 d.9; vetting ledger | "if we need a new token we can create one, the old one will expire..." |
| 29 | SHOULD-FIX | §7.2 does not define acceptance, companion files, Pending rows in an accepted ADR, or whether code may depend on a Pending row | `CLAUDE.md` §7.2, §9; ADR-0014 "Decision" preamble | — |
| 30 | SHOULD-FIX | §7.4 item 1 forbids a change of mind without a measurement; ADR-0014 is one | `CLAUDE.md` §7.4; ADR-0014 F6, Evidence | "No plan or ADR change without a new measurement" against "Argument (the operator's decisions)" |
| 31 | SHOULD-FIX | Solver spike criteria and wording predate B2; README stale | `spikes/2026-12-solver-go-no-go/README.md` | "Velocity output where the user would be"; go/no-go on face-normal force only |
| 32 | SHOULD-FIX | "The four points now in §5.4" | Appendix Q15 | §5.4 has seven points; point 3 has an added sentence |
| 33 | SHOULD-FIX | Standing operator rulings exist only in the assistant's memory | — | "never solidify", "holes forbidden (leak airflow)", "blades may press" |
| 34 | NOTE | The acceptance statements themselves are not quoted anywhere | ADR-0013, ADR-0014 status lines | "yep im ok with both ADRs ..."; "the rest is good i think..." |
| 35 | NOTE | Dates mix local and UTC | Appendix Q10, Q11 | Q10 was 2026-11-25 local; all of Q11 was 2026-11-29 local |
| 36 | NOTE | ADR-0013 cites a commit not reachable from `main` | ADR-0013 d.5; lists file | `8158e1a` exists only on branch `adr-0013/execute` |
| 37 | NOTE | Label collisions and undefined jargon | ADR-0014 rows C1–C4 against coupons C1–C6; section 6 | — |
| 38 | NOTE | Vocabulary drift | Tier 1–3 against unnumbered tiers; "V2"; T/S test numbers; state-column variants; "✅ Accepted", "Settles:" | — |
| 39 | NOTE | `direction.md` §5 "Why" column cites "The operator's statement of the goal" with no date or Q number | `direction.md` §5 | Its own header: "every statement cites an accepted ADR or a dated statement" |
| 40 | NOTE | "kept with fix" rows have no defined end state | `CLAUDE.md` §7.6, §9; ledger intro | "Don't build on a module that the vetting ledger does not mark 'kept — verified'" |
| 41 | NOTE | A1 "plus the pivot pin": whether the pin may be non-printed was never asked | ADR-0014 A1; `CLAUDE.md` Tier 1 | "build this entire thing with 3d printing" |
| 42 | NOTE | Lists file says the audit tests are "still in place" and counts 319 | Lists file, Tests section | Branch: `tests/test_audit/` is gone from the tree; 315 collected |

**What I could not check.** Whether the operator read the corrected ADR-0014 text on GitHub before merging
#97 (the transcript shows only the merge). Any operator message after 23:47 local on 2026-12-18. Statements
made in the other assistant session, except where the operator pasted them. The 315 count was collected
in this environment; optional dependencies that are missing here would lower it.
