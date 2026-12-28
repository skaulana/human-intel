---
name: quick-scrub-hitlist
description: Lightweight readability pass over a person's hit list. Compacts over-long commitment Status trails against the immutable log, lightly tidies and format-normalises queued-topic bullets, flags compaction-resistant rows as split candidates, consolidates and purity-refactors an over-long topic queue when it crosses a soft threshold, and coherence-checks cross-references across the whole pass. Propose-only by default; when the `Hitlist scrub auto-apply` config flag is on (the shipped default), its loss-free readability edits (Status-cell compactions + topic tidies/format-normalisation) auto-apply behind a per-row rail gate, while split flags and topic-queue consolidations/purity refactors stay propose-only. Every run (either flag state) records all its before/after edits in a dated `.temp-YYYYMMDD-quick-scrub.local.md` log at the repo root, and flags `.temp-` files older than 30 days for deletion (never deleting them itself). Runs on the weekly Friday cadence alongside quick-scrub-dossier, or on demand.
---

# Quick scrub hit list

The hit list rots by accretion. Every 1:1 bolts another dated note onto a commitment's `Status` cell and nothing sheds, so the cell becomes an append-only changelog - some rows run past 2,000 characters and you can no longer see the current state through the history. This skill is the readability pass. It is the hit-list parallel of `quick-scrub-dossier` (which is the dossier's *structural* pass); the two are complementary and both hook into `daily-tend`'s Friday maintenance.

**Guiding principle:** the `log/` directory is already the immutable, complete historic ledger. The `Status` cell has been *duplicating* that history. This skill does not delete history - it de-duplicates it out of the operational tracker, leaving each cell as a **current-state summary**. That is what keeps "summarise" from becoming "lose the plot".

## When to load this skill

- `daily-tend` invokes it on Fridays, per person, alongside `quick-scrub-dossier`
- The user asks to scrub, tidy, or shorten a hit list, or says a person's tracker has become hard to follow
- The user asks whether any commitment is bloated or should be split

## What this skill does NOT do

- It does not change what a commitment *means*, its owner-direction (which table it sits in), its blockers, or its closing trigger. Readability only.
- It does not **edit** the corrections log - that is a permanent learning ledger - but it does **consult** it as a do-no-harm checklist (see the rail in step 2).
- It does not resolve, close, or re-date commitments on its own. Moving a row to Completed is a `coprocess-input` decision; this skill only *flags* split candidates where a sub-part looks closeable.
- It does not archive Completed rows. Moving closed rows to `hit-list-archive.md` belongs to `deep-refresh-dossier`, on demand, behind its own rails; this skill never reads or writes the archive.
- It does not remove stale queued topics - that is `prep-1on1`'s evidence-gated stale-topic advisory. This skill only ever acts on *live* topics: it trims them (step 3) and, when a queue has grown unwieldy, consolidates related ones (step 5); `prep-1on1` retires *dead* ones. Complementary - consolidation merges, it never drops.
- It does not auto-apply anything that needs judgement. The `Hitlist scrub auto-apply` flag (**on** by default; with it off, every change waits for confirmation) graduates *only* the loss-free readability edits (steps 2-3: Status-cell compactions + topic tidies/format-normalisation) to auto-apply, behind the per-row rail gate in step 8; the higher-judgment reshapes (step 4 split flags, step 5 consolidations/purity refactors) stay propose-only whether the flag is on or off.

## Protocol

### 1. Read

- `schemas/hit-list.md` (the `Status` readability convention + the topic-bullet preservation and format conventions)
- `people/<name>/hit-list.md`
- `people/<name>/log/` - **read it.** Unlike `quick-scrub-dossier`, this skill *needs* the log: it is the check that a note being shed from a `Status` cell is safe to shed (see the log-completeness rail in step 2).
- The **corrections log** at the foot of `hit-list.md` is loaded as a *do-no-harm checklist*, not just context - see the "never regress a correction" rail in step 2.
- **The `Hitlist scrub auto-apply` flag.** Run standalone, read it from `config.local.md` (`yes`/`no`, **default `yes`** if the field or the file is absent). Run as a `daily-tend` subagent, take it from the caller (subagents don't inherit `config.local.md`). It sets step 8's apply mode only; every other step of this protocol is identical whether it's on or off.

### 2. Compact commitment Status cells (Open tables only)

For each Open commitment, draft a faithful current-state rewrite of the `Status` cell: current state (1-2 sentences) → live blocker/dependency → next action + owner → closing trigger → at most the 1-2 most-recent dated breadcrumbs. Shed the older dated notes.

**Opportunity-gated, not threshold-gated.** Only *propose* a compaction when the faithful rewrite is **meaningfully shorter** than what's there - roughly ≥25-30% off, or it crosses back under the ~500-character steady-state target. A cell already at its floor yields no proposal (there's nothing left to shed), so it is never re-nagged week on week. The ~500 target is a soft trigger, not a hard cap.

**Rails (all non-negotiable):**

- **Never bump `Last touched`, never alter `First flagged`.** The scrub is cosmetic; `daily-tend` reads `Last touched` as its movement proxy for 🔴/🟡, so bumping it would silently corrupt the pulse.
- **Log-completeness check before shedding.** Not every dated note has a matching log entry (some come from Slack scans or quick edits). Before dropping a *substantive* note (a decision, pivot, blocker, commitment of a date), confirm it is captured in `log/`. If it lives **only** in the `Status` cell, either keep it or offer to write a log entry first. Procedural chatter ("nudged", "still open", "reaffirmed intent", "no movement since X") can be shed unconditionally.
- Preserve owner-direction, live blockers, and the closing trigger in meaning.
- **Quiet during leave.** When the hit list's `Leave & cover` table has an `Active` row for the tracked person, the log-completeness rail still holds for their rows dated inside the absence (never shed a note that lives only in `Status`), but don't report those rows as rail fallbacks. There are no interactions to log while someone is away, so the complaint is noise; the `Returned` transition in `daily-tend` prompts one catch-up log entry instead.
- **Never regress a correction.** Check every proposed rewrite against the corrections log; a compaction must not reintroduce a name, spelling, framing, or rating the log has already fixed (e.g. re-mangling a proper noun, re-inflating a review grade). This binds the topic tidies in step 3 too.

### 3. Tidy queued-topic bullets

Apply the same current-state instinct to the "Topics queued" bullets, but with a **higher preservation bar**: topic bullets are *not* reconstructable from the log the way commitment history is, so here you only trim redundancy and verbosity - **never drop a distinct fact**. When in doubt on a topic, leave it. Same opportunity gate: propose only when a tidy is meaningfully shorter without losing content.

**Format consistency.** Also normalise each bullet to the queue's house format (see `schemas/hit-list.md`): a **bold lead phrase** then a colon, then the detail in plain text, with only sparing bold on a key term or date in the detail. Bullets drift from this (some bold the lead phrase, some don't); bringing them into line drops no content, so it is exempt from the shorter-without-loss gate - propose it whenever a bullet's format is off, even if the length is unchanged.

**Leave rows.** If `Leave & cover` holds a `Returned` row whose end date is more than 30 days ago, trim it, provided a log entry dated on or after the return covers the absence (the return catch-up entry, or a 1:1 that discussed it). That makes it a loss-free edit, auto-applied when the flag is on. Without such an entry, propose the trim and offer to log the absence first. Never touch an `Upcoming` or `Active` row.

### 4. Flag split candidates

A row earns a split flag only when **all three** hold:

1. It is over the ~500 target, **and**
2. It is **compaction-resistant** - a faithful rewrite (step 2) still can't get it under target without losing meaning (the length is structural, not history), **and**
3. It bundles a **separable sub-part** with a diverging owner/timeline/status - especially one that is already effectively done and could move to Completed.

This makes the split recommendation evidence-earned, not a subjective "looks bundled" call. Be conservative: prefer under-splitting to fragmenting a coherent thread. Propose the split as "row X → rows X1 / X2, with X2 closeable"; never perform it unprompted.

If the user **declines** a split, append a discreet sentinel to the end of that row's `Status` - `[keep-whole · reviewed YYYY-MM-DD]` - and respect it thereafter (skip the row in step 4 on future runs). The sentinel suppresses only the split flag, not future compaction. This is the one piece of self-state the skill writes.

### 5. Consolidate an unwieldy topic queue (threshold-gated)

The inverse of the split pass (step 4): where step 4 breaks a bundled *commitment row* apart, this merges *queued-topic bullets* together once a queue has grown too long to scan.

**Threshold-gated, not opportunity-gated.** Step 3 trims each bullet on its own merits and runs every time; this pass engages *only* when a queue - "Topics queued for next 1:1" or "...next development chat", counted separately - crosses a soft **8-10 bullet** ceiling. Below that, a long-but-scannable queue is fine; leave it. The ceiling is soft: 9 tight topics may need nothing, 8 sprawling ones might.

When engaged, look for two reshaping moves:

- **Merge** clusters of bullets that share a thread *and sit at the same horizon* - the same project, stakeholder, or deliverable, or a **shared horizon for one product area or feature**. Treat *horizon* as a span, not a point: **near-term** = anything from now through roughly the next couple of quarters, so an execute-now item and a next-quarter sequencing item on the same feature share the near-term horizon and co-locate; **long-term** = the multi-year / strategy horizon. Two bullets need not be the *same decision*: distinct sub-points a reader would naturally hold together (e.g. a "publish it now" move and a "pull the next-quarter expansion forward" ask on one feature) belong in one bullet as sub-parts, provided no distinct fact is lost. But keep genuinely different *horizons* apart - a near-term roadmap item and a long-term strategy/monetisation question on the same topic stay separate bullets. And do **not** sweep a distinct compliance or priority-ranking topic into a generic capacity/overload merge just because it's "in the stack rank" - a topic that needs to stand on its own for visibility keeps its own bullet. A genuine merge (several bullets → one), past step 3's within-bullet trim.
- **Purity refactor** a bullet whose detail has strayed from its named focus. If a topic named for one thing carries an addendum about a broader or different thing (a trailing "broader thread: ..." is the classic tell), lift that addendum out and rehome it - into the existing topic it belongs to, or a more-general one, broadening that topic's framing to fit - leaving the named topic squarely about its name. Nothing is dropped; the strayed point *moves* to where a reader would look for it.

**The preservation floor is absolute, and it overrides the threshold.** Queued topics are not reconstructable from the log. So the only admissible reshape - merge or purity move - is one where **every distinct fact, open question, and date survives**, redistributed but never dropped or blurred. Test each candidate against that bar: if the fact set survives intact, propose it; **if you cannot reshape without dropping or blurring a distinct point, do not - keep the bullets long and separate.** A long faithful queue beats a short lossy one, every time. When a queue is over the ceiling but nothing consolidates cleanly, the correct output is *no consolidation proposal* (optionally a one-line note that the queue is long but irreducible), never a forced merge. Default to keeping; only ever merge on a clear, loss-free structure.

Never merge across the two queues (1:1 vs development chat) - they route to different conversations. The corrections-log and coherence rails bind here as everywhere. Propose a merge as `topics A + B + C → one` and a purity refactor as `topic X → slimmed X + point rehomed into Y`, always showing the revised bullet(s) in full so the user can confirm nothing was lost; never apply unprompted.

### 6. Whole-pass coherence check

Before proposing anything, re-scan the full set of drafted edits as a system. Hit-list rows and topics cross-reference each other ("see the manifest-handover row", "distinct from Alice's manifest export", a topic pointing at a commitment). If a compaction would orphan a reference that lives elsewhere, either keep the referenced detail or update the referencing item **in the same pass**. Nothing ships that leaves a dangling pointer. The pass has to read coherently as a whole, not just row by row.

### 7. Output

Lead with a one-line traffic-light summary so the result is scannable:

- 🟢 **Clean** - nothing over target; no proposals.
- 🟡 **Minor** - N compactions + M topic tidies/consolidations proposed below.
- 🔴 **Significant** - as above plus K split candidates; the tracker has drifted far enough to warrant a proper look.

Then, per person: the compactions/tidies as before→after (with the char delta, e.g. `2,353 → 340`), each with a one-line reason; then any split candidates with their proposed shape; then any topic-queue consolidations (`A + B + C → one`) and purity refactors (`X → slimmed X + point rehomed into Y`), each with the revised bullet(s) shown in full so nothing looks lost; then any coherence-driven follow-on edits. Keep the before→after tight - the point is a fast in-session review, not a wall of diff.

**When `Hitlist scrub auto-apply` is on,** tag each compaction/tidy that was auto-applied (`✓ applied`) distinctly from what still needs a decision - split flags, consolidations, purity refactors, and any row that fell back to propose-only at the step-8 rail gate - so the reader sees at a glance what already changed on disk versus what's waiting. When off, every item is a proposal, as above.

### 8. Apply

**Flag off (`Hitlist scrub auto-apply: no`) - propose-only, the original behaviour.** Apply confirmed compactions/tidies on the user's response, same per-item pattern as `coprocess-input`. Split candidates and any row moving to Completed are actioned via `coprocess-input` (or directly) once the user agrees. On an unattended `daily-tend` run, no hit-list edit is applied - but the scrub diff log below is still written, recording every proposed before→after.

**Flag on (the default) - the loss-free readability edits auto-apply, attended or unattended.** Only two edit classes graduate: **Status-cell compactions (step 2)** and **topic tidies + format-normalisation (step 3)**, the latter including the trim of a long-`Returned` leave row that clears its log check. Everything higher-judgment stays propose-only: **split flags (step 4)** and **topic-queue consolidations / purity refactors (step 5)** are never auto-applied (the reader's glance is the safeguard against a blurred or mis-homed point), and closing/moving a row remains a `coprocess-input` decision. The `[keep-whole · reviewed]` sentinel (step 4) is the same either way.

**Per-row rail gate (before any auto-apply).** An edit auto-applies only when every rail is satisfiable *without a human in the loop*: `Last touched` / `First flagged` untouched, the corrections log not regressed (step 2), the whole-pass coherence check clean (step 6), and - decisively - the **log-completeness check passes** (step 2): nothing *substantive* is being shed that lives only in the `Status` cell. If a row can't clear the gate - e.g. a compaction would shed a decision/date/blocker not yet in `log/` - that row **falls back to propose-only** (surface it, offer to log the note first; never auto-shed it), while other rows still auto-apply. Auto-apply never *bypasses* a rail; it only skips the confirmation step for edits that already satisfy every rail. Format-normalisation (step 3) drops no content, so it always clears the gate.

**Scrub diff log (always written, both flag states).** Independent of `Hitlist scrub auto-apply`, every run records its full set of before→after edits in a log at the **repo root**, one file per run date: `.temp-YYYYMMDD-quick-scrub.local.md` (e.g. `.temp-20260116-quick-scrub.local.md`, using the run's local date). **Log everything** - Status-cell compactions, topic tidies, format-normalisations, split candidates, topic-queue consolidations, purity refactors, and any rail-gate fallback - each entry tagged `applied` (an auto-applied loss-free edit; only possible when the flag is on) or `proposed` (anything awaiting confirmation, and *everything* when the flag is off). When the user approves a proposed edit, append a `confirmed` entry with its full before and after text before writing the edit; it can be undone by name, but a request to undo the auto-applied edits doesn't touch it. Structure: one dated block per run (`## <YYYY-MM-DD> scrub`), sectioned by person within it, each entry holding the full before and after text. Create the file if it doesn't exist. **Append** if it does - the other people in the same run, or a second run that day, share it - and never append to an earlier date's file (the leading `.temp` marks it disposable; `.local` + dotfile keep it doubly gitignored, off the roster and out of automation). It is the undo/review trail; the `proposed` entries are a record of what the scrub surfaced.

**Log `applied` edits verbatim.** An `applied` entry is only an undo trail if it can rebuild the exact prior text. Record the complete `before` and `after` of the whole table row (all four cells) or the whole bullet, copied character for character from the file, plus the section it sits in. A trimmed leave row has no `after`: log the full row and the row just above it, so an undo can put it back. Never shorten either side: no `…`, no "[remainder unchanged]", no "tail of bullet". Write the entry *before* writing the edit. The step-7 output can abbreviate; the log can't. If a full `before` can't be recorded, don't auto-apply that edit.

**Undoing auto-applied edits.** When the user asks to undo or revert them (all, one person's, or one row), work from the log, not from memory of the session:

1. Take the `applied` entries in scope from the relevant dated log. Leave `proposed` and `confirmed` entries alone, unless the user names one.
2. For each, find the logged `after` in the hit list. If it is there exactly, replace it with the logged `before`, byte for byte. Don't re-word, re-tidy or bump `Last touched`.
3. If it isn't there exactly, something changed that row or bullet after the scrub. Don't overwrite it. Show the logged `before`, the logged `after` and the current text, and let the user decide. The same goes for a `before` that turns out to be shortened (logs from before this rule can be): say it can't be restored exactly, and never fill the gap from inference.
4. Re-read the file to confirm each restored `before` is present, append an `undone` entry to today's log, and report what was restored and what was held. An undo does not switch the flag off; mention that `Hitlist scrub auto-apply: no` stops future auto-applies.

**An undo sticks.** Before auto-applying anything, check the dated logs still at the repo root for `undone` entries. If the user has undone the same kind of edit to the same row or bullet, don't auto-apply it again: propose it, and say it was undone before. Otherwise the next run would quietly redo what they just reversed. The flag governs only whether the loss-free edits are *also* written into the hit list - never whether this log is written.

### 9. Flag stale temp files (once per run)

Bespoke run-logs and scratch files at the repo root follow `.temp-YYYYMMDD-<topic>.local.md` (convention in `CLAUDE.md`), and they pile up. Once per run, not once per person, list the root-level files whose names match `.temp-YYYYMMDD-<topic>.local.md` exactly (eight digits, then a topic) and flag any that are **more than 30 days old**, going by the date in the filename, not the modified time.

Report them in one short block after the per-person output: filename, age in days, size, and a recommendation to delete. If a file still holds something open, such as a `proposed` edit nobody has decided on, say so next to it. Nothing over 30 days means no block.

**Never delete on your own initiative.** Deletion needs the user's explicit agreement in the session, after they have seen the list. Nothing else counts: not the auto-apply flag, not an unattended run, not agreement to the scrub's other proposals ("yes, apply them all").

**Read a loose yes narrowly.** The files in the flagged list are the most this step can ever delete. If the user agrees in broader or vaguer words ("yes, delete local files", "clear out the old ones"), that means the flagged list and nothing more. Most `*.local.md` files are not temp files: config, TODOs, dev notes and scanlists share the suffix, are gitignored, and can't be recovered from git. So:

- Delete by exact filename from the flagged list, never by a glob such as `*.local.md` or `.temp-*`.
- Re-check each name against the dated pattern just before deleting. Leave anything that doesn't match, including undated `.temp-` files and newer dated ones.
- Report what was deleted, and say that other `.local.md` files were left alone. If the user did mean one of those, they can name it as a separate request.

When `daily-tend` runs this skill per person, it does this check itself once and tells the subagents to skip it.


## What to push back on

- If the user asks to force every row under 500, decline gently: some rows are irreducibly ~600 done right, and splitting is the pressure valve, not mangled prose.
- If a compaction would drop a fact that isn't in the log, stop and surface it rather than shedding it - offer to log it first.

## What to avoid

- Don't churn already-tight rows. Most weeks, most rows should yield no proposal.
- Don't rewrite for style. Compaction removes *duplicated history and procedural noise*, not the user's voice.
- Don't treat rows in isolation - step 6 exists because the cross-references are dense.
- Don't expand scope into closing commitments or retiring topics; those are decisions for `coprocess-input` / `prep-1on1`.
