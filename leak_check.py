#!/usr/bin/env python3
"""
Scan files for names, identifiers and secrets that shouldn't leave this machine.

The one leak scanner in the repo. `promote-upstream` runs it over everything git
would publish (--tracked); `export-sample` runs it over an anonymised sample
(--source). Improve it here and both get better.

What it looks for:
  * Roster terms, read from people/: every live person's folder slug, the
    name in their dossier H1 (whole name and each part), and the Slack
    handles, Slack user IDs and emails in their dossiers. `_`-prefixed and
    dotted folders (templates, the worked example) are skipped. Your own name
    and handle come from config.local.md. File and folder names are checked too.
  * Your scanlist, if `.promotion-scanlist.local.md` exists: one regex
    fragment per line, `#` comments allowed.
  * Generic patterns: email addresses (other than example.com/.org), Slack
    IDs, links to Slack / Notion / Google Docs / Atlassian / Gong, absolute home
    paths, and passwords, keys and access tokens (shown masked).
  * Any extra terms you pass with --terms FILE (one regex fragment per line).

In a git worktree with no people/ of its own, names, config and scanlist come
from the main checkout. If there are none there either, it says so: names were
then not checked at all.

With --source PATH (the original file or folder the sample was made from), it
also lists capitalised words that survive from the source into the sample.
That is how it catches colleagues, teams and products that have no folder of
their own and aren't in your scanlist. With --tracked it lists the outside links.
Both lists are for review, not failures.

LICENSE is skipped, because it names its copyright holder on purpose. It is still
scanned when you name it yourself, or under --tracked when it differs from
origin/main.

Usage:
    python3 leak_check.py --tracked                        # all git would publish
    python3 leak_check.py exports/2026-12-02-sample/ --source people/alice
    python3 leak_check.py out.md --terms extra-terms.txt
    python3 leak_check.py out.md --no-roster               # generic + scanlist only

Exit code 0 when nothing matched, 1 when anything did, 2 on a usage error (the
review lists don't change it). Matching is case-insensitive; roster names match
on word boundaries. A clean run means "nothing I know about", not "safe": always
read the output yourself too. Stdlib only, like the backup scripts.
"""

import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

# Name parts too short or too common to scan for on their own; the whole name
# is still scanned. Kept small on purpose: over-reporting is the safe side.
SKIP_PARTS = {"a", "an", "the", "of", "de", "da", "van", "von", "le", "la", "al", "el"}

# Documented placeholders the template itself uses; never a real ID.
PLACEHOLDERS = {"u01abcdefgh", "u0xxxxxxxxx"}

# Passwords, keys and tokens. Matches are masked when printed.
SECRETS = [
    ("access token", r"(?-i:\b(?:gh[pousr]_|github_pat_|glpat-|sk-|xox[abeoprs]-|xapp-)[A-Za-z0-9_-]{16,})"),
    ("access key", r"(?-i:\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|\bAIza[0-9A-Za-z_-]{35})"),
    ("web token", r"(?-i:\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,})"),
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    # A value has to be long and contain a digit, so prose and code about tokens don't match.
    (
        "password or key",
        r"(?:password|passwd|secret|token|api[_ -]?key)[\"'`*]*\s*[:=]\s*[\"'`]?"
        r"(?=[^\s\"'`]*[0-9])[A-Za-z0-9_+/=.!@#$%^&*-]{12,}",
    ),
]
SECRET_LABELS = {label for label, _ in SECRETS}

GENERIC = [
    ("email", r"[A-Za-z0-9._%+-]+@(?!example\.(?:com|org)\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    # Case-sensitive and must contain a digit, so ordinary words don't match.
    ("slack user id", r"(?-i:\b[UW](?=[0-9A-Z]*[0-9])[0-9A-Z]{8,11}\b)"),
    ("slack channel id", r"(?-i:\b[CDG]0[0-9A-Z]{7,10}\b)"),
    ("slack link", r"https?://[\w.-]*slack\.com/\S*"),
    ("notion link", r"https?://(?:www\.)?(?:app\.)?notion\.(?:so|site|com)/\S*"),
    ("google docs link", r"https?://(?:docs|drive)\.google\.com/\S*"),
    ("atlassian link", r"https?://[\w.-]+\.atlassian\.net/\S*"),
    ("gong link", r"https?://[\w.-]*gong\.io/\S*"),
    ("home path", r"(?:/Users/|/home/)[A-Za-z0-9._-]+"),
    *SECRETS,
]


def _read(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def roster_terms(people_dir: str) -> list[tuple[str, str]]:
    """(label, regex) pairs for every live person under `people_dir`."""
    terms: list[tuple[str, str]] = []
    if not os.path.isdir(people_dir):
        return terms
    for slug in sorted(os.listdir(people_dir)):
        folder = os.path.join(people_dir, slug)
        if slug.startswith(("_", ".")) or not os.path.isdir(folder):
            continue
        words = {slug, *re.split(r"[-_]", slug)}
        dossier = os.path.join(folder, "dossier.md")
        text = _read(dossier) if os.path.exists(dossier) else ""
        first = text.lstrip().split("\n", 1)[0] if text else ""
        if first.startswith("#"):
            name = re.sub(r"\s*[-—]\s*Dossier\s*$", "", first.lstrip("#").strip(), flags=re.I)
            if name:
                words.add(name)
                words.update(re.split(r"[\s-]+", name))
        for w in words:
            w = w.strip()
            if len(w) < 3 or w.casefold() in SKIP_PARTS:
                continue
            terms.append((f"roster name ({slug})", rf"\b{re.escape(w)}\b"))
        for handle in set(re.findall(r"@[A-Za-z0-9._-]{2,}", text)):
            terms.append((f"slack handle ({slug})", re.escape(handle)))
        for uid in set(re.findall(r"\b[UW][0-9A-Z]{8,11}\b", text)):
            terms.append((f"slack user id ({slug})", re.escape(uid)))
        for email in set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)):
            terms.append((f"email ({slug})", re.escape(email)))
    return terms


def list_terms(path: str, label: str) -> list[tuple[str, str]]:
    """Regex fragments from a one-per-line file; `#` starts a comment."""
    if not path or not os.path.exists(path):
        return []
    out = []
    for line in _read(path).splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            out.append((label, line))
    return out


def compile_terms(terms: list[tuple[str, str]]) -> list[tuple[str, re.Pattern]]:
    compiled = []
    for label, pattern in terms:
        try:
            compiled.append((label, re.compile(pattern, re.IGNORECASE)))
        except re.error:
            compiled.append((label, re.compile(re.escape(pattern), re.IGNORECASE)))
    return compiled


def scan_text(text: str, patterns: list[tuple[str, re.Pattern]]) -> list[tuple[int, str, str]]:
    """(line number, label, matched text) for every hit, in line order."""
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        seen = set()
        for label, rx in patterns:
            for m in rx.finditer(line):
                if m.group(0).casefold() in PLACEHOLDERS:
                    continue
                key = (m.group(0).casefold(), label)
                if key not in seen:
                    seen.add(key)
                    hits.append((n, label, m.group(0)))
    return hits


# Capitalised in any document, so never worth reviewing.
CALENDAR = set(
    "january february march april may june july august september october november december "
    "jan feb mar apr jun jul aug sep sept oct nov dec monday tuesday wednesday thursday friday "
    "saturday sunday mon tue tues wed thu thur thurs fri sat sun".split()
)
# Words the schemas, statuses and export placeholders use, so they survive into every
# sample. Kept by hand, and never a word that could be somebody's name: hiding one of
# those would defeat the list.
VOCAB = set(
    "ai api app available archive client closed colleague commitment commitments completed corrections "
    "customer deferred development done dossier dropped english executive feature first flagged growth "
    "hit lesson link links list log manager moot next notes open organisation parked partner person product project "
    "prototype queued resources segment shared slack snapshot source squad status strategy strengths "
    "superseded team topics tool vendor weekly withheld".split()
)
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9'’-]*[A-Za-z0-9]")


def _words(text: str) -> list[str]:
    text = re.sub(r"https?://\S+", " ", text)
    return [re.sub(r"['’]s$", "", w) for w in _WORD_RE.findall(text)]


_MID_RE = re.compile(r"(?<=[a-z0-9,)] )[A-Z][A-Za-z0-9'’-]*")


def surviving_names(source: str, sample: str) -> tuple[list[str], list[str]]:
    """Name-like words present in both texts, as (likely, possible).

    `likely`: capitalised mid-sentence in the source, where only a name would be,
    and either never written there in lower case or capitalised mid-sentence at
    least three times. The second half matters for names that are also ordinary
    words (a team called Rockets, a colleague called Will). Two-letter names count.
    `possible`: only ever opens a line, cell or sentence, and never appears in
    lower case. Calendar words, the schema's section names and VOCAB are dropped.
    Heuristic by design: it over-reports so that a person can look."""
    src = _words(source)
    lower = {w for w in src if w[0].islower()}
    mids: dict[str, int] = {}
    for w in _MID_RE.findall(re.sub(r"https?://\S+", " ", source)):
        w = re.sub(r"['’]s$", "", w)
        mids[w] = mids.get(w, 0) + 1
    mid = {w for w, n in mids.items() if len(w) > 1 and (w.lower() not in lower or n >= 3)}
    opener = {w for w in src if w[0].isupper() and len(w) > 2 and w.lower() not in lower} - mid
    headings = {w for line in sample.splitlines() if line.startswith("#") for w in _words(line)}
    source_headings = {w for line in source.splitlines() if line.startswith("## ") for w in _words(line)}
    skip = lambda w: (
        w.lower() in CALENDAR
        or w.lower() in VOCAB
        or re.fullmatch(r"[QH][1-4]", w)
        or (w in headings and w in source_headings)
    )
    in_sample = set(_words(sample))
    likely = sorted(w for w in mid & in_sample if not skip(w))
    possible = sorted(w for w in opener & in_sample if not skip(w))
    return likely, possible


def own_terms(config_path: str) -> list[tuple[str, str]]:
    """The user's own name, handle and Slack ID from config.local.md."""
    if not os.path.exists(config_path):
        return []
    out = []
    for label in ("Name", "Slack handle", "Slack user ID"):
        m = re.search(rf"{label}\**\s*:\s*\**\s*([^\s<]+)", _read(config_path))
        if m and len(m.group(1)) > 2:
            out.append((f"your {label.lower()}", rf"(?<!\w){re.escape(m.group(1))}(?!\w)"))
    return out


def _files(paths: list[str]) -> list[str]:
    out = []
    for p in paths:
        if os.path.isdir(p):
            for dirpath, _, names in os.walk(p):
                out.extend(os.path.join(dirpath, n) for n in sorted(names) if not n.startswith("."))
        elif os.path.isfile(p):
            out.append(p)
        else:
            sys.exit(f"Not found: {p}")
    return out


def _git(*args: str) -> str:
    try:
        done = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)
    except OSError:
        return ""
    return done.stdout if done.returncode == 0 else ""


def tracked_files() -> list[str]:
    """Everything git would publish: tracked files, plus new ones it doesn't ignore."""
    names = _git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
    return [p for p in (os.path.join(ROOT, n) for n in names if n) if os.path.isfile(p)]


def license_changed() -> bool:
    """Whether LICENSE differs from origin/main, or from the last commit if there's no origin/main."""
    base = "origin/main" if _git("rev-parse", "--verify", "--quiet", "origin/main^{commit}") else "HEAD"
    # A new file that hasn't been added yet doesn't show in a diff.
    new = _git("ls-files", "--others", "--exclude-standard", "--", "LICENSE")
    return bool(new or _git("diff", "--name-only", base, "--", "LICENSE"))


def has_people(root: str) -> bool:
    return bool(roster_terms(os.path.join(root, "people")))


def private_root() -> str:
    """Where the private files are: here, or the main checkout when this is a worktree."""
    if has_people(ROOT):
        return ROOT
    common = _git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    main_checkout = os.path.dirname(common) if common else ""
    return main_checkout if main_checkout and has_people(main_checkout) else ROOT


def show(label: str, match: str) -> str:
    return match[:4] + "… (masked)" if label in SECRET_LABELS else match


_LINK_RE = re.compile(r"https?://[A-Za-z0-9][^\s)>\]\"'`<]+")


def outside_links(text: str) -> set[str]:
    found = (m.group(0).rstrip(".,;:") for m in _LINK_RE.finditer(text))
    return {u for u in found if not re.match(r"https?://(?:localhost|127\.0\.0\.1|(?:[\w-]+\.)*example\.(?:com|org))\b", u)}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="leak_check.py", description="Flag names, identifiers and secrets before anything leaves this machine."
    )
    parser.add_argument("paths", nargs="*", help="files or folders to scan")
    parser.add_argument("--tracked", action="store_true", help="scan everything git would publish from this checkout")
    parser.add_argument("--source", help="the original a sample was made from; lists names that survived")
    parser.add_argument("--terms", help="file of extra terms, one regex fragment per line")
    parser.add_argument("--no-roster", action="store_true", help="skip names from people/ and config.local.md")
    args = parser.parse_args(argv)
    if bool(args.paths) == args.tracked:
        parser.error("give files or folders to scan, or --tracked")

    private = private_root()
    names = [] if args.no_roster else roster_terms(os.path.join(private, "people"))
    scanlist = list_terms(os.path.join(private, ".promotion-scanlist.local.md"), "scanlist")
    terms = [*GENERIC, *names, *scanlist, *list_terms(args.terms, "extra term")]
    if not args.no_roster:
        terms += own_terms(os.path.join(private, "config.local.md"))
    patterns = compile_terms(terms)

    files = tracked_files() if args.tracked else _files(args.paths)
    named = {os.path.abspath(p) for p in args.paths}
    skipped = [f for f in files if os.path.basename(f) == "LICENSE" and os.path.abspath(f) not in named]
    if args.tracked and license_changed():
        skipped = []
    files = [f for f in files if f not in skipped]
    if not files:
        parser.error("found no files to scan")
    total = 0
    for path in files:
        text = _read(path)
        where = os.path.relpath(path, ROOT)
        path = where if args.tracked else path
        for _, label, match in scan_text(where.replace(os.sep, " / ").replace("-", " ").replace("_", " "), patterns):
            print(f"{path}: in the file or folder name: {label}: {show(label, match)}")
            total += 1
        for n, label, match in scan_text(text, patterns):
            print(f"{path}:{n}: {label}: {show(label, match)}")
            total += 1
    if args.source:
        likely, possible = surviving_names(
            "\n".join(_read(f) for f in _files([args.source])), "\n".join(_read(f) for f in files)
        )
        if likely:
            print(f"Review: {len(likely)} likely name(s) carried over from the source:")
            print("  " + ", ".join(likely))
        if possible:
            print(f"Also: {len(possible)} word(s) that only ever open a line or sentence there:")
            print("  " + ", ".join(possible))
        if not likely and not possible:
            print("Review: no capitalised words carried over from the source.")
    if args.tracked:
        links = sorted(set().union(*(outside_links(_read(f)) for f in files)))
        if links:
            print(f"Review: {len(links)} outside link(s). Each should be public:")
            print("\n".join("  " + u for u in links))

    print(f"\nScanned {len(files)} file(s).", end=" ")
    if skipped:
        print("Skipped LICENSE (unchanged)." if args.tracked else "Skipped LICENSE.", end=" ")
    if private != ROOT:
        print(f"Names came from {private}.", end=" ")
    print()
    if not args.no_roster and not names:
        print("WARNING: found no people files, so names were NOT checked. Maintainers: run this where your people/ folder is.")
    if args.tracked and not scanlist:
        print("WARNING: no .promotion-scanlist.local.md, so organisation and product names were NOT checked.")
    if total:
        print(f"{total} possible leak(s). Fix them, then run again.")
        return 1
    print("Clean: nothing matched what was checked. Read it yourself before sharing.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
