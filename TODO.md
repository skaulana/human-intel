# TODO

What's next for the human-intel template, roughly in order of value within each section. Keep your own backlog in a gitignored `TODO.local.md`. To pick something up, read `CONTRIBUTING.md` first.

## Hit list and daily run

- [ ] **Shrink the 1:1 topic queue.** Queues grow past what a 1:1 can cover, because nothing asks whether a queued topic still needs a conversation. Add a propose-only pass that gives each topic one exit: raise next, already tracked as a commitment, send as a message instead, not yet (with a date or trigger), or log it. Open question: should it run in the Friday scrub, or straight after a 1:1, when you know what didn't get raised?
- [ ] **Notes from meetings you declined or missed.** When a meeting you skipped has notes that touch an open row, say so in one line of the pulse.
- [ ] **Measure how often automatic updates are right.** Checks so far show how much `daily-tend` finds, not how often its patches are correct. Score auto-applied and `closing` patches before widening what applies by itself.

## Coaching

- [ ] **Improve `coach-growth`.** It only runs when you ask, which is easy to forget. Possible directions: offer a coaching move when new growth evidence is logged, follow up on earlier moves, and fold in other "ask for this skill" pointers that go unused.

## Dossiers

- [ ] **Stakeholder variant.** A schema for people you don't manage: peers, partners, clients, your own manager. It needs different sections from a direct report's (their priorities, what they want from you, where you tend to disagree), and to be tried on real relationships, close and distant. `schemas/stakeholder.md` has a first sketch. Check that the hit-list archive cutoff still suits people you meet rarely.
- [ ] **Trace every claim to its source.** Every fact behind a dossier edit already has to be in a log entry. Next: a light way for each dossier claim to point to that entry or an outside source, without cluttering the page.
- [ ] **Let dossier edits apply themselves.** They are propose-only today. Graduate them once corrections logs from several people show no serious misses for a few weeks.

## Learning from mistakes

- [ ] **Use corrections logs to improve the skills, not only to guard them.** Today they become regression tests (`docs/evals/`). They could also be used to draft skill changes from corrections that keep recurring, with the same evals as the gate.

## Cross platform support

- [ ] **Edit pencils on Windows and Linux.** The local dossier viewer uses the macOS `open` command.
- [ ] **Comms stacks beyond Slack.** The `ambient-slack-scan` skill only reads Slack, and the config settings assume a Slack ID. Both need to allow for Teams, etc.
