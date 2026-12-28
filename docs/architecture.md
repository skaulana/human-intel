# Architecture

The three-part model is the spine of this project. Each part has a specific job and a specific update cadence. Mixing them is the most common failure mode.

Each person lives in `people/<name>/`. **Folders whose name starts with `_` (e.g. `people/_example/`) are scaffolding or worked examples, not live people** - every automation that walks the roster (`daily-tend`, `ambient-slack-scan`, the dev-server index) excludes `_`-prefixed and dotted folders. Real people use plain lowercase names. When two share a first name, disambiguate the slug with `firstname-lastinitial` (`alex-r`, `alex-c`); the slug is a routing key only - the dev-server reads the display name from each dossier's H1, so a rename never changes what's shown. A folder may also carry an optional square `avatar.<ext>` that the viewer renders as a circular photo (falling back to a coloured initial when absent); see `docs/dev-server.md`.

## The Dossier

**Job:** distilled, current view of the person. The thing you'd hand to a fresh agent who needs to get up to speed in 2-3 minutes. Strategic, curated, long-term and forward-looking.

**File:** `people/<name>/dossier.md`

**Update rules:**

- Stable section headers, defined by the schema (`schemas/direct-report.md` etc.).
- Ruthlessly synthesised. If something has been true for a while, it's a dossier item. If it's a one-off observation, it stays in the log.
- ~1 page when printed. If a section grows past 6-7 bullets, that's a signal to compact.
- Every dossier edit goes via propose-diff during the prototype phase. The agent never writes to dossier.md without the user approving the diff. The one exception is `quick-scrub-dossier`'s mechanical fixes (a garbled fragment, a stray "TODO"), which are applied, logged and undoable.
- When a section is updated, the old version is implicitly overwritten. Historical versions live in git history if needed.

**Why it exists:** synthesis is the value. Raw history is cheap; distillation is what makes the dossier portable and useful.

## The Hit List

**Job:** live trackers that need a tabular shape and frequent updates. Operational, tactical, date-driven, ephemeral.

**File:** `people/<name>/hit-list.md`

**Contents:**

- **Open commitments**: two tables, present-tense headings. Only rows with `Status: Open` (or any in-flight variant) live here.
  - `### I owe <Name>`
  - `### <Name> owes me`
- **Completed commitments**: two tables, past-tense headings. Closed-out rows (`Done`, `Superseded`, `Cancelled`, etc.) move here from Open commitments so the live view stays uncluttered while traceability is preserved.
  - `### I owed <Name>`
  - `### <Name> owed me`
- **Leave & cover** (only once there's a first row): planned absences of the person or the user, with cover owner, handover status and an `Upcoming → Active → Returned` state that `daily-tend` drives. Commitments paused for an absence carry `Parked until <Who> returns <date>` and are listed for un-parking on the return date.
- **Topics queued for next 1:1**: what to bring up. Cleared after each 1:1 (resolved items go into the log entry; unresolved items get carried forward with a note).
- **Topics queued for next development chat**: development-track items, queued separately from regular 1:1 topics.
- **Corrections log**: when the co-processor misread something, what it claimed vs what was true, and the lesson. Read at the start of every session before doing anything else.

Completed holds rows closed since the last full review. `deep-refresh-dossier` moves older ones to `people/<name>/hit-list-archive.md` (append-only, read on demand), so every skill that reads the hit list isn't paying for its whole history.

All commitment tables share the same columns: `Commitment | First flagged | Last touched | Status`. In Completed, `Status` carries any closing note.

Empty tables use a single `_(none open)_` / `_(none yet)_` placeholder row so the table shape is preserved.

**Update rules:**

- Adds and status changes can be auto-applied after the user confirms the distillation.
- When a commitment's status moves off Open (to Done / Superseded / Cancelled / etc.), **move the row** from the relevant Open table into the matching Completed table. Don't leave it in Open with a non-Open status.
- Corrections log entries are only written when the user explicitly says "you got that wrong, here's why". The agent doesn't self-correct silently.

## The Log

**Job:** episodic record of interactions. One file per interaction. Long-term historic ledger.

**Folder:** `people/<name>/log/`

**File naming:** `YYYY-MM-DD-<short-slug>.md`. E.g. `2026-05-15-weekly-1on1.md`, `2026-05-18-corridor-chat-on-roadmap.md`.

**Format:** defined canonically in `schemas/log-entry.md` (entry template, optional `Source quality note` / `References` lines, immutability rule). The per-person `log/README.md` files just point there.

**Contents per file:**

- Date and a short title (the title carries the interaction type - 1:1, dev chat, observation, group meeting; it isn't a separate field)
- 3-5 bullets on what happened or was discussed
- Decisions, if any
- 1-2 bullets on what's worth carrying into the dossier or hit list (signal flags for the co-processor)
- Signal flagged `log only for now` if it's an observation worth keeping but not yet ready for the dossier
- Optional `Source quality note:` one-liner under the title, only when the source had a questionable reliability issue (e.g. unreliable transcript attribution)
- Optional `References` section: external source links the user provided (e.g. an external transcript or shared doc)

**Update rules:**

- New entries auto-write after the user confirms the distillation.
- Existing entries are immutable. If something turns out to be wrong, the correction goes in the corrections log or a later log entry, not by editing history.
- Raw inputs (transcripts, etc.) stay in the root `inputs/` folder as cold storage, not embedded. External source links the user provides go in the entry's `References` section; local raw files are not linked.

**Why it exists:** the dossier compacts away nuance. The log preserves it. You need both: the dossier for synthesis, the log for traceability and for spotting patterns the agent missed.

## The read-then-write protocol

Every co-processing session follows the same shape:

1. **Read**: load `dossier.md`, `hit-list.md` (especially the corrections log), and the most recent 5-10 log entries. Don't write a single character until this is done.
2. **Ingest**: take the user's input. Distil into the log entry shape.
3. **Propose**: produce a diff. New log entry (drafted), suggested dossier edits with reasoning, hit list commitment table updates.
4. **Commit**: the user reviews. Log entry and hit list updates apply on confirmation. Dossier edits apply only on explicit approval per section.

Skipping the Read step is the highest-severity failure mode. Without it, the agent overwrites synthesis with raw observation, the dossier accretes contradictions, and the corrections log fills up.

## What goes where (decision rules)

- "Alice said her career goal is a director role in 5-10 years" → Dossier (Long-term arc), already there from her development plan. Log the conversation if it's the first time she restated it spontaneously.
- "Alice was visibly frustrated about the planning ambiguity in today's 1:1" → Log entry. If this is the third time in two months, signal that to the dossier (Context to handle with care or Working relationship health).
- "I committed to Alice I'd unblock the data access she needs" → Hit list (Open commitments, I owe Alice). Log the conversation.
- "Alice's tone on the strategy was more confident than last month" → Log entry. If sustained, eventually a dossier update on Growth edges progress.
- "Alice pushed back on the prioritisation framing I used" → Log entry. Possibly a dossier note on How they work if it's part of a pattern.

When in doubt: log it. The dossier earns the synthesis by demonstrating signal across multiple log entries.
