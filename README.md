# human-intel

Local Claude Code workspace for turning scattered notes into structured, long-term context about the people you work closely with.

Using your notes, transcripts and observations, the agent builds out a three-part memory in plain Markdown that you control and approve: **dossier** (strategic), **hit list** (tactical), **log** (historic).

[![tests](https://github.com/skaulana/human-intel/actions/workflows/tests.yml/badge.svg)](https://github.com/skaulana/human-intel/actions/workflows/tests.yml)

## Quick start

1. Clone the repo and `cd` into this directory.
2. Optional but recommended: create your own `config.local.md` with your name, Slack ID, and preferences; [`docs/configuration.md`](./docs/configuration.md) has a block to copy and explains each setting.
3. Run `claude` (or open in your Claude Code session of choice).
4. Drop input. Examples:
   - "Just had my weekly with Alice. Here are my notes: ..."
   - "I had a corridor chat with Alice about the Q3 strategy. She said ..."
   - Paste a meeting transcript and say "co-process this for Alice"
   - Drop a transcript file into `inputs/` and say "co-process `inputs/alice-1-1-21may.md` for Alice"
5. The agent will identify the person, read their existing dossier, and follow the co-processing protocol (read, ingest, propose, commit).

To add someone new: drop any history you have into `inputs/` first, then "set up a new dossier for Alice Manning". The agent picks the schema, reads all your inputs up front, interviews you for anything missing, and seeds her dossier & a working hit list in one pass (the `bootstrap-person` skill). Read [`docs/ethics.md`](./docs/ethics.md) before adding anyone.

For 1:1 prep: "prep me for my 1:1 with Alice tomorrow".

For coaching: "help me think through how to coach Alice on stakeholder management this quarter".

Dossiers are ordinary Markdown files, and can be viewed locally: run `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` once, then `.venv/bin/python serve_dossier.py` and open http://localhost:3000 (see [`docs/dev-server.md`](./docs/dev-server.md)).

Back up with `python3 export_backup.py`; `daily-tend` reminds you when it's been a while.

## Daily pulse

`daily-tend` produces a colour-coded pulse across your direct reports each morning (🔵 Confirm / 🔴 Action / 🟡 Watch / 🟢 Clear), checks Slack for evidence the hit list is stale, preps you on 1:1 days, and runs the Friday scrubs. Run it by hand ("pulse check") or as a scheduled routine: setup and design notes in [`docs/daily-tend-routine.md`](./docs/daily-tend-routine.md).

## Folder map

```
human-intel/
├── CLAUDE.md                    # Read at every session start
├── README.md                    # This file
├── TODO.md                      # Open work on the template
├── LICENSE / CONTRIBUTING.md    # MIT; how to contribute (and the PR licensing note)
├── docs/
│   ├── alpha.md                 # Alpha tester guide: what to try, how to share feedback safely
│   ├── architecture.md          # Dossier / hit list / log model explained
│   ├── configuration.md         # Every config.local.md setting and what it does
│   ├── daily-tend-routine.md    # Scheduling the daily pulse
│   ├── dev-server.md            # The local viewer
│   ├── ethics.md                # What goes in, what stays out
│   ├── maintaining-the-template.md  # Tracked vs local, backups, promoting upstream
│   └── evals/                   # Corrections-derived regression evals (two-tier)
├── schemas/
│   ├── direct-report.md         # Dossier schema for direct reports
│   ├── hit-list.md              # Operational tracker schema
│   ├── log-entry.md             # Per-interaction log schema
│   └── stakeholder.md           # Placeholder, see TODO
├── skills/
│   ├── bootstrap-person/        # Cold-start a new person's tracker
│   ├── coprocess-input/         # The ingest-and-distil protocol
│   ├── prep-1on1/               # 1:1 and dev chat prep
│   ├── coach-growth/            # Coaching advice on growth areas
│   ├── quick-scrub-dossier/     # Weekly (Fri) structural hygiene of the dossier
│   ├── quick-scrub-hitlist/     # Weekly (Fri) readability scrub of the hit list
│   ├── deep-refresh-dossier/    # Quarterly anti-confirmation-bias pressure test
│   ├── ambient-slack-scan/      # Pre-triage Slack sweep (invoked by daily-tend)
│   ├── daily-tend/              # Daily pulse + orchestration across people
│   ├── leave-catchup/           # One-shot catch-up after leave or a gap in running the system
│   ├── export-sample/           # Anonymised sample for feedback or another agent
│   └── promote-upstream/        # Template maintainers only
├── serve_dossier.py             # Local viewer (docs/dev-server.md)
├── export_backup.py / restore_backup.py   # Backups (stdlib)
├── leak_check.py                # Flags names, identifiers and secrets before you share or publish
├── inputs/                      # Single drop-zone for raw transcripts (gitignored)
│   └── README.md
└── people/                      # Live dossiers (gitignored); only the example ships
    ├── README.md
    └── _example/                # Worked example - delete once you've added your own
        ├── dossier.md           # Strategic view
        ├── hit-list.md          # Tactical trackers (commitments, leave, queued topics)
        └── log/                 # Per-interaction entries
```

## Project status

Alpha: usable for direct reports. Testers can start at [`docs/alpha.md`](./docs/alpha.md).

Dossier edits always go through propose-diff; hit list and log writes are confirmed once, then applied. There is no telemetry: this repo sends nothing anywhere by itself. Claude processes the notes you give it, so check your AI provider's data terms.

## License and contributing

MIT (see [`LICENSE`](./LICENSE)). Contributions to the template are welcome: see [`CONTRIBUTING.md`](./CONTRIBUTING.md).

## Iterating on the agent

The skills and schemas in this repo are markdown files. Edit them directly when you spot something the agent should do differently. The corrections log in each person's `hit-list.md` is the lower-friction path for one-off misreads. Reach for schema or skill edits when the pattern repeats.

## Evals (regression from corrections)

Every person's `hit-list.md` has a corrections log - the times the agent got something wrong and the lesson that followed. Those double as regression tests, in two tiers:

- **Local (Tier 1):** your real corrections logs, replayed verbatim against a proposed skill change. High-fidelity, private, never committed or shared.
- **Template (Tier 2):** a small, versioned set of near-universal failure modes under [`docs/evals/`](./docs/evals/), abstracted from real corrections so nothing org-specific ships. Coarser by design - it catches whether a change re-introduces a known *class* of mistake.

`promote-upstream` runs both as a regression gate before shipping a skill change, and offers to curate new qualifying corrections into Tier 2 behind a strong universality filter (reusing the leak scan). Full model in [`docs/evals/README.md`](./docs/evals/README.md).
