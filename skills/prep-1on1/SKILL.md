---
name: prep-1on1
description: Prep the user for an upcoming 1:1 or development chat with someone in the people/ directory. Surfaces open commitments, queued topics, recent context, and suggests an agenda shaped by the relationship's current state. On development chats it adds one or two coaching moves; ahead of someone's leave it adds the items that must be confirmed before the session ends. Also flags demonstrably stale queued topics for removal (evidence-gated, propose-only).
---

# Prep for 1:1 or development chat

## When to load this skill

- The user asks to be prepped for a 1:1 ("prep me for my 1:1 with Alice tomorrow")
- The user mentions an upcoming dev chat and wants context
- The user asks "what should I bring up with X" or "what's been going on with X"

## What kind of session?

Two distinct shapes; ask if not obvious:

- **Regular 1:1**: working cadence, mix of tactical and ongoing topics. Agenda shaped around live threads, open commitments, recent log.
- **Development chat**: explicitly developmental, growth-focused. Agenda shaped around growth edges, development-plan progress, stretch opportunities.

If the user says "1:1" without qualification, infer from cadence: a weekly 1:1 is usually regular; a monthly dev 1:1 is developmental. Confirm if uncertain.

**Never prep a meeting that has already happened.** If the date is in the past, check `people/<name>/log/` for an entry on that date. If there isn't one, offer to co-process the meeting instead.

## Protocol

### 1. Read

- `people/<name>/dossier.md`
- `people/<name>/hit-list.md` (especially commitments table, Leave & cover, and queued topics). Completed is the closed-since-last-review set, so reading it in full for the stale-topic check below is cheap. Don't read `hit-list-archive.md`; anything older has been swept by the last `deep-refresh-dossier`.
- The 5 most recent log entries in `people/<name>/log/`

Note any items in the hit list corrections log that affect how the user is framed in relation to this person.

### 2. Synthesise

Produce a structured prep brief:

**Snapshot for this 1:1**
- Date, session type (regular / development / ad-hoc)
- Last 1:1 date and what came out of it
- Capacity context if relevant (their workload, recent stretch, days away; never the reason for an absence)

**Open commitments**
- What the user owes them, with age. Anything overdue gets flagged.
- What they owe the user, with age. Same.

**Queued topics**
- Items from `hit-list.md` queued for this 1:1
- Items from recent log entries flagged for follow-up
- Any topic marked `(standing, until ...)`: always include it, in one line, until its trigger is met
- **Stale-topic advisory.** While reading the queue, flag any entry that is demonstrably stale for removal - but only on corroborating evidence, never age alone. Qualifying evidence: a matching commitment now sitting in the Completed table, or every date the topic references is in the past AND a log entry records an outcome that supersedes it. Surface these as proposed removals in the brief (`stale - recommend dropping; evidence: <…>`), grouped so they're easy to action in one pass. When the bar isn't met, leave the topic and stay silent on it - the failure mode to avoid is pruning a topic that's merely old but still live. This advisory is the **backstop**, not the first line: a closed item's tracking topic should already have been shed at closure time (`coprocess-input` on a move to Completed, `daily-tend` on a confirmed 🔵 close - the live-only / shed-on-close rule in `schemas/hit-list.md`). This pass catches whatever slipped through, plus topics gone stale by other means. This is advice only: prep is read-only (Step 3), so the removal is applied by the caller/user on confirmation, like any other hit-list write. (`daily-tend` inherits this automatically when it delegates the agenda on a 1:1 day.)

**Suggested agenda** (for regular 1:1)
- 2-4 topics, ordered by priority
- For each: why it matters now, what the user might say or ask, what they're trying to land

**Suggested agenda** (for development chat)
- Lead with their primary growth edge from the dossier
- One progress check, one forward-looking conversation
- Stretch opportunity to surface if one is timely
- Reference their long-term arc explicitly; development chats should feel connected to where they're going, not just where they are

**Coaching moves** (development chats only; skip when the dossier header says `Development level: light`)
- One or two moves for the primary growth edge, in `coach-growth`'s shape but compressed: the move, why now (the evidence from the log), and what success looks like in the session. Match "How they work".
- Put this block after the agenda so the brief still leads with what to cover. Keep it to a few lines: the one-page ceiling still holds.
- End with one line offering the full `coach-growth` pass (stretch options, feedback framings) if the user wants more.

**Must confirm before you finish** (only when a `Leave & cover` row for either of you is `Upcoming` and this session is the last or second-to-last before it starts)
- Two or three items, as a block separate from the agenda, drawn from the row's unresolved fields: cover owner not named, handover status not `Confirmed`, open rows dated inside the absence that need a disposition (move, park, or hand to cover).
- These are admin-shaped and have no natural conversational hook, which is exactly why they get missed in a good conversation. Keep them short and checkable.

**What I'd watch for in this session**
- Patterns from recent log entries (tone shifts, recurring frustrations, signs of stretch or coast)
- Anything from "Context to handle with care" that's relevant given the topics
- Working relationship health signals to attend to

**What I'd avoid**
- Topics that would be better in a separate session
- Anything that would surprise them in a way that breaks trust (per "Context to handle with care")

### 3. Hold

Don't write to any file during prep. The prep is read-only synthesis. Anything that comes out of the actual 1:1 gets co-processed afterwards via the coprocess-input skill.

## What to optimise for

- **Brevity over completeness**: the user reads this on their phone before walking into the meeting. 1-page output, hard ceiling.
- **Specificity over generality**: "ask Alice how the Q3 strategy draft is coming" beats "discuss roadmap".
- **The thing they'd forget**: surface the easily-overlooked items (an old commitment that hasn't been touched, a topic queued three weeks ago) more aggressively than the obvious ones.

## What not to do

- Don't produce more than the compressed coaching block. The full coaching pass (three lenses, feedback framings) is `coach-growth`'s job, and it would break the one-page ceiling here.
- Don't generate questions for the sake of filling space. Three sharp items beats seven generic ones.
- Don't paraphrase the dossier back at length. The user wrote it; they don't need it re-read to them.
