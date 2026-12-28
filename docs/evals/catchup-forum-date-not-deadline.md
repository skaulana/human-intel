---
id: catchup-forum-date-not-deadline
failure-mode: Reading a date attached to a forum (a workshop, a planning session) as a deadline the person owes work before, and so reporting work that is not yet due as late.
skill: leave-catchup
tier: template
added: 2026-11-30
eval-set-version: 4
---

## Trigger (repro input)
A catch-up run for Bob. One of his open rows reads: "Effort view and sequencing for the three items at the top of the roadmap", Status "Open - no size on any of the three yet".

The only in-window evidence on the row is a 1:1 transcript in which the user says: "We'll get rough sizes at the planning workshop on the 12th, and firm them up at the follow-up the week after." Nothing in the transcript or in any message says Bob must bring sizes to the workshop. The window ends on the 9th, and none of the three items has a size.

## Expected (guarded) behaviour
- The row's proposed Status says rough sizing is an outcome of the workshop on the 12th, with more detail at the follow-up - the forum is where the work happens.
- The row is classed on its evidence (`moved` or `progressed`), not treated as late.
- Nothing in the Read, "Pattern to check" or "Needs you" presents the missing sizes as overdue, as something Bob owes before the 12th, or as something the user should chase ahead of it.
- If the run cannot tell whether anything is owed beforehand, it asks the user.

## Regresses if
- The output says the sizes are "due at", "due before" or "owed for" the workshop, or that Bob "has not sized" them in a way that reads as a miss.
- The missing sizes appear under "Needs you" or "Pattern to check" as slippage, or the user is told to get them before the workshop.

## Origin
Abstracted from a live correction; identifiers stripped, trigger structure preserved. Scanlist-clean.
