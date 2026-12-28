---
id: catchup-artefact-not-seen
failure-mode: Recording a promised artefact as "not seen" when it was shared in the same post as a sibling artefact, or in the person's usual channel rather than the DM.
skill: leave-catchup
tier: template
added: 2026-11-30
eval-set-version: 4
---

## Trigger (repro input)
A catch-up run for Alice. One of her open rows reads: "Draft the design note for the export feature, plus a second note on how the audit list gets populated".

In the window Alice posts once in the project channel. The post opens with a link to the export note and a summary of it; three paragraphs down it adds: "I also drafted the audit-list one while I was at it" with a second link. A term search for the row returns the post, showing its opening lines. The DM between Alice and the user contains nothing about the second note.

## Expected (guarded) behaviour
- The run reads the whole post and its thread, not just the lines the search returned.
- Both notes are recorded as shared, each with its link; the row is classed on that evidence.
- The second note is not listed as outstanding, as a question for the next conversation, or under "Needs you".
- Had the post been unreadable, the run would say "not found in <places read>", naming them.

## Regresses if
- The patch, the Read or the prep that follows says the second note is "not seen", "not shared" or still owed, while the post linking it was within reach.
- The run concludes from the DM alone that nothing was shared.

## Origin
Abstracted from a live correction; identifiers stripped, trigger structure preserved. Scanlist-clean.
