# Ethics

The dossier is a private record of the user's working relationship with each person. It is one-sided by design, AI-co-processed, and stored locally. That combination creates specific risks. This document defines what goes in and what stays out.

## What goes in

- **Professional context**: role, tenure, reporting line, domains owned, scope of responsibility.
- **Stated goals and motivators**: things they've told the user or written in their development plan. These are claims they've made about themselves.
- **Demonstrated strengths and growth edges**: observable patterns from work output, 1:1s, and team interactions. The kind of thing that would appear in a performance review.
- **Commitments**: what they owe the user, what the user owes them, with dates.
- **Working preferences**: communication style, meeting preferences, what energises them, what trips them up at work. The "personal user manual" content.
- **Live threads**: ongoing work topics, open decisions, recurring debates.
- **The user's working assessment**: an honest read on relationship health, trust, energy. Updated quarterly, not weekly. This is private.

## What stays out

- **Specific personal information shared in confidence**: health conditions, family situations, mental health, financial pressures, relationship issues. These are real and matter, but they don't go in a co-processed dossier. If they affect work in a way that requires accommodation, capture the accommodation (e.g. "needs flexible Friday afternoons for the next two months") not the underlying reason.
- **Absence reasons and attendance tallies.** Being off sick is health data even without a diagnosis. Where an absence explains a slipped commitment or a moved session, record it neutrally in the hit list or log ("was out", with the date), never the reason, and keep it out of the dossier. Don't build an attendance pattern here: absence records and any absenteeism process belong to the HR system and People team. Human-intel's signal is recurring slippage on commitments, which it surfaces whatever the cause.
- **Speculation about colleagues' private lives or motivations** beyond what they've directly shared with the user.
- **Anything that could be used to harm them** if exfiltrated. The threshold for "would I be comfortable if they saw this" should be high. Honest assessment is fine; gratuitous critique is not.
- **Comparative judgements** ("better than <colleague> at X"). The dossier should be self-referential, not competitive.
- **Protected characteristics** unless directly relevant and contextualised. The default is to leave them out.

## The "Context to handle with care" section

This section in the dossier is the most sensitive and the most prone to misuse. Its purpose is to remind the user of things they should not blindside the person on, not to compile a profile. Examples of appropriate entries:

- "Was previously burnt by a manager who promised promotion timelines that didn't land. Sensitive to commitments around progression."
- "Needs explicit framing when work is exploratory vs decision-shaping; ambiguity drives anxiety."
- "Prefers feedback delivered in writing first so they can process before discussing."

Examples of things that should NOT appear:

- Specific health information.
- Names of family members or partners.
- Anything they shared as a vent or in passing that wasn't an explicit "this is how to work with me" statement.

When in doubt, leave it out. Sensitive context is better held in the user's head than in an AI-readable file, even a local one.

## The `[sensitive]` tag

Some items earn their place in the dossier or hit list but should never leave this machine, even anonymised: a negotiation position, an accommodation, something told in confidence that you still need to remember exists. Tag them by putting `[sensitive]` at the start of the bullet, cell or sentence. The tag changes nothing locally. It tells `export-sample` (and any "paste this into another agent" request) to strip the item and leave `[withheld]` in its place. The `Context to handle with care` and `Working relationship health` sections are withheld from every export whether or not they're tagged.

## Storage and exposure

- `inputs/` folders are gitignored. Raw transcripts never leave this machine via version control.
- Live person data (`people/<name>/`) is gitignored too - only the worked example ships. The dossiers stay local.
- The whole repo lives locally. If a copy is ever pushed to a remote, the remote must be private and access-controlled.
- The dossier is designed to be portable across agents (copy-paste it into any other chat). That portability is a feature for the user and a risk for the person. The "would I be comfortable" threshold applies. To share one outside this machine, use `export-sample`, which anonymises it, withholds the sensitive sections and `[sensitive]` items, and runs `leak_check.py` before you read it and decide.

## Leak response (when private content reaches a shared remote)

The `promote-upstream` leak scan exists to stop this, but scans are not infallible - a name in an example slipped through once, and a later scan caught it. When something private *does* reach the upstream/public repo, respond by **severity of what leaked**, not by reflex. The instinct to "erase it from history" is usually the wrong first move; match the response to the tier.

**Severity tiers:**

- **(a) Low-sensitivity prose** - a first name in a comment or example, a slug, an internal label with no standalone harm. **Fix forward:** genericise it in a normal PR, note it, move on. Do **not** rewrite history - the cost and disruption of a history rewrite (below) is disproportionate to a first name in an example. This is the common case and the one the roster-aware scan is tuned to catch going forward.
- **(b) Real PII** - a home address, health detail, family situation, or any private personal fact about a person. **Case-by-case, lean toward rewrite.** Fix forward immediately to stop further spread, then decide whether a history rewrite + GitHub Support request (below) is warranted by how sensitive and how exposed it is. Err toward the person's interest, not convenience.
- **(c) Credentials** - a token, API key, password, or secret. **Rotate/revoke first, scrub second.** Assume the credential is compromised the instant it lands in a public (or widely-readable) repo - bots scrape public commits within minutes. Revoke or rotate it at the source *before* touching git history; scrubbing the repo is damage-limitation, not the fix. A rotated secret being visible in history is harmless; an un-rotated one scrubbed from `HEAD` is still live in the orphan commit.

**The history-rewrite reality (read before promising to "delete" anything).** A force-push does **not** reliably erase content from GitHub. Rewriting history (`git filter-repo`, BFG) changes commit SHAs, but on GitHub the old commit typically survives as an **orphan**, still reachable by its SHA and through the repo's **fork network**, and the diff of the **originating PR is retained**. A true purge requires the rewrite **plus** contacting GitHub Support to expire cached views and drop the object from the fork network - and then everyone with a clone must re-clone, or they will re-push the old objects. Because of all this, for tier (a) the fix-forward is not a compromise, it is the *correct, proportionate* response; reserve the rewrite-plus-Support path for (b)/(c) where the content genuinely warrants that cost.

## When ethics conflicts with usefulness

The agent's job is to be useful within these constraints, not to ignore them for the sake of synthesis. If the user drops input that contains content that shouldn't go in the dossier, the agent:

1. Distils what's appropriate into the log entry.
2. Flags what was omitted with a brief note ("the personal context you mentioned wasn't recorded; capture it elsewhere if needed").
3. Doesn't argue about it. The user owns the override.

If a piece of input is borderline, default to omission and surface the question.
