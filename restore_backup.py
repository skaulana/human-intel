#!/usr/bin/env python3
"""
Restore local instance state from a backup zip, after cloning the template.

This is the other half of export_backup.py. On a new machine you:

    git clone <repo>
    cd <repo>
    python3 restore_backup.py /path/to/human-intel-backup-YYYY-MM-DD.zip

and your person dossiers, raw inputs, personal notes and local config land back
exactly where they were. The tracked template files are already present from the
clone; this only writes the gitignored instance files the backup captured.

Safeguards:
  * Refuses to run unless the current directory is a human-intel repo.
  * Refuses zip members with absolute or escaping (..) paths (zip-slip).
  * Refuses to overwrite existing files unless --force.
  * Warns (but proceeds) if the backup was taken against a different template
    commit than the one you just cloned.
  * Says how old the backup is, so a gap between the backup and the old
    machine's last use is visible now rather than discovered later.

Usage:
    python3 restore_backup.py backup.zip            # restore, abort on conflicts
    python3 restore_backup.py backup.zip --dry-run  # show what would happen
    python3 restore_backup.py backup.zip --force    # overwrite existing files
"""

import hashlib
import json
import os
import subprocess
import sys
import zipfile
from datetime import datetime

MANIFEST_NAME = "MANIFEST.json"


def _git(root: str, *args: str) -> str | None:
    out = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True
    )
    return out.stdout.strip() if out.returncode == 0 else None


def _target_root() -> str:
    """Repo root of the current directory, validated as a human-intel repo."""
    root = _git(os.getcwd(), "rev-parse", "--show-toplevel")
    if root is None:
        sys.exit("Not inside a git repository — run this from your cloned human-intel repo.")
    markers = ("serve_dossier.py", "CLAUDE.md")
    if not all(os.path.exists(os.path.join(root, m)) for m in markers):
        sys.exit(
            f"{root} does not look like a human-intel repo "
            f"(missing {' or '.join(markers)}). Aborting."
        )
    return root


def _safe_member(name: str, root: str) -> str:
    """Resolve a zip member to an absolute path inside root, or bail (zip-slip)."""
    if os.path.isabs(name) or name.startswith("/"):
        sys.exit(f"Unsafe absolute path in backup: {name}")
    dest = os.path.normpath(os.path.join(root, name))
    if dest != root and not dest.startswith(root + os.sep):
        sys.exit(f"Unsafe path escapes repo root: {name}")
    return dest


def backup_age_note(created_at: str, now: datetime | None = None) -> str:
    """One line on how old a backup is, from MANIFEST `created_at` (ISO).

    Over 14 days old adds a warning: anything changed on the old machine after
    that date is not in the backup. Unparseable input gives a neutral line.
    """
    try:
        taken = datetime.fromisoformat(created_at)
    except (TypeError, ValueError):
        return "Backup date unknown (no created_at in MANIFEST.json)."
    now = now or datetime.now()
    days = (now.date() - taken.date()).days
    when = "today" if days == 0 else ("1 day ago" if days == 1 else f"{days} days ago")
    line = f"Backup taken {taken.date().isoformat()} ({when})."
    if days > 14:
        line += (
            "\n⚠  Anything changed on the old machine after that date is not in this "
            "backup. Check its trackers before relying on this restore."
        )
    return line


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    args = sys.argv[1:]
    force = "--force" in args
    dry_run = "--dry-run" in args
    positional = [a for a in args if not a.startswith("--")]
    if len(positional) != 1:
        sys.exit("Usage: restore_backup.py <backup.zip> [--dry-run] [--force]")

    zip_path = positional[0]
    if not os.path.isfile(zip_path):
        sys.exit(f"Backup file not found: {zip_path}")

    root = _target_root()

    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        if MANIFEST_NAME not in names:
            sys.exit(f"{zip_path} has no {MANIFEST_NAME} — not a human-intel backup.")
        try:
            manifest = json.loads(zf.read(MANIFEST_NAME))
        except (json.JSONDecodeError, KeyError):
            sys.exit(f"{MANIFEST_NAME} is malformed — refusing to restore.")

        members = [n for n in names if n != MANIFEST_NAME and not n.endswith("/")]
        # Validate every path up front; abort before writing anything.
        for n in members:
            _safe_member(n, root)

        print(backup_age_note(manifest.get("created_at", "")) + "\n")

        # Drift check — warn but proceed.
        backup_commit = manifest.get("template_commit", "?")
        current_commit = _git(root, "rev-parse", "HEAD") or "?"
        if backup_commit != current_commit:
            print("⚠  Template version drift:")
            print(f"     backup taken against: {backup_commit[:12]}")
            print(f"     this clone is at:     {current_commit[:12]}")
            print("   Schema may have changed since the backup. Proceeding anyway.\n")

        # Clobber check.
        conflicts = []
        identical = []
        for n in members:
            dest = _safe_member(n, root)
            if os.path.exists(dest):
                if _sha256_bytes(zf.read(n)) == _sha256_bytes(open(dest, "rb").read()):
                    identical.append(n)
                else:
                    conflicts.append(n)

        if conflicts and not force:
            print("Refusing to overwrite existing files (content differs):")
            for n in conflicts:
                print(f"     {n}")
            if identical:
                print(f"({len(identical)} other file(s) already identical, would be skipped.)")
            sys.exit("\nRe-run with --force to overwrite, or restore into a clean clone.")

        # Extract.
        written = skipped = 0
        for n in members:
            dest = _safe_member(n, root)
            if n in identical:
                skipped += 1
                continue
            if dry_run:
                action = "overwrite" if n in conflicts else "create"
                print(f"  would {action}: {n}")
                written += 1
                continue
            os.makedirs(os.path.dirname(dest) or root, exist_ok=True)
            with open(dest, "wb") as out:
                out.write(zf.read(n))
            written += 1

    verb = "Would restore" if dry_run else "Restored"
    print(f"\n{verb} {written} file(s); {skipped} already identical (skipped).")
    if conflicts and force and not dry_run:
        print(f"Overwrote {len(conflicts)} conflicting file(s) (--force).")


if __name__ == "__main__":
    main()
