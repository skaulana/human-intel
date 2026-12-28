---
name: ambient-slack-scan
description: Pre-triage Slack sweep for daily-tend. For a named person, reads their authored messages between two explicit endpoints (their coverage floor and now) across public channels, private channels, DMs to the user, and group DMs that include the user, and joins them against the open commitments on their hit list. Reads the thread under any message that touches a row, since closing evidence often arrives as someone else's reply. Reports what it actually covered (count, oldest and newest message per pass) so a short sweep can't pass as a clean one, plus any asks left unanswered in either direction. Runs a scoped second pass over the user's own authored messages, matched only against that same person's commitment rows, to catch movement that only the user's messages reveal (a promised DM sent, a meeting forced). Reports candidate patches (Done / Superseded / re-dated / blocked) as evidence for the user to confirm. Does not write to the hit list itself.
---

# Ambient Slack scan

The hit list lags reality whenever a person communicates outside the 1:1. For some people, async/Slack is the default channel, so the hit list will systematically trail unless something else watches that surface. This skill is that watcher. It is partial co-processing on purpose - it surfaces evidence, it does not commit conclusions.

## Scan window

The caller (`daily-tend`) passes the window as **two endpoints**: `after_ts` (the person's coverage floor) and `before_ts` (now), both Unix timestamps. On a normal day that's the default window, `max(48h, back to 07:00 on the previous business day)`; after a gap it reaches back to the person's floor, normally no more than 7 days (the user can override that in `daily-tend`). Do not compute business days inside the skill - the caller has the calendar context. If you're given only `after_ts`, take `before_ts` as now.

Use Unix timestamps for the window, not date strings. Slack's `after:YYYY-MM-DD` treats the date as exclusive (results start from the day after), which silently drops a full day. Timestamps avoid that trap.

**Never describe the window as a duration** in your output. Report the endpoints you were given and the oldest and newest message you actually saw. A run once passed a correct multi-day `after_ts` but described it as "≈96h", and both passes then reported nothing after the first day: a stated duration hides a truncated scan, endpoints expose it.

## When to load this skill

- Invoked by `daily-tend` as pre-triage, before colour assignment
- The user asks "did <person> post anything that changes the hit list?"
- Ad-hoc before a 1:1 when the user suspects the hit list is stale

## What this skill does NOT do

- It does not patch the hit list. Output is candidate patches only; the user confirms via `coprocess-input` or directly, or, under an opted-in confidence threshold, `daily-tend` applies it.
- It does not read message history before `after_ts`. The point is to catch what hasn't been reviewed yet, not to re-audit the past.
- It does not search for messages where the person is only @-mentioned. Its searches are authored-only by design. The one widening is thread reads (step 3): replies under a message that already touches one of this person's rows.
- It does not infer mood, sentiment, or growth-edge signals. That belongs in `coprocess-input`, not here.

## Scope of the sweep

The sweep runs in two passes over the same channel surface and scan window:

**Pass A - person-authored (primary).** Messages authored by `<name>` within the scan window. This is the main watcher; it catches movement the person reports themselves (the common case, since async/Slack is their default channel).

**Pass B - user-authored (scoped).** Messages authored by the user within the same window, matched ONLY against this person's own commitment rows (both "I owe `<name>`" and "`<name>` owes me"). This catches movement that Pass A structurally cannot see, because the message that carries the state-change is the user's, not the person's:

- The user completing something they owe the person (e.g. "DM'd you the workshop takeaways") - an `I owe <name>` row.
- The user driving a change on the person's side (e.g. forcing a meeting, re-dating, unblocking) - a `<name> owes me` row, where the person's own messages show no change ("still outstanding" is not a state-change signal and is correctly skipped in Pass A).

Pass B is deliberately narrow. It is NOT a free sweep of everything the user said - the user touches many people's items in a single channel. A user-authored message produces a candidate patch only if it term-matches one of THIS person's rows AND carries a state-change signal (the same two-part test as Pass A). Everything else the user said is ignored.

Both passes search the same surfaces (the search tool only sees what the user can see, which is the correct boundary):

- **Public channels** (any channel the user has access to)
- **Private channels** the user is a member of
- **1:1 DMs between the user and the person**
- **Group DMs that include both the user and the person**

Channels the user is not a member of are out of scope.

## Protocol

### 1. Inputs

The invoking skill (typically `daily-tend`) must provide:

- The person's name, Slack handle, and Slack user ID (all three live in the Supplementary resources section of their dossier)
- **The user's own Slack user ID** (for Pass B's `from:` filter). The caller sources it from `config.local.md` ("Slack user ID" field); if absent there, the caller resolves it once via `slack_search_users` on the logged-in identity. See "User config" in CLAUDE.md.
- The current open commitments table from `people/<name>/hit-list.md` (both "I owe <name>" and "<name> owes me")
- The `after_ts` and `before_ts` Unix timestamps marking the window's endpoints

If any are missing, stop and ask. Do not guess. (In particular, do not re-resolve the Slack handle from email if it's missing - that's a sign the dossier hasn't been initialised for ambient-slack-scan yet, and the caller should fail closed.)

**Own-ID fallback (ad-hoc / inline runs).** When invoked directly rather than via `daily-tend`, no caller supplies the user's own ID: read it from `config.local.md` ("Slack user ID"); if the file or field is absent, resolve it once via `slack_search_users` (which returns the logged-in user's ID) and use it for the run. Never hardcode it into this file - that leaks a personal ID into the tracked template and breaks on the next template update.

### 2. Pull messages

Run two independent queries with `slack_search_public_and_private`. The user ID form (e.g. `from:<@U01ABCDEFGH>`) is more reliable than the handle form when the handle has dots or special characters.

Pass the window through the tool's dedicated **`after` and `before` parameters** (Unix timestamps), never inside the search text. The `after:` modifier in search text only accepts a `YYYY-MM-DD` date; a Unix timestamp placed there is silently rejected and the search returns **zero results**. The author goes in whichever parameter takes Slack's search modifiers: `filters` in current versions of the connector, `query` in older ones. Check the tool's own definition rather than assuming.

- **Pass A (person-authored):** `from:<@PERSON_USER_ID>` with `after=<after_ts>`, `before=<before_ts>` (the person's ID from their dossier)
- **Pass B (user-authored):** `from:<@OWN_USER_ID>` with the same window (the user's own ID supplied per the Inputs section)

Results can come back in a timezone that isn't the user's. Work out every time you report from the raw message timestamp, in the user-config timezone.

For each pass, paginate via the `cursor` field until either:

- All results in the time window are consumed, or
- A hard cap of **200 messages** is reached (the cap applies per pass).

Per-page limit: 20 (the tool's max). Sort by `timestamp` descending so the cap (if hit) keeps the **most recent** messages. Recent state usually supersedes older state in the same window (e.g. "delayed" yesterday followed by "actually shipped this morning"), so the newest pages are the highest-signal ones to keep.

Pass B is the higher-volume pass - the user posts across many people's threads in a window - so the cap is more likely to bite, especially over a multi-day window. **If a pass hits its cap, split the window into two halves and run each half once** (cap 200 per half), so the oldest part of the window isn't silently dropped. If a half still caps, keep its newest 200 and say so in the coverage line.

Track, per pass, the number of messages read and the timestamps of the oldest and newest one. These go in the coverage line (step 4).

Warn in the output when the Pass A (person-authored) count exceeds 100, even if the cap isn't hit - it's a signal the person is high-volume and the scan rules may need tightening for them.

### 3. Match against open commitments

For each open commitment row, look for an authored message in the sweep that satisfies BOTH:

- **Term match:** the message contains at least one distinctive term from the commitment row (e.g. a project name, a deliverable, a feature name). Skip common-language terms ("update", "post", "thing") - they'll false-positive on everything.
- **State-change signal:** the message contains at least one of:
  - Done / shipped / landed / live / confirmed / signed off / closed
  - Delayed / pushed to / slipping / blocked / waiting on / dependency
  - Superseded / no longer needed / dropped / rescoped

If only one of the two is present, do not surface it on its own. Narrow definition by design - the failure mode we are guarding against is patching the hit list on a misread.

**Thread reads.** For every message (either pass) that term-matches one of this person's rows, read its thread with `slack_read_thread`, whether or not the message itself carries a state change. Apply the same two-part test to each reply in the window, whoever wrote it. A third party's reply in a thread the person or the user started ("merged this morning", "we've pushed it to January") is often the only closing evidence anywhere, and the authored-only searches can't see it. Report its author as `thread reply (<name>)`. Only threads under a term-matched message; never browse channels.

**Across a multi-day window,** keep the latest state-change evidence per row and judge the row on that. When the window spans more than 48h, add a `Class:` line to each patch: `fresh` (evidence under 24h old), `standing` (older, still the latest word), `superseded` (later evidence in the window contradicts an earlier state change: give the later one), or `closing` (the row's closing trigger now looks met).

The same two-part test applies to both passes. The only difference: Pass B messages (user-authored) are matched against the identical set of this person's rows, in both directions. Most Pass B hits will land on "I owe `<name>`" rows (the user reporting they did the thing they owed), but a Pass B hit on a "`<name>` owes me" row is valid too (e.g. the user wrote "forcing a meeting since this is still outstanding" - that re-dates / unblocks the person's row even though the person said nothing). If a single row is matched by both a Pass A and a Pass B message, prefer the message with the clearer state-change verb and note both permalinks; do not emit two separate patches for one row.

### 4. Output

For each match, produce one candidate patch with this shape:

```
Commitment: <verbatim commitment row text>
Current status: <from hit list, e.g. "Open - due 2026-05-21">
Evidence author: <person-authored (Pass A) | user-authored (Pass B) | thread reply (<name>)>
Slack evidence: <permalink>
   "<quoted snippet, ~2 sentences max>"
Proposed patch: <one of: Mark Done / Mark Superseded / Re-date to <YYYY-MM-DD> / Flag as Blocked - note <reason>>
Confidence: <high | medium>
Class: <fresh | standing | superseded | closing>      # only when the window spans more than 48h
```

The `Evidence author` line matters for the user's review: a user-authored patch is them confirming their own message against the record, which they can usually verify at a glance; a person-authored patch is third-party evidence they may want to read in context. Make the provenance explicit so they are not left guessing whose message moved the row.

`high` = unambiguous state-change verb + exact term match.
`medium` = state-change verb is softer ("almost there", "wrapping up") or the term match is partial. Surface anyway, but mark it.

If no matches: output a single line `No contradicting evidence in the window.` so the caller knows the sweep ran and was empty.

**Unanswered asks** (optional block, only when there are any). From the 1:1 DMs between the person and the user in the window: a direct question or request from the person with no reply from the user after it, and a direct question or request from the user with no visible response from the person. At most three per direction, oldest first, each as `<who> asked <what, a few words>, <age>` with a permalink. These are FYI for the caller and never a candidate patch.

Always end with a **coverage line**, so a short sweep is visible:

`Coverage <after> → <before>: Pass A N msgs (oldest <time>, newest <time>); Pass B M msgs (oldest <time>, newest <time>); T threads read.`

Times in the user-config timezone the caller gave you (otherwise UTC, and say so). Append `- CAP HIT (<pass>), window split; <detail>` if a cap bit, and `- high volume, consider tightening match rules for this person.` if Pass A read more than 100 messages without capping. If Pass A finds nothing at all, search once more for the same author with no window, newest first, limit 1, and report that message's time (`none in window; last message <time>`), or `ID returns nothing` if even that is empty. If Pass A's newest message is more than 24h before `before_ts`, say so plainly (`- nothing from <name> in the last 24h`): the caller decides whether that's a quiet day or a broken sweep.

### 5. Hand back

Return the output to the caller. Do not write to disk. Do not edit the hit list. Do not propose dossier changes - this skill is operationally scoped.

## Execution shape

Run this as an Agent subagent (via the `Agent` tool) when invoked by `daily-tend`. Slack search results are bulky and shouldn't pollute the main daily-tend context. The subagent does the search, applies the matching rules, returns only the structured output above.

When invoked ad-hoc by the user directly (not via daily-tend), run inline - no subagent needed for a single-person interactive check.

## What to push back on

- If the user asks to widen the scope to @-mentions or message reactions, note that this was a deliberate v1 design decision to keep false positives low. Iterate only on observed eval failures, not pre-emptively.
- If the user asks this skill to apply patches itself, decline: it stays read-only. Auto-apply is an opt-in that lives in `daily-tend`, gated on the `Daily-tend auto-apply patches if confidence at least` threshold in `config.local.md` (default `none`), and it relies on the `Confidence` tag above. So keep the `high` / `medium` definitions strict: loosening them silently widens what gets written unattended.
- If matches are coming back persistently empty for a person who is clearly active in Slack, the handle resolution is likely wrong. Re-check `slack_search_users` rather than assuming the person is silent.

## What to avoid

- Don't quote more than ~2 sentences per match. The point is evidence, not transcript.
- Don't infer commitments that aren't already on the hit list. New commitments belong in `coprocess-input`.
- Don't combine matches across commitment rows. One row = one candidate patch, even if the same message touches several.
- Don't widen thread reads into channel browsing. A thread is read only because a message in it already term-matched one of this person's rows.
- Don't run this against people without an open commitments table. A 🟢 person with no open commitments has nothing to contradict.
