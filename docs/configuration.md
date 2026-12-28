# Configuration

Your personal settings live in one optional file, `config.local.md`, at the repo root. It holds the few facts about you that the skills reuse (name, Slack ID, timezone) and the switches that control how much they do without asking.

It is gitignored (it matches `*.local.md`), so it stays on your machine and a template update never overwrites it. Keep real values there and nowhere else: this page is tracked and public.

## Set it up

1. Create `config.local.md` at the repo root and paste in this block:

   ```markdown
   # User config

   - **Name:** Alex
   - **Slack handle:** @alex
   - **Slack user ID:** U01ABCDEFGH
   - **Timezone:** America/New_York
   - **Upstream contributor:** no
   - **Hitlist scrub auto-apply:** yes
   - **Daily-tend auto-apply patches if confidence at least:** none
   - **Last backup:** never
   ```

2. Replace the first four values with your own. To find your Slack user ID, ask Claude to run `slack_search_users` on your handle.
3. Leave the last four as they are to start with; those are the defaults. Change them once you have read what they do below.

Keep the setting names exactly as written. Changes apply from the next run, with nothing to restart.

## If something is missing

Every setting is optional, and so is the file.

- **About you:** a missing value is looked up when needed (your Slack ID comes from the logged-in Slack user, for example). If that fails, Claude asks. Filling these in saves the lookup and avoids ambiguity in scheduled runs, where nobody is there to answer.
- **Behaviour switches:** a missing value means the default in the table. These are never looked up or asked about.

## All settings

| Setting | Values | Default | What it does |
|---|---|---|---|
| `Name` | your first name | looked up | How skill output addresses you |
| `Slack handle` | `@your.handle` | looked up | Identifies you in Slack searches |
| `Slack user ID` | `U...` | looked up | Identifies you in Slack searches, exactly |
| `Timezone` | IANA name, e.g. `America/New_York` | looked up | Sets the Slack scan window and which day it is |
| `Upstream contributor` | `yes` / `no` | `no` | Turns on prompts for contributing to the template |
| `Hitlist scrub auto-apply` | `yes` / `no` | **`yes`** | Lets the weekly scrub apply its safe tidy-ups |
| `Daily-tend auto-apply patches if confidence at least` | `none` / `high` / `medium` | `none` | Lets the daily run apply updates it found in Slack |
| `Last backup` | a date / `never` / `disabled` | `never` | Drives the backup reminder; `export_backup.py` fills it in |

Note that `Hitlist scrub auto-apply` is the one switch that is on by default.

## Behaviour switches in detail

### Upstream contributor

Only useful if you maintain the template or send changes back to it. `yes` turns on suggestions to run `promote-upstream` and to refresh `.promotion-scanlist.local.md`, the list of private terms checked before anything is published. With `no`, you never see either. You can still run `promote-upstream` yourself at any time.

When the switch goes from `no` to `yes`, the scanlist is rebuilt across everyone under `people/`. A scanlist older than the latest change under `people/` is refreshed the same way before it is relied on.

### Hitlist scrub auto-apply

`quick-scrub-hitlist` runs on Fridays and tidies each hit list.

- **`yes`:** it applies edits that lose no information: shortening a commitment's Status when the history is already in the log, and tidying or reformatting topic bullets. An edit that would drop something recorded nowhere else is held for you instead.
- **`no`:** it applies nothing, and every edit waits for you.

Splitting a row, merging topics and moving points between topics always wait for you, whichever you choose.

### Daily-tend auto-apply patches if confidence at least

`daily-tend` compares each hit list with recent Slack activity and suggests updates, each rated high or medium confidence.

- **`none`:** every update waits for you.
- **`high`:** high-confidence updates are applied.
- **`medium`:** medium-confidence updates that change a date or mark something blocked are applied too. A medium-confidence update never closes a commitment.

Any other value counts as `none`, and the daily summary tells you so.

Some updates wait for you even when they meet the threshold. Examples are evidence that covers only part of a commitment, a meeting date being taken as a deadline, or a clash with a past correction. The full list is in Step 5 of `skills/daily-tend/SKILL.md`.

Because this is a standing instruction, it also applies to scheduled runs. The daily summary lists everything that was applied.

### Last backup

`export_backup.py` writes today's date here each time it succeeds, so you shouldn't need to edit it. `daily-tend` reads it and adds one line to its closing recap when a backup is due: every 14 days after that date, and on each monthly anniversary of it.

- **`never`:** reminds you on the first run, then counts from there.
- **`disabled`:** no reminder. Use it if you back up another way (Time Machine, a synced folder).

## Undoing automatic edits

Both auto-apply switches keep a full before-and-after record at the repo root, one file per day:

- `.temp-YYYYMMDD-quick-scrub.local.md`, written on every scrub, even with auto-apply off. It also holds the weekly dossier scrub's small mechanical fixes
- `.temp-YYYYMMDD-daily-tend-autoapply.local.md`, written when something is applied

To reverse them, say so: "undo what you auto-applied today". Anything you have edited since is shown to you rather than overwritten, and an edit you have undone is not automatically applied again.

The weekly scrub points out `.temp-` files more than 30 days old and recommends deleting them. It deletes only those, and only once you agree. After that, the edits they recorded can no longer be undone.
