---
name: deep-refresh-dossier
description: Pressure-test a person's dossier against the log and hit list, then fix what it finds in the same run. Checks the dossier still does its job (length, shape, one growth frame), resolves deferrals parked for the refresh, audits claims for confirmation bias, triages zombie and recurring hit-list rows, archives old Completed rows, plays the findings back, takes the user's dispositions, and proposes the diff. Writes only after confirmation, and leaves a durable log entry of what was audited. Quarterly cadence; the heavyweight counterpart to quick-scrub-dossier.
---

# Deep refresh dossier

The single biggest failure mode for the dossier is confirmation bias: once a claim is in the dossier, every new observation pattern-matches to it. This skill is the counter. Its second job is upkeep that only makes sense with the whole corpus loaded: keeping the dossier short enough to do its job, and moving old closed rows out of the hit list.

## When to load this skill

- The user asks to audit, challenge, or pressure-test a dossier
- The user asks "is this still true about X"
- Quarterly check: it's been ~90 days since the last full review (check the "Last full review" date at the top of dossier.md). `daily-tend` surfaces this; it never runs the refresh unattended.
- A dossier that has never been audited since its seed
- After a major event that might have shifted the relationship (promotion, project failure, restructure)

## Protocol

### 1. Read, and size the inputs first

The inputs are usually far bigger than they look. Start by reporting the byte size of the dossier, the hit list and the log folder, so the user knows the scale.

- `people/<name>/dossier.md`, in full.
- `people/<name>/hit-list.md`: the corrections log, Open commitments, Leave & cover and both topic queues in full. Read Completed when you need evidence (step 5) or are choosing archive candidates (step 7), not up front.
- `people/<name>/log/`: the last 6 months at minimum, all of it if the log is younger than that. Find the most recent `*-deep-refresh.md` entry: it records which sections the last audit covered and what was decided.
- `people/<name>/hit-list-archive.md`, only if a cross-reference points at a row that isn't in `hit-list.md`.
- Today's `.temp-YYYYMMDD-quick-scrub.local.md` and `.temp-YYYYMMDD-daily-tend-autoapply.local.md` at the repo root, if present: note any edits to this person's dossier or hit list, because the audit is then reading a tracker that just moved.
- Optional, for sections that were seeded from an external document: the development plan or shared 1:1 page linked in Supplementary resources. Re-reading the source is the best retest for Long-term arc and Strengths.

### 2. Fitness for purpose

Before checking whether claims are true, check whether the dossier still does its job: getting a fresh agent up to speed in 2-3 minutes. Report each of these with a one-line finding:

- **Length.** The target is about one printed page (roughly 4-6 KB of markdown). Report the size, and the size the last `*-deep-refresh.md` entry recorded, so regrowth shows. Past ~25 KB it no longer does its job, and the fix is a rewrite, not a trim. A long-running relationship may not get down to a page: a first refresh of a 35-45 KB dossier has landed near 15 KB. Take that as a ceiling to beat next time, not the target.
- **Section shape against the schema.** Bullet counts against the caps in `schemas/direct-report.md`: How they work 4-7, Strengths 3-5, Growth edges 3-5. Then bullet length: list every bullet over 120 words (schema, "Bullet length"), because counts alone pass a section made of page-long bullets. Flag any section that has turned into a dated changelog or running tally instead of a current-state read.
- **One growth frame.** If Growth edges carries more than one development frame (a seed plan, a review cycle's asks, this quarter's steps), propose one organising frame and map or retire the rest. Respect `Development level: light` in the header: then Growth edges is 2-3 short feedback themes with no tallies.
- **Live threads.** Flag any thread that restates hit-list status, and any `tracked on the hit list` pointer that doesn't resolve to an Open row or queued topic (retire or re-track it).
- **Header.** `Last full review` and `Last input processed` should be bare dates. The one allowed suffix is ` (seed)`; it, and any older free-text suffix such as `(seed only, awaiting first audit)`, gets dropped when this refresh completes.

### 3. Sweep deferrals parked for the refresh

Search the log, the hit list and the dossier itself for anything explicitly deferred to this moment: "deep refresh", "next refresh", "next audit", "at the audit", "quarterly review", "revisit at". Then widen it: "only once decided", "later Q4", "once X eases", "parked", "queued for" a date that has passed. Most deferrals don't name the refresh. List every hit with its source and resolve each one explicitly in the findings (act on it, re-defer with a reason, or drop it). Deferrals that aren't swept here are lost, because nothing else looks for them.

### 4. Choose the sections to audit

- **First audit since the seed:** every section.
- **Otherwise:** 3-4 sections, rotating. If the last audit covered everything, prefer sections it only swept rather than claim-checked. Prefer sections the last `*-deep-refresh.md` entry didn't cover, plus any section that step 2 flagged. Say which you picked and why.

### 5. Audit claims

For each chosen section, pick three claims at random (or the highest-stakes ones for a focused audit) and check each:

- What's the evidence for this claim? Search the log **and** the hit list, Completed included. Some facts arrive through commitment rows and never get a log entry, so "no log support" is not the same as "unsupported".
- What's the strongest evidence against it? Look for contradicting entries, even small ones.
- When was it last reaffirmed, as opposed to inherited from an earlier version of the dossier?
- If it were wrong, what would the user be missing?

Give each claim a status:

- `confirmed`, `drifting`, `contradicted`, `stale` (not touched in the log for 6+ months, or never retested since the seed), or
- `true, not live`: the facts hold, but the thing they describe is parked, finished or no longer the person's. Recommend retiring it, not rewording it, or
- `unverifiable from log - user first-hand`: a claim the log can't confirm by design, because `docs/ethics.md` keeps personal and social context out of it. Ask the user rather than marking it stale.

**Look for drift:**

- Is the dossier framing diverging from what the recent log shows?
- Is there a recurring theme in the log that the dossier doesn't reflect yet?
- Are Strengths credited on past evidence while recent evidence is mixed?
- Are Growth edges still framed as edges when the person has moved past them? A Primary focus that hasn't moved in months gets a "stuck or wrong?" flag.

**Look past the claims.** Checking what the dossier says finds what is wrong with it, not what it leaves out. Ask these four of the recent log, whichever sections you picked:

- **Does the person's main job have a live thread?** Compare Current quarter focus with Live threads. The biggest piece of work often has none, because the threads date from an earlier job.
- **When does their work land, and when does it drift?** Compare three or four asks that landed with three or four that didn't. Look at how each was set (date, audience, quality bar) before concluding anything about the person.
- **What evidence towards the Primary focus is already in the log but not in the dossier?**
- **What is the user's half?** Feedback recorded but never given, promises that slipped, questions left unanswered, conflicting messages about level or prospects. Report these as plainly as findings about the person. They are often the most useful ones, and nobody else will raise them.

**Before flagging a gap from tracker silence** (e.g. "nothing replaces the old three-way"), check the calendar or the relevant channels, or ask. An absence in the tracker is not an absence in reality, and an open row is not evidence that the issue is still open. Confirm either one before it becomes a finding.

**Working relationship health honesty check.** Reread the section. Does it match the tone of recent log entries? If the dossier says "trust improving" but the log shows three difficult conversations, surface it. The schema keeps this section quarterly, and this refresh *is* the quarterly moment: the user's confirmed disposition in step 8 is the quarterly update.

### 6. Triage the hit list

Open-row counts read as a signal about the person, but part of the count is the tracker. Clean it before drawing person-level conclusions.

- **Zombie rows.** Open rows with no real movement for 6+ weeks, or overtaken by events. Judge by what the Status says happened, not by `Last touched`: an administrative edit can make a dead row look fresh. Propose one of: close (Done / Superseded / Moot, with the evidence), re-gate (a new trigger or date), or keep (with a reason). Note how many of the zombies were opened from the user's own asks rather than an agreed commitment, since that's tracker over-recording, not a follow-through problem.
- **Recurring obligations.** Any recurring row (contract, renewal, licence, review cycle) that closed without a successor: propose the successor row with a lead-time date (`schemas/hit-list.md`, "Recurring obligations").
- **Topic sweep.** Give every queued topic an exit, or a reason to stay: already carried by an open row, settled by a message, parked past its date, worth logging but not raising, or still needing a conversation. Aim for a queue that fits a couple of 1:1s. As part of that, match every queued topic against Completed and the rows being archived in step 7, and propose sheds per the live-only rule in `schemas/hit-list.md`. This is the deep backstop that `prep-1on1`'s advisory can't afford to be.

### 7. Choose archive candidates

Move old closed rows to `people/<name>/hit-list-archive.md` (format in `schemas/hit-list.md`, "Archive file"):

- **Cutoff:** rows whose closing date (`Last touched`) is on or before the `Last full review` date in the header **as this refresh begins**, before you update it. That sends the rows the last refresh closed along with it. On a first refresh, where that date is only the seed, propose a cutoff from the log (about 90 days back, or before the most recent 6-8 entries) and let the user set it.
- **Rails, per row.** A row that fails any of these stays in Completed, and the report says why:
  - Its closing note's substance is already in a log entry. Otherwise keep it, or offer to log it first.
  - Nothing live points at it: no Open row, queued topic or dossier line says "see Completed: ..." about it.
  - When the first rail holds back a large share of the rows (common where rows were closed from Slack or a scan rather than a conversation), offer one short backfill log entry covering their closing facts, and say how many rows it would release.
- **Fix a wrong label before the move.** Rows move verbatim, with one exception: a closed row whose `Status` still opens with "Open" gets that word corrected first, and the playback says so.
- **Count first.** Record the row counts of Open, Completed and the archive before the move; step 9 checks them after.

### 8. Play back, then take dispositions

Present the findings in chat **before** drafting any diff. The playback is valuable on its own and stays even when the user wants to move fast.

**Audit summary**
- Today's date, date of the previous full review, input sizes
- Fitness findings (step 2), deferrals found (step 3), sections audited (step 4) and claims checked
- Overall read: holding up / drifting / significantly out of date

**Number everything the user can rule on, in one sequence across the whole playback** (1, 2, 3 ... through findings, hit-list changes and housekeeping), so they can answer "accept all except 4 and 12". Group by what is being asked, most useful first: things for the user to do; facts only they can settle; the dossier's shape; its content; the hit list. Where there is a real choice of wording or action, letter the options (15a, 15b). Say that no reply to a number means accept, and mark the few that are questions of fact as needing an answer, since silence can't settle those. A long run of small, similar items (topics to shed, rows to archive) can share one number, with sub-numbers (38.1, 38.2) in the evidence file.

Keep the playback readable in one sitting. Each number gets a line or two; the full block below goes in a dated `.temp-YYYYMMDD-<name>-refresh.local.md` at the repo root for anyone who wants the evidence. Claims that came back `confirmed` need no number: name them in one line.

**Findings**, one block per claim in that file:

```
**Section: <section name>**
**Claim:** <existing dossier text>
**Status:** confirmed / drifting / contradicted / stale / true, not live / unverifiable from log - user first-hand
**Evidence:** <log entries or hit-list rows that support or undermine>
**Recommendation:** keep as-is / revise to "<proposed text>" / remove / needs first-hand check by the user
```

**Things the dossier is missing.** Patterns in the log that haven't reached the dossier. Propose specific additions with reasoning.

**Things the dossier might be wrong about.** The strongest contradictions. Don't soften these.

**Hit-list triage.** Zombie rows with proposed dispositions, missing successor rows, topic sheds, and the archive candidates as counts per table plus any rows held back by a rail.

Then ask for dispositions: per finding (accept / reject / amend), on the WRH flag, on the archive list, and on the deferrals.

**Scanlist check (defence-in-depth).** Upstream-contributor mode only (see CLAUDE.md User config); skip entirely unless `config.local.md` sets `Upstream contributor: yes`. While the full corpus is loaded, scan the dossier and hit list for private proper nouns (colleagues, internal team names, codenames, products, partners) that aren't yet in the gitignored `.promotion-scanlist.local.md`. Surface gaps as a separate list the user can triage term by term, with how often each appears. Test each term against the tracked files first, and leave out any that match the template's own text; on confirmation, append the agreed terms (regex fragments, one per line) to that file, following `bootstrap-person` step 5: first names where that's the form the files use, and no bare entry for a name that is also an ordinary word. Never write them into a tracked file. Skip generic third-party tool names.

### 9. Propose the diff, then write on confirmation

In the same run, once dispositions are in, draft the changes:

- **Dossier edits** in the `coprocess-input` propose-diff shape (`Current / Proposed / Reasoning`), per section. When step 2 found a section, or the whole dossier, needs restructuring, propose a whole-section (or whole-file) rewrite rather than a line-by-line diff, and say what was dropped and where it now lives (log, hit list, or nowhere).
- **Nothing personal from the rulings.** Users explain themselves freely when ruling on findings. Family, health and travel details mentioned along the way stay out of every draft (`docs/ethics.md`).
- **Hit-list reconciliation** for every approved dossier change, plus the approved zombie closes, successor rows and topic sheds.
- **The archive move** as a list of rows per table.
- **Check the drafts before showing them:** every link also appears in the original files, the corrections log and the untouched rows are unchanged, and each queued topic you dropped is listed in the refresh log entry, so nothing disappears without a record.

Write only what the user approves:

- Dossier edits per section, as `coprocess-input` does. "Yes to all" means all.
- Hit-list changes and the archive move. After the move, re-count Open, Completed and archive rows: the totals must equal the step 7 counts plus any rows added or closed in this pass. On any mismatch, stop and restore the hit list from the pre-move text.
- **The refresh log entry**: `people/<name>/log/YYYY-MM-DD-deep-refresh.md`, in the `schemas/log-entry.md` shape. Under the title, an italic note that this records an audit, not an interaction. `What happened`: input sizes, fitness findings, overall read. `Decisions`: the user's dispositions. `Signal`: **the sections audited this pass** (the next refresh rotates from this line), the new dossier size, and rows archived. This is what lets the next audit see what this one concluded.
- `Last full review` set to today as a bare date. Do this last, and only if the user confirms the audit is complete.
- Appending confirmed terms to `.promotion-scanlist.local.md` (scanlist check, upstream-contributor mode only).

Nothing else is written. `hit-list-archive.md` is written only by this skill.

## What to push back on

- If the user argues for keeping a claim the audit found contradicted, ask for the evidence. Don't fold to assertion.
- If the user is overly self-critical about a relationship the log shows is fine, surface the discrepancy.
- If a growth edge has been listed for 6+ months without progress, challenge whether it's still the right framing or whether something has changed (a different blocker, priority, or person).
- If the user wants to skip the playback and go straight to edits, offer the short form of the summary, but don't drop it: the dispositions are only as good as the findings they're based on.

## What to avoid

- Don't audit every section every time, except on the first audit after a seed. Rotate.
- Don't surface every minor inconsistency. Focus on findings that would change the user's behaviour with the person.
- Don't be edgelord-honest for its own sake. The goal is accuracy, not provocation.
- Don't archive a row because it's old. The cutoff is relative to the previous review, and the rails bind.
