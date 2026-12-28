---
name: leave-catchup
description: Pulled, one-shot catch-up after the user has been away (roughly a week or more) - back from leave or holiday, or the system simply has not been run for a while and is out of sync. Uses the user's handover notes as the spine - every ask left on the way out gets a verdict - then reconciles each person's open commitments against Slack, calendar, meeting notes and any transcripts the user supplies. Output is one short evaluative read per person, the things that need the user, staffing and money movements, and a "back to baseline" checklist; row-level patches sit in an appendix. Propose-only until the user confirms. Never run unattended.
---

# Leave catch-up

`daily-tend` looks back 48-72 hours and assumes yesterday's pulse was read. After an absence neither holds: the window is weeks, nothing was read, and replaying the missed daily runs would produce N pulses of near-duplicate work. This skill is the one consolidated run that replaces them, and its job is to get the user back to a state `daily-tend` can run from.

A returning user asks three things about each person, in this order: **did what I handed over land, how did they get on while I was out, and what do I now need to do?** The hit list is the wrong index for that. The handover is the right one, and the hit list gets reconciled underneath it.

## Two modes

Settle which applies at intake and say it in the roster-level block. The protocol below is written for the first; the second changes the points in this table.

- **Away** - the user was absent. The default.
- **Present, system not run** - the user was at work throughout but did not run this system, so the tracker fell behind. There is no handover, no cover and no return.

| | Away | Present, system not run |
|---|---|---|
| Spine | Handover, else parting asks, else rows | Rows only |
| Cover pass (C) | One per cover owner | Skipped; say so |
| User-authored pass (B) | Page the window, then filter | Do not page it - it is the user's whole working fortnight. Read the DM with the person directly, search messages `with:` the person, then row terms. Label it "scoped" in Coverage |
| A date that passed in the window | Not slippage | May be slippage. State the fact and raise the question; still no verdict |
| The user's own overdue rows | Un-parked and re-dated from the return | A main finding: they go in the front table and in "Needs you", and "Pattern to check" may be about the user's side ("three things you owe her stood still all window"). The user may have discharged one where the scan cannot reach - a comment in a design tool, a ticket, a call - so write "no trace found", not "did not move" |
| `un-park`, `spent`, `(SR)` | As defined in Step 6 | Empty by construction; do not use them. Mark a conclusion that rests only on the person's own account as "own account" |
| Front table title | "Handover verdicts", or "Was due while you were out" | "Was due while the system was not run" |
| Read: first element | Handover outcomes | What was due or urgent at the baseline |
| Read: "their own account" | From a since-return conversation | From the in-window 1:1s |
| Catch-up log entry | One per person, dated the return day | Often unnecessary, because the user's own meetings each get a log entry. Write one only for movement no interaction covers, dated the window end |

## When to load this skill

- The user says they are back from leave / holiday / time off and wants to catch up
- The gap since the last processed input is more than ~5 working days across the roster
- `daily-tend` would otherwise have to look back further than its window

**Pulled, never pushed.** Do not run this from a scheduled task. A catch-up nobody asked for is the backlog it exists to prevent.

## What this skill does NOT do

- It does not audit the dossier. Strategic drift is `deep-refresh-dossier`'s job; this skill flags a dossier change only for a hard structural fact (role, reporting line, scope, contract).
- It does not prep for meetings that already happened, and it does not replay each missed day.
- It does not write anything before the user confirms. Not the hit list, not the log. The one exception is material the user was in the room for and supplies for co-processing (Step 3). `daily-tend`'s opt-in auto-apply threshold does not extend here: the `high` / `medium` marks in Step 6 guide the user's review and never authorise a write.
- It does not record why anyone was away - see "Absence reasons" below.
- It does not treat a date that passed during an absence as slippage (away mode; see "Two modes").
- It does not issue performance verdicts. It can point at a pattern in the evidence and ask (Step 7).

## Protocol

### 1. Intake

Ask once, in a single message, and carry on with whatever is answered. Never block on it.

- **Absence shape.** Last working moment, first working moment, and any part-time days either side - or, in present mode, when the system was last run. Take times from the user or from message timestamps, never from file modification times or a connector's rendered clock.
- **Handover notes.** Anything written on the way out, and where it lives. This is the single most valuable input.
- **Cover.** Who covered, per person or per area.
- **Transcripts and notes from meetings since the return**, and from any meeting during the absence the user has a record of. If the user has already been back some days, these carry most of the evaluative picture and are not discoverable any other way. Ask for them up front.
- **1:1s with no transcript.** List the in-window 1:1 slots from the calendar and ask which ran and whether the user has notes, however rough. "Unknown whether it ran" is cheap to resolve by asking, and notes that arrive after the scan force a second pass over rows already patched.
- **Where decisions get written down** besides Slack.

**If handover or cover is not given, find it.** Read the user's own messages from the last working day: handover notes are usually linked there, and cover is usually named there ("ping X while I'm out"). A handover found this way is read exactly as if the user had supplied it. There may be several cover owners, split by area.

**Running without a handover.** A handover is the best spine, not a precondition. Short or unplanned absences often have none, and the run must still work. Pick the spine by walking this ladder, stop at the first rung that yields something, and say in the roster-level block which rung was used:

1. **Written handover** - supplied at intake, or found linked from the last-day messages.
2. **Parting asks** - no document, but the user left asks in messages on the last one or two working days ("can you pick up X", "please send Y by Friday"). Collect them per person; they are the de facto handover and get verdicts exactly as handover lines do.
3. **Rows only** - no document and no parting asks. The spine is the open commitment rows, ordered by what was most time-sensitive on the day the user left: due dates falling inside or just after the absence first, then rows the last log entry or the 1:1 topics queue marked as urgent.

On rung 3 the front table still uses the verdict words, for readability; the row class in the appendix is the record. On this rung the output changes shape, and should say so rather than fake a handover:

- The **Read** leads with the time-sensitive rows instead of handover outcomes: of what was due or urgent when the user left, what moved and what did not.
- The **Handover verdicts** table is replaced by a short **"Was due while you were out"** table - the same columns, built from those rows.
- "How they covered" is only reportable where there is evidence the person picked something up unasked. Otherwise leave it out; do not infer cover from routine activity.
- Add one line to the roster-level block: "No handover or parting asks found - spine is the hit list." It tells the user why the read is thinner, and that a two-line handover next time would sharpen it.

Never invent asks to fill the table. An empty rung is a finding, not a gap to paper over.

### 2. Fix the window as explicit endpoints

The window **start** is the previous catch-up's recorded window end, if there is one. Otherwise, per person, it is the earlier of the newest log entry's date and the latest `Last touched` in the hit list, then back one further business day as overlap. The window **end** is now.

Record the window end in the roster-level block so the next run can start from it. After a retroactive catch-up, `Last touched` values and log dates can be later than the evidence they hold, so the fallback rule is unsafe on its own.

- State every window as two timestamps in the user-config timezone, never as a duration. A duration invites a silently truncated scan; endpoints can be checked.
- Pass endpoints to search tools as Unix timestamps through their dedicated parameters, not as date strings in the query.
- **Convert every time you report.** Connectors render in the machine's timezone, which may not be the configured one. Derive times from the raw message timestamp.
- **If the user has already been back some days,** still classify once, as of now. Tag evidence dated after the return, and say so when a conclusion rests only on it - the user's own catch-up activity can make things look more settled than they were.

### 3. Co-process what the user was in the room for, first

Transcripts and notes the user supplies go through `coprocess-input` **before** the scan, oldest first - each with its normal confirm, or in one batch if the user says to write them directly. Then classify against the tracker as it stands afterwards.

The first no-handover run classified and co-processed in a single pass, and ended with rows half-applied from a transcript and half-proposed from Slack. Doing the conversations first leaves the scan to cover only what no conversation did, which is usually a short list. Rows that co-processing creates in this step are listed in the appendix, not classed.

### 4. Read the baseline

For each real person (exclude `_`- and `.`-prefixed folders): the hit list's open rows, both topics queues and the corrections log in full (skim the Completed tables - they can be most of the file), the dossier, and the last two or three log entries. The baseline is what the user believed on the day they left.

Then build the **ask list** for the person from whichever spine Step 1 settled on: every handover line or parting ask that names them, is owned by them, or bears on one of their rows - or, on the rows-only rung, their time-sensitive rows. Each item gets a verdict in Step 5.

- **Decompose.** A line holding two asks ("update the cards and sanity-check with X") is two items.
- **Not asks:** routing lines ("ping X on finance") tell you who covered; context lines describe work owned by others. Use both as evidence, give neither a verdict.
- **The user's own items** - things they parked for their return, or said they would drop - are not the person's to land. List them under "Needs you" as un-parked, with whatever happened to them meanwhile.

### 5. Gather evidence

The orchestrator does the shared work once: intake, reading the handover, fetching the calendar and reducing each event to a one-line fact, and collecting roster-level facts (Step 7). Then run one `Agent` subagent per person so message bulk stays out of the main context. Subagents do not inherit CLAUDE.md or `config.local.md`: pass the user's Slack ID, timezone, absence shape, cover owners, window endpoints, the handover text for that person, calendar facts and transcript paths explicitly.

Work **outward from the ask list**: search for evidence on each handover ask first, then each open row, then sweep for what is new.

**Slack - four passes over the same window.**

- **Pass A - person-authored.** Everything the person wrote. The primary source.
- **Pass B - user-authored, scoped** (away mode; present mode differs, see "Two modes"). Not sparse: the last working day alone can run to a hundred messages. Page the whole window first, then keep only (a) the DM with the person, (b) threads the person is in, (c) messages containing a handover or row term, and (d) the last working day in full, which is where asks were left. Exclude self-DMs and bot output.
- **Pass C - cover-authored**, for each cover owner: messages that touch this person, their rows or their handover asks.
- **Pass D - term sweep, any author.** One or two distinctive terms per ask and per row. A generic term (a platform or vendor name) will hit the cap; pair it with a second term or drop it.

Rules for all passes:

- **Slice by time, oldest first.** A newest-first cap drops the start of the absence, the part the user is least able to reconstruct.
- **Read the thread, not just the hit.** Closing evidence is very often a third party's reply. For any hit that bears on an ask or a row, read its thread.
- **Coverage assertion (mandatory).** Each pass reports its count plus the oldest and newest timestamp seen. A pass is **coverage-suspect** if a slice hit its cap, if newest-seen is more than two of the person's own working days short of the window end (a part-timer's days off are not a gap), or if the count is far below what that person's normal week suggests. Re-slice, or cross-check by reading the DM channel and the person's home channel directly, before reporting. If the direct read confirms a low count is real (a week spent in meetings), say so and drop the flag. Never report a clean empty from a truncated scan. Label any pass reused from an earlier run as reused.
- **Say what search cannot see.** It only reaches what the user can reach. DMs between the person and whoever covered are invisible; state that in Coverage.

**Asks in both directions.** Collect: asks the user left that have no visible response; asks from the person to the user or the cover with no reply; and asks from others that name both. Mark an ask "answered in a meeting" when a transcript shows it.

**Calendar.** From the orchestrator's one-line facts: every meeting with the person inside the window, and every one in the seven days after.

- **"Accepted" is not attendance, and "no response" is not absence.** A 1:1 instance inside the full absence did not run with the user, whatever the status says. Before settling on "unknown", read the DM around the slot - a moved or repurposed 1:1 usually shows there - and ask the user.
- **Meeting notes are evidence.** Where an in-window event carries a notes or transcript document and the person attended or the meeting bears on an ask or row, read it. Meetings that ran without the user are where decisions were taken out loud and never typed. These documents are large: search them for the person's name and the ask and row terms first, and read in full only where that hits. Where the document connector can only return a whole document, hand the triage to a helper agent that returns extracts. Say in Coverage which were read, read via helper, searched or skipped. Auto-generated notes often label in-room speakers by the room's name: treat attribution as unreliable.
- **Small meetings the user attended are interactions.** A meeting of up to about four people that the user and the person were both in, with notes attached, is a co-process candidate in its own right. List it under "Back to baseline" rather than folding it into the catch-up entry.

**Supplied transcripts.** Read every transcript the user supplied for this person. They are evidence for this run **and** each one still needs its own log entry afterwards (Step 8).

**Linked artefacts.** Read documents, tickets or pages linked from a handover ask or an open row where a connector is available. They show current state only. Where a verdict depends on an artefact that could not be read, say so next to the verdict.

**"Not seen" needs the place read in full.** Before recording that an artefact has not been shared, read the whole message and thread where a sibling artefact landed - one post often carries two documents - and the channels where this person's work normally lands (the dossier's Supplementary resources may list them), not only the DM. If those could not be read, write "not found in <places read>", never "not seen".

**Email - always, where a mail connector exists.** In away mode volume is small by construction. In present mode most of it is notifications: leave them out of the listing, or use them only as pointers to the thread or meeting they announce. Mail carries signal nothing else does:

- **Handover asks that are emails** to people outside the organisation ("send the agenda to the partner by Friday") leave no trace anywhere else.
- **Threads the user was cc'd on** show what led up to an external meeting: who asked for what, who chased, and when.

Search mail from and to the person across the window, and mail involving the external counterparts named in each handover ask. List headers and snippets first and open a thread body only on a hit - bodies are bulky with quoted replies and signatures. Record **whether a thing was done proactively or on a prompt**: an agenda sent only after the partner asked for it is `landed`, with "late, on their prompt" in the evidence clause. Where no mail connector exists, the verdict for an email ask is `no trace` with "email not searched", never `not landed`.

### 6. Classify

**Every handover ask gets one verdict:**

| Verdict | Meaning |
|---------|---------|
| `landed` | Done. If it landed somewhere other than where asked, or on a different date, say so in the evidence clause |
| `partly` | Some of it done; name the missing part |
| `not landed` | The place it should have appeared was read directly and it is not there |
| `not yet due` | A conditional ask ("once X is live, do Y") whose trigger has not happened |
| `overtaken` | Stood down or replaced by a later decision; name who and when |
| `no trace` | Nothing found either way, or the place it would live could not be searched |

Suffix `(SR)` on any verdict or row class that rests only on evidence from after the return - above all on the person's own account of what they did. The user should know which conclusions nobody else has corroborated.

**Every open commitment gets exactly one class.** Later evidence beats earlier. Where more than one fits, the first in this order wins:

| Class | Meaning | Proposed action |
|-------|---------|-----------------|
| `closing` | The closing trigger was met | Mark Done, cite the evidence |
| `superseded` | Overtaken - no longer needed in this form | Mark Superseded, name what overtook it |
| `spent` | Scoped to the absence, or to a date that fell inside it, and nothing shows it happened | Ask: Done / Moot / carry forward |
| `un-park` | Explicitly waiting for the user's return | Re-date from the return |
| `moved` | Still live, but re-dated, re-scoped, re-owned or blocked | Rewrite the Status to the new state |
| `progressed` | Real movement toward the trigger; date, scope and owner unchanged | Add a dated note; no other change |
| `standing` | Evidence shows it is still true as written | No change; say what confirmed it |
| `no evidence` | Nothing in the window touched it | No change; queue a question |

- **Silence is not confirmation.** `standing` needs evidence from the window. A row confirmed early and silent since is `standing` with the date of the last evidence.
- **A date that passed while the user was away is not slippage.** For "I owe" rows, propose a re-date from the return. For "owes me" rows past due with no evidence, queue the question; do not flag the person. A date already past before the absence began is not `spent` - classify the row on its evidence.
- **One row, one class, one patch.** If closing a row leaves a real next step behind, list it under "New since you left", not as a new row. The one exception is a recurring obligation (a contract or licence renewal, a review cycle): propose its successor row with the close, per `schemas/hit-list.md`, so the next instance isn't lost.
- **Later evidence is applied before the precedence order.** A row with a dated step inside the absence that later evidence shows moving is `moved` or `progressed`, not `spent`. `spent` is for rows nothing else explains.
- **A trigger that is only a date** ("w/c X done") is not met by time passing. With no evidence it is `spent`; ask.
- **A date attached to a meeting is not a deadline before it.** "We will size these at the planning workshop" means the workshop produces the sizing. The row is `progressed`: add a dated note saying what the forum is for. Call work owed beforehand only when the evidence says so; if it is unclear, put the question to the user beside the row patch.
- **A lapsed date with real movement and no new date** is `progressed`; note "date lapsed, none set" rather than inventing one.
- **A row that gains an open question but no state change** stays `standing`; put the question under "Questions for the next conversation".
- **Delivered, but the outcome opened new work** (a review that finished with blockers): close the row on what it asked for and list the successors under "New since you left". Do not hold it open as `moved`.
- **Trigger met on its face, but closing is the owner's judgement:** `closing (medium)`, proposed and never applied without the user.
- **The place was read directly and nothing is there** (a thread still ending on the unanswered question): `standing`, with "read directly, unanswered since <date>". That is stronger than `no evidence` and usually earns a line in "Needs you".
- **A `standing` "I owe" row** may take a dated "still open" note; say so in the patch.
- **Evidence bar** for `closing` / `superseded` / `moved`: a distinctive term match plus a state-change signal, as in `ambient-slack-scan`. Mark `high` or `medium` and name whose evidence it is (person / user / cover / third party / transcript).

**New since the user left** - candidates for `coprocess-input`, never patches: decisions made without the user, new work or deadlines with no row, residual next steps from closed rows, and the person's own absences (dates only).

### 7. Output

The first run of this skill produced 190 findings for three people and buried its own conclusions. Budget hard: **each person's front section is at most ~400 words of prose** (link URLs, table markup and table cell text do not count). The verdict table shows at most eight rows in the front section, least-landed first, and overflows to the appendix; "Needs you" stops at five.

**Roster-level block, once, at the top.** Facts that apply across people are stated once, not per person: the user's own role or reporting change, organisation announcements, who covered (and any dates a cover owner was themselves out), and which spine was used. Where dossiers carry the user's own title or reporting line, propose that change once here for all of them rather than as a per-person diff.

**Order of the whole report.** The user reads top-down and should be able to stop early:

1. The roster-level block.
2. **Every person's front section**, one after another - the six parts below. Nothing else sits between them.
3. **One appendix** after all the front sections, with a sub-section per person.
4. The closing recap.

Do not interleave a person's appendix with their front section: a reader three people deep should not have to scroll past two appendices to reach the third read. Have each subagent return its front section and its appendix as two separately delimited blocks so the orchestrator can assemble them in this order.

**Per person, front section:**

1. **Read** - one paragraph, about 100 words, at the altitude the user thinks at. It must touch all five of these, in roughly a sentence each:
   - **Handover** - of the things flagged on the way out, what landed and what did not.
   - **Delivery** - whether their mainline work kept moving. The handover is not the whole job; a Read that covers only unmet asks misrepresents someone who shipped throughout.
   - **Their own account** - where a since-return conversation exists, how they say it went, in their terms ("says the squad pushed back on X", "says she has enjoyed working directly with the engineers"). What they said, not a mood inferred.
   - **Stuck** - what is blocked, and whether the block sits with them, above them, or with the user.
   - **Yours** - the one or two things the user now needs to do.

   Evidence-backed statements only.
2. **Pattern to check** - at most two lines, and only when evidence stacks up: several asks with no trace, a stated capacity concern, the same blocker on multiple rows. Phrase it as a question for the user ("three of four handover asks left no trace and he raised squad capacity twice - is load the issue?"). Recurring slippage is this system's signal; the cause and the judgement are the user's.
3. **Handover verdicts** - a table: ask, verdict, one-clause evidence with a link. With no handover or parting asks, this becomes the **"Was due while you were out"** table (see "Running without a handover" in Step 1).
4. **Needs you** - at most five: asks awaiting the user in either direction, decisions waiting on them, and the user's own overdue commitments to this person, oldest first.
5. **Staffing and money** - only when present, and pulled to the fore when it is: contract starts, ends and renewals, hiring, budget, supplier or commercial movements that affect the person's work. Facts and dates only. A staffing fact seen only in the user's private messages may not be public yet: include it here, marked "may not be announced", and do not write it to the hit list or log until it has been told to the person or announced.
6. **Back to baseline** - the checklist of what it takes to make this person `daily-tend`-ready again: transcripts to co-process (each named), the count of row patches by class, topics-queue changes, the absence-period log entry, and any dossier propose-diff. This is the user's actual to-do list from the run; make it complete and short.

**Appendix, one sub-section per person, after all front sections** - reference, not reading:

- **Row patches** - one entry per row that is not `standing` / `no evidence`: the Commitment cell verbatim, the current Status cut to its latest dated note (Status cells run to a thousand characters; do not reproduce them), class, evidence link with at most two sentences quoted, proposed Status, confidence, evidence author. `un-park` and `spent` first.
- **Row-class table** - every open row and its class, one line each.
- **New since you left** - the Step 6 list: decisions made without the user, new work or deadlines with no row, residual next steps from closed rows. Candidates for `coprocess-input`.
- **Meetings** - one render line per in-window meeting (forms below).
- **Questions for the next conversation** - `no evidence` rows worth asking about; proposed additions to the 1:1 topics queue.
- **Topics-queue amendments** - shed or rewrite queued topics tracking a closing row, per the live-only / shed-on-close rule in `schemas/hit-list.md`. Also propose trimming bullets the co-processed conversations covered, and moving reminders addressed to the user out of the person's queue.
- **Dossier** - normally "no change". Otherwise a propose-diff, broad timeframes only.
- **Coverage** - window endpoints, per-pass counts with oldest/newest seen, meetings and documents read / searched / skipped, and what search could not see.

**Closing recap** - last thing in the output, one line per person, then the disk-state line. Nothing follows it.

Meetings inside the window never get a prep brief. Render each as one of:

- `⧗ <Name> <meeting> on <date> - ran, no log entry; co-process it?` (with the user, or with a transcript in hand)
- `<Name> <meeting> on <date> - ran without you; notes read` (or `notes not available`)
- `<Name> <meeting> on <date> - ran; co-processed in this pass`
- `<Name> <meeting> on <date> - ran with you; their attendance unknown`
- `<Name> <meeting> on <date> - did not run`
- `<Name> <meeting> on <date> - unknown whether it ran`

### 8. Confirm, then write

Wait for the user. Then, per person, in the order of the "Back to baseline" checklist:

1. **Co-process the remaining interactions**: anything supplied since Step 3, and the small meetings listed as candidates, through `coprocess-input`, oldest first, so every interaction gets its own log entry.
2. Apply the confirmed commitment-table patches and their paired topics-queue amendments.
3. Write **one** log entry for the absence period (meetings that ran without the user fold into it, with their notes linked as references - the log is per-interaction, and the user had none), `YYYY-MM-DD-return-catch-up.md` dated the return day (in present mode `YYYY-MM-DD-catch-up.md` dated the window end, and only if something is left for it to hold), to `schemas/log-entry.md`'s shape. It records what moved while the user was out and is not covered by a transcript, so the substance does not live only in Status cells.
4. Route any dossier change through propose-diff, and reconcile the hit list against it in the same pass.
5. Record misreads the user corrects in that person's corrections log.
6. **Hand back to `daily-tend`.** In `.daily-tend-state.local.md` (create it if absent; format in `skills/daily-tend/SKILL.md`, "Run state"), set each covered person's `Coverage floor` to this catch-up's window end and `Last acknowledged` to now, empty `Unread full runs`, and clear their `Pending 🔵` and `🔵 since`. The next `daily-tend` run is then a normal one instead of re-scanning the whole absence.

When every person is confirmed, say so in one line and hand back to `daily-tend`. If the scheduled routine was switched off for the absence, remind the user once.

## Boundaries

**Absence reasons.** The evidence will contain them - the user's own, and other people's - in DMs, replies and the opening minutes of most transcripts. Link to such a message if it is needed as evidence, never quote it, and never carry the reason, or any health, family or personal detail, into the output, the hit list or the log. Record absences as "was out" with dates. If personal context plainly bears on someone's load, say only that personal context exists and was not recorded; the user holds it.

**Upward context.** The user's messages with their own manager or with the cover owner are often the best cover evidence and are also the user's upward context. Use only what touches this person's asks or rows. Nothing about the user's own standing, remit or relationships goes into a person's file.

**Third parties.** People without a dossier appear only as far as a fact about them changes this person's work: a contract ending, a new starter, a re-assignment. State the fact and the date. No assessment of them, and not their reasons for a decision such as declining a renewal.

## What to push back on

- **"Just apply all of it."** This is the largest batch of patches the system ever proposes, built from traces rather than conversations. Confirm per person at minimum.
- **Running it weeks after the return.** Past about a fortnight back, the user's own activity swamps the absence. Recommend `deep-refresh-dossier` instead.
- **Widening it into a full audit.** If the user starts questioning the dossier's reads, stop and switch skills.

## What to avoid

- Don't describe the window as a duration, in the output or in a subagent prompt.
- Don't report `standing` without evidence, or an empty scan without the coverage assertion.
- Don't flag absence-induced overdue dates as red, on either side.
- Don't turn a new item into a commitment row; it has not been through `coprocess-input`. Rows created by Step 3's co-processing are the exception: they have.
- Don't let the appendix leak upward. If the Read needs a sixth sentence, cut one.
- Don't state a pattern as a conclusion about the person.
- Don't quote more than about two sentences of any message or transcript.
