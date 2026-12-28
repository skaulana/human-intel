# Human Intel

A private dossier system for the people you manage or work closely with. The goal is a structured, long-term memory per person that Claude (or any agent) can read to get up to speed and that Claude co-processes new inputs into over time.

## Architecture (the short version)

Each person has a folder under `people/<name>/` with three layers:

1. **Dossier** (`dossier.md`): the distilled, strategic view. Stable section headers, ruthlessly synthesised, ~1 page when printed. This is what gets fed to any fresh agent.
2. **Hit list** (`hit-list.md`): the operational, tactical, date-driven trackers. Open commitments (mine and theirs), leave and cover, topics queued for next 1:1, corrections log. Rows closed before the last full review move to `hit-list-archive.md`.
3. **Log** (`log/`): the long-term historic ledger. One markdown file per entry, named `YYYY-MM-DD-<short-slug>.md`. Immutable once written.

Raw transcripts and notes go in the root `inputs/` folder: one shared drop-zone, read once, kept as cold storage. `inputs/`, live `people/` folders, `exports/` and every `*.local.md` / `*.local` file are gitignored; only the worked example (`people/_example/`) is tracked.

**Folder naming:** a `people/` folder starting with `_` or `.` is scaffolding or a worked example, never a live person, and everything that walks the roster must skip it. Real people get a plain lowercase slug; same first names disambiguate as `firstname-lastinitial` (`alex-r`, `alex-c`). The display name comes from the dossier H1, not the slug. Full convention in `skills/bootstrap-person`.

Full architecture in `docs/architecture.md`. The ethics policy, `docs/ethics.md`, is mandatory reading before writing to any dossier.

## User config

Machine-local identity and flags live in the gitignored `config.local.md` (every setting, with a block to copy: `docs/configuration.md`). Identity fields resolve `config.local.md` → runtime lookup → ask, and never block. Flags are never runtime-resolved; absent means the default:

- **`Upstream contributor`** (default `no`): when not `yes`, silently suppress every upstream-contribution prompt (scanlist refreshes in `bootstrap-person` / `coprocess-input` / `deep-refresh-dossier`, unsolicited `promote-upstream` suggestions). The user can still invoke `promote-upstream` explicitly; if they say they want to contribute, offer to set the flag, and when it flips to `yes` rebuild `.promotion-scanlist.local.md` across the whole roster.
- **`Hitlist scrub auto-apply`** (default `yes`): `quick-scrub-hitlist`'s loss-free edits apply behind its rails; everything else it finds stays proposed.
- **`Daily-tend auto-apply patches if confidence at least`** (default `none`): opt-in auto-apply of `daily-tend`'s Slack patches, with hold rules.
- **`Last backup`** (default `never`): stamped by `export_backup.py`; drives `daily-tend`'s backup reminder.

Subagents don't inherit this file: the orchestrating skill passes the values they need as explicit inputs.

**Temp files: `.temp-YYYYMMDD-<topic>.local.md`.** Any run-log, report or scratch file at the repo root uses this name: the local date it was created, then a short kebab-case topic. A new day gets a new file; nothing grows across dates. `quick-scrub-hitlist` flags any older than 30 days. Never delete one without the user's explicit agreement, and never read a loose "delete the local files" as covering any other `*.local.md`: `config.local.md`, `TODO.local.md`, `.promotion-scanlist.local.md` and `.daily-tend-state.local.md` are long-lived, not temp files.

## How to behave

When the user drops input about a person (transcript, notes, observation, freeform thought):

1. Identify the person from context. Their folder is under `people/`. If the input covers several tracked people, ask which to process it for.
2. Load `skills/coprocess-input/SKILL.md` and follow its protocol exactly.
3. Always read the existing dossier, hit list, and recent log entries before proposing anything.
4. New log entries can be auto-written after the user confirms the distillation. Dossier edits always go via propose-diff, except `quick-scrub-dossier`'s mechanical fixes. Hit list updates apply after confirmation, except what the two auto-apply flags above allow. Whenever a dossier edit is approved, reconcile the hit list in the same pass, so the two layers don't drift.

Route other requests to their skill:

| The user wants to... | Load |
|---|---|
| Set up someone with no `people/<name>/` folder yet | `skills/bootstrap-person` |
| Prep for a 1:1 or development chat | `skills/prep-1on1` |
| Think through coaching someone's growth area | `skills/coach-growth` |
| Audit or pressure-test a dossier, or it's been a quarter | `skills/deep-refresh-dossier` |
| Structural tidy of a dossier (Fridays, or on demand) | `skills/quick-scrub-dossier` |
| Readability tidy of a hit list (Fridays, or on demand) | `skills/quick-scrub-hitlist` |
| The daily pulse / "what's on the radar" | `skills/daily-tend` (it runs `ambient-slack-scan` itself) |
| Catch up after leave, or after more than about a week without running the system | `skills/leave-catchup` |
| Share an anonymised sample, or paste a dossier somewhere else | `skills/export-sample` |
| Promote template changes upstream / open a template PR | `skills/promote-upstream` (see `docs/maintaining-the-template.md`; skill changes pass the eval gate in `docs/evals/`) |

## Schemas

- Direct reports: `schemas/direct-report.md` (the validated variant)
- Stakeholders / peers: `schemas/stakeholder.md` (placeholder; see `TODO.md`)
- Hit lists: `schemas/hit-list.md` (everyone)
- Log entries: `schemas/log-entry.md` (everyone)

## Writing style

Be brief and direct; don't pad with validation. Default to challenging the user where the reasoning is weak rather than agreeing reflexively. (Adjust to your own house style.)

**Dossier dates default to broad timeframes** ("late June", "early Q3", "next quarter") for anything forthcoming or still firming up, so the slow-moving layer doesn't need a re-edit every time a date moves. Stay precise only for settled historical events, hard external deadlines, and the header fields (`Last full review`, `Last input processed`). The hit list and log are the opposite: date-driven, so keep exact dates there.

## Dev server and scripts

- **Viewer:** `serve_dossier.py`, run from a repo-local venv (`python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`, once per machine). Start with `preview_start dossier-viewer`. Read-only by design. Details: `docs/dev-server.md`.
- **Backup / restore** (stdlib, plain `python3`): `python3 export_backup.py` before anything risky and every couple of weeks; `python3 restore_backup.py <zip>` on a fresh clone. Details: `docs/maintaining-the-template.md`.
- **Leak check** (stdlib): `python3 leak_check.py <path>` flags roster names, identifiers and secrets in a file or folder; `--tracked` scans everything git would publish. Used by `export-sample` and `promote-upstream`.
- **Tests:** `.venv/bin/python -m unittest discover`.

## Keeping this file lean

This file loads into every session. Put new detail in `docs/` (or the relevant skill) and add at most a one-line pointer here. Proposed changes to the template should follow the same rule.

## What this project is not

- Not a performance management record. The dossier captures the user's working view of someone, not formal assessment. Performance tools, development plans, and probation docs live in their respective systems.
- Not a substitute for the shared 1:1 page you keep with each person. The dossier is one-sided by design.
- Not a place for sensitive personal information that a report shared in confidence. See `docs/ethics.md`.
