# Schema: Direct Report

The dossier template for someone the user directly manages. Each section has a defined purpose, an update cadence, and rules about what belongs in it.

When co-processing input, the agent uses this schema to decide which dossier section (if any) a piece of signal belongs in. The companion file `people/<name>/dossier.md` is the live instance of this schema.

Dossier prose defaults to **broad timeframes** for anything forthcoming or in-flight ("late June", "early Q3"); see CLAUDE.md Writing style. The metadata header dates below stay exact - they are tracking fields, not narrative.

**Bullet length.** The section caps below count bullets, so a bullet has to stay a bullet: one point, in current-state terms, usually under 60 words. Past 120 words it is carrying history or several points; split it, or move the history to the log. A dossier can sit inside every cap and still be five times too long. `quick-scrub-dossier` checks this weekly and `deep-refresh-dossier` at each audit.

**Optional folder asset — avatar.** Alongside `dossier.md`, `hit-list.md`, and `log/`, a person's folder may carry an optional square image `avatar.<png|jpg|jpeg|webp|gif>`. The dev-server renders it as a circular avatar on the roster and person page (clipped at render time, so a plain square drop-in is fine); with no file it draws a coloured circle bearing the person's initial. Cosmetic and never required - `bootstrap-person` offers to seed it from the person's Slack profile picture once their Slack user ID is known. Rendering details in `docs/dev-server.md`.

---

## Section: Header metadata

**Purpose:** the fields at the top of the dossier that skills key off.

**Contents:**

- **Variant:** `direct report` (or `stakeholder` once that schema exists)
- **Last full review:** date of the last `deep-refresh-dossier` pass, as a bare `YYYY-MM-DD`. `daily-tend` and the dev-server flag the dossier for a refresh once this is 90+ days old. The one allowed suffix is ` (seed)`, which `bootstrap-person` writes on a new dossier and the first refresh removes; it marks a dossier that has never been audited.
- **Last input processed:** date of the most recent co-processed input. Bare date.
- **Development level** (optional): `full` (the default when absent) or `light`. Use `light` for someone whose development you've deliberately chosen not to coach in depth (a contractor, someone on a fixed-term engagement, a report whose development sits with another manager). With `light`, Growth edges is 2-3 short feedback themes, with no `Progress looks like` / `My support` sub-bullets and no instance tallies, and `prep-1on1` skips the coaching block.

**Update cadence:** `Last input processed` on every co-process; `Last full review` only on a deep refresh.

---

## Section: Snapshot

**Purpose:** the bare facts. The thing a new colleague would want to know in 30 seconds.

**Contents:**

- Role and seniority (their title and level)
- Team / area
- Tenure (time in role, time at the organisation)
- Reporting line (your manager line; who they report to if not you directly)
- 1:1 cadence (e.g. weekly + monthly development 1:1)
- Location, working hours, languages if relevant
- Anything else that's stable structural fact

**Update cadence:** rarely. Only on role changes, promotions, restructures.

---

## Section: How they work

**Purpose:** the "personal user manual" content. How to communicate with them effectively.

**Contents:**

- Preferred channels (email, chat DM, walk-and-talk)
- Communication style (direct/indirect, written/verbal first)
- What energises them at work
- What drains or frustrates them
- Default mode under pressure (do they shut down, get more direct, ask for help, push back, etc.)
- How they prefer to receive feedback
- How they prefer to make decisions (need time to think, decide in the room, want options, want a recommendation)

**Update cadence:** quarterly review, ad-hoc when a clear new signal lands. Should be 4-7 bullets, not exhaustive.

---

## Section: Long-term arc

**Purpose:** their career direction in their own words. What they're optimising for.

**Contents:**

- 5-10 year direction or target role
- 12-24 month focus
- What "good" looks like to them
- Values or environment preferences (e.g. startup, mission-driven, autonomy)

**Update cadence:** as it evolves. Refresh after development-plan sessions or when they signal a meaningful change in direction.

---

## Section: Current quarter focus

**Purpose:** what they're working on now. The "what's actually on their plate" view.

**Contents:**

- 3-5 priorities for the current quarter
- Strategic threads they own
- Anything the user has explicitly delegated or is watching

**Update cadence:** quarterly, refresh at planning.

---

## Section: Strengths to lean into

**Purpose:** where they outperform. What to put on their plate to get the best output.

**Contents:**

- 3-5 strengths
- For each, a one-line note on how it shows up at work
- Optional: where the user has seen it land recently (informs the audit skill)

**Update cadence:** quarterly review, ad-hoc when something becomes undeniable.

---

## Section: Growth edges

**Purpose:** what they're working on, what the user is watching, what stretch looks like.

**Contents:**

- 3-5 growth areas (ideally aligned to their development plan)
- The single biggest one called out at the top as **Primary focus:**, ideally with a concrete completion marker - an observable "done" signal (e.g. "takes over the forward position on X that you currently hold")
- Each edge follows a consistent sub-shape:
  - one line on what the edge is / its current state
  - `Progress looks like:` - the observable signal that it's moving
  - `My support:` - the specific mechanism you're providing (or `TBD`, with where it'll be agreed)

**Update cadence:** quarterly review, also after any 1:1 where development was the explicit topic.

**One frame at a time.** Growth edges carries one organising development frame. When a new one is set (a new review cycle's asks, a new development plan), map the old edges into it or retire them rather than stacking frames. `deep-refresh-dossier` checks this.

---

## Section: Context to handle with care

**Purpose:** things the user should not blindside them on. Things that affect how to deliver hard news, how to time difficult conversations.

**Contents:**

- Past experiences at work that shape their reactions (e.g. "previously burnt by promised promotion timelines")
- Ambiguity preferences (e.g. "ambiguity in scope drives anxiety; needs explicit framing")
- Feedback preferences that go deeper than the "How they work" section
- Anything they've explicitly asked the user to be mindful of

**Update cadence:** only when there's a real signal. This section should not accrete. Read `docs/ethics.md` carefully before adding anything.

---

## Section: Live threads with me

**Purpose:** the strategic arc of each ongoing topic - why it matters and where it stands. The slow "why / where" layer, distinct from the hit list's fast "what / who / when".

**Contents:**

- Each thread is a bold short name with three sub-bullets:
  - `At stake:` - why the thread matters / what's being decided. Changes rarely.
  - `Last position:` - where the *strategic* arc stands, not the latest task update. Update only when the position genuinely shifts, not every time a commitment beneath it moves.
  - `Next:` - the next *strategic* move only. Once a next step becomes a dated, owned deliverable it belongs on the hit list - point to it ("tracked on the hit list") rather than restating its status here.
- A thread is an umbrella over (usually several) hit-list commitments and queued topics. One thread maps to many items, and an item can sit under two threads - so threads overlay the hit list, they don't duplicate it row-for-row.
- Distinct from hit list commitments. A commitment has an owner and a date and closes; a thread is an ongoing topic that may not have a closeable shape.
- Keep dates broad here, per the dossier date convention; precise due dates belong on the hit list.

**Do not:** restate the current status of the commitments beneath a thread - that status lives on the hit list and goes stale here. If, after stripping restated task-status, a thread holds nothing but a list of its commitments, delete it: it isn't carrying strategic content.

**Update cadence:** living, but slow - threads move when the *strategy* shifts (monthly-ish), not on the weekly commitment churn. Added as new threads emerge, removed once resolved.

---

## Section: Working relationship health

**Purpose:** the user's honest read on the relationship. Private. The most sensitive section.

**Contents:**

- Trust level and direction (improving, steady, declining)
- Candour level (are they telling me the real things, or filtering)
- Energy of the relationship (generative, transactional, strained)
- One sentence on what would move it in the right direction

**Update cadence:** quarterly only. The `deep-refresh-dossier` run is that quarterly moment: the user's confirmed answer to its relationship check is the update. Resist the urge to update after a single difficult 1:1. The quarterly cadence forces synthesis over reactivity.

---

## Section: Supplementary resources

**Purpose:** canonical IDs and pointers to live external documents. The "where do I go to find more" layer. Used by skills that need to resolve the person across systems (e.g. `ambient-slack-scan` needs the Slack handle; `deep-refresh-dossier` may want to pull from a performance/HR tool, development plan, or shared 1:1 page).

**Contents:**

- **Canonical IDs:** email, Slack handle (with the `@` prefix) and Slack user ID (e.g. `U01ABCDEFGH`). The Slack user ID is load-bearing: `ambient-slack-scan` keys off it rather than the handle, so capture it explicitly (format: `@handle (user ID \`U...\`)`). Plus any other identifier worth pinning (a username in another tool you use to track this person) when relevant
- **Live documents:** URLs to anything that holds authoritative state outside this repo. Common ones:
  - Shared 1:1 page (e.g. a shared doc or wiki page)
  - Development plan
  - Performance / HR tool profile or review cycle page
  - Their team's home page / area doc
  - Anything else a fresh agent would benefit from reading before a deep refresh

Format: simple `- **Label:** value` bullets. For URLs, use markdown link syntax so they're clickable in the dev viewer.

**Update cadence:** ad-hoc. Add when a new resource becomes load-bearing, remove when stale. Not subject to the quarterly review rhythm - this is a reference layer, not a synthesis layer.

**Not for:**

- Sensitive personal information (home address, personal phone, etc.). See `docs/ethics.md`.
- Things that belong in other sections - reporting line stays in Snapshot, channel preferences stay in How they work. This section is for IDs and links, not facts.

---

## Section template (for filling in a new dossier)

```markdown
# <Name> - Dossier

**Variant:** direct report
**Last full review:** YYYY-MM-DD (seed)
**Last input processed:** YYYY-MM-DD

## Snapshot
- 

## How they work
- 

## Long-term arc
- 

## Current quarter focus
- 

## Strengths to lean into
- 

## Growth edges
**Primary focus:** <biggest edge; include a concrete completion marker if there is one>

- <edge>
  - Progress looks like: 
  - My support: 

## Context to handle with care
- 

## Live threads with me
- **<thread name>**
  - At stake: 
  - Last position: 
  - Next: 

## Working relationship health
- Trust: 
- Candour: 
- Energy: 
- What would move it: 

## Supplementary resources
- **Email:** 
- **Slack handle:** @handle (user ID `U...`)
- **Shared 1:1 page:** 
- **Development plan:** 
- **Performance/HR tool:** 
```
