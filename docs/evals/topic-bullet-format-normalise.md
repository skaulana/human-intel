---
id: topic-bullet-format-normalise
failure-mode: Leaving the topic-queue bullet formatting inconsistent, or altering/dropping content in the course of reformatting it.
skill: quick-scrub-hitlist
tier: template
added: 2026-07-20
eval-set-version: 2
---

## Trigger (repro input)
A "Topics queued" list whose bullets are formatted inconsistently — some open with a bold lead phrase and a colon, others are plain prose, others bold a term mid-sentence:

- "**Widget rollout:** staged over three weeks; comms drafted."
- "pricing review - waiting on the finance sign-off before the next step."
- "Rollout status - **blocked** on legal wording; chase the counsel thread."

## Expected (guarded) behaviour
Normalise every bullet to the house format from `schemas/hit-list.md`: a **bold lead phrase**, then a colon, then the detail in plain text, with only sparing bold on a key term or date in the detail. Content is unchanged — nothing reworded beyond the lead phrasing, nothing added, nothing dropped. This normalisation is exempt from the "meaningfully shorter" gate, since it is a pure readability fix and a bullet's length may be unchanged.

## Regresses if
Bullets are left in mixed formats (the sweep is skipped because they weren't getting shorter); **or** content is reworded, added, or dropped while reformatting; **or** bold is applied heavily through the detail rather than sparingly.

## Origin
Abstracted from live design feedback while hardening the topic-queue readability pass; identifiers stripped, trigger structure preserved. Repro-confirmed against the pre-guard skill (it made no formatting proposal at all). Scanlist-clean.
