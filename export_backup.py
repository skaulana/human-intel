#!/usr/bin/env python3
"""
Export local instance state to a zip, for machine migration.

human-intel is a template repo: the code, schemas, skills and the worked
example are tracked in git, but your real instance data (person dossiers, raw
inputs, personal notes, local config) is gitignored and never committed. This
script zips up exactly that local-only data so you can carry it to a new machine
and restore it after cloning the template. See restore_backup.py for the other
half.

The backup set is "everything git ignores, minus OS cruft" — git computes it for
us, so it stays in sync with .gitignore automatically. Tracked files come back
from `git clone` and are never included.

Usage:
    python3 export_backup.py                      # -> ../human-intel-backup-YYYY-MM-DD.zip
    python3 export_backup.py /path/to/out.zip     # custom destination
    python3 export_backup.py --force              # overwrite an existing zip

The zip stores each file at its repo-relative path plus a MANIFEST.json sentinel
recording the template version (git commit) the backup was taken against, a
timestamp, and a per-file sha256.

On success it also stamps today's date into the `Last backup:` field of
config.local.md (if that file exists), so daily-tend's backup reminder counts
from the real date rather than a hand-edited one. The stamp lands before the zip
is written, so the backup itself carries the correct date; a failed export puts
the original config back. A field set to `disabled` is left alone.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime

# Format version of the backup itself (MANIFEST schema), independent of the
# template version. Bump if the manifest layout changes incompatibly.
TOOL_VERSION = 1

# Gitignored but worthless to migrate — OS junk and editor scratch files.
CRUFT_NAMES = {".DS_Store", "Thumbs.db"}
CRUFT_SUFFIXES = (".swp", "~")
# Gitignored, machine-specific and regenerable — rebuild on the new machine instead.
CRUFT_DIRS = {".venv", "__pycache__"}


def _git(root: str, *args: str) -> str:
    """Run a git command in `root` and return stripped stdout."""
    out = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True
    )
    if out.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed:\n{out.stderr.strip()}")
    return out.stdout.strip()


def _repo_root() -> str:
    """Locate the repo root from this script's directory, or bail."""
    here = os.path.dirname(os.path.abspath(__file__))
    out = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=here, capture_output=True, text=True,
    )
    if out.returncode != 0:
        sys.exit("Not inside a git repository — cannot determine what to back up.")
    return out.stdout.strip()


def _is_cruft(rel_path: str) -> bool:
    # Checks every segment, including the last, so a symlinked `.venv` (which git
    # lists as a file, e.g. in a worktree that links the main checkout's venv) is
    # skipped like a real one.
    if CRUFT_DIRS.intersection(rel_path.split("/")):
        return True
    name = os.path.basename(rel_path)
    if name in CRUFT_NAMES:
        return True
    return any(name.endswith(s) for s in CRUFT_SUFFIXES)


def _ignored_files(root: str) -> list[str]:
    """Repo-relative paths of all gitignored files, minus cruft and stray zips."""
    raw = _git(root, "ls-files", "--others", "--ignored", "--exclude-standard", "-z")
    files = [p for p in raw.split("\0") if p]
    keep = []
    for rel in files:
        if _is_cruft(rel):
            continue
        # Never re-capture a previous backup sitting at the repo root.
        if os.path.dirname(rel) == "" and rel.endswith(".zip"):
            continue
        keep.append(rel)
    return sorted(keep)


def _uncommitted_template_work(root: str) -> list[str]:
    """Untracked-but-NOT-ignored files: uncommitted template work, not instance data."""
    raw = _git(root, "ls-files", "--others", "--exclude-standard", "-z")
    return sorted(p for p in raw.split("\0") if p)


_LAST_BACKUP_RE = re.compile(
    # `- **Last backup:** 2026-07-21 - note`, `**Last backup**: never`, ...
    r"^(?P<lead>[^\n]*?Last backup\**\s*:\s*\**[ \t]*)(?P<value>[^\s]*)",
    re.IGNORECASE | re.MULTILINE,
)


def stamp_last_backup(text: str, date: str) -> str:
    """Return config text with the `Last backup:` field set to `date`.

    Rewrites only the value on that one line and leaves every other byte alone.
    A value of `disabled` is kept (the user backs up some other way). With no
    such field, appends a `- **Last backup:** <date>` line. Tolerates the
    markdown bold the config file uses (`**Last backup:**`).
    """
    m = _LAST_BACKUP_RE.search(text)
    if m:
        if m.group("value").strip("*").lower() == "disabled":
            return text
        return text[: m.start("value")] + date + text[m.end("value") :]
    sep = "" if text.endswith("\n") or not text else "\n"
    return f"{text}{sep}- **Last backup:** {date}\n"


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _human_size(n: int) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def main() -> None:
    args = [a for a in sys.argv[1:]]
    force = "--force" in args
    positional = [a for a in args if not a.startswith("--")]
    if len(positional) > 1:
        sys.exit("Usage: export_backup.py [output.zip] [--force]")

    root = _repo_root()
    files = _ignored_files(root)
    if not files:
        sys.exit("Nothing to back up — no gitignored instance files found.")

    today = datetime.now().strftime("%Y-%m-%d")
    default_out = os.path.join(
        os.path.dirname(root), f"human-intel-backup-{today}.zip"
    )
    out_path = os.path.abspath(positional[0]) if positional else default_out

    if os.path.exists(out_path) and not force:
        sys.exit(f"Refusing to overwrite existing file: {out_path}\nPass --force to replace it.")

    # Stamp config.local.md first so the zip carries the new date; put the
    # original bytes back if anything below fails.
    cfg_path = os.path.join(root, "config.local.md")
    cfg_original = None
    if os.path.exists(cfg_path):
        with open(cfg_path, encoding="utf-8") as f:
            cfg_original = f.read()
        stamped = stamp_last_backup(cfg_original, today)
        if stamped != cfg_original:
            with open(cfg_path, "w", encoding="utf-8") as f:
                f.write(stamped)
    out_existed = os.path.exists(out_path)
    try:
        _write_backup(root, files, out_path)
    except BaseException:
        if cfg_original is not None:
            with open(cfg_path, "w", encoding="utf-8") as f:
                f.write(cfg_original)
        if not out_existed and os.path.exists(out_path):
            os.remove(out_path)  # a half-written zip; never touch a pre-existing one
        raise
    if cfg_original is not None and stamp_last_backup(cfg_original, today) != cfg_original:
        print(f"Stamped Last backup: {today} in config.local.md")

    stray = _uncommitted_template_work(root)
    if stray:
        print("\n⚠  Uncommitted template work is NOT in this backup (it belongs in git):")
        for rel in stray:
            print(f"     {rel}")
        print("   Commit and push these before migrating, or they will be lost.")


def _write_backup(root: str, files: list[str], out_path: str) -> None:
    manifest_files = []
    total = 0
    for rel in files:
        abs_path = os.path.join(root, rel)
        size = os.path.getsize(abs_path)
        total += size
        manifest_files.append(
            {"path": rel, "size": size, "sha256": _sha256(abs_path)}
        )

    manifest = {
        "tool_version": TOOL_VERSION,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "template_commit": _git(root, "rev-parse", "HEAD"),
        "template_branch": _git(root, "rev-parse", "--abbrev-ref", "HEAD"),
        "template_dirty": bool(_git(root, "status", "--porcelain")),
        "files": manifest_files,
    }

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("MANIFEST.json", json.dumps(manifest, indent=2))
        for rel in files:
            zf.write(os.path.join(root, rel), arcname=rel)

    print(f"Backed up {len(files)} file(s), {_human_size(total)} -> {out_path}")
    print(f"Template commit: {manifest['template_commit'][:12]} ({manifest['template_branch']})")
    if manifest["template_dirty"]:
        print("Note: template had uncommitted tracked changes when backed up.")


if __name__ == "__main__":
    main()
