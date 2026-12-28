# Schema: Hit List

The operational tracker for a person the user manages or works closely with. Live trackers that need a tabular shape and frequent updates: open commitments (the user's and theirs), leave and cover, topics queued for the next conversation, and a corrections log. The live instance is `people/<name>/hit-list.md`; closed rows older than the last full review move to `people/<name>/hit-list-archive.md` (see "Archive file" below).

Read the whole file - especially the corrections log - at the start of every co-processing session, before proposing anything.

Dates here are **exact** (not broad). The hit list is date-driven by design: `daily-tend` triggers off precise due dates, so keep specific dates throughout. This is the opposite of the dossier, where dates default to broad timeframes (see CLAUDE.md Writing style).

---

## Section: Open commitments

**Purpose:** every in-flight commitment, split by direction so it's obvious who owes whom.

**Contents:** two tables, present-tense headings:

- `### I owe <Name>`
- `### <Name> owes me`

Only rows with `Status: Open` (or an in-flight variant) live here. When a row's status moves off Open, move it to the matching Completed table - don't leave a non-Open row in this section.

**Update cadence:** living. Adds and status changes auto-apply after the user confirms the distillation.

**What earns a row.** A row is an agreed deliverable with an owner and a closing trigger, not a reminder. Open one only when the input shows someone actually committed to it ("I'll send it Friday", "can you own the write-up?"). Before opening, look for an existing row on the same deliverable and update it instead. Things worth remembering that nobody committed to go in the log's Signal section or a queued topic. Over-opening is the main reason hit lists balloon: rows accrete faster than they close, and stale rows then read as a follow-through problem with the person when part of it is the tracker.

**Recurring obligations.** Some rows describe one instance of something that repeats: a contract or licence renewal, a review cycle, a quarterly plan. When such a row closes, open its successor in the same pass (e.g. "Next contract renewal - ends 2027-01-15") with a lead-time date in `Status` ("start by 2026-12-15"), so the next instance is tracked before it's urgent. The first one needs the same: any fixed end date (a contract, a secondment, a licence) gets a row with an action date, `due` about six weeks ahead of the end unless the user says otherwise. Take the end date from the paperwork: if it was only said or half-remembered, write `end date unconfirmed` and make confirming it the row's first action, with a near `due` date of its own. The pulse watches due dates, not end dates.

**Parked rows.** A row deliberately paused for someone's absence carries `Parked until <Who> returns YYYY-MM-DD` at the start of its `Status` (an in-flight variant, so it stays in Open). `daily-tend` lists parked rows for un-parking on the first run on or after that date. See "Leave & cover" below.

---

## Section: Leave & cover

**Purpose:** the structured record of planned absences that affect this relationship, so automation can warn ahead of time, park and un-park dependent commitments, and spot collisions. Leave isn't a commitment, so it doesn't go in the commitment tables.

**Contents:** one table. Omit the section entirely until there is a first row.

`Who | Dates | State | Cover owner | Handover status | Stated`

- **Who:** the tracked person, or `Me` for the user's own absence. Nobody else: their reports' or colleagues' leave is third-party data and stays out, even when it's delivery-relevant.
- **Dates:** `YYYY-MM-DD → YYYY-MM-DD`, optionally followed by a short qualifier in brackets when the absence isn't one solid block (`(half-days 22-24 Jul)`). Treat the range as approximate: never suppress someone from the pulse because they're nominally off.
- **State:** `Upcoming` → `Active` → `Returned`. `daily-tend` moves the state on the first run on or after each date and proposes the follow-ups (see below).
- **Cover owner:** who covers, or `-` if not yet named.
- **Handover status:** `Not started` / `Informal` / `Confirmed` / `n/a`.
- **Stated:** the date the absence was mentioned. When the dates change, keep the old statement and append the revision (`2026-07-27; revised 2026-08-17`) so it reads as a correction, not a silent edit.

**Ethics:** record timing, cover and handover only. Never the reason for the absence (see `docs/ethics.md`).

**Lifecycle (driven by `daily-tend`):**

- `Upcoming`: a tiered warning when cover or handover is unresolved (🟡 within ~2 weeks, 🔴 the day before), plus a count of open rows dated before the start (the pre-leave crunch) and any collision with another person's leave, a contract end, or a hard deadline already in the tracker.
- `Active`: `quick-scrub-hitlist` stays quiet about unlogged `Status` notes for that person's rows dated inside the absence. There are no interactions to log while someone is away, so the complaint is noise; the rail itself still holds.
- `Returned`: one prompt that lists every row parked until this return, asks for a disposition on rows scoped to the absence (Done / Moot / carry forward), and offers to log the absence period. Remove `Returned` rows once handled; `quick-scrub-hitlist` trims any left more than 30 days past their end date.

**Update cadence:** whenever leave is mentioned. `coprocess-input` watches for it.

**Format:**

```markdown
## Leave & cover

| Who | Dates | State | Cover owner | Handover status | Stated |
|-----|-------|-------|-------------|-----------------|--------|
| <Name> | 2026-12-21 → 2027-01-02 | Upcoming | Bob | Not started | 2026-11-30 |
```

---

## Section: Completed commitments

**Purpose:** rows closed since the last full review, kept for traceability out of the live view.

**Contents:** two tables, past-tense headings (`### I owed <Name>`, `### <Name> owed me`). Same columns as Open. `Status` carries the resolution (Done / Superseded / Cancelled / Moot / etc.) plus any closing note.

**Update cadence:** rows arrive here only by being moved out of Open on a status change. They leave only when `deep-refresh-dossier` archives them (see "Archive file").

---

## Archive file

Completed grows without bound otherwise, and every co-processing, prep and scan run pays to read it. `deep-refresh-dossier` moves older closed rows to `people/<name>/hit-list-archive.md`, on demand during a refresh, never on a timer.

- **Cutoff:** rows whose closing date is on or before the *previous* `Last full review`, so everything closed since the last audit stays in `hit-list.md`. This adapts to each person's cadence without a fixed window. On a first refresh, the user sets the cutoff.
- **Rails:** a row moves only if its closing note's substance is already in the log, nothing live (an Open row, a queued topic, a dossier line) points at it, and the row counts across Open + Completed + archive are equal before and after.
- **Format:** same two past-tense tables, rows moved verbatim, under a dated batch heading. Newest batch on top. Append-only.

```markdown
# <Name> - Hit-list archive

Closed rows moved out of `hit-list.md` by `deep-refresh-dossier`. Append-only, newest batch first. Read on demand only.

## Archived YYYY-MM-DD (deep refresh)

### I owed <Name>

| Commitment | First flagged | Last touched | Status |
|------------|---------------|--------------|--------|

### <Name> owed me

| Commitment | First flagged | Last touched | Status |
|------------|---------------|--------------|--------|
```

Skills read the archive only when a cross-reference points at a row that isn't in `hit-list.md`. Only `deep-refresh-dossier` writes to it.

---

## Commitment table columns

All four commitment tables share the same shape:

`Commitment | First flagged | Last touched | Status`

- **Commitment:** the deliverable, one row each. Owner is implied by which table it sits in.
- **First flagged:** date it first appeared (YYYY-MM-DD, or YYYY-MM when the day isn't known).
- **Last touched:** the day the row was last edited, which can be later than the conversation behind it. The conversation's own date goes in `Status`.
- **Status:** `Open` (or an in-flight variant such as `Deferred`, `Blocked` or `Parked until <Who> returns YYYY-MM-DD`) with a short dated note on the latest state. When there is a deadline, put it first and in one form, `due YYYY-MM-DD`, so nobody has to guess which date in the prose is the deadline; in Completed, the resolution verb plus a closing note. Keep it a **current-state summary, not an append-only changelog** - the full history lives in `log/`. Steady-state target ~500 characters (up to a paragraph, not an essay); `quick-scrub-hitlist` compacts cells that drift past this against the log, and flags irreducibly-long rows as split candidates.

Empty tables use a single placeholder row (`_(none open)_` / `_(none yet)_`) so the table shape is preserved.

---

## Section: Topics queued for next 1:1

**Purpose:** what to bring up at the next regular 1:1.

**Contents:** a bulleted list. Each bullet is a topic with enough context to raise it cold, often carrying a dated note on the latest state. Cleared after each 1:1 - resolved items fold into the log entry; unresolved items carry forward with a note. Topic bullets aren't reconstructable from the log the way commitment history is, so `quick-scrub-hitlist` reshapes live topics here - trimming verbosity, and (once a queue grows unwieldy) consolidating and rehoming them - but never drops a distinct fact, and `prep-1on1` flags demonstrably stale bullets for removal.

**Live-only - shed on close.** The queue holds *live* items; it is not a changelog. A topic's lifetime is tied to its **conversational purpose**, not to the status of any commitment it references:

- **Tracking / chase topics** ("confirm X landed", "chase the owed Y", "check whether Z unblocked") are shed **the moment their underlying item closes** - there is nothing left to raise. Don't annotate a closed item's tracking topic (e.g. "(done)", "(row closed)") and leave it queued; remove it.
- **Independent-purpose topics** (give feedback, debrief / get their read, sense-check a still-open question, a decision still to make) **survive** their item closing - the conversation is the point. Reframe to drop any now-moot tracking clause, but keep the bullet.
- A **mixed** bullet is decomposed: shed the dead tracking sub-part, keep the live one.
- **Standing topics:** a topic whose lead phrase says `(standing, until <trigger>)` is raised at every 1:1 and stays queued until that trigger. Use it sparingly, for a reminder to the user that has to survive being ticked off (e.g. "Candour is safe (standing, until the lead decision)").
- **Exception:** keep a topic past closure when the bullet's own wording says the closure should be raised (e.g. "confirm at the 1:1"). Inferred from the wording - there is no separate marker.

Who sheds, and when: **closure-time is the primary sweep**, owned by whoever closes the item - `coprocess-input` on a move to Completed, `daily-tend` when a confirmed 🔵 patch closes a row. `prep-1on1`'s evidence-gated stale-topic advisory is the **backstop** for anything that slips through (or goes stale by other means). `quick-scrub-hitlist` never retires topics - on live ones it trims verbosity and, once a queue grows unwieldy, consolidates and rehomes them (never dropping a distinct fact).

**Format (suggested):** open each bullet with a short **bold lead phrase** naming the topic, then a colon and the detail in plain text; bold a key term or date in the detail only sparingly. This keeps the queue scannable at a glance and applies to the development-chat queue below too. Each bullet should stay *pure* to its named focus - a point that has strayed into a broader thread belongs in the topic it's actually about. `quick-scrub-hitlist` normalises bullets to this shape (and rehomes strayed points) once a queue grows unwieldy.

---

## Section: Topics queued for next development chat

**Purpose:** development-track items, queued separately from operational 1:1 topics so growth conversations don't get crowded out.

**Contents:** same bulleted shape as the 1:1 queue, and the same **live-only / shed-on-close** rule applies. Tied to the dossier's Growth edges / Live threads where relevant.

---

## Section: Corrections log

**Purpose:** the misread ledger. When the co-processor got something wrong about the person, or the user caught a wrong framing, capture it so the mistake isn't repeated.

**Contents:** a table - `Date | What the skill claimed | What was actually true | Lesson`. Read at the start of every session before doing anything else.

**Update cadence:** entries are written only when the user explicitly says "you got that wrong, here's why". The agent does not self-correct silently.

---

## File template (for filling in a new hit list)

```markdown
# <Name> - Hit list

Live trackers. Read at the start of every co-processing session.

## Open commitments

Only rows with `Status: Open` (or any in-flight variant). On status change to Done / Superseded / Cancelled / etc., move the row into the Completed commitments section below.

### I owe <Name>

| Commitment | First flagged | Last touched | Status |
|------------|---------------|--------------|--------|
| _(none open)_ | | | |

### <Name> owes me

| Commitment | First flagged | Last touched | Status |
|------------|---------------|--------------|--------|
| _(none open)_ | | | |

## Completed commitments

Closed since the last full review. Same column shape; `Status` carries the resolution and any closing note. Older rows move to `hit-list-archive.md` during `deep-refresh-dossier`.

### I owed <Name>

| Commitment | First flagged | Last touched | Status |
|------------|---------------|--------------|--------|
| _(none yet)_ | | | |

### <Name> owed me

| Commitment | First flagged | Last touched | Status |
|------------|---------------|--------------|--------|
| _(none yet)_ | | | |

## Topics queued for next 1:1

- 

## Topics queued for next development chat

- 

## Corrections log

When the co-processor misreads <Name>, or you catch a wrong framing, capture it here. Read at the start of every session before doing anything else.

| Date | What the skill claimed | What was actually true | Lesson |
|------|------------------------|------------------------|--------|
| | | | |
```
