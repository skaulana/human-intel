---
name: coprocess-input
description: Take raw input about a person (transcript, notes, observation, freeform recall) and distil it into the dossier system. Always follows the read-then-write protocol; never writes to the dossier without proposing the diff first.
---

# Co-process input

This is the core skill. Anytime the user drops something about a person, this is what runs.

## When to load this skill

- The user pastes a transcript or notes and references a person
- The user describes an interaction in freeform ("just had my 1:1 with Alice...")
- The user shares an observation about how someone is showing up at work
- The user pastes a chat thread and asks to log it
- The user drops a file into `inputs/` (root-level drop-zone, shared across people) and asks to process

If unsure which person the input is about, ask before doing anything else. If it covers several tracked people (a group meeting, a three-way), ask which of them to process it for, also before reading anything.

If the person has no `people/<name>/` folder yet, this is a cold start - use `bootstrap-person` to seed the tracker first, then come back here for the per-entry log backfill (oldest-first) once the seed exists.

## The 4-step protocol

### 1. Read

Before any writing or proposing, load:

- `CLAUDE.md` (project rules)
- `docs/ethics.md` (what stays out)
- `schemas/direct-report.md` (for direct reports) or `schemas/stakeholder.md` (for stakeholders)
- `people/<name>/dossier.md` (the current strategic view)
- `people/<name>/hit-list.md` (especially the corrections log at the bottom)
- The 5 most recent files in `people/<name>/log/`
- `people/<name>/hit-list-archive.md`, **only** when something you're reading says "see Completed: ..." and the row isn't in `hit-list.md`. Never write to the archive; only `deep-refresh-dossier` does.
- **Any external link or resource the user supplies as part of the input you're co-processing** (a shared doc, transcript, thread, ticket, page, recording). This *is* the material to distil, so follow it through and read the full contents before ingesting - use whatever tool reads that resource type: WebFetch for a public URL, the matching connector for a Notion / Google Doc / Slack / Jira / Gong link, the browser if nothing else fits. Read through anything nested that the user is plainly relying on - a Slack message that links out to a doc -> read both; a thread with replies -> read the replies - not just the landing view. **Scope this to the current input.** A link that appeared earlier in the conversation for a different purpose (e.g. a patch you reviewed during `daily-tend` before the user pivoted to co-processing) is *not* part of what you're distilling now - don't read it in and don't cite it. If a link can't be accessed (gated, dead, permission error), say so in the proposal rather than guessing at its contents.

Do not skip this step. Misreads happen when the agent treats input as standalone instead of in context - and a supplied link filed unread is the same failure.

### 2. Ingest

Take the input. Draft the log entry to the format defined in `schemas/log-entry.md`.

A log entry should be tight: 3-5 bullets on what happened, decisions if any, 1-2 bullets on what's worth carrying into the dossier or hit list. The log stays factual; durable interpretation flows into the dossier via the Propose step. Snapshot observations not yet ready for the dossier sit in the Signal section tagged `log only for now`.

The header is just the date and title (interaction type lives in the title / slug, not a separate field). If the user provided an external source link (e.g. an external transcript or shared doc) - which you will already have read in full during step 1 - cite it in a `References` section at the foot of the entry, and let its actual contents inform the distillation. External links only; local `inputs/` files are not linked. If the source had a questionable reliability issue (e.g. unreliable transcript attribution), add a single italic line under the title starting `Source quality note:`; omit it when the source was clean.

If the input contains content covered by the "what stays out" list in `docs/ethics.md`, omit it from the log entry. Note the omission to the user in the proposal step.

**Inputs that cover several tracked people** (a group meeting, a three-way, a thread with two reports in it). Once the user has said which people to process it for (asked up front, see "When to load"), run step 1 for each of them and treat it as one input per person: a separate log entry in each person's `log/`, each written from that person's angle, and a separate proposal block per person. Attribute anything you carry across ("in the 12 May team sync, Bob said Alice's draft was..."), so that one person's read of another lands as *their* read, not yours. Don't carry content *about* someone who has no folder; naming them in a role (the cover owner, the person whose read you're attributing) is fine. Group dynamics that aren't about any one person stay in the Signal sections; there's no group dossier.

**Challenge the read when the source disagrees.** Default to synthesis. But when the user's framing of the input and the input itself diverge in a way you can point to ("you called that pushback; the transcript reads like a clarifying question: <the line>"), say so in the proposal, quote the evidence briefly, and propose the entry on the source's reading unless the user overrules. This is about what happened, never about names: auto-transcripts are lossy on proper nouns, so prefer the tracker's known spelling of a person, team or product, and flag a term that matches nothing in the tracker as unverified rather than committing it. Nor does an auto-transcript or auto-generated notes outrank the user on a rating, a date, a figure or a "not": those are misheard just as easily, so say what differs, ask, and record neither as settled until they answer. And before reading a "yep" as a change of position, check what exactly was agreed to. No textual evidence, no challenge: you're not second-guessing the user's memory of a conversation you only have notes from.

**Leave ambiguity unresolved.** A vague reference ("the mandated thing for next quarter", "that issue from before") stays as an open question in the Signal section unless the input or the tracker pins it down. Don't map it to a tracked item because it would fit. Ask about it in the proposal; if it's still open afterwards and it names a piece of work or a deadline, propose a queued 1:1 topic for it too, because nothing chases a question that lives only in the log. For a garbled word, try the tracker's own vocabulary and abbreviations before calling it unrecoverable.

**Partial dates.** Resolve a date with no year ("3-14 August") to its next occurrence after the input's date, and a weekday ("next Tuesday") from the input's date, not today's. Say how you resolved it when it matters.

### 3. Propose

Present a single response covering:

**Proposed log entry** (full draft, ready to write)

**Proposed dossier edits** (per section, with reasoning)

For each suggested dossier edit, structure it as:

```
**<Section name>**
Current: <quote the existing bullet or "[empty]">
Proposed: <new or revised bullet>
Reasoning: <why this update; what signal supports it; if it's a single observation, flag that explicitly>
```

Be conservative. A single log entry rarely justifies a dossier edit. Look for:

- Multiple log entries showing the same pattern → safe dossier update
- A direct quote from the person stating a preference, goal, or value → safe dossier update for "How they work" or "Long-term arc"
- A first-time observation → log it; don't propose a dossier edit unless the user prompts

**Proposed hit list updates** (commitments, queued topics; format in `schemas/hit-list.md`)

- New commitments: extract owner, deliverable, first-flagged date. New rows go into the matching Open commitments table (`I owe <Name>` or `<Name> owes me`). **Be sparing.** Propose a row only for an agreed deliverable with an owner and a closing trigger (`schemas/hit-list.md`, "What earns a row"). Check first for an existing row on the same deliverable and update it instead. Something worth remembering that nobody committed to goes in the log's Signal section or a queued topic, not a new row. When unsure, say "not opening a row for X; logged in Signal" so the user can overrule.
- Existing commitments that progressed: status change with date. If status moves off Open (to Done / Superseded / Cancelled / etc.), **move the row** from the Open table into the matching Completed table (`I owed <Name>` / `<Name> owed me`). Don't leave non-Open rows in the Open section. **On close, also sweep the queued-topic lists and shed any topic (or sub-part) that existed only to *track* that item** - per the live-only / shed-on-close rule in `schemas/hit-list.md`. Keep independent-purpose topics (feedback, debrief, a still-open question, or one whose wording says to raise the closure at the 1:1); decompose a mixed bullet, shedding the dead part and keeping the live one. Never annotate a closed item's tracking topic ("done", "row closed") and leave it queued. **If the closing row is a recurring obligation** (a contract or licence renewal, a review cycle), propose its successor row with a lead-time date in the same pass (`schemas/hit-list.md`, "Recurring obligations").
- Topics to queue for next 1:1 (or next development chat) if not yet on the list.
- **Leave mentioned** (see "What to watch for"): a proposed `Leave & cover` row, or a revision to an existing one, and for an upcoming absence, any Open rows that should be parked (`Parked until <Who> returns YYYY-MM-DD`).

**Provenance for dossier edits.** Every fact a dossier edit relies on must be in a log entry: the one you're proposing now, or an existing one you name in the Reasoning line. If a fact only lives in a hit-list row or a Slack thread, put it in this log entry's What happened or Signal section first. Otherwise the next `deep-refresh-dossier` finds a claim it can't trace.

### 4. Commit

Wait for the user's response. Apply changes based on their confirmation:

- **Log entry**: write after they confirm. Path: `people/<name>/log/YYYY-MM-DD-<short-slug>.md`. Slug should be 2-4 words describing the interaction type. If the input is listed under `## Backfill pending` in the person's `log/README.md`, remove that line. If others are still listed, say so in one line (`2 older notes not logged yet - want the next one?`), at most once a session. New input doesn't have to wait for the backlog.
- **Hit list updates**: apply on confirmation. Update the relevant tables in `people/<name>/hit-list.md`.
- **Dossier edits**: apply only on explicit per-section approval. If the user says "yes to all", proceed. If they select some and not others, apply only what's approved.
- **Reconcile the hit list with any approved dossier edit, in the same pass.** An approved dossier change often resolves, supersedes, or contradicts an open commitment or a queued topic (e.g. a Live-threads update saying a deliverable is done means the matching open commitment should move to Completed). Scan the hit list for the affected item and propose / apply the matching patch alongside the dossier edit, rather than leaving the two layers out of sync. This applies wherever a dossier edit is approved - not only inside this skill. Reconciliation runs downward too: when a commitment moves to Completed (whether from a dossier edit or a direct close), sweep the queued topics in the same pass and shed the ones that only tracked it (see the Step 3 close rule / the live-only rule in `schemas/hit-list.md`).

If the user corrects the proposal ("you got that wrong, here's what actually happened"), add an entry to the corrections log in `people/<name>/hit-list.md` before doing anything else. Format:

```
| YYYY-MM-DD | What the skill claimed | What was actually true | Lesson |
```

## What to watch for

- **Confirmation bias**: if the existing dossier says "Alice is delivery-focused", don't pattern-match new input to that framing. Read the input on its own merits first, then check whether it fits or challenges the existing view.
- **Single-event dossier edits**: a single observation should almost never justify a dossier change. Wait for the second or third instance.
- **Sensitive content**: re-read `docs/ethics.md` if you're unsure about a piece of context. Default to omission.
- **The "How they work" section accreting too much**: if it grows past 7 bullets, propose a compaction (merge similar items, drop weaker ones).
- **Leave and absences.** Leave mentions usually arrive as a throwaway line at the end of a conversation ("just a heads up, I'm off from the 21st"), so watch for them across the whole input: off, away, booked, holiday, annual leave, OOO, out of office, taking time, back on, parental leave, sabbatical. This covers the **user's own** leave as well as the tracked person's. Record only those two people; a report's mention of *their* team's leave stays out. Propose a `Leave & cover` row per `schemas/hit-list.md`: dates, state, cover owner, handover status, stated-on date. It's a **revision** only when it's the same absence (the new dates overlap or adjoin an existing `Upcoming` or `Active` row for the same person): then update the dates and append the revision to `Stated` rather than overwriting. Anything else is a new row; never repurpose a `Returned` row. Never record the reason.
- **New private names → leak scanlist** (upstream-contributor mode only - skip unless `config.local.md` sets `Upstream contributor: yes`; see CLAUDE.md User config): if the input introduces a genuinely new org / person / product proper noun (not one already in the tracker), offer to add it to the gitignored `.promotion-scanlist.local.md` so `promote-upstream`'s leak scan stays current. Add the form the files use, first names included, and handle collision-prone names as `bootstrap-person` step 5 describes. Propose-then-confirm; only ever write the term to that local file, never into a tracked file. Don't nag when the input just reuses known names.

## What not to do

- Don't create a person folder with a leading `_` (or `.`). That prefix is reserved for template scaffolding / worked examples and is excluded from automation (`daily-tend`, `ambient-slack-scan`, the dev-server roster). Real people use plain lowercase names.
- Don't file a supplied link into `References` without reading it. A link the user hands you as part of the input being co-processed is material to distil, not just a citation - follow it through in step 1 (see the read rule above).
- Don't overwrite a dossier section silently.
- Don't quote raw transcript content verbatim in the log entry. Distil it.
- Don't speculate about feelings or motivations beyond what the user has flagged or what the input directly supports.
- Don't update the dossier in the same response as the proposal. The diff and the write are separate steps.
