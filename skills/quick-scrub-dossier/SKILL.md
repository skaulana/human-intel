---
name: quick-scrub-dossier
description: Lightweight structural hygiene pass over a person's dossier. Catches schema violations, stale dates, fragments, embedded to-dos, mis-housed content, and cross-checks with the hit list. Auto-applies trivial fixes, proposes diffs for judgement calls. Runs in seconds; designed for weekly Friday cadence or on demand.
---

# Quick scrub dossier

The dossier rots in two ways: structural and content. This skill is the structural pass. It does not read the log and does not challenge claims; that's `deep-refresh-dossier`. The two are complementary.

## When to load this skill

- The user asks to scrub, tidy, or sanity-check a person's dossier
- The user asks "is the dossier still clean / is it accreting cruft"
- `daily-tend` invokes it on Fridays as part of weekly maintenance
- After a manual edit pass where the user wants the structure validated

## What this skill does NOT do

- It does not validate whether dossier claims are still true against the log. That's `deep-refresh-dossier`, which is heavier and quarterly.
- It does not rewrite the hit list. It only reads it to cross-check.
- It does not change the "Last full review" date - that belongs to `deep-refresh-dossier`.

## Protocol

### 1. Read

- `schemas/direct-report.md` (or `schemas/stakeholder.md` once it lands)
- `people/<name>/dossier.md`
- `people/<name>/hit-list.md`

Do NOT read the log. Log evidence is out of scope.

**Corrections-log guardrail.** The corrections log at the foot of `hit-list.md` (which you've just loaded) is a do-no-harm checklist binding the whole pass: no auto-applied fix or proposed diff may reintroduce a name, spelling, framing, or rating it has already corrected. ("Do NOT read the log" just above means the `log/` directory, not this - the corrections log lives in the hit list.)

### 2. Check

Run these checks against the dossier:

**Hygiene (typically auto-applyable):**

- **Stale placeholders:** any remaining `[needs first-hand input]` or similar TBD markers. Flag for the user to populate or downgrade to a clearer "revisit at next audit" note.
- **Garbled fragments:** orphaned phrases, trailing commas, half-sentences, duplicated words. Sentences that don't complete grammatically.
- **Stale relative dates:** "recently", "this quarter", "last month" without an anchor; "as of <past date>" notes more than a month old.
- **Embedded to-dos:** parenthetical instructions like `(need to monitor)`, `(remember to follow up)`, `(check with X)`. These belong in the hit list, not the dossier.
- **Coaching nudges in observational sections:** `(encourage them to X)`, `(remind them to Y)` in How they work or similar. The observation should stand alone; coaching intent belongs in Growth edges or the hit list.

**Structural (typically propose-diff):**

- **Schema compliance per section:** every section has a defined purpose in the schema. Flag bullets that don't fit:
  - Observation-only sections (How they work, Context to handle with care) should not contain action items
  - Strengths and Growth edges should describe state, not next actions
  - Live threads must follow `At stake / Last position / Next` per the schema
  - Growth edges must follow `Current state / Progress looks like / My support` per the schema, unless the header says `Development level: light`: then expect 2-3 short feedback themes without those sub-bullets, and flag tallies or extra themes instead
- **Section over-accretion:** "How they work" past 7 bullets, or any section that has clearly outgrown its purpose. Propose compaction.
- **Bloat.** Count the words in every bullet and take the file's size. This is the check that stops a dossier quietly growing back between audits.
  - Over ~25 KB: don't compact line by line. Report the size in one line and recommend `deep-refresh-dossier`; skip the per-bullet check.
  - Otherwise, any bullet over 120 words (schema, "Bullet length"): propose a shorter current-state version as a **propose-diff**, longest first, at most three per run. This skill doesn't read the log, so list what the shorter version drops and ask the user to confirm it's logged, or offer to log it through `coprocess-input` first. Never auto-apply one, and never use flag-only for it.
- **Live threads that restate the hit list.** A `Last position:` that reads as task status ("sent", "due Friday", "waiting on X") duplicates a commitment row and goes stale. Propose cutting it back to the strategic position.
- **Mis-housed content:** content that should live in another section. Common cases:
  - Operational specifics with dates in Current quarter focus -> hit list or compressed to initiative level
  - Coaching action ideas in Growth edges -> hit list dev chat queue
  - Workload notes in Context to handle with care that are actually behavioural observations -> How they work
- **Duplicated facts across sections:** the same claim restated. Pick one home.

**Cross-check with hit list:**

- Items in the dossier that look like commitments, deadlines, or queued topics. These should live in the hit list. Flag them.
- Conversely: if the dossier references something tracked in the hit list using stale phrasing ("flag any new release"), simplify to ownership language and let the hit list carry the operational detail.

### 3. Triage findings

Categorise each finding into one of three buckets:

- **Auto-apply:** Mechanical fixes with no judgement call. Examples: fixing garbled fragments where the intent is unambiguous; removing parenthetical `(need to monitor)` or `(TODO)` from observational text; replacing "recently" with a concrete date that exists elsewhere in the dossier.
- **Propose-diff:** Anything that involves restructuring, moving content between sections, filling schema gaps, or rewriting more than a phrase. Output as a unified diff per file.
- **Flag-only:** Things the user needs to fill in themselves. Examples: remaining `[needs first-hand input]` placeholders, missing schema fields where neither dossier nor hit list has the data.

### 4. Output

Lead with a one-line traffic-light summary so the result is scannable:

- 🟢 **Clean** - nothing material; auto-applied N trivial fixes (or zero).
- 🟡 **Minor** - auto-applied N trivial fixes; M judgement-call diffs proposed below.
- 🔴 **Significant** - auto-applied N trivial fixes; M judgement-call diffs and K flag-only items below. Structural drift large enough to warrant attention.

Then:

**Auto-applied** (if any): bulleted list of what was changed, with file and section. Diffs already written.

**Proposed diffs** (if any): per file, unified-diff format. Each diff prefaced with a one-line reasoning.

**Flag-only** (if any): bulleted list of things the user needs to populate or decide.

Hold a tight ceiling: if proposed diffs exceed five distinct changes, the dossier may need a deep refresh instead. Suggest escalating to `deep-refresh-dossier`.

### 5. Apply

- Auto-apply happens before the report is written. Log each auto-applied fix first, tagged `applied`, in that day's `.temp-YYYYMMDD-quick-scrub.local.md` at the repo root, to `quick-scrub-hitlist` step 8's verbatim rule (full before and after, section, person, file `dossier.md`). That makes it undoable, and lets a same-day `deep-refresh-dossier` see what moved.
- Proposed diffs are applied only on the user's confirmation, same per-section approval pattern as `coprocess-input`.
- Do not write to the hit list. If a finding implies a hit list change, flag it for the user to action via `coprocess-input` or directly.

## What to push back on

- If the user asks to skip the auto-apply category and review everything, do so - but note that scrub is meant to be cheap, not ceremonious. Most weeks should be 🟢.
- If a finding feels like it should be a content challenge (e.g. "this claim contradicts recent log entries"), say so and recommend `deep-refresh-dossier` rather than trying to handle it here.

## What to avoid

- Don't reach for the log. If you're reaching for it, you're using the wrong skill.
- Don't propose stylistic rewrites that don't change meaning. The dossier is the user's voice; the scrub is for structural defects, not prose preferences.
- Don't accumulate every minor observation across runs. Each run is stateless; the scrub finds what's there today.
