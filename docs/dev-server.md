# Dev server

A local Markdown viewer lives at `serve_dossier.py` (repo root). It is the intended way to inspect dossiers inside the Claude Code preview tab.

**Setup (one-time per machine):** the project's Python runs from a repo-local venv at `.venv/`, with dependencies listed in `requirements.txt` (currently just `markdown`). A venv rather than a global `pip install`, because modern system/Homebrew Pythons refuse global installs (PEP 668) and a Python upgrade silently strands a global package. `.venv/` is gitignored and skipped by `export_backup.py` - it is machine-specific, so recreate it on each machine rather than migrating it.
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
`.claude/launch.json` runs the server with `.venv/bin/python`, so `preview_start dossier-viewer` fails at startup until the venv exists. If a Python upgrade breaks the venv, delete `.venv/` and re-run the two lines above.

The backup scripts (`export_backup.py`, `restore_backup.py`) are stdlib-only and deliberately run on plain `python3`, so a restore works on a fresh clone before any venv exists.

**Start:**
```bash
.venv/bin/python serve_dossier.py        # default port 3000
.venv/bin/python serve_dossier.py 4000   # custom port
```

Or via the Claude Code preview system (config is in `.claude/launch.json`):
```
preview_start dossier-viewer
```

**Routes:**
- `/` — index of all people
- `/<name>` — person page with three tabs
- `/<name>/avatar` — that person's avatar image, if present (read-only)
- `/_open?file=<abs-path>` — hands a file to macOS `open` (the edit-pencil / inputs passthrough). `_`-prefixed so it can't collide with a person slug; restricted to files under `people/` or `inputs/`.

**Roster dashboard (index):**
Beside each name is the same `I owe them : they owe me` pill of open commitments as on the person page's Hit list tab. Under it, one muted line: how many topics are queued for the next 1:1, days since the last log entry, days since the last full review (`never reviewed` for a seed-only dossier), and any `Upcoming` or `Active` row from the hit list's `Leave & cover` table. Ages are highlighted at the thresholds `daily-tend` uses (review 90+ days, no log for 3+ weeks), so the two never disagree. Non-direct-report dossiers get a variant badge (e.g. `stakeholder`). With no people yet, the index shows a first-run card pointing at `bootstrap-person` and the worked example.

**Display name:**
The name shown on the index and at the top of a person page is read from that person's dossier H1 (`# Alex Rivera - Dossier` → "Alex Rivera"), stripping a trailing "- Dossier" suffix. It falls back to the title-cased folder slug only when there's no dossier or no usable H1. This decouples the display name from the routing slug: a folder can carry a disambiguating suffix (`alex-r`) for a unique route while the page still shows a clean, self-chosen name. Renaming a folder changes its route (and 404s the old one) but never changes the displayed name.

**Avatars:**
Each person may have an optional square image at `people/<slug>/avatar.<png|jpg|jpeg|webp|gif>`. The viewer renders it as a circle — small beside the name on the index, larger beside the H1 on the person page — clipping the square at render time (`border-radius` + `object-fit: cover`), so you just drop in a square file (a Slack profile picture is already square). With no avatar it draws a coloured circle with the person's first initial, the colour derived deterministically from the name so it stays stable. Served read-only at `/<slug>/avatar` with a `?v=<mtime>` cache-buster, so replacing the file shows on the next load. `_example` ships without an avatar, so it demonstrates the fallback.

**Tab → file mapping:**
| Tab | File |
|-----|------|
| Hit list (default) | `people/<name>/hit-list.md` |
| Dossier | `people/<name>/dossier.md` |
| Log | `people/<name>/log/*.md` (newest first) |
| Archive (only when the file exists) | `people/<name>/hit-list-archive.md`, one collapsible per archive batch |

**Edit icons:**
Edit affordances are embedded in the page rather than floating:
- Hit list and Dossier tabs each carry a ✏ at the top-right that opens their backing `.md`.
- Each Log entry carries its own ✏ to the right of its title, opening that specific entry file.

Clicking any of them calls `GET /_open?file=<abs-path>` on the server, which runs macOS `open <file>` to open the file in the system default editor. The route is `_`-prefixed (like the roster convention for non-people folders) so it can never be shadowed by — or shadow — a person whose slug happens to be `open`, and it only opens files under `people/` or `inputs/`, never arbitrary repo files. The only floating action left is the 📥 bubble (bottom-right), which opens the shared `inputs/` drop-zone in Finder.

The server is intentionally read-only aside from the `/_open` passthrough. Do not add write endpoints; dossier edits go through the co-process skill or directly in an editor.

**Tests:**
`test_serve_dossier.py` (repo root) covers the pure logic helpers — display-name derivation, avatars, markdown splitting, the roster summary and leave parsing, the archive tab, and the `/_open` path guard — with the stdlib `unittest` module, so there's no test framework to install (reading the module needs `markdown`, so run it from the venv above):
```bash
.venv/bin/python -m unittest test_serve_dossier      # or: .venv/bin/python -m unittest discover
```
`discover` also picks up `test_backup.py` (the backup scripts' helpers, stdlib-only).
Run it after editing `serve_dossier.py`. CI runs the same suite (`.github/workflows/tests.yml`) on any PR that touches Python and on pushes to main — a PR with no Python changes shows the job as "Skipped" rather than a hollow pass. `promote-upstream` also runs it locally before opening a PR when the dev server is in the diff.
