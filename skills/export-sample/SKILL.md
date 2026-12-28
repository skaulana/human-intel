---
name: export-sample
description: Produce an anonymised, structure-preserving sample of a person's dossier, hit list and log, safe to share as alpha feedback or to paste into another agent. Replaces every name and identifier with a placeholder, withholds the sensitive sections and anything tagged [sensitive], runs leak_check.py over the result until it's clean, and hands it to the user to read before they send it themselves. Never sends anything.
---

# Export sample

The alpha needs real dossiers and hit lists from other people's use: the shape of what they track, where the schema strained, what their corrections logs say. Those files are the most private thing in the repo. This skill turns one person's files into a sample whose **structure** is real and whose **content** can't identify anyone, and it puts the user in the loop as the last check. Nothing leaves the machine unless the user sends it.

## When to load this skill

- The user wants to share a dossier, hit list or log sample as feedback ("export a sample for the maintainer", "anonymise Alice's hit list so I can share it")
- The user wants to paste a dossier into another agent or tool with the sensitive parts stripped
- `docs/alpha.md` sent them here

## What this skill does NOT do

- It never sends, uploads or posts anything. The user shares the folder through whatever channel they choose.
- It never writes the name mapping to disk, in the export or anywhere else. The chat session it ran in still holds the originals, so that stays private too. A saved mapping next to the export would undo the anonymisation.
- It never touches the source files under `people/`.

## Protocol

### 1. Scope

Ask, unless the user already said:

- **Who will receive it.** If they work at the same organisation as the subject, or know the user's team, stop: a colleague will recognise the person from their start date and role within a minute, whatever is replaced. This skill protects against strangers and accidental forwarding, not against people who were there. Offer the corrections log's lessons and the size counts on their own instead.
- **Which person**, and **which layers.** The default for feedback is the light sample: the dossier, the hit list's Open rows, topic queues and corrections log, and one or two ordinary 1:1 log entries (not development chats or audits). Completed rows are given as counts and Status lengths only: they are most of the file, most of the risk, and little of the value. Include them in full only if the user asks.
- **The purpose.** *Feedback on the system* (the default) keeps structure, section lengths, row counts, dates and the corrections log's lessons, and abstracts the content. *Paste into another agent* keeps more content, but still strips the sensitive sections and `[sensitive]` items.
- **Dates.** Keep them (default; dates rarely identify anyone on their own) or shift every date by a constant number of days the user picks. The person's start date is the exception: give it as rough tenure ("about a year").

### 2. Read

- `docs/ethics.md`
- The person's chosen files, in full.
- The roster (`people/*/`, excluding `_`- and `.`-prefixed folders), so you know every tracked name, including colleagues who appear in this person's files.

### 3. Build the placeholder map (in memory only)

List every identifying term in the files: the person, every colleague, customer and partner, team and squad names, products, codenames, internal tools, channel names, project names, places, URLs, emails, Slack handles and IDs. Assign each a neutral, consistent placeholder: `Person A` for the subject, then `Manager B`, `Colleague C`, `Customer 1`, `Team 1`, `Product 1`, `Project 1`. Use letters for people and numbers for everything else (`Colleague B`, `Customer 3`, `Team 1`), so they don't collide, and don't let a letter match the person's initial. Use "they" for everyone. Replace descriptions that point to one person as firmly as a name would ("the only analyst since a named predecessor left"). Keep the role a term plays (a manager stays a manager) so the sample still reads coherently. Generic third-party tools (a spreadsheet, a ticketing system) can stay generic: "the ticket tracker", not the brand. Generalise sector vocabulary too (the industry, its regulator, market segments, volumes): together they can name the organisation. A link in a row or bullet becomes `[link]`.

Show the user the list of **categories** you found and how many of each, not the mapping itself. Don't wait for a reply; repeat it in the hand-over.

### 4. Write the sample

Write to `exports/YYYY-MM-DD-<placeholder-slug>/` (gitignored), one file per layer (rename log files whose names contain a person or project), keeping each file's headings, tables and bullet structure:

- **Replace** every term in the map, everywhere, including inside table cells, link text and log filenames.
- **Withhold, keeping only the heading and a count:** `Context to handle with care`, `Working relationship health` (or `Relationship health`), and Supplementary resources links and IDs. Write `[withheld: N bullets]` under each heading. Their shape is useful feedback; their content never is.
- **Withhold unless the user asks for it by name:** Growth edges, the user's view of the person's level or prospects, feedback they haven't been given, contract, pay, hiring and extension details, and anything a named colleague hasn't been told. For a feedback export, `[withheld: 3 edges, about 40 words each]` says what the maintainer needs.
- **Withhold the repeats.** The rest of the dossier (How they work, Strengths, Long-term arc, Live threads), the hit list and the log restate those sections, usually untagged. Withholding a section and leaving its repeats in place protects nobody.
- **Keep the labels blank.** `[withheld]`, with a count or length if useful. Never say what was withheld ("they haven't been told yet"): the label then gives it away.
- **Strip** every bullet, row or sentence tagged `[sensitive]` (see `docs/ethics.md`), leaving `[withheld]` in its place.
- **Paraphrase** any direct quote of what the person said; quotes are the most identifying thing in a log.
- **Corrections log** (feedback purpose): keep every row and its lesson, abstracted. Where a row turns on something withheld (a rating, a contract, feedback not yet given), withhold the fact and keep the lesson. The `Lesson` column is the most valuable thing in the export for improving the skills.
- **Add `NOTES.md`** to the folder: what the export contains, the purpose, whether dates were shifted, the counts of what was withheld, the original lengths of sections, Status cells and topics (abstracting shortens them), and a short feedback prompt (from `docs/alpha.md`) the user can fill in.

### 5. Check, then hand over

1. Run `python3 leak_check.py exports/<folder>/ --source people/<name>`. It knows the roster, the scanlist (if any) and the generic identifier patterns. Fix every hit and re-run until it prints `Clean`. `--source` adds a `Review` list: likely names that survived from the original, then words that only ever open a sentence there (skim those). Most people named in a dossier have no folder of their own and most users have no scanlist, so this list is the only automatic check that sees them. Go through every likely name: replace anything that names a person, team, product, customer or place. A hit on a placeholder you chose (e.g. "Person A") means the placeholder collides with a real name: pick another.
2. Re-read the whole sample yourself for anything `leak_check.py` can't know: a distinctive project description, a rare job title, an event that only one organisation had. Generalise those ("a vendor migration", "a senior IC role").
3. Tell the user where the folder is, what was withheld, and ask them to **read every file before sharing it**. They are the only one who can recognise their own colleagues in a description.

## What to push back on

- If the user asks to keep real names "because it's only going to one person", say that the sample may be forwarded, stored or pasted into other tools, and offer to keep real *roles* instead.
- If the user asks to include the withheld sections, explain why they're withheld (`docs/ethics.md`) and offer their shape (heading, bullet count, a one-line description of what kind of thing lives there) instead.

## What to avoid

- Don't summarise instead of anonymising. The value is the real structure: section lengths, row counts, how long Status cells got, how the queues look.
- Don't skip `leak_check.py` because the sample "looks clean". It catches what a reader skims past.
- Don't write the mapping anywhere, including in `NOTES.md`.
