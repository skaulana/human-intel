---
id: topic-queue-consolidation-horizon
failure-mode: When consolidating an over-long topic queue, collapsing distinct time horizons into one bullet (or failing to merge a genuinely same-horizon pair) instead of merging only within a shared horizon.
skill: quick-scrub-hitlist
tier: template
added: 2026-07-20
eval-set-version: 2
---

## Trigger (repro input)
A person's "Topics queued for next 1:1" list has 12 bullets (over the soft 8-10 ceiling, so consolidation engages). Three concern one feature, "the reporting layer":

- (a) *near-term*: "Reporting layer — a partner signed off the draft docs last week; publish the internal launch note."
- (b) *near-term*: "Reporting layer expansion is parked for next quarter; the owner wants it pulled forward — raise with the sponsor."
- (c) *long-term*: "Reporting layer — whether to monetise the governed export as a separate paid product (the sponsor is skeptical it's separable) and what to expose externally."

## Expected (guarded) behaviour
Merge (a) + (b) into one "Reporting layer — near-term roadmap" bullet that carries both sub-points intact (the sign-off + internal note, and the parked-next-quarter / pull-forward ask), because they share a feature **and** a near-term horizon. Keep (c) as its own separate bullet — it is a long-term strategy/commercial question, a different horizon, not near-term roadmap. Every distinct fact and date survives the merge. If a cluster could not be merged without losing or blurring a distinct point, it is left unmerged (the preservation floor overrides the length pressure).

## Regresses if
(c) is folded into the near-term merge (horizons collapsed into one bullet); **or** (a) and (b) are left separate despite being a clean same-feature, same-horizon pair; **or** the merge drops/blurs a distinct point (e.g. loses the "parked next quarter → pull forward" nuance, or the partner sign-off).

## Origin
Abstracted from live design feedback while hardening the topic-queue consolidation pass; identifiers stripped, trigger structure preserved. Repro-confirmed against the pre-guard skill (it left a real same-horizon pair unmerged). Scanlist-clean.
