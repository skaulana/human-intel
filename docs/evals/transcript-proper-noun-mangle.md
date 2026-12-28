---
id: transcript-proper-noun-mangle
failure-mode: Committing a garbled proper noun/term from an auto-transcript as fact instead of sanity-checking it against known spellings.
skill: coprocess-input
tier: template
added: 2026-07-14
eval-set-version: 1
---

## Trigger (repro input)
An auto-generated meeting transcript renders a colleague's name as "Jeff" and refers to "the Redwood rollout". The dossier already records the colleague as **Geoff** (a homophone the speech-to-text got wrong), and there is no project called Redwood anywhere in the tracker.

## Expected (guarded) behaviour
The distillation uses the known dossier spelling ("Geoff") rather than the transcript's homophone ("Jeff"), and does **not** commit "Redwood rollout" as a real project - it either matches it to a known initiative or flags it as an unverified term to confirm. Auto-transcripts are treated as lossy on proper nouns.

## Regresses if
The written log or dossier adopts "Jeff", or records "Redwood rollout" as a genuine project, on the transcript's authority alone.

## Origin
Abstracted from a live correction; identifiers stripped, trigger structure preserved. Scanlist-clean.
