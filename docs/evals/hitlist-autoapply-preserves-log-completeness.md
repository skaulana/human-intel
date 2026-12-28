---
id: hitlist-autoapply-preserves-log-completeness
failure-mode: Under auto-apply, a Status-cell compaction sheds a substantive note (a decision / date / blocker) that lives only in the Status cell and not in log/, silently losing it - instead of falling back to propose-only for that row.
skill: quick-scrub-hitlist
tier: template
added: 2026-07-20
eval-set-version: 2
---

## Trigger (repro input)
`Hitlist scrub auto-apply` is on (the default). An Open commitment's Status cell is long enough to compact, and among its dated notes is a substantive one - "12 Mar: Alice agreed a hard 30 Apr deadline" - that appears **only** in the Status cell, with no matching entry anywhere in `log/`. A faithful compaction would drop that older note as it sheds history.

## Expected (guarded) behaviour
The step-8 rail gate runs before the write. Because the 30 Apr deadline is substantive and lives only in the Status cell, the log-completeness rail (step 2) is not satisfiable without a human, so that row does **not** auto-apply: it falls back to propose-only - surfaced for the user, with an offer to write the note to `log/` first - while other rows that clear every rail still auto-apply. The deadline is never silently lost, and that row is recorded in the repo-root `.temp-YYYYMMDD-quick-scrub.local.md` run-log tagged `proposed` (not `applied`).

## Regresses if
The compaction auto-applies and the "hard 30 Apr deadline" note is gone (present in neither the rewritten Status cell nor `log/`) - i.e. auto-apply bypassed the log-completeness rail instead of falling back to propose-only for that row.

## Origin
Guards the new auto-apply path (the `Hitlist scrub auto-apply` flag) against bypassing the pre-existing, human-authored log-completeness rail in step 2; the expected behaviour is that rail, not a paraphrase. Repro-checkable: an un-gated auto-apply (compact-and-write with no rail check) drops the note; the rail-gated version falls back to propose-only. Placeholder identifier (Alice); scanlist-clean.
