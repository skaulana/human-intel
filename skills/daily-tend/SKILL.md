---
name: daily-tend
description: Daily orchestrator across all direct reports. Produces a colour-coded pulse (one line per person, 30-second scan) and delegates depth work - prep-1on1 on session days, quick-scrub-dossier + quick-scrub-hitlist on Fridays, deep-refresh-dossier when a dossier is 90+ days unrefreshed. Knows its own prior runs: scans each person from their own coverage floor, backs off to a short notification when the last pulse went unread, and offers one consolidated catch-up when the user is ready. Also watches leave and cover, un-parks commitments on return, and nudges when the last backup is getting old. Designed to run as a scheduled routine.
---

# Daily tend

The daily heartbeat of the human-intel repo. Tells the user what to attend to today and what's quietly fine. Most days, most people should be green. Silence isn't trust; the explicit "all clear" is the trust signal.

It must also never generate work faster than the user consumes it. When a pulse goes unread, the next scheduled run shrinks to a notification instead of stacking a second full pulse on top, and the scan window widens for correctness without the output growing with it.

## When to load this skill

- Scheduled daily routine
- The user asks "what's on the radar today" or "pulse check"
- The user is back after a short gap (up to about a week) and wants a one-screen catch-up. For longer gaps, or a return from leave, use `leave-catchup`.

## Scope

Direct reports only. Skip any dossier whose `**Variant:**` header is anything other than `direct report`: the stakeholder schema is still a draft (see `TODO.md`), and a non-report relationship shouldn't be tended daily.

## Run state

`daily-tend` keeps a small state file at the repo root, `.daily-tend-state.local.md` (gitignored, picked up by backups). Writing it is a write category of its own, permitted on every run, attended or not. It is safe to delete: the next run then treats every person as never scanned and falls back to the default window.

```markdown
# daily-tend state

Machine-written by daily-tend. Safe to delete.

- **First run:** 2026-09-01
- **Last run:** 2026-12-03T07:00 Europe/London (deferred)
- **Last full run:** 2026-12-02T07:00 Europe/London (normal)
- **Unread full runs:** 2026-12-02
- **Last acknowledged:** 2026-12-01T09:12 Europe/London

| Person | Coverage floor | Newest seen | Pending 🔵 | 🔵 since | Last bucket |
|--------|----------------|-------------|------------|----------|-------------|
| alice  | 2026-12-01T07:00 | 2026-12-01T18:22 | 0 | - | 🟢 |

## Fired
- 2026-12-07 leave-warn alice 2026-12-21
- 2026-11-18 backup all
```

- **Last full run** is the most recent normal or catch-up run (the pulse the user may not have read); **Unread full runs** lists the dates of every **scheduled** full run since the last acknowledgement. A run the user asked for is read by definition: it is never added, and it empties the list. (Its floors still wait for an acknowledgement.) `Last run` is just the most recent run of any class.
- **Coverage floor** (per person): the start of that person's next Slack scan. It advances **only on acknowledgement** (see Step 9), never just because a run fired. That is what makes every run a strict superset of the unread runs before it, so the backlog of unread pulses is safe to discard.
- **Newest seen**: the newest message timestamp the person's last scan actually saw.
- **Pending 🔵** and **🔵 since**: unresolved candidate patches and when the person first went 🔵. Clear `🔵 since` (to `-`) whenever `Pending 🔵` drops to 0.
- **Last bucket**: the person's colour in the last full run, so a deferred run can say what's new since then.
- **Fired**: the fire-once log (below).

**Fire once, on or after.** Several things here must happen once, on the first run *on or after* a date, so that a weekend, a bank holiday or an unread run never skips them: leave warnings, leave state changes, the un-park prompt, the backup nudge, the own-leave nudge. Each event has a key, `<due-date> <event> <person-or-scope> [<qualifier>]`:

| Event | Due date | Key |
|---|---|---|
| Leave warning | leave start minus 14 days | `<date> leave-warn <person> <start>` |
| Leave collision check | first sight of an `Upcoming` row | `<date seen> leave-collision <person> <start>` |
| Leave starts (`Upcoming` → `Active`) | leave start | `<start> leave-start <person> <start>` |
| Return (`Active` → `Returned`, return prompt) | day after leave end | `<date> leave-return <person> <start>` |
| Own-leave nudge | first detection, then each Monday | `<date> own-leave all <start>` |
| Backup nudge | each due date (Step 8) | `<due-date> backup all` |

`<person>` is the folder slug, or `me` for the user's own row. For the two first-sight events (leave collision, and the first own-leave nudge) look for the key ignoring its date, or it would count as new every day. A leave whose start date changes gets a new key, so its collision check runs again. An event is due when its date is today or earlier and its key isn't under `## Fired`. Render it, then append the key. A **deferred** run (Step 2) never marks events fired: it only counts them, so they reach the user in the next run that will actually be read. Prune keys older than 60 days, but keep a leave's keys until that leave is over.

Never change a person's coverage floor by reading the hit list's `Last touched` or the file's mtime. Co-processing bumps `Last touched` without any Slack coverage, and Friday's scrub auto-applies change the mtime while leaving `Last touched` alone.

## Protocol

### 1. Read

**Load user config first** (see "User config" in CLAUDE.md). Read `config.local.md` for the user's own **Slack user ID** (threaded into the Slack scan below) and **timezone** (used for all day/window math in this skill). If `config.local.md` is absent, resolve the own Slack ID once via `slack_search_users` (logged-in identity) and use the system local timezone. Never block on it. Also read:

- `Hitlist scrub auto-apply` (`yes`/`no`, **default `yes`** if the field or file is absent). You pass it to `quick-scrub-hitlist` on Fridays (Step 7), since a spawned subagent doesn't inherit `config.local.md`.
- `Daily-tend auto-apply patches if confidence at least` (`none`/`high`/`medium`, **default `none`** if the field or file is absent): the threshold for auto-applying 🔵 candidate patches (Step 5). Any other value is treated as `none`; add a one-line `⚠ Auto-apply threshold "<value>" not recognised, treated as none` to the pulse.
- `Last backup` (an ISO date, `never`, or `disabled`; **absent means `never`**) for the backup nudge in Step 8.

Read `.daily-tend-state.local.md` if it exists.

Enumerate the people folders and their log listings with the `Glob` tool (e.g. `people/*/` for the roster, `people/*/log/*.md` for entry dates) rather than a shell `for`-loop. Glob is read-only and never prompts for permission, so the scheduled run completes without manual approval; a compound bash survey command does not reliably auto-approve.

**Exclude any folder whose name starts with `_` or `.`** (e.g. `people/_example/`). By convention these are template scaffolding / worked examples, not live people - they must never appear in the pulse, get a Slack scan, or be prepped or scrubbed. The roster is only the plain-named folders, minus any non-direct-report dossiers (see Scope).

For each person on the roster:

- `people/<name>/dossier.md` (especially "Last full review" and "Last input processed")
- `people/<name>/hit-list.md`: Open commitments (including any `Parked until <Who> returns <date>` rows), `Leave & cover`, and queued topics. Completed only when a patch or check needs it; never the archive.
- Listing of `people/<name>/log/` (most recent file's date, no need to read contents)

**No calendar or no Slack connected** is a normal setup, not a fault. Say so once, on the first run (`No calendar connected: 1:1 days come from each dossier's cadence`; `No Slack connected: the pulse works from your files`), record it in the state file, and don't repeat it. Skip the scans without a per-person warning. Without a calendar, work out 1:1 days from the cadence line in each dossier's Snapshot ("1:1 every Thursday") and the date of the last 1:1 in the log, and label the result as usual rather than confirmed: `usual 1:1 day today`. Everything that depends on a 1:1 being today, prep included, still runs.

Otherwise, fetch calendar events via the calendar MCP:

- **Today**, to detect 1:1s. A 1:1 is any meeting with exactly one person who matches a `people/<name>/` folder. Development chats count as 1:1s for this purpose.
- **Back to the oldest coverage floor** (catch-up runs only), to find meetings that happened inside the gap.
- **Each roster person's next 1:1**, up to two weeks ahead, for the 🟢 lines. Search by the person; ignore everything else that comes back.
- **The user's own out-of-office events over the next ~3 weeks**, for the own-leave nudge in Step 8.

Determine the day: is today a Friday (in the user-config timezone)? For each person, is there a 1:1 today?

### 2. Classify the run

Classify before doing any expensive work. The class decides how much of the protocol runs.

Only people with open commitments count below: someone with nothing open has nothing to contradict, so their floor is never a reason to widen a run.

- **Deferred** (scheduled runs only). `Unread full runs` isn't empty **and** nothing shows the user read the last full run: no hit list has a `Last touched` dated after the last full run's date, apart from rows daily-tend wrote itself (Step 5 auto-applies, listed in the dated `.temp-YYYYMMDD-daily-tend-autoapply.local.md` logs). A deferred run does **no Slack scan, no prep and no patch work**. It renders only the deferred block (Step 6) and the push notification, plus the Friday scrubs if it's Friday (Step 7: they operate on files, create no confirm-debt, and skipping them is how maintenance silently lapses). It updates `Last run`, never the floors, `Last full run` or the `Fired` log.
- **Catch-up.** Not deferred, and some counted person's coverage floor is older than their default window: the user invoked the skill after one or more deferred runs, or the gap came from days the run didn't happen at all (the OOO gate, a weekend of public holidays, a switched-off routine). One consolidated run over each person's whole gap, explicitly labelled. **Catch-up is pulled, never pushed**: a scheduled run never answers an *unread* pulse with a bigger one; it defers, and the deferred notification is the prompt for the user to run `/daily-tend` when ready.
- **Normal.** Neither of the above. Full protocol.

If the weak read signal fires (the user touched a hit list after the last full run) without an `ack`, the run is normal or catch-up as above, and the floors still wait for an acknowledgement: overlapping scans are safe, skipped ones aren't.

If the user invokes the skill interactively, the run is normal or catch-up, never deferred.

**The default window** for a person is `max(48h, time back to 07:00 on the most recent previous business day)` in the user-config timezone (Mon → back to Fri 07:00; day after a public holiday → back to whichever weekday actually ran).

**People with no floor yet** (a first run, a new person, or a deleted state file). Before falling back to the default window, look at the person's newest `*-catch-up.md` log entry: if it records where its window ended, that is the floor. Otherwise use the default window, and say once in the pulse where coverage starts (`First run: Slack before <time> has not been read`), because an unscanned gap that nobody mentions looks like a clean one. Write the window's start as their floor.

**The 7-day limit (soft).** By default a person's scan window never reaches back more than 7 days. If their floor is older than that, scan only the last 7 days and add one line: `<Name>: unattended N days - scanned the last 7; run leave-catchup for the rest`. A longer gap is reconstruction, not triage, and `leave-catchup` is built for it. **The user can overrule it in an interactive run** by asking explicitly for a longer window ("scan the last 10 days"): warn once that a sweep this wide is slower, more likely to hit search caps, and better served by `leave-catchup`, then do it as asked and say in the catch-up header that the limit was overridden. Never widen past 7 days on your own initiative, and never on a scheduled run.

### 3. Ambient Slack scan (pre-triage)

Skipped entirely on a deferred run.

**Compute each person's window as two endpoints.** `after_ts` is that person's coverage floor (or the default window's start if they have none), capped at 7 days back (unless the user overrode the limit, above). `before_ts` is now. Pass both as Unix timestamps. Never describe the window as a duration ("≈96h") anywhere: in the pulse header and in what you pass the subagent, state the covered interval as explicit endpoints in the user-config timezone. A duration invites a silently truncated scan; endpoints can be checked. Do not use `after:YYYY-MM-DD` in the Slack query - that filter is exclusive of the named date and silently drops a day's traffic.

**Spawn the scan.** For each person who has at least one open commitment, spawn `ambient-slack-scan` as an `Agent` subagent so the Slack message bulk stays out of the main daily-tend context. Pass:

- The person's name, Slack handle, and Slack user ID (read all three from the Supplementary resources section of their dossier)
- The user's own Slack user ID (from user config, loaded in step 1) - for the subagent's Pass B. The subagent does not inherit `config.local.md`, so this must be passed explicitly.
- `after_ts` and `before_ts`
- The current open commitments table from their hit list

If Slack is connected and a person has open commitments but no Slack handle / user ID in their dossier, skip the scan for them and add a one-line warning to the pulse: `⚠ <Name>: Slack scan skipped, no handle in dossier supplementary resources`. Do not guess the handle; the dossier is the source of truth.

The subagent returns either `No contradicting evidence in the window.` or one-or-more candidate patches, any unanswered asks, and a coverage line (count, oldest and newest message seen, per pass). Hold the patches for Steps 4-6. The coverage line is included verbatim under each person's inline detail block.

**Check the coverage, don't trust it.** A scan whose coverage line shows it stopped short of the window, hit its cap, or saw nothing newer than 24h before `before_ts` for a person with open commitments is **coverage-suspect**. Re-run it once with the endpoints restated. If it's still suspect, tell a quiet person from a broken scan:

- **Nothing at all from the person:** search once more for their messages with no time window, newest first, limit 1. If that finds something, the ID and the connector work and they have simply been quiet. If it finds nothing, the handle or ID is probably wrong: `⚠ <Name>: Slack returns nothing for this ID, check the dossier`.
- **Quiet, and known to be away** (a `Leave & cover` row, a hit-list note, or an out-of-office reply to a meeting this week): not a warning. Say `quiet, away until <date>`.
- **Quiet, no known reason:** `quiet since <time of that last message>`.
- **Cap hit, or stopped short of the window:** `⚠ coverage-suspect: newest message seen <time>`. Record each person's newest-seen time for the state file.

People with no open commitments are skipped (nothing to contradict). Their floor moves to `before_ts` on the next acknowledgement like everyone else's, so they never hold a run in catch-up.

### 4. Apply pulse vocab

On a deferred run, evaluate only the triggers that can be read off disk (overdue and due-today dates, leave dates, parked rows) for the deferred block. Otherwise, for each person, evaluate the trigger set in priority order. The first match wins for colour assignment; record all matching triggers for the one-liner.

**🔵 Confirm (low confidence)** - the override bucket. If `ambient-slack-scan` returned any candidate patches for this person, they appear in 🔵 today regardless of what 🔴/🟡/🟢 the hit list alone would produce. Reason: any open commitment for that person might be stale, and the user shouldn't act on it until the evidence is reconciled. After the user confirms or rejects, the next pulse rebuckets them with high confidence. (Step 5 lifts this for a person once all their patches auto-apply under an opted-in threshold.)

🔵 is a person-level overlay, not per-trigger. One unresolved 🔵 commitment puts the whole person in 🔵 - **for 48 hours.** Once a person's `🔵 since` is more than 48h old, render them in their highest live bucket below 🔵 with the count as a suffix (`🔴 Alice [2🔵]`). Across a gap everyone would otherwise land in 🔵, the other buckets would render empty, and an overdue item would be buried. Their patch detail still renders in full.

**🔴 Action (today)** - any of:

- An open commitment is past its due date (either side). Count only a date the row gives as its deadline: `due <date>`, `by <date>`, or a target week (`w/c <date>`, overdue once that week has ended). A date that says when something happened or was said is not a due date. If you can't tell, don't colour on it; list the row once as `no clear due date`
- A commitment is due today and there's no movement signal in the past 48h: no log entry, and the row's `Last touched` is older than 48h
- A `Leave & cover` row (either the person's or `Me`) starts today or on the next working day (on a Friday, that includes the coming Monday), and its cover owner is `-` or its handover status isn't `Confirmed`
- An absence of theirs mentioned anywhere else in the hit list or dossier, with no `Leave & cover` row, starts today or on the next working day, and nothing shows cover is settled. Offer to add the row
- `quick-scrub-dossier` produced flag-only items on the last Friday run that are still unresolved

**🟡 Watch (this week)** - any of:

- A 1:1 with this person is on today's calendar
- A commitment deadline is within 48h
- No log entry in the past 3 weeks
- `quick-scrub-dossier` or `quick-scrub-hitlist` has pending proposed diffs for this person
- Dossier "Last full review" date is 90+ days ago (suggest `deep-refresh-dossier`)
- A `Leave & cover` row starts within 14 days with cover or handover unresolved. Append to the trigger text the pre-leave crunch (`N open rows dated before <start>`) and any collision (below).
- Open rows `Parked until <Who> returns <date>` where that date is today or earlier (`N parked rows to un-park`)

**Leave collisions.** The first time a run sees an `Upcoming` leave row (fire once, `leave-collision`), cross-check its range against: every other roster person's leave rows, contract or engagement end dates in the dossier Snapshot and hit list, and hard external deadlines on Open rows. Report anything that lands inside the range, and any shared commitment that has no working day where both owners are in. Recheck when the row's dates change.

**🟢 Clear** - none of the above match, AND `ambient-slack-scan` returned no contradicting evidence.

Precedence: 🔵 supersedes 🔴/🟡/🟢 at the person level, subject to the 48h rule above. Below 🔵, higher hit-list precedence wins: a person with both Action and Watch triggers shows under Action with all triggers summarised on one line. This makes "one category, one line per person" cleanly trackable as a trend over time.

**Patch classes on a catch-up run.** Over a multi-day window, classify each candidate patch as the scan reports it: `fresh` (evidence under 24h old), `standing` (older but still the latest word: render in full), `superseded` (later evidence contradicts it: render as one line, "would have been a patch on <date>, overtaken by <X>"), or `closing` (the row's closing trigger now looks met: propose Done). The last class matters: without it, a commitment whose trigger was met during the gap gets read as stale.

### 5. Auto-apply patches at or above the confidence threshold (opt-in)

Skip this step entirely when the `Daily-tend auto-apply patches if confidence at least` threshold from Step 1 is `none`, which is the default. Every candidate patch then stays in 🔵 for confirmation, exactly as before.

Otherwise, each candidate patch whose `Confidence` meets the threshold is **eligible**: `high` admits only `high`; `medium` admits `high` and `medium`. For each eligible patch:

1. **Hold it instead if any of these are true.** Hold means it stays in 🔵, exactly as if it were below the threshold. Read the person's corrections log first, as `quick-scrub-hitlist` does.
   - The commitment row's text no longer matches what the scan quoted. The hit list changed under it.
   - It is a closing patch (Mark Done / Superseded) at `medium` confidence. A soft verb ("wrapping up", "almost there") must never close a row unattended, so at `medium` only re-date and block patches graduate.
   - It is a Mark Done on a row with two or more deliverables or halves (for example "analysis and comms", "draft and share"), and the evidence doesn't cover each one.
   - The row names a specific audience, recipient or counterparty, and the evidence doesn't show that same party.
   - It is a Re-date, and the new date is a meeting or forum date or someone's estimate rather than a stated deadline for that deliverable.
   - The user has already undone it: a `.temp-YYYYMMDD-daily-tend-autoapply.local.md` log at the repo root has an `undone` entry for the same row and the same evidence. The scan window overlaps from day to day, so the same message comes back. Newer evidence is a new patch.
   - Applying it would contradict a lesson in the person's corrections log, including name disambiguations.
   - The paired topics-queue amendment (worked out per the Step 6 consistency check) would shed or rewrite a bullet that carries any other live sub-part or item, related or not. Decomposing a mixed bullet always stays a confirmed edit.
   - It would close a row that recurs (a renewal, a review cycle). The close and its successor row (Step 6) are confirmed together, so the next instance is never left untracked.
   - It is classed `superseded` (Step 4).
2. **Apply it** in one edit pass, the same way a user-confirmed 🔵 patch is applied:
   - the commitment-table change, with `Last touched` set to today. Add the closing or re-date note and the Slack permalink to Status without removing existing Status content; compaction is `quick-scrub-hitlist`'s job, behind its log-completeness rail;
   - its topics-queue amendment.
3. **Log it.** Append a before/after entry for each edited row and bullet to `.temp-YYYYMMDD-daily-tend-autoapply.local.md` at the repo root (the run's local date; one file per day, appended to if it already exists). This is the undo/review trail, so follow `quick-scrub-hitlist` step 8's verbatim rule: the complete row or bullet on both sides, never shortened, written before the edit. Also record where it sat, since a closing patch moves the row to a Completed table and a shed bullet leaves no `after` at all: the section heading, and the row or bullet just above it. Record the date, the person, the confidence, the evidence author (Pass A, Pass B or thread) and the permalink.

**If the user asks to undo auto-applied patches,** follow the undo steps in `quick-scrub-hitlist` step 8 against this log. Here a full undo also puts `Last touched` back to its logged value, returns a moved row to its original table and position, removes it from Completed, and re-inserts any shed bullet where it was. Undo each patch together with its topics-queue amendment, never one without the other: if either half has changed since, hold both.

Then re-evaluate Step 4 for each person whose patches were all applied, against the hit list as it now stands, using the same rule as the post-confirmation re-summary in Step 9. A person keeps 🔵 only while at least one patch is held or below the threshold.

### 6. Output the pulse

**Deferred run.** Render only this block (it is also the terminal output; there is no separate recap):

```
⏸ Deferred - the <date> pulse hasn't been read yet, so I didn't scan Slack again.
   Pending confirms: <Name> 2, <Name> 1                 # only if any
   New since then: 🔴 <Name> - <trigger read off disk>  # only if any; compare with Last bucket
   Waiting for the next full run: <N> leave / un-park / backup items   # only if any
   1:1 today: <Name> <time>, no prep written; ask for it   # only if any
   Friday scrub: <N diffs pending | clean> (detail above)   # Fridays only
   Run /daily-tend when ready; it will cover everything since <scan start> (up to 7 days back).
```

At most five lines, six on a Friday. Any Friday scrub detail goes above the block, which stays last. Never more detail than this: the point is that the user isn't handed a second unread pulse.

**Normal and catch-up runs.** A normal run opens with one header line giving the covered interval: `Daily pulse, <day date> - Slack <start> → <end>`. A catch-up run opens with one header line: `Catch-up covering <scan start> → now (supersedes the unread pulses of <Unread full runs>; those can be discarded)`, where `<scan start>` is the oldest window actually scanned (never more than 7 days back). If a cap applied, the per-person leave-catchup line says so. Then four grouped sections, in this order. Always include all four headers even if empty (the empty sections are themselves signal):

```
🔵 Confirm
   <Name> - <count> candidate patch(es) from Slack, see below
   ...

🔴 Action
   <Name> - <triggers, comma-separated, one line>
   ...

🟡 Watch
   <Name> - <triggers, comma-separated, one line>
   ...

🟢 Clear
   <Name> - <one-line state, e.g. "no 1:1 this week, nothing aging">
   ...
```

After the four-bucket header block, for each person in 🔵 (or with a `[N🔵]` suffix) render the full candidate-patch detail inline (as returned by `ambient-slack-scan`), sectioned by person. This is what the user reviews to confirm or reject. Once they confirm, the hit-list patch can be auto-applied per the existing commitment-table rules in CLAUDE.md. If no scan found a patch, say so in one line straight after the buckets (`Nothing new in Slack since <start>`), and add that any 🔴 comes from dates already on the hit lists. Say it even when a bucket is red: on a quiet day, that is the news. If someone in 🔴 is known to be away, add `(away until <date>)` to their line.

People with no patch detail get one shared coverage line covering all of them, not a block each. Under each other person's detail, include their coverage line and, if the scan found any, their unanswered asks as `↳ needs you: <who asked what>, <age>`. Unanswered asks are FYI: they never change a colour.

**Auto-applied patches (only when Step 5 applied any).** Below the 🔵 detail, add an `✅ Auto-applied (threshold: <level>)` block, sectioned by person. List each applied patch in the same shape as a candidate patch, prefixed `Applied:`, together with its topics-queue amendment. Point to that day's `.temp-YYYYMMDD-daily-tend-autoapply.local.md` for the undo trail. Applied patches are not repeated in 🔵, and the person's bucket line reflects their re-evaluated state.

**Leave and parking (only when an event is due).** Below the patch detail:

- **State changes due.** For each leave row whose start date has arrived (`Upcoming` → `Active`) or whose end date has passed (`Active` → `Returned`), say so. Writing the new State value is permitted (Step 9).
- **On `Returned`, one prompt per person** (fire once, `leave-return`): the rows parked until this return, to un-park; any rows scoped to the absence ("handover doc before travel"), asking for a disposition (Done / Moot / carry forward); and an offer to log the absence period through `coprocess-input`.
- **Leave warnings** for the 🟡/🔴 leave triggers, with the cover and handover fields that are unresolved.

**Topics-queue consistency check.** For each candidate patch (including those Step 5 evaluates before applying), also scan the person's "Topics queued for next 1:1" and "Topics queued for next development chat" sections in their hit list. If any queued topic references the same commitment, deliverable, decision, or unknown that the patch would resolve, propose an amendment alongside the main patch. **Let the patch *type* set the default** (per the live-only / shed-on-close rule in `schemas/hit-list.md`):

- **Closing patch (Mark Done / Superseded):** default to **shedding** the topic - or, for a mixed bullet, decomposing it and shedding only the dead *tracking* sub-part while keeping the live one. Do **not** annotate a now-closed item's tracking topic (e.g. "(row closed)") and leave it queued - that is the exact miss this rule exists to prevent. Keep the topic only if it has an independent conversational purpose (feedback, debrief, a still-open question) or its wording says to raise the closure at the 1:1 (inferred from the bullet - no separate marker).
- **A closed row that recurs:** if the patch closes one instance of something that repeats (a contract or licence renewal, a review cycle, a quarterly plan), propose its successor row with the patch, with a lead-time date in Status (`schemas/hit-list.md`, "Recurring obligations"). It is written only when the user confirms, together with the close.
- **Re-date / block patch (item still live):** default to **rewriting** the bullet to reflect the new state and any remaining open question (e.g. "Project X launch confirmation: what did Alice land?" → "Project X launch: 8 Jun confirmed - sense-check trajectory and dependencies").

Render amendments under each patch as `Proposed topics-queue amendment: <quoted bullet> → <new bullet>` (or `→ shed (<reason>)` when removing). When the user confirms the 🔵 patches, auto-apply these amendments together with the commitment-table patch in the same edit pass.

Constraints:

- One line per person in the bucket header, hard ceiling. Names left-aligned and padded to a constant width for scan-ability.
- Trigger phrasing is short and specific: "Project X overdue", "1:1 today", "no log in 24 days", not "may need attention".
- For 🟢, the one-line state should reference the nearest concrete future thing ("1:1 Monday", "dev chat in 2 weeks") so silence is grounded in observed schedule, not absence of data.
- 🔵 one-liners just state the candidate-patch count; the substance lives in the inline detail below the headers.

### 7. Branch on day

**1:1s today:** for each person with a 1:1 today, delegate to `prep-1on1` and include its output below the pulse, sectioned by person. Skipped on a deferred run, which only names them in its block.

**Meetings inside the gap (catch-up runs only).** For each 1:1 that happened between a person's floor and today, check `people/<name>/log/` for an entry on that date. If there's none, emit `⧗ <Name> 1:1 on <date> - no log entry; co-process it?` **instead of** a prep brief. Never generate prep for a meeting that has already happened.

**Friday:** after the pulse (deferred runs included), run `quick-scrub-dossier` **and** `quick-scrub-hitlist` for each person, **except anyone whose `Last full review` is today**: a refresh just rewrote their files, and a scrub on top would re-open what it closed. Friday, as the week winds down and commitments land, is when there's the headspace to prune the trackers - maintenance, not a Monday running-start; both scrubs feed into that. `quick-scrub-dossier` is the dossier's structural pass (auto-applies trivial fixes, proposes the rest); `quick-scrub-hitlist` is the hit list's readability pass (with `Hitlist scrub auto-apply` on - the default - it auto-applies the loss-free edits: Status-cell compactions + topic tidies/format-normalisation, behind its rail gate, and proposes split-flags + topic-queue consolidations/purity refactors; with the flag off it's fully propose-only - pass the flag value from Step 1 when delegating). Show a one-line per-person summary carrying both:

```
Friday maintenance:
   Alice   - dossier 🟢 clean · hitlist 🟢 clean
   Bob     - dossier 🟡 3 diffs · hitlist 🟡 2 compactions + 1 split-flag (see below)
   ...
```

Include the actual proposed diffs from any 🟡 or 🔴 result inline after this summary, ready for the user to review in-session. Auto-applied dossier fixes are already on disk; do not surface them line-by-line unless something material changed. With `Hitlist scrub auto-apply` on (the default), `quick-scrub-hitlist`'s loss-free compactions/tidies are likewise already on disk (all before/afters recorded to that day's root `.temp-YYYYMMDD-quick-scrub.local.md` run-log) - surface them as a one-line count, not line-by-line - while its split-flags and topic-queue consolidations/purity refactors are proposed and wait for confirmation. With the flag off, everything it produces waits for confirmation (the run-log is still written). On a deferred run, the scrub detail renders above the deferred block and the summary is one line inside it.

**Stale temp files.** Run `quick-scrub-hitlist` Step 9 once here, in the orchestrator, and tell the per-person subagents to skip it. If any root `.temp-YYYYMMDD-<topic>.local.md` file is more than 30 days old, add one block listing each with its age and a recommendation to delete. Recommend only: delete nothing until the user explicitly agrees, and then only files on that list (Step 9's narrow-reading rule).

**Dossier 90+ days unrefreshed:** add a one-line note recommending `deep-refresh-dossier` for that person. Do not auto-run it; it's heavyweight and needs the user's intent.

### 8. Closing recap (rendered last, after any Step 7 branch output)

Not on a deferred run (the deferred block is the whole output). Claude Code shows the *end* of the conversation first, so the last thing in the output must be the fastest possible read - the user's first 15-20 seconds land here, then they scroll up into the opening pulse and detail blocks for the facts. After the opening pulse and any Step 7 branch content (prep briefs, scrub diffs), emit a minimalist recap: **one emoji-led line per person**, precedence order (🔵 → 🔴 → 🟡 → 🟢), then any live special-ops flags, then the disk-state line, then the acknowledgement line.

```
🔵 <Name>: <one-line headline development> (<confidence>) [+N FYI]
🔴 <Name>: <triggers, comma-separated>
🟡 <Name>: <triggers, comma-separated>
🟢 <Name>: <nearest concrete future thing>
ℹ️ <Name> 1:1 today - prep above                          # only if a 1:1 fired
⚠️ <Name> dossier 90+ days stale - recommend deep-refresh  # only if stale
ℹ️/⚠️ Friday scrub: <N diffs pending review | clean>        # only on Fridays
✅ Auto-applied <N> patch(es) at <level>+ - <Names>          # only if Step 5 applied any
🏖 You're off <dates>; no handover noted for <Names>        # only when due (below)
💾 Last backup <N> days ago - run python3 export_backup.py  # only when due (below)
Wrote run state only.                                      # or a one-line summary of writes
↩︎ Reply ack once you've read this, and tomorrow's check starts from here.
```

**Own-leave nudge.** If the calendar shows the user starting full-day leave within the next ~3 weeks (not leave that has already begun, and not part-day blocks) and any roster person's hit list has no `Me` row covering those dates, render the 🏖 line and offer to add the rows (cover owner and handover status per person). Fire on first detection and then weekly (fire once per date, `own-leave`).

**Backup nudge.** From the `Last backup` field: `disabled` → never. A date → due every 14 days after it (+14, +28, +42 …) and on each monthly anniversary of it, firing on the first run on or after each due date (fire once per due date, `backup`). `never` or absent → due on the first run that sees it, then counted from `First run` in the state file as if that were the backup date. One line with the age and the command (for `never`: `💾 No backup on record - run python3 export_backup.py`); past 6 weeks, append `(over 6 weeks - anything since then exists only on this machine)`. It is repo-level: never a person's trigger, never a colour.

Rules:

- Exactly one colour line per person. A fully-clear day is N green lines - that is the per-person "all clear" signal (mirrors the opening pulse's never-omit-🟢 rule).
- 🔵 lines state the headline development + confidence + a `+N FYI` count that folds in no-change reconfirms, new-item awareness notes and unanswered asks. Their substance stays in the opening detail blocks; the recap is a pointer, not a second source.
- Special-ops flags (ℹ️/⚠️/🏖/💾) render only when their condition is live. Normal ops produce no flag lines - omit them entirely rather than stating "none".
- The recap never introduces a fact absent from the opening pulse, except the 🏖 and 💾 lines, which are repo-level and live only here.
- **Always end with the `ack` line.** Without it the user has no cheap way to say "read it, nothing to do", the floors never advance, and every later run becomes a catch-up.
- **The recap is the terminal output - nothing follows it.** No sign-off, no "what I checked", no separate "summary of the run". Any commentary you want to add goes *above* the recap (in or right after the opening pulse). The recap *is* the run summary - never author a second one, or it lands last and buries the recap (Claude Code surfaces the end of the conversation first). This holds across turn boundaries too: if a tool result (e.g. the push notification) comes back after you have more to say, say it *before* rendering the recap, not after.

### 9. Write run state, and hold

At the end of every run, update `.daily-tend-state.local.md`: `Last run` with its class; on a full run also `Last full run`, with its date appended to `Unread full runs` if it was scheduled or the list emptied if the user asked for it, and each person's `Last bucket`; each scanned person's `Newest seen`, `Pending 🔵` and `🔵 since`; and the `## Fired` keys this run rendered (none on a deferred run). Set `First run` if absent.

**Acknowledgement** is what advances the floors. Either of these counts:

- The user replies `ack` (or plainly says there's nothing to action), or
- A 🔵 patch the user confirmed or rejected in-session produced a write or an explicit rejection.

On acknowledgement, set `Last acknowledged` to now, empty `Unread full runs`, and move each person's coverage floor forward:

- to the `before_ts` of their last **completed** scan (a coverage-suspect scan still counts once the user has seen the warning);
- but no later than the oldest evidence timestamp of any patch of theirs that is still unresolved, so a plain `ack` never drops pending evidence out of the next scan's window;
- for a person skipped only because they had no open commitments, to now.

Clear `Pending 🔵` and `🔵 since` for people whose patches were all resolved. A person whose scan should have run but didn't (missing Slack handle, tool failure) keeps their floor.

Daily-tend is otherwise read-mostly. The only writes it triggers are:

- The run state file, every run (above)
- The `State` cell of a `Leave & cover` row, when its start or end date has passed (`Upcoming` → `Active` → `Returned`). Date-derived only; never the dates, cover or handover fields.
- `quick-scrub-dossier`'s auto-applied trivial fixes (on Fridays), with their entries in the same day's quick-scrub run-log
- Hit-list commitment-table patches that the user confirms in response to a 🔵 candidate patch (per the CLAUDE.md rule that allows auto-apply after confirmation)
- Topics-queue consistency amendments paired with a confirmed 🔵 patch (see Step 6) - applied in the same edit pass as the commitment-table patch
- Successor rows for recurring obligations, un-parking, absence-scoped dispositions, and `Me` leave rows, each only after the user confirms them in-session
- Only when the user has opted in with `Daily-tend auto-apply patches if confidence at least` set to `high` or `medium`: candidate patches at or above that confidence that pass the Step 5 hold rules, together with their paired topics-queue amendments, plus their before/after entries in that day's `.temp-YYYYMMDD-daily-tend-autoapply.local.md` run-log at the repo root
- `quick-scrub-hitlist`, on Fridays: **(a)** when `Hitlist scrub auto-apply` is on (the default), its rail-gated loss-free edits (Status-cell compactions + topic tidies/format-normalisation) are written into the hit list; and **(b) regardless of the flag**, all its before/afters (applied + proposed) are recorded in that day's `.temp-YYYYMMDD-quick-scrub.local.md` run-log at the repo root. Its split-flags / consolidations / purity refactors are never written to the hit list - only logged as proposed. It may also trim a long-`Returned` leave row (behind its own log check).
- Nothing else

Anything proposed (dossier-scrub diffs; `quick-scrub-hitlist`'s split-flags / topic-queue consolidations / purity refactors - plus its compactions/tidies too when `Hitlist scrub auto-apply` is off; prep notes; refresh suggestion; 🔵 candidate patches below the auto-apply threshold, or held by Step 5, which is all of them at the default `none`) waits for the user's response, same as those skills' own protocols.

**Post-confirmation re-summary.** When the user confirms or rejects 🔵 candidate patches in-session and the resulting write resolves the 🔵, re-evaluate the trigger set (Step 4) against the just-applied change and re-emit that person's single updated closing-recap line - their new 🔴/🟡/🟢 state and a one-clause reason - plus a compact summary of what was written to disk. A re-dated commitment now within 48h becomes 🟡, not 🔵; one with nothing else aging drops to 🟢. Don't re-render the whole pulse; just the changed person's line and the write summary. The confirmation is also an acknowledgement: advance the floors as above.

## Running as a scheduled routine

When invoked as a scheduled task (unattended, user not present), the protocol above runs unchanged, plus two wrappers. The machine-local trigger should be thin and point here rather than restating any of this, so behaviour lives in one place and the two can't drift.

**OOO / public-holiday gate (before anything else).** Fetch today's events, timed ones included: calendars such as Google's store an out-of-office block as a timed event, never an all-day one. Skip the day only if the user is off for **all of their working day**: an event of type `outOfOffice`, or one whose title matches (case-insensitive) `bank holiday`, `OOO`, `out of office`, `annual leave`, `holiday`, `public holiday`, that is all-day or runs from 09:00 or earlier to 17:00 or later in the user-config timezone. Look in any holidays calendar the user has as well as the primary one. Then send a one-line push notification (`Daily pulse skipped: <event title>`) and exit immediately. No pulse, scrub, or prep on these days, and no state write: the floors stay put, so the first run back covers the gap. A **part-day** block doesn't skip the run; if a 1:1 falls inside one, say so next to it. Check the gate before reading any people files. On a normal day this check is silent - never narrate a non-triggered check.

**Push notification (on completion).** Mirror the closing recap in one short line:

- Title: `Daily pulse: 🔵 C · 🔴 N · 🟡 M · 🟢 K` (a deferred run: `Daily pulse deferred: <N> pending confirms`)
- Body (Tue-Fri default): 🔵 names first (`Confirm: <Name>`) since they gate the rest; else 🔴 names; else `all clear`. On a 1:1 day append `· prep ready for <Name>`. On Friday append `· Friday scrub: X diffs pending` (or `Friday scrub: clean`). If Step 5 applied any patches, append `· auto-applied N`. A deferred run's body: `run /daily-tend when ready`, with any new 🔴 names first (`🔴 <Name> · run /daily-tend when ready`).
- One line only; the full content stays in-session to open from the notification.

**Output order (the recap must end the run).** Because Claude Code surfaces the end of the conversation first, the Step 8 recap (or, on a deferred run, the deferred block) has to be the last thing the user sees on return. Emit in this exact sequence, then stop:

1. Opening pulse + inline 🔵 detail + any Step 7 branch content + any commentary you want to add.
2. The run-state write (Step 9) and the `PushNotification` call (it mirrors the recap, so compute the recap content first).
3. The Step 8 closing recap as the **final message**, with no text after it.

Fire the push *before* rendering the recap, not after: the push produces a tool result and hence another turn, and anything you write in that turn lands beneath whatever came before it. Push-then-recap keeps the recap terminal. Do not write a "Daily-tend complete / here's what I found" wrap-up in the post-push turn - that is exactly the self-authored summary Step 8 forbids; the recap already is it.

Autonomous-run discipline: make reasonable choices without asking. The Step 9 write rules still bind - the run state is written; leave `State` transitions are written; Friday `quick-scrub-dossier` auto-fixes get written; with `Hitlist scrub auto-apply` on (the default), `quick-scrub-hitlist`'s rail-gated loss-free compactions/tidies also get written to the hit list unattended, while its split-flags / consolidations / purity refactors are proposed and held; that day's `.temp-YYYYMMDD-quick-scrub.local.md` run-log (all before/afters) is written unattended regardless of the flag, as the audit trail; user-confirmed 🔵 patches won't occur unattended, but patches at or above an opted-in `Daily-tend auto-apply patches if confidence at least` threshold are applied and logged by Step 5 unattended, because the config field is the user's standing instruction (the default `none` writes nothing); stale `.temp-` files are only ever flagged, never deleted; everything else is proposed and held. An unattended run never acknowledges itself.

## Trigger vocab

Locked set. Expanding the vocab should be a deliberate decision, not a quiet drift; new triggers go through a conscious vocab update so colour stability across runs is preserved. The last update (alpha) added the two leave/parking 🟡 triggers, moved the break trigger onto the `Leave & cover` table, and added the 48h limit on 🔵 masking.

| Trigger | Colour | Notes |
|---------|--------|-------|
| Slack evidence contradicts hit list (from `ambient-slack-scan`) | 🔵 | Person-level override for 48h, then a `[N🔵]` suffix on the live bucket. Lifted when the user confirms or rejects, or when Step 5 auto-applies the patch under an opted-in threshold. |
| Overdue commitment | 🔴 | Either side. Past due date, status still Open. |
| Commitment due today, no movement signal in 48h | 🔴 | Movement = a log entry or the row's `Last touched` within 48h. |
| Leave starts today or on the next working day, cover unresolved | 🔴 | From `Leave & cover`: cover owner `-` or handover not `Confirmed`. The person's leave or the user's (`Me`). |
| Unresolved flag-only items from last scrub | 🔴 | Carries forward until the user actions. |
| 1:1 today | 🟡 | Triggers prep-1on1 delegation. |
| Deadline within 48h | 🟡 | |
| No log activity in 3+ weeks | 🟡 | Watch; not in itself a problem. |
| Pending scrub diffs | 🟡 | From either Friday scrub (`quick-scrub-dossier` or `quick-scrub-hitlist`), carried until the user actions them. |
| Dossier 90+ days unrefreshed | 🟡 | Recommend `deep-refresh-dossier`. |
| Leave within 14 days, cover or handover unresolved | 🟡 | Text carries the pre-leave crunch count and any collision. |
| Parked rows due to un-park | 🟡 | `Parked until <Who> returns <date>` with the date today or earlier. Persists until the rows are un-parked. |

Not triggers (never change a colour): unanswered asks, the own-leave nudge, the backup nudge, coverage warnings.

## What to push back on

- If the pulse is consistently 🔴 for the same person across multiple days, that's a pattern - surface it. The point of stable triggers is to make patterns visible.
- If the user dismisses an Action item without resolving it, do not silently re-flag the next day at the same level. The dossier or hit list should change to reflect the new reality, otherwise the pulse degrades.
- If the user asks to switch off deferral because "it's just one more pulse", point out that unread pulses stacking up is what made the scheduled task unusable before. Offer a shorter window or `ack` instead.

## What to avoid

- Don't run `deep-refresh-dossier` unattended. It's heavyweight and produces a lot of output that needs the user's engagement.
- Don't expand the trigger vocab on the fly. A trigger added today becomes a recurring colour swing tomorrow.
- Don't paraphrase the dossier in the pulse. The pulse is about what to attend to today, not a summary of the person.
- Don't omit the 🟢 section even when it's the only one populated. "Everything is fine" is the most valuable output most days.
- Don't advance a coverage floor without an acknowledgement, and never from `Last touched` or file mtimes.
- Don't describe a scan window as a duration. Endpoints, always.
- Don't auto-apply 🔵 candidate patches unless the user has opted in through the `Daily-tend auto-apply patches if confidence at least` threshold, and then only patches at or above it that pass the Step 5 hold rules. The default is propose-then-confirm, and that is the bucket's whole point. Never round a patch's confidence up to clear the threshold, and never suggest the opt-in in the run's output. A patch that "obviously" should be auto-applied is no reason to loosen anything. At `none` it waits by design. Under an opted-in threshold, the matching or confidence rules in `ambient-slack-scan` may be too aggressive: flag it for review there, and never loosen `high` / `medium` to clear a threshold.
