# People

One folder per person, named in lowercase (`people/<name>/`). Each folder holds the three layers:

> **Naming convention.** Folders whose name starts with `_` (e.g. `people/_example/`) are template scaffolding or worked examples, **not live people**. Everything that automates over the roster - the `daily-tend` pulse, `ambient-slack-scan`, the dev-server index - excludes `_`-prefixed (and dotted) folders, so they're never treated as real reports. Use plain lowercase names for real people.

- `dossier.md` - distilled strategic view (schema: `schemas/direct-report.md`)
- `hit-list.md` - operational trackers (schema: `schemas/hit-list.md`)
- `log/` - per-interaction entries (schema: `schemas/log-entry.md`)

## Privacy

**Real person data is gitignored.** Only `people/_example/` and this README are tracked. Anything you add under `people/` (e.g. `people/alice/`) stays local to your machine and is never committed - see `.gitignore`. That keeps your dossiers private while letting the template (skills, schemas, docs) sync upstream.

## Getting started

`people/_example/` is a fully worked, fictional example (the report "Alice", with colleagues Bob and Carl referenced). Read it to see the shape end to end, then delete it once you've created your own first person:

```
people/
└── alice/                 # your real person - gitignored, stays local
    ├── dossier.md
    ├── hit-list.md
    └── log/
        └── 2026-06-26-first-entry.md
```

The best way to create a new person is the `bootstrap-person` skill (`skills/bootstrap-person/SKILL.md`) - the deliberate cold start. Drop everything you have into `inputs/` first (historical notes, transcripts, any log material), then ask to "set up a new person / dossier for X"; the skill picks the schema, reads all your inputs up front, interviews you for anything missing, and seeds a dossier + working hit list without rushing the per-entry log. (For a quick manual start you can still copy the structure from `_example/` and clear the content; for ongoing input once the folder exists, use `coprocess-input`.)
