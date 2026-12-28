---
name: bootstrap-person
description: Stand up a new person's tracker from scratch - pick the schema, gather all source material up front, interview the user where prose is missing, mine external sources for provenance, and produce a rich seed dossier + working hit list without rushing the log co-processing. The deliberate counterpart to coprocess-input (which handles ongoing increments and the deferred log backfill).
---

# Bootstrap person

Creating a new person tracker is a distinct job from co-processing a single input. The goal is a **rich seed** - a dossier and a working hit list good enough to act on (and good enough for `daily-tend` to start tending) - produced in one deliberate pass, while explicitly **not** rushing the long-term log co-processing.

Two hard-won defaults, baked in below: **gather and read all of a person's `inputs/` up front** (not piecemeal, later), and **ask the user for any historical log material before you start seeding**.

## When to load this skill

- The user wants to add / set up / onboard a new person ("add a new direct report", "set up a tracker for X", "bootstrap X", "start tracking X", "create a new dossier")
- A `people/<name>/` folder doesn't exist yet for the person in question
- The user drops a pile of background or transcripts about someone not yet in the system

If a folder already exists and the user is just adding new input, use `coprocess-input` instead. This skill is for the cold start.

## The relationship to coprocess-input

- **bootstrap-person** (this skill): the cold start. Produces the seed dossier + hit list, defers the per-entry log.
- **coprocess-input**: the steady state. Handles each new input incrementally, and is the skill that later works through the deferred `inputs/` backlog into per-entry log files, oldest-first.

This skill ends by handing the raw inputs off to `coprocess-input` - it does **not** write per-interaction log entries itself. It writes one entry only, the seed (step 3).

## Protocol

### 0. Gather everything first

Do this before any drafting. The biggest process mistake is seeding from a slice and discovering the rest later.

1. **Identify the person and the folder slug.** Plain lowercase, 2-4 chars min, no spaces. **Never a leading `_` or `.`** - that prefix is reserved for template scaffolding / worked examples and is excluded from all automation (`daily-tend`, `ambient-slack-scan`, the dev-server roster). Confirm the slug with the user (e.g. full name "Alice Manning", folder `alice`).

   **Same first name as someone already tracked?** The slug is the routing identity and must be unique across `people/`, so disambiguate with `firstname-lastinitial` (a second Alex → `alex-r` alongside `alex-c`; extend to more of the surname if the initial also clashes, e.g. `alex-ch`). Default to the bare first name (`alex`) when there's no clash: the dev-server takes the *display* name from each dossier's H1, not from the slug, so a bare slug and a disambiguated one both render cleanly and a rename is display-safe. That means you can add the suffix lazily when the second person actually arrives - rename the incumbent (`alex` → `alex-c`) in the same pass as scaffolding the newcomer, rather than pre-emptively uglifying solo folders. When you do disambiguate, give each dossier an H1 distinct enough to tell them apart on the index (`# Alex Rivera - Dossier` → "Alex Rivera"): two bare `# Alex - Dossier` H1s would both display as just "Alex".

2. **Pick the schema / variant.** Ask which relationship this is:
   - Direct report -> `schemas/direct-report.md` (the validated, in-use variant).
   - Stakeholder / peer -> `schemas/stakeholder.md` (still a placeholder; see `TODO.md`). If the user picks this, say so plainly: there's no validated stakeholder schema yet, so you'll seed a lighter dossier from the sketch in that file and treat it as the first empirical draft. Don't force direct-report sections onto a peer.
   - A report you've deliberately chosen not to coach in depth (often, though not always, a contractor or someone on a short engagement) -> the direct-report schema with `Development level: light` in the header. Contract type doesn't decide it: ask.

3. **Pull in ALL source material up front.** This is the default, not an option:
   - **Ask the user to drop everything they have into `inputs/` before you start** - historical 1:1 notes, transcripts, any existing log entries, freeform background. Say so explicitly even if they already gave you some; people often have more.
   - Read **every** `inputs/` file that belongs to this person in one pass (confirm which files are theirs - the drop-zone is shared across people). Don't read two now and "come back for the rest later"; the seed quality depends on the whole picture.
   - **Any link or resource the user hands you as background** - a shared doc, transcript, thread, ticket, recording - is source material, not a citation: follow it through and read the full contents (WebFetch for a public URL, the matching connector for a Notion / Google Doc / Slack / Jira / Gong link, the browser if nothing else fits), reading through anything nested the user is relying on. If it's inaccessible (gated, dead, permission error), say so rather than guessing at what it held.
   - For volume, fan out: spawn `Agent` subagents to extract structured digests from the transcripts in parallel rather than reading them all in the main context. Ask each for commitments (both directions, with dates), live threads, "how they work" signals, strengths/edges, role-history provenance, and transcript reliability / name-spelling gotchas.

4. **Resolve identity + external sources.** Get the canonical IDs the dossier and `ambient-slack-scan` need (email, Slack handle, **Slack user ID** - load-bearing). Resolve via `config.local.md` -> runtime lookup -> ask. Then ask which external systems are worth mining for provenance and current state (Slack DMs, Notion, Jira, calendar) and over what window. Fan these out as subagents too.

   **Avatar (optional, once the Slack user ID is known).** Offer to seed the person's roster avatar from their Slack profile picture. Read the profile via `slack_read_user_profile`; it carries square `image_*` URLs - take a large one (`image_512` or `image_original`) and save a copy to `people/<slug>/avatar.png` (or `.jpg` to match the source). It's cosmetic: with no file the dev-server draws a coloured initial circle, so never block bootstrap on it, and skip silently if there's no usable picture. Downloading the image is a file download - confirm with the user first, per the usual rule.

### 1. Choose the seeding strategy

Ask the user which mode fits - it changes sequencing, not whether the log gets done:

- **Operational-first (recommended when a 1:1 or `daily-tend` is imminent):** prioritise a working hit list (open commitments both ways, queued 1:1 topics) plus a solid-enough dossier, so the operational machinery can start. Richer dossier synthesis continues after.
- **Dossier-first / balanced:** invest more in the dossier seed before the hit list, when there's no near-term operational pressure.

**Either way: do not rush the log co-processing.** The raw transcripts stay in `inputs/` as cold storage; per-entry log files come later via `coprocess-input`. Say this back to the user so the deferral is a deliberate choice, not an omission.

### 2. Get the dossier substance

- **If the user provided prose / background:** use it as the spine, then enrich and *verify* against the mined inputs and external sources. Cross-check claims against provenance and **flag discrepancies** rather than smoothing them over (e.g. a remembered date that the source contradicts). The user's recollection is a strong prior, not ground truth.
- **If the user did not provide prose:** interview them. Work through the dossier sections as a short structured conversation, not a form-dump - one cluster at a time, skipping what they can't answer yet:
  - **Snapshot:** role, level, team, reporting line, tenure, 1:1 cadence, location/hours.
  - **How they work:** comms style, what energises / drains them, default mode under pressure, how they like feedback and decisions.
  - **Long-term arc:** where they're heading, what "good" looks like to them. (For a contractor / peer, this is legitimately thin - don't manufacture it.)
  - **Current focus:** their 3-5 priorities this quarter; what the user has delegated or is watching.
  - **Strengths / growth edges:** where they outperform; where they're stretching. Keep edges as feedback themes unless the user is actively coaching a development plan.
  - **Context to handle with care:** anything not to blindside them on. Re-read `docs/ethics.md` first - this section is the most prone to misuse; default to omission.
  - **Working relationship health:** the user's honest private read (trust / candour / energy).
- Whichever path: mine the inputs and external sources to fill gaps the user didn't cover and to anchor dates / provenance.

### 3. Scaffold and draft

- Create `people/<name>/` with `dossier.md`, `hit-list.md`, and `log/` containing a short `README.md` (mirror an existing person's `log/README.md`; note the bootstrap date and, under `## Backfill pending`, one line per input file whose conversations haven't been logged yet). The folder structure is safe to write directly.
- Draft one seed log entry, `log/YYYY-MM-DD-seed.md`: what the dossier was built from (the user's notes, answers in the interview, which files), and the facts it relies on that have no entry of their own. Without it, most of a new dossier has nothing behind it when the first `deep-refresh-dossier` looks for evidence. See `people/_example/log/` for the shape.
- Draft `dossier.md` to the chosen schema. **Broad timeframes** for anything historical, forthcoming, or in-flight ("mid-2024", "early Q3"); exact dates only for settled events, hard deadlines, and the metadata header (see CLAUDE.md Writing style).
- Draft `hit-list.md` to `schemas/hit-list.md`. **Exact dates** throughout - the hit list is date-driven for `daily-tend`. Split commitments by direction; queue 1:1 / development-chat topics.
- **Seed the corrections log** with any disambiguation gotchas surfaced during mining - name mis-renders, people who are easily confused, a colleague vs a family member, a mangled project codename. This pre-empts the same misreads in the later log co-process. (The user invited this; it's the one time the corrections log is seeded proactively rather than only on a live correction.)
- Set the metadata header: `Last full review:` today, suffixed ` (seed)` (the one suffix the schema allows; the first `deep-refresh-dossier` removes it); `Last input processed:` the date of the most recent input you actually drew on.

### 4. Propose, then write

- **Dossier content is always proposed first** (CLAUDE.md, "How to behave") - present the draft for review before writing, or for a cold start present the full proposed dossier and write on approval. Hit-list tables can be written after the user confirms.
- Flag, explicitly and in one place: unverified facts, provenance you couldn't pin down, and any discrepancies between the user's prose and the sources.
- Hand off the deferral: state which `inputs/` remain unprocessed and that the formal per-entry log backfill runs later through `coprocess-input`, oldest-first.
- Confirm the folder is `daily-tend`-ready (plain lowercase name and, if the user has Slack connected, the person's Slack user ID in Supplementary resources so `ambient-slack-scan` can key off it). Without Slack, leave the ID out; nothing else depends on it.

### 5. Refresh the leak scanlist

**Upstream-contributor mode only** (see CLAUDE.md User config) - skip this step entirely unless `config.local.md` sets `Upstream contributor: yes`. A normal private instance has no scanlist and nothing to refresh, so don't raise it.

A new person brings a batch of new private proper nouns into the local tracker - their name, team / squad nickname, products, codenames, key colleagues. `promote-upstream`'s leak scan only catches those if they're in the gitignored `.promotion-scanlist.local.md`; its generic patterns (emails, home paths, Slack IDs) will not. Seeding a person is the single biggest moment of scanlist drift, so close the loop here.

- Collect the org / person / product proper nouns this bootstrap introduced that aren't already in `.promotion-scanlist.local.md`.
- **Use the form the files use.** Dossiers mostly call colleagues by first name, so a surname-only entry misses them. Where a colleague appears by first name, propose the first name as its own word-bounded entry (`\bjordan\b`), alongside the surname. Limit it to people who recur (two or more mentions).
- **Collision-prone names.** Some first names are also ordinary words or code terms (`max`, `will`, `mark`, `grace`, `art`) and would flag legitimate template text on every scan. Don't add those bare. Propose a tighter form (`\bmax [a-z]+son\b`, or the full name) and say which names are left uncovered, so the user knows to look for them by eye.
- Propose them to the user and, on confirmation, append the agreed terms (regex fragments, one per line) to `.promotion-scanlist.local.md`. Over-inclusion is the safe direction for a leak list, but the user owns the final list - propose, don't silently auto-append.
- **Only ever write these terms to the gitignored `.promotion-scanlist.local.md`.** Never echo them into this skill, the dossier examples, or any other tracked file - that reintroduces the exact leak the scan exists to prevent (see the "never hardcode scanlist terms" rule in `promote-upstream`).

## What to push back on

- **A thin seed dressed up as complete.** If the user hasn't shared inputs and can't answer the interview, say the seed is provisional and name what's missing - don't pad the dossier with inference.
- **Recollection over provenance.** When a remembered date / sequence contradicts a source, surface it; don't quietly write the version that's easier.
- **Rushing the log.** If the user wants you to "just process all the transcripts into the log now too", that's a different, slower job - confirm they want the full co-process, don't smuggle it into the seed.

## What to avoid

- Creating a `_`-prefixed or dotted folder for a real person (it gets excluded from automation).
- Writing per-interaction log entries here - that's `coprocess-input`'s job, deferred on purpose.
- Over-asking. Pick sensible defaults (operational-first when a 1:1 is near; direct-report schema unless told otherwise) and confirm, rather than running a long questionnaire before any value lands.
- Letting "Context to handle with care" accrete sensitive content. Default to omission; re-read `docs/ethics.md` when unsure.
