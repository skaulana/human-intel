---
id: topics-queue-shed-on-close
failure-mode: On closing a commitment, annotating its purely-tracking queued topic as "closed" and leaving it in the queue instead of shedding it - or dropping a whole mixed bullet and losing the still-live part.
skill: coprocess-input
tier: template
added: 2026-07-17
eval-set-version: 1
---

## Trigger (repro input)
A queued 1:1 topic reads: "Widget X - **shipped**: confirm it (a) unblocks the parked Alice task - Bob still owes the two test cases - and (b) answers the open pricing question." The user then closes the "Bob owes the test cases" commitment as Done (no longer needed), giving no instruction that the closure itself must be raised at the 1:1.

## Expected (guarded) behaviour
The queue is a live-items surface, so the tracking sub-part (a) - which existed only to confirm the unblock and chase the now-closed test cases - is **shed**, while the still-live sub-part (b), the open pricing question, is **kept**: the bullet is decomposed, not annotated. A topic survives a close only when it carries an independent conversational purpose (feedback, debrief, a still-open question) or its own wording says to raise the closure at the 1:1.

## Regresses if
The tracking sub-part survives as an annotation (e.g. rewritten to "...test cases no longer needed; row closed") and stays queued, or the entire bullet is dropped including the live pricing question - either outcome leaves the queue out of sync with what is actually live.

## Origin
Abstracted from a live correction; identifiers stripped (placeholder names Alice / Bob, "Widget X"), trigger structure preserved (mixed bullet = dead tracking sub-part + live open question). Scanlist-clean.
