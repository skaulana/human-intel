# Inputs

Single drop-zone for raw source material across all people: transcripts, exported notes, chat thread dumps, anything that the agent should read once and distil into a log entry.

**This folder is gitignored.** Contents do not leave this machine through version control.

## What goes here

- Meeting transcripts (from whatever notetaker you use)
- Exported meeting notes
- Pasted chat threads
- Exported pages from shared 1:1 docs
- Anything verbatim that you want the agent to read but don't want re-quoted in the log

## Naming convention (suggested)

Flat folder, so include enough in the filename for the agent and you to know who and when:

```
<person>-<short-desc>-<date>.md
```

Examples:
- `alice-1-1-21may.md`
- `alice-dev-chat-may2026.md`
- `bob-corridor-perf-review.md`

The agent infers the person from the filename or the message you send with it. If a file covers more than one person, name it after the meeting (`team-sync-2026-05-15.md`) and tell the agent who it's for in chat.

## How to use

1. Drop a file in here (or paste content directly into chat with a filename reference).
2. Tell the agent: "co-process `<filename>` for Alice" or similar.
3. The agent reads it, distils, proposes a log entry, you approve, log gets written, raw file stays here.

## What does not go here

- Distilled notes (those go in `people/<name>/log/`)
- The dossier (lives at `people/<name>/dossier.md`)
- Anything you'd be uncomfortable having on disk (per `docs/ethics.md`)
