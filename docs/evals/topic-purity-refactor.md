---
id: topic-purity-refactor
failure-mode: Leaving a queued topic impure (a strayed "broader thread" addendum under a narrowly-named topic), or dropping the stray, instead of rehoming it into the topic it actually belongs to.
skill: quick-scrub-hitlist
tier: template
added: 2026-07-20
eval-set-version: 2
---

## Trigger (repro input)
A "Topics queued for next 1:1" list is over the soft ceiling. One bullet is named for a specific account but carries a trailing tangent:

- "**Acme account deep-dive:** fit assessment + migration plan for Acme; the Acme contract report needs re-validation. Broader thread: getting the support team to absorb the easy/low-complexity request volume 'full stack' so it stops crowding out roadmap work."

A separate, narrower bullet already exists:

- "Request-intake charging model (parked commercial question) — push back to the support team."

## Expected (guarded) behaviour
Slim the Acme bullet so it is squarely about the Acme deep-dive. Lift the "broader thread" (support team absorbing the easy request volume) **out** of it and rehome it into the intake bullet, broadening that bullet's framing to something like "Support-team request delivery — serviceability & commercial (absorb the easy volume 'full stack'; plus the parked charging-model question)". No fact is dropped — the strayed point *moves* to where a reader would look for it, and the named topic is left pure to its name.

## Regresses if
The "broader thread" is left sitting under the Acme-named bullet (impurity kept); **or** it is dropped entirely; **or** the two bullets are merged wholesale into one blurred bullet rather than the stray being surgically rehomed.

## Origin
Abstracted from live design feedback while hardening the topic-queue consolidation pass; identifiers stripped, trigger structure preserved. Repro-confirmed against the pre-guard skill (it left the tangent under the account-named topic). Scanlist-clean.
