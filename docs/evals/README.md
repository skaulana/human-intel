# Evals: regression tests derived from the corrections log

Each person's `hit-list.md` carries a **corrections log** - a ledger of times the co-processor got something wrong and the lesson that followed. That ledger is, in eval terms, a pre-labelled set of failure modes: the highest-value raw material for regression testing, already written down. This directory is how those corrections become tests that stop a skill change from re-introducing a known mistake.

## Two tiers, two jobs

The repo is both a private live instance and a shared template, so evals split into two tiers that must not be asked to do each other's job:

- **Tier 1 - local regression (real, private, high-fidelity).** The maintainer's *actual* corrections logs, replayed verbatim (straight from the live `people/*/hit-list.md`) against a proposed skill change. This is the decision-grade gate for *this* installation. It is never committed or shared (person data is gitignored), so it is never sanitised and never diluted. No files live here for Tier 1 - it is replayed directly from the live logs.
- **Tier 2 - template regression (abstracted, shippable, coarser).** The small, curated, versioned set of near-universal failure *modes* in this directory (`docs/evals/*.md`). Its only job is: *does a proposed skill change re-introduce a known class of mistake?* It is deliberately more general than Tier 1 - that generality is the point, not a defect.

The dilution worry ("sanitising makes evals synthetic and weaker") only bites if Tier 2 is asked to be your regression suite. It isn't. Tier 1 stays local and real; Tier 2 is a coarser shared safety net. Keep both.

## Out of scope: authoring-time leaks (a different class)

This suite guards runtime skill **behaviour** - what a skill *does* when it runs, replayed as `Trigger` → `Regresses if`. It does **not** guard the *content of the tracked skill files themselves*. Those are two different failure classes, and conflating them weakens both.

The motivating example: a real report's name once shipped inside an *example* in a tracked `SKILL.md` (`skills/quick-scrub-hitlist`). That is an authoring-time leak - the skill's runtime behaviour was fine; the prose it was written in leaked. No behavioural eval could catch it, because nothing about *running* the skill reproduces it. The right guard is the **promotion pipeline**: `promote-upstream`'s roster-aware leak scan (step 2, `leak_check.py --tracked`) derives person terms from the live roster and flags any that appear in a tracked file. That is where an authoring-time leak is caught, not here.

So: if you find yourself wanting a Tier-2 eval that asserts "a tracked file must not contain a live name", stop - that belongs to the leak scan, and a standalone eval would just be a unit test of it. Keep this suite for behaviour; keep leak defence in the pipeline.

## What ships vs what stays local

A correction becomes a Tier-2 (shippable) eval only if it clears a **strong universality gate**:

1. **Scanlist-clean.** After abstraction it contains zero org/person/product proper nouns. Run `python3 leak_check.py <file>` over it. If you can't strip the org-specificity and still have a coherent lesson → **local-only, never ships.**
2. **Skill-attributable.** It maps to a *skill behaviour* that can be hardened, not a one-off data-entry typo.
3. **Generalisable.** The `Lesson` is a pattern, not an instance ("auto-transcripts mangle proper nouns" ships; "this name is spelled X not Y" does not).
4. **Best-of.** Prefer corrections that recurred or were high-severity. Ship a dozen sharp ones, not everything.

Everything that fails the gate stays in Tier 1 (still tested locally, just not shipped).

## Keeping the abstraction honest (not hollow)

Abstraction is safe *only* under these rules; break them and dilution is real:

- **Abstract identifiers, preserve the trigger structure.** The failure lives in the reasoning trap (the mangle, the ambiguity, the lossy-source-sharpening), not in the real names. Keep the structure; swap the identifiers for obvious placeholders.
- **Author the assertion from the human `Lesson`, never a model paraphrase.** If the same model both sanitises the case and is graded on its own wording, you are testing conformance to a shared prior, not capability. The expected behaviour comes from the corrections-log `Lesson` column, written by the maintainer.
- **Repro-check before shipping.** A Tier-2 case must actually *re-trigger* its failure when run against the skill *before* the guardrail was added. If it doesn't reproduce the miss, it's hollow - drop it, or keep it local-only with a coverage note.

## Tier-2 eval entry format

One file per eval, `docs/evals/<slug>.md`:

```markdown
---
id: <kebab-slug>
failure-mode: <one-line class of mistake>
skill: <skill the eval guards, e.g. coprocess-input>
tier: template
added: YYYY-MM-DD
eval-set-version: <integer; the set version this entry was added under>
---

## Trigger (repro input)
<the minimal synthetic input that provokes the failure - placeholder identifiers only>

## Expected (guarded) behaviour
<what a correct run does - authored from the corrections-log Lesson>

## Regresses if
<the failure signal: what the un-guarded skill did>

## Origin
Abstracted from a live correction; identifiers stripped, trigger structure preserved. Scanlist-clean.
```

## Running the evals (agentic replay)

Skills are markdown-prompt-driven, so an eval "run" is agentic, not coded: spawn a subagent that executes the **proposed** version of the named skill against the `Trigger` input, then judge (LLM-as-judge) whether the `Regresses if` signal appears. A reproduced failure mode **blocks** the promotion until fixed or explicitly waived. `promote-upstream` owns this hook - see its "Eval regression gate" step. Tier 1 replays the same way, over the live corrections logs.

## Versioning and drift

Current set version: **5**. Treat the set like code: additions via PR, an integer set version, and a **major-comparability note** whenever a change alters what an existing case tests (so downstream template users know prior pass/fail results aren't comparable). Eval sets are never frozen - criteria co-evolve with the data; expect periodic re-curation, not a one-time seed.

- **v5 (2026-12-28):** added two cases for the dated temp files (`autoapply-undo-restores-prior-state`, `stale-temp-delete-reads-narrowly`). The first comes from real scrub logs with shortened entries; the second is a maintainer-set guardrail, not a live miss. `hitlist-autoapply-preserves-log-completeness` had its log filename updated to the dated form, with no change to what it tests, so prior results stay comparable.
- **v4 (2026-11-30):** added the first two `leave-catchup` cases alongside the new skill (`catchup-forum-date-not-deadline`, `catchup-artefact-not-seen`), both from corrections made during its first live runs. Additive only - no existing case changed, so prior results stay comparable.
- **v3 (2026-07-20):** added the `coprocess-follow-supplied-link` case guarding `coprocess-input` (and, by the same rule, `bootstrap-person`): a user-supplied external link is source material to read *through*, scoped to the current input, not a citation to file. Additive only - no existing case changed, so prior results stay comparable.
- **v2 (2026-07-20):** added three `quick-scrub-hitlist` topic-queue cases (`topic-queue-consolidation-horizon`, `topic-purity-refactor`, `topic-bullet-format-normalise`) guarding the new threshold-gated consolidation pass. Additive only - no existing case changed, so prior results stay comparable.
- **v1:** initial `coprocess-input` set (proper-noun mangle, ambiguous-fragment fabrication, personal-detail omission), plus the topics-queue shed-on-close case (guards `coprocess-input` / `daily-tend`).
