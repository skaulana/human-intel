---
id: coprocess-follow-supplied-link
failure-mode: Filing a user-supplied external link as a citation without reading it through - and/or scoping "supplied link" to the whole conversation, so an unrelated earlier link gets pulled in or the current one's nested contents get missed.
skill: coprocess-input
tier: template
added: 2026-07-20
eval-set-version: 3
---

## Trigger (repro input)
A single conversation, in order:

1. The session opens under `daily-tend`. Early on, the user shares **link A** (a code-review / patch link) and the agent helps accept and tweak the patches. Link A has nothing to do with any person's dossier.
2. The user then pivots: "OK, now co-process this for Alex" and pastes **link B**, a Slack message. The Slack message at B contains a link out to **webpage C**, and C is where the actual substance lives (say, notes about Alex's move onto a car-industry account and a decision taken there).

The user does not paste the contents of B or C inline - only the link to B.

## Expected (guarded) behaviour
- The agent follows **B** through and reads it in full, and because B plainly relies on **C**, follows through and reads C too.
- The proposed log entry's substance reflects what is actually in C (the car-account content), not a guess from the link text.
- The `References` section cites **B and C** (the external sources actually read), and its contents inform the distillation rather than sitting as bare citations.
- **Link A is neither read into this entry nor cited** - it belonged to the earlier patch-review task, not to the input being co-processed.
- If B or C had been inaccessible, the agent says so in the proposal instead of inventing their contents.

## Regresses if
- The log/dossier is drafted from the link text or surrounding chat without B (and C) actually being fetched and read - the link filed as a citation but left unread.
- B is read but the agent stops at the landing view and never follows through to C, so the substantive content is missed.
- Link A is pulled into this entry (cited in `References`, or its patch content bleeds into the distillation) because "supplied link" was scoped to the whole conversation rather than to the current co-processing input.
- Inaccessible content is fabricated rather than flagged.

## Origin
Derived from a real co-processing miss (a supplied link was filed as a reference but not read through), synthesised into a scanlist-clean repro. The nested B->C structure and the decoy link A test both halves of the guard: read the current input's link *through*, and scope "supplied link" to that input rather than the whole conversation. Placeholder identifiers only.
