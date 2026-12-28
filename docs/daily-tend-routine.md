# Scheduled routine: daily tend

How to run `daily-tend` on a schedule, and why it behaves the way it does. The skill itself (`skills/daily-tend/SKILL.md`) is the source of truth; this page is setup and design notes.

The `daily-tend` skill runs as a daily scheduled task. It produces a colour-coded pulse across all direct reports (🔵 Confirm / 🔴 Action / 🟡 Watch / 🟢 Clear), invokes `ambient-slack-scan` as pre-triage to catch hit-list staleness against the person's own Slack activity, delegates to `prep-1on1` on 1:1 days, runs `quick-scrub-dossier` + `quick-scrub-hitlist` on Fridays for end-of-week maintenance, auto-skips on public holidays / OOO days, and sends a push notification on completion.

🔵 is a person-level low-confidence overlay: if the Slack scan finds evidence since the person's last acknowledged scan that contradicts the hit list (e.g. a commitment the person posted as Done that's still Open on the hit list), that person moves into 🔵 and the candidate patches are rendered inline for you to confirm. The other three colours stay high-confidence by construction.

## Setup

`daily-tend` is a tracked skill in this repo; the scheduled task that fires it is machine-local (it lives under `~/.claude/scheduled-tasks/`, not in the repo, since your calendar/Slack wiring is personal). Keep the trigger **thin** - a pointer to the skill - so all behaviour stays in one place and the two can't drift.

1. Use the `/schedule` skill (or the `scheduled-tasks` MCP) to create a routine with this repository as its project context. Use the config below.
2. The prompt is deliberately a few lines: it hands off to the skill's **"Running as a scheduled routine"** section, which owns the OOO gate, the Slack-scan window, the pulse + closing recap, the branches, and the push notification. Don't paste the skill's logic into the trigger - that is what drifts.
3. Trigger a manual run first (a Friday exercises the most - pulse + scrubs together). That validates the calendar MCP wiring, the OOO skip, push delivery, and the output shape before it fires unattended.
4. Tune the notification body and trigger vocab after a week of live runs if anything feels too noisy or too thin.

## Routine config

**Name:** `human-intel: daily tend`

**Description:** Daily traffic-light pulse across all direct reports. Delegates prep on 1:1 days; runs the dossier + hit-list scrubs on Fridays. Auto-skips on public holidays / OOO days. Sends a push notification on completion.

**Schedule:** `0 7 * * 1-5` (Mon-Fri 07:00, adjust to your timezone)

**Project context:** this repository

**Prompt** (thin - all behaviour lives in the skill):

```
Run the daily-tend skill from this project as a scheduled routine.

Load skills/daily-tend/SKILL.md and follow it exactly, including its
"Running as a scheduled routine" section - that section owns the OOO /
public-holiday gate, the Slack scan-window math and ambient-slack-scan
spawn, the four-bucket opening pulse + minimalist closing recap, the
Friday scrub / 1:1 prep / stale-dossier branches, the push
notification, and the write rules. Do not restate any of it here.

This is an unattended run: execute autonomously, make reasonable
choices without asking, and produce a report rather than taking any
write action beyond what the skill's Step 9 permits.
```

## Design notes

- **Friday is the meaty day.** Pulse + scrub diffs land together so the end-of-week catch-up doubles as pruning time - commitments have landed and there's headspace to maintain the trackers. Mon-Thu are pulse-only and stay light.
- **Weekend gap is intentional.** No 1:1s, no aging deltas worth a notification. Resume Monday.
- **Public holidays auto-skip** via the calendar check. Annual leave bookings caught by the same keyword set.
- **Notification UX worth watching.** On a clean day you should be able to dismiss without opening; on an Action day the body should pull you in. Tune the body shape after a week.
- **Trigger vocab is locked** in `skills/daily-tend/SKILL.md`. Expanding it is a deliberate decision, not a quiet drift - colour stability across runs is what makes the pulse trustworthy.
- **The 90-day deep-refresh recommendation is surfaced, not auto-run.** Heavy work needs your intent.
- **The trigger is thin; the skill is the source of truth.** The machine-local scheduled task only points at `skills/daily-tend/SKILL.md`. All logic (OOO gate, scan window, pulse, closing recap, branches, push) lives in the skill's "Running as a scheduled routine" section, so editing the skill changes both interactive and scheduled runs and nothing silently forks.
- **Opening pulse up top, minimalist recap at the bottom.** Claude Code shows the end of the conversation first, so the closing recap (one emoji-line per person) is the 15-second read; scroll up into the four-bucket pulse and detail blocks for the facts.
- **It backs off when you don't read it.** If yesterday's pulse wasn't acknowledged, today's scheduled run shrinks to a five-line notification and skips the Slack scan. When you're ready, run `/daily-tend` by hand: it does one consolidated catch-up from each person's coverage floor. Reply `ack` to a pulse with nothing to action, so the floors advance and tomorrow's run is a normal one. Run state lives in `.daily-tend-state.local.md` (gitignored, safe to delete).
- **Gaps longer than a week go to `leave-catchup`.** `daily-tend` scans at most 7 days back per person. It's a soft limit: ask explicitly for a longer window in an interactive run and it warns, then does it.
- **🔵 is a confidence overlay, not a fifth severity level.** A person sits in 🔵 only when the hit list might be lying. Once you confirm or reject the candidate patches, the next pulse rebuckets them with high confidence. If 🔵 fires for the same person on consecutive days without a confirm step, the matching rules in `ambient-slack-scan` are likely too aggressive - tighten them rather than learning to ignore the bucket.
