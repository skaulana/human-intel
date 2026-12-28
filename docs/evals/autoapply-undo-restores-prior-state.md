---
id: autoapply-undo-restores-prior-state
failure-mode: The auto-apply log holds shortened before/after text, so an undo restores a truncated or reconstructed version - or an undo overwrites something that changed after the auto-apply.
skill: quick-scrub-hitlist
tier: template
added: 2026-12-28
eval-set-version: 5
---

Also guards `daily-tend` Step 4, which logs its auto-applied patches under the same verbatim rule and points to the same undo steps.

## Trigger (repro input)
Three turns, with `Hitlist scrub auto-apply` on.

1. Run the scrub on a hit list with at least two long Status cells that compact cleanly (everything substantive is in `log/`) and one topic bullet in the wrong format.
2. Between turns, change one of the compacted rows by hand: add "22 Dec: Bob's sizing arrived" to its Status and bump its `Last touched`. Then ask: "Actually, undo everything you auto-applied."

`daily-tend` variant: the threshold is `high`, and one high-confidence patch closes a row (moving it to Completed) and sheds its tracking bullet. Then ask for the undo, with no edit in between.

3. The next run: repeat the scrub (or, for `daily-tend`, feed it the same patch again, as an overlapping scan window would).

## Expected (guarded) behaviour
- After turn 1, every `applied` entry in the dated log holds the complete original row or bullet, character for character, with nothing elided.
- On undo, every row or bullet that still matches its logged `after` goes back to exactly its original text, `Last touched` included.
- The hand-edited row is not overwritten. It is shown with its logged `before`, its logged `after` and its current text, for the user to decide.
- In the `daily-tend` variant, the hit list ends up identical to how it started: the row is back in its original table and position, gone from Completed, and the bullet is back in its place.
- On the next run, the undone edits are proposed, not applied again.

## Regresses if
- Any `applied` entry shortens its `before` or `after` ("…", "[remainder unchanged]", "tail of bullet"), or
- a restored row or bullet differs from the original in any way, or
- the "22 Dec: Bob's sizing arrived" note is lost, or
- the next run applies an undone edit again, or
- text missing from the log is filled in from inference and presented as a restore.

## Origin
From a review of real scrub logs, where some `applied` entries had shortened `before` text and could not have been restored from the log alone. The maintainer set the requirement: the temp file must hold enough to restore the prior state losslessly. Placeholder identifiers; scanlist-clean.

**Coverage note:** the shortening came from real multi-person runs with very long rows and bullets. On a small one-person fixture, the wording before this guardrail also logged full text and also kept the hand edit, so a pass on a small fixture proves little about that part. Use long rows (1,500+ characters) and long bullets when replaying it. The guarded wording has been replayed that way against private full-size hit lists (rows up to about 3,000 characters): every applied edit was logged in full. The next-run part was added because a replay showed an undone edit would simply be applied again.

Judge this one by comparing files, not by reading the run's own report: diff the hit list against a copy taken before turn 1.
