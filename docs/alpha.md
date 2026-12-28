# Alpha tester guide

Thanks for trying human-intel early. This page says what the alpha is, what to try, what feedback is most useful, and how to share it without exposing anyone.

## What the alpha is

- **The core loop for direct reports is the validated part.** It has been run for months on real reports: set someone up (`bootstrap-person`), feed it after every conversation (`coprocess-input`), prep from it (`prep-1on1`), let it tend itself (`daily-tend`, with Friday scrubs), and audit it every quarter (`deep-refresh-dossier`).
- **Direct reports only, for now.** A variant for peers, partners and your own manager is being tested separately. If you want to track someone who isn't a report, tell us who and why: that's exactly the feedback that will shape it.
- **There is no telemetry.** Nothing in this repo phones home, counts usage, or sends anything anywhere. Feedback happens only when you choose to send it, by hand.
- **Dossier edits are always proposed first.** The agent shows you a diff and writes only what you approve. The one exception is `quick-scrub-dossier`'s mechanical fixes (a garbled fragment, a stray "TODO"), which are applied, logged and undoable. Log entries and hit-list updates are confirmed once, then applied; the Friday tidy-ups of the hit list apply by themselves unless you switch them off (`docs/configuration.md`).

## Before you start

- **Check you're allowed to.** You'll be keeping written notes about people you work with, and an AI service will process them. Check your employer's policies on personal data and AI tools first.
- **Write as if they might read it.** Depending on where you work, people may have a legal right to ask for the notes you hold about them, private ones included.

## Setup (about 15 minutes)

1. Clone the repo and open it in Claude Code.
2. Create `config.local.md` from the block in `docs/configuration.md`: your name, timezone, Slack details and what may apply without asking (optional, but `daily-tend` is much better with Slack).
3. Optional, for the local viewer: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`, then `.venv/bin/python serve_dossier.py` and open http://localhost:3000, or ask Claude Code to start the dossier viewer (`docs/dev-server.md`).
4. Read `docs/ethics.md`. It decides what goes in and what stays out, and it is mandatory.
5. Set up your first person: drop anything you have on them into `inputs/`, then say "set up a new dossier for <name>".

Everything you add under `people/` and `inputs/` is gitignored and stays on your machine. Run `python3 export_backup.py` now and then; `daily-tend` reminds you.

## Words you'll see

- **Dossier / hit list / log:** who they are / what's open between you / what happened when.
- **Co-process:** hand over notes or a transcript, and the agent turns them into a log entry and proposed updates.
- **Proposed, then applied:** you see each dossier change before it's written.
- **Pulse:** the daily one-screen check. Reply `ack` when you've read it; until you do, the next one stays short instead of piling up.
- **Connector:** a link between Claude and a tool such as Slack or your calendar. Optional.

## What to try

**Week 1**
- Set up one or two people you have regular 1:1s with.
- After every 1:1, paste your notes or the transcript and say "co-process this for <name>". Correct the agent when it gets something wrong: corrections land in that person's corrections log, and those logs are the single most useful thing you can tell us about.
- Before the next 1:1, ask "prep me for my 1:1 with <name>".

**Weeks 2-4**
- Turn on `daily-tend` as a scheduled routine (`docs/daily-tend-routine.md`), or run it by hand each morning. Reply `ack` when there's nothing to action.
- Let the Friday scrubs run. Look at what they changed in that day's `.temp-YYYYMMDD-quick-scrub.local.md`; say "undo what you auto-applied today" to reverse it.
- Mention someone's leave in a co-process and watch what happens to the hit list.

**Around week 4-6**
- Run "deep refresh <name>'s dossier" on your first person. It audits the dossier against everything logged since, and proposes the fixes.

## What feedback is most useful

In rough order of value:

1. **Your corrections logs**, anonymised (see below). Each row is a real failure with your lesson attached; they become regression tests.
2. **Who you're tracking that the schemas don't fit.** Skip-levels, clients, a manager, a mentee, a cross-functional peer, a contractor: what did you have to bend?
3. **What you stopped using, and when.** A skill you never ran again is a finding.
4. **Where it cost more time than it saved.** Long proposals, too many hit-list rows, noisy pulses.
5. **The shape of a real dossier and hit list after a month**, anonymised: how long sections got, how many rows, how the queues look.

A short note covering these, in any format, is plenty: email it to the maintainer with "human-intel" in the subject line. GitHub issues are switched off during the alpha. `NOTES.md` in every export has the questions in it.

## How to share safely

Never send the raw files in `people/` or `inputs/`, and never send even a cleaned sample to anyone at your own organisation: a colleague will recognise the person straight away. Instead:

1. Say "export a sample of <name>'s files for feedback". The `export-sample` skill replaces every name and identifier with a placeholder, withholds the sensitive sections, growth areas, your view of their level, feedback they haven't heard yet, contract and hiring details, anything a colleague hasn't been told, and anything you've tagged `[sensitive]`, and writes the result to `exports/` (gitignored).
2. It runs `python3 leak_check.py` over the sample, which checks against your roster and common identifier patterns, and fixes what it finds.
3. **Read every file yourself before sending.** You're the only one who will recognise a colleague from a description.
4. Email the folder to the maintainer, with "human-intel" in the subject line. You'll have the address from whoever invited you. Please don't post samples or feedback anywhere public.

You can tag anything you never want exported: put `[sensitive]` at the start of the bullet or row (`docs/ethics.md`).

## Known limits

- There's no schema yet for people who aren't your reports. Forcing a peer into the direct-report shape is fine to try, but tell us where it bent.
- `daily-tend` needs a calendar connector for 1:1 detection and leave look-ahead, and a Slack connector for the scan. Without them it still works from your files: overdue items, deadlines and leave all show, and 1:1 days come from the cadence in each dossier.
- The dev viewer's edit pencils use macOS `open`.
- Back from a long absence? Use `leave-catchup`, not `daily-tend`.
