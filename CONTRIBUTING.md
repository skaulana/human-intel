# Contributing

Thanks for helping improve human-intel. This repo is both a template and, for most people, a private live instance, so contributions are always to the **template**: skills, schemas, docs and scripts. Your own dossiers, hit lists, logs and inputs are gitignored and never belong in a PR.

## Before you open a PR

- Read `docs/maintaining-the-template.md`: what's tracked vs local, the leak scan, and the skill-authoring conventions (whole-number protocol steps, and so on).
- Run `python3 leak_check.py --tracked` and fix any hit. No real names, organisations, products, emails, Slack IDs or internal links. If an example needs a name, use the fictional Alice / Bob / Carl.
- If you changed Python, run `.venv/bin/python -m unittest discover`.
- If you changed a skill, say which evals in `docs/evals/` it touches. The maintainer runs the eval gate before merging.
- Keep `CLAUDE.md` lean: new detail goes in `docs/` or the skill, with at most a one-line pointer.

Alpha testers sharing feedback rather than code: see `docs/alpha.md` and the `export-sample` skill. Never send raw files.

## Licensing of contributions

This project is licensed under the MIT License (see `LICENSE`). By submitting a pull request, you confirm that you have the right to license your contribution under the MIT License, and that you agree to it being distributed under that license as part of this project.
