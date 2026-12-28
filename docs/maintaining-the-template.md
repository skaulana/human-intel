# Maintaining the template

This repo is designed to be used two ways at once:

1. **As a live instance** - you keep your real dossiers here and work in them daily.
2. **As the master template** - the generic skills, schemas, and docs are the thing other people (or a fresh setup) start from.

The working copy is both. What separates them is git tracking, not separate folders.

## What's tracked vs local

| Tracked (the template, syncs upstream) | Local-only (gitignored, never leaves your machine) |
|---|---|
| `skills/`, `schemas/`, `docs/` | Real person data under `people/*` (all except `people/_example/`) |
| `CLAUDE.md`, `README.md`, `TODO.md` | Raw inputs under `inputs/*` |
| `serve_dossier.py`, `requirements.txt`, `.claude/launch.json` | Personal notes (`*.local.md`, e.g. `TODO.local.md`) |
| `people/_example/` (the worked example) | Local config (`*.local`, e.g. `.promotion-scanlist.local.md`) |
| | `.claude/settings.local.json` |
| | The Python venv `.venv/` (machine-specific; recreated per machine, not backed up) |

**The rule:** if `git status` shows changes, they are template changes worth promoting upstream. Changes to your real person data are invisible to git by design and never need a PR. There is no fork and no second remote - your working copy *is* the template, and `origin` *is* upstream.

## Licensing

The template is MIT-licensed (`LICENSE`). Outside contributors confirm, by opening a PR, that they have the right to license their work under MIT (`CONTRIBUTING.md`). The same applies to changes you promote yourself.

## Promoting a core change upstream

Use the `promote-upstream` skill (`skills/promote-upstream/SKILL.md`) - ask the agent to "promote this upstream" or "open a template PR". It will:

1. Diff your tracked changes against `origin/main` and confirm the scope.
2. Run the **leak scan** (see below) - the gate that stops private content shipping.
3. Branch, commit, and open the PR.
4. After merge, pull `main` back so the instance and template stay in lockstep.

You can of course do these steps by hand; the skill just makes them repeatable.

## The leak scan

Because the template ships outside your machine, every promotion is gated on a scan for content that shouldn't ship:

```bash
python3 leak_check.py --tracked
```

It checks everything git would publish. `export-sample` uses the same scanner on samples, so an improvement in `leak_check.py` helps both. It looks for:

- **Generic patterns** (built in): home paths, emails (other than `example.com`), Slack IDs, links to private workspaces, and passwords, keys and access tokens.
- **Your roster** (read from `people/` each time): every live person's name, handle, ID and email, plus your own from `config.local.md`. In a git worktree, these come from the main checkout.
- **Your scanlist** (`.promotion-scanlist.local.md`): a gitignored list of *your* org, colleague, and product names. This is where the sensitive terms live so they never end up in a tracked file. Create it once:

  ```
  # .promotion-scanlist.local.md - one regex fragment per line, case-insensitive.
  # Your organisation, colleagues, internal product names, your own handles/IDs.
  acme-corp
  \bjordan\b
  widgetplatform
  ```

  Keep entries tight (use `\b…\b` for short or common words) so the scan doesn't drown in false positives. List colleagues by first name too, since that is how dossiers mention them; for first names that are also ordinary words (`max`, `will`, `mark`), use the full name instead and check those by eye. If a name is genuinely needed in an example, replace it with a fictional one (the template uses Alice / Bob / Carl).

If the scan finds a hit, fix it before promoting. Never add your real terms to the skill or this doc to "document" them - that defeats the purpose.

## Skill authoring conventions

Decisions about how skills are written, each with its reason. `promote-upstream` checks them on the way out.

### Protocol steps are whole numbers

Number a skill's protocol steps 1, 2, 3 and so on. No lettered or decimal steps (`2b`, `1.5`).

- **Inserting a step means renumbering.** Give the new step its own whole number, shift every step after it, and update every reference to the shifted steps: in the skill itself, in any other skill that cites it, in `CLAUDE.md`, and in `docs/evals/`.
- **Detail inside a step is not a step.** Use bullets or a nested list under the step it belongs to.

**Why.** A half-step is what an insertion leaves behind when nobody renumbers, and it reads ambiguously: an agent following the skill cannot tell whether `2b` is part of step 2, a step of its own, or optional. Whole numbers keep "Step 3" meaning one thing in every cross-reference. The cost is a renumbering pass on each insertion, which is mechanical and checkable; the ambiguity is not.

**The check** (run by `promote-upstream` whenever a skill changes; expect no output):

```bash
git grep -nP --untracked '^#{2,4} [0-9]+(\.[0-9]+|[a-z])\. |[Ss]teps? [0-9]+(\.[0-9]+|[a-z])\b' -- skills CLAUDE.md docs
```

It catches a lettered or decimal step heading and any reference to one. It cannot catch a reference that still points at a step's old number after a renumbering, so read those by hand.

## Pulling template updates back in

If you maintain other copies, or the template advances elsewhere, bring updates into a working copy with a normal `git pull` on `main`. Your local-only files are untouched because they were never tracked.

## Backup & restore

The tracked/local split above has one consequence: a fresh `git clone` gives you the template but none of your real state. `export_backup.py` and `restore_backup.py` (repo root) close that gap for machine migration.

**The model.** A backup captures exactly the *local-only* column of the [What's tracked vs local](#whats-tracked-vs-local) table — nothing more. The *tracked* column comes back from `git clone`. So a restored machine is `clone + backup = your old state`.

**How the set is computed.** Export runs `git ls-files --others --ignored --exclude-standard` and drops OS cruft (`.DS_Store`, `Thumbs.db`, `*.swp`, `*~`), regenerable machine-specific directories (`.venv/`, `__pycache__/`) and any stray `.zip` at the root. Because the set *is* "what git ignores", it never drifts from `.gitignore` — add a new local file pattern and it's automatically in the next backup. We do not re-implement ignore matching.

**What is NOT backed up.** Untracked files that are *not* ignored (e.g. a new skill you wrote but haven't committed) are template work, not instance data — they belong in git. Export prints a loud warning listing any such files so you commit and push them before migrating, rather than losing them silently.

**`MANIFEST.json`.** Each backup zip carries one at its root:

| Field | Meaning |
|---|---|
| `tool_version` | Schema version of the manifest format itself (currently `1`). |
| `created_at` | ISO timestamp the backup was taken. |
| `template_commit` | Git HEAD the backup was taken against — the template version anchor. |
| `template_branch` | Branch name at backup time (informational). |
| `template_dirty` | `true` if the template had uncommitted *tracked* changes when backed up. |
| `files` | List of `{path, size, sha256}` — repo-relative path and per-file hash for corruption / identity checks on restore. |

**Migration runbook.** On the new machine:

```bash
git clone <repo> && cd <repo>
python3 restore_backup.py /path/to/human-intel-backup-YYYY-MM-DD.zip
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # dev-server venv
```

Restore runs on plain `python3` (both backup scripts are stdlib-only). The venv is never in a backup - rebuild it on the new machine with the last line.

If `template_commit` differs from the clone's HEAD, restore prints a **drift warning** (showing both hashes) and proceeds anyway — the files are just placed where they were. A very old backup against a since-changed schema is the case to eyeball; usually they match and there's no warning.

**Safety guarantees (restore).** It refuses to run outside a human-intel repo (checks for `serve_dossier.py` + `CLAUDE.md`), rejects any zip member with an absolute or `..`-escaping path, and will not overwrite an existing file whose content differs unless you pass `--force` (identical files are skipped silently). Use `--dry-run` to preview.
