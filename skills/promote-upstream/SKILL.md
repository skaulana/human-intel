---
name: promote-upstream
description: Promote core/template changes to the upstream repo as a pull request. Diffs tracked changes against origin/main, runs `leak_check.py` (generic patterns and secrets, names from the live roster, plus a local scanlist) so no private, person-specific, or org-specific content ships, replays corrections-derived evals as a regression gate for skill changes, then branches, commits, and opens the PR. For maintainers who keep private person data local and contribute template changes back.
---

# Promote upstream

Use when the user wants to "promote", "publish", or "push core changes upstream", "open a template PR", or similar.

## The model (why this exists)

The working copy is both the maintainer's live instance and the master template. Tracked files are the template; untracked files are private data that must never ship:

- Real person data under `people/*` (only `people/_example/` is tracked)
- Raw inputs under `inputs/*`
- Personal notes (`*.local.md`) and local config (`*.local`)
- Machine-local settings (`.claude/settings.local.json`)

Any change to a *tracked* file is a template change and goes upstream via PR. Changes to untracked private data are invisible to git and never need promoting. The mechanical signal: if `git status` shows changes, they are template changes worth a PR. Full context in `docs/maintaining-the-template.md`.

## Protocol

### 1. Scope the change

- `git fetch origin`, then `git diff --stat origin/main -- .` to see the tracked changes ahead of upstream. Also check `git status` for uncommitted tracked edits.
- Summarise the change set back to the user and confirm it's what they want to promote. If the working tree mixes the intended change with unrelated experiments, ask which files to include.

### 2. Leak scan (mandatory, before any branch or commit)

The whole point of the local/template split is that private content never reaches the upstream repo. Scan everything git would publish:

```bash
python3 leak_check.py --tracked
```

It is the same scanner `export-sample` uses, so fix or extend it in `leak_check.py`, never with a one-off command here. It covers tracked files and new files git doesn't ignore, in the checkout you run it from, so run it from the branch you are about to push. It checks:

- **The live roster** (always, self-maintaining): every live person's folder slug, dossier name, Slack handle and ID, and email, plus the user's own from `config.local.md`. This is the primary defence. It is read from `people/` at scan time, so it can't go stale; a hand-kept list can, and a real leak once got through that way. In a worktree with no `people/`, it reads the main checkout's and says so.
- **The scanlist** (if present): `.promotion-scanlist.local.md`, one regex fragment per line. It covers what the roster can't see: organisation and product names, colleagues with no folder, and *former* people. Never committed.
- **Generic patterns** (always): emails, Slack IDs and links, Notion / Google / Atlassian / Gong links, home paths, and passwords, keys and access tokens (shown masked).

Then act on what it prints:

- **Any hit, or exit code 1: STOP.** Show the hits, propose genericisations, and do not branch or commit until the scan is clean (or the user explicitly waives a specific, reviewed hit).
- **A secret is different.** Editing the file isn't enough if the value was ever real: tell the user to revoke it.
- **`WARNING: ... names were NOT checked`: STOP** for a maintainer. The scan ran without a roster, so a clean result means little. Run it on the machine that holds `people/`.
- **`WARNING: ... organisation and product names were NOT checked`:** tell the user, and offer to create the scanlist (`docs/maintaining-the-template.md`).
- **Review: outside links.** Read the list; each one should be public and meant for everyone.

The scan sees the files as they are now, not the branch's earlier commits. If a commit on this branch added something private and a later one removed it, squash before pushing.

Keep the scanlist fresh at write-time: `bootstrap-person` proposes new terms when a person is seeded, and `coprocess-input` when a new name surfaces. If the user is activating upstream-contributor mode now, or no scanlist exists yet, or the existing one is stale (its mtime predates recent `people/` changes), build/refresh it by running the `bootstrap-person` scanlist pass across all `people/` folders (see the activation rule in CLAUDE.md User config).

### 3. Regression gates + curation (evals for skills, unit tests for the dev server)

Two gates guard against shipping a regression; each fires only when the diff touches what it guards, and the whole step is skippable for a pure docs / schema / config change that touches neither a skill prompt nor the dev server. Full eval model, entry format, and honesty rules live in `docs/evals/README.md`; this step is the runtime hook.

- **Eval gate (mandatory for skill changes).** Skills are markdown-prompt-driven, so evals guard *behaviour* and only bite when the promotion touches a skill prompt (`skills/*/SKILL.md`). Replay both tiers against the *proposed* skill version, agentically (spawn a subagent that runs the changed skill against each eval's `Trigger`, then judge whether the `Regresses if` signal appears):
  - **Tier 2** - every `docs/evals/*.md` whose `skill` matches a changed skill.
  - **Tier 1** - the maintainer's live corrections logs (`people/*/hit-list.md`), replayed the same way. Local-only; never committed or shared.
  - A reproduced failure mode is a **STOP**, exactly like a leak-scan hit: show it, fix the skill (or the user explicitly waives a specific, reviewed case), and don't open the PR until the gate is clean.
- **Test gate (mandatory for Python changes).** If the diff touches any `.py` file or `requirements.txt`, run `.venv/bin/python -m unittest` from the repo root (the repo-local venv - see `docs/dev-server.md`; create it first if `.venv/` is missing). A failing test is a **STOP**, exactly like an eval regression - fix it (or the user waives a specific, reviewed case) before opening the PR. The GitHub Actions workflow (`.github/workflows/tests.yml`) runs the same suite on any PR that touches Python; this local run is the fail-fast so a red branch is never pushed. Keep test fixtures fictional-named too (the step-2 roster scan covers test files).
- **Curation (offer, when new corrections exist).** Harvest corrections-log entries added since the last promotion and run each through the **universality gate**: reuse the step-2 leak scan / `.promotion-scanlist.local.md` as the org-agnostic test (a candidate that can't be abstracted scanlist-clean stays Tier-1 local), plus skill-attributable + generalisable + best-of. For survivors, abstract per the honesty rules in `docs/evals/README.md` (preserve the trigger structure; author the expected behaviour from the `Lesson`, not a paraphrase; repro-check that it still trips the failure), and **propose** new `docs/evals/<slug>.md` files for the user to confirm before they ship. Include confirmed ones in this PR; bump the eval-set version and add a comparability note if a change alters what an existing case tests.

### 4. Branch and commit

- Branch from an up-to-date main: `git fetch origin && git switch main && git merge --ff-only origin/main` then `git switch -c <type>/<short-slug>` (`feat/`, `fix/`, `docs/`, `chore/`).
- Stage only the intended template files. Do not use `git add -A` blindly - confirm via `git status` that no untracked private file is being added (the gitignore should prevent it, but check).
- Commit with a clear message. End the message with the Co-Authored-By trailer when an agent co-authored the change.

### 5. Open the PR

- `git push -u origin <branch>`, then `gh pr create` with a title and a body that summarises what changed and why, and includes a line confirming the leak scan passed.
- Return the PR URL to the user.

### 6. After merge

- `git switch main && git pull` to bring the merged change back into the working copy, so the local instance and the template stay in lockstep.

## What to watch for

- **Never hardcode the scanlist terms** into this skill, the maintainer doc, or any other tracked file - that reintroduces the exact leak the scan exists to prevent. The terms live only in `.promotion-scanlist.local.md` (and, optionally, the agent's project memory).
- **Never use a live-roster name in an example in a tracked file.** When a skill, schema, or doc needs an illustrative name, use the fictional set - Alice / Bob / Carl, and Alex (`alex-r` / `Alex Rivera`) for disambiguation examples - never a real report's name lifted from a live dossier or hit list. The leak that motivated the roster check began as exactly this: an example paraphrased near-verbatim from a live hit list instead of invented. The scan in step 2 now catches it at promotion time, but authoring it fictional in the first place is the cheaper fix. (Same convention noted in `docs/maintaining-the-template.md`.)
- **Real person data should never appear in a promotable diff.** If `git status` shows changes under `people/<a-real-person>/`, that is a gitignore problem, not a change to promote - flag it.
- **Keep CLAUDE.md and the schemas in sync.** If a promoted change alters the shape of an artefact (a hit-list heading, a dossier label), update the schema and CLAUDE.md in the same PR.
- **Whole-number protocol steps.** When the diff touches any `skills/*/SKILL.md`, run the check below and expect no output. A lettered or decimal step (a `2b`, a `1.5`) is a fix-before-PR: give it its own whole number, renumber the steps after it, and update every reference to them in that skill, in other skills, in `CLAUDE.md` and in `docs/evals/`. The check cannot see a reference left pointing at a step's old number, so after any renumbering read the skill's step references by hand. Convention and reasoning: `docs/maintaining-the-template.md`, "Skill authoring conventions".

  ```bash
  git grep -nP --untracked '^#{2,4} [0-9]+(\.[0-9]+|[a-z])\. |[Ss]teps? [0-9]+(\.[0-9]+|[a-z])\b' -- skills CLAUDE.md docs
  ```
- **Scope per PR.** One coherent change per PR; don't bundle unrelated edits just because they're both sitting in the working tree.
- **Ship the eval with the guardrail.** A skill change that fixes a failure mode should carry the Tier-2 eval that locks it in, so the fix can't silently regress later (see `docs/evals/`).
