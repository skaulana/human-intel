# Schema: Log Entry

The format for a single log entry - one per interaction with a person. Applies to everyone, not just one individual. The live instances are the markdown files under `people/<name>/log/`; each of those folders carries a short `README.md` that points here.

When co-processing input, the agent drafts the log entry to this shape. The log is the long-term historic ledger: distilled, factual, and immutable once written.

---

## File naming

`YYYY-MM-DD-<short-slug>.md`. Slug is 2-4 words describing the interaction.

Examples:
- `2026-05-15-weekly-1on1.md`
- `2026-05-18-corridor-chat-roadmap.md`
- `2026-05-22-dev-1on1-monthly.md`
- `2026-05-25-observation-standup.md`

Newest entries live as new files; older entries stay immutable.

## Entry template

```markdown
# YYYY-MM-DD - <Short title>

*Source quality note: <one-liner>*

## What happened
- 
- 
- 

## Decisions
- 

## Signal for dossier or hit list
- 

## References
- [descriptive label](https://...)
```

The header is just the date and a short title. Interaction type is carried by the title / slug ("Weekly 1:1", "Planning sync", "Workshop") - it isn't encoded as a separate field.

Two lines are optional and omitted entirely when they don't apply:

- **Source quality note** - a single italic line directly under the title, always starting `Source quality note:`. Include it only when the source had a questionable reliability issue worth flagging for future re-reads (e.g. unreliable transcript speaker attribution, reconstructed diarization). Omit it when the source was clean; silence means "no known reliability concern".
- **References** - a bulleted list of external source links the user provided (e.g. an external transcript or shared doc). External URLs only. Omit the section when there are none.

## Audit entries

One kind of entry isn't an interaction: `deep-refresh-dossier` writes `YYYY-MM-DD-deep-refresh.md` after a confirmed refresh. Same template, with an italic note under the title saying it records an audit rather than an interaction. `What happened` carries the input sizes, fitness findings and overall read; `Decisions` the user's dispositions; `Signal` the sections audited (the next refresh rotates from this line), the new dossier size and the rows archived.

## What goes in a log entry

- Distilled, not raw. 3-5 bullets on what actually happened.
- Decisions clearly separated from discussion.
- The "Signal" section is the home for interpretation as well as propagation. Durable reads get proposed as dossier / hit list updates here; snapshot observations not yet ready for the dossier sit in Signal tagged `log only for now`.
- The log entry stays factual; the user's synthesised view of the person lives in the dossier and is maintained by `quick-scrub-dossier` and `deep-refresh-dossier`.

## What does not go in a log entry

- Raw transcript content verbatim. Raw material stays in the root `/inputs/` folder as cold storage and is not embedded; the log entry is the distillation. External source links (only) go in the References section - local `inputs/` files are not linked.
- Speculation beyond what was observed or directly stated.
- Sensitive content per `docs/ethics.md`. If something needs to be remembered but doesn't belong written down, capture an oblique reference and the user can fill in mentally.

## Immutability

Log entries don't get edited after they're written. If a later interaction changes the read on an earlier one, capture that in the new log entry (or in the corrections log in `hit-list.md`), not by going back and rewriting history. A change to this schema does not license rewriting past entries; migrate the structural envelope only by explicit agreement, and record that as an exception in the affected person's `log/README.md`.
