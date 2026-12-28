#!/usr/bin/env python3
"""
Dossier viewer for the Claude Code preview tab.

Usage:
    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    .venv/bin/python serve_dossier.py          # default port 3000
    .venv/bin/python serve_dossier.py 4000     # custom port

Tabs per person:
    Hit list  (hit-list.md): open commitments, queued 1:1 topics — tactical view
    Dossier   (dossier.md):  who they are, arc, strengths, growth edges — strategic view
    Log       (log/*.md):    episodic entries, newest first

Edit icons (✏):
    Each tab carries a top-right pencil that opens its backing .md; every log
    entry carries its own pencil opening that entry's file. They call
    GET /_open?file=<abs-path>, which runs macOS `open <file>` on the server
    process to open the file in the system default editor. Opens are restricted
    to files under people/ or inputs/, plus the specific repo-root developer files
    surfaced on /_devtools (see _safe_open_path / DEVTOOL_OPENABLE).

Inputs bubble (bottom-right 📥):
    A floating action on each person page — opens the shared inputs/ drop-zone in Finder.

Developer shortcuts (index bubble 🛠️ → /_devtools):
    On the index only, a second bubble appears when this is an upstream-contributor
    instance (config.local.md sets Upstream contributor: yes) or a TODO.local.md is
    present. It opens /_devtools: /open links to the local dev files (the
    latest quick-scrub-hitlist diff log, the promotion scanlist — greyed when absent) and
    inline, editable renders of the upstream (TODO.md) and local (TODO.local.md)
    TODO lists. Upstream TODOs render only on an upstream-contributor instance.

Display name:
    The index and each person page show the name from the dossier H1 (stripping a
    trailing "- Dossier"), not the folder slug — so a slug can carry a
    disambiguating suffix (e.g. alex-r, alex-c) for a unique route while the
    page still shows a clean "Alex Rivera" / "Alex Chen". Falls back to the
    title-cased slug when there's no dossier or H1. See _display_name().

Roster dashboard (index):
    Beside each name sits the same `mine : theirs` pill of open commitments as on
    the person page's Hit list tab. Under it, one read-only line: topics queued
    for the next 1:1, days since the last log entry, days since the last full
    review (or "never reviewed" for a seed-only dossier), and any upcoming or
    active leave from the hit list's `Leave & cover` table. Review and log ages
    are highlighted at the thresholds daily-tend uses (90 days, 3 weeks). With no
    people yet, the index shows a first-run card pointing at bootstrap-person and
    the worked example instead. See _person_summary().

Archive tab:
    When people/<slug>/hit-list-archive.md exists (written by deep-refresh-dossier
    when it archives old Completed rows), the person page gets a fourth tab that
    renders it, one collapsible per archive batch, with the row count as a badge.

Avatars:
    An optional square image at people/<slug>/avatar.<png|jpg|jpeg|webp|gif> is
    rendered as a circle (clipped at render time) beside the name on the index
    and the H1 on the person page, served read-only at /<slug>/avatar. With no
    file, a coloured circle with the person's initial is drawn. See _avatar_html().
"""

import glob
import hashlib
import os
import re
import subprocess
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

try:
    import markdown
except ImportError:
    sys.exit(
        "Missing `markdown`. Set up the repo-local venv, then run the server with it:\n"
        "  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt\n"
        "  .venv/bin/python serve_dossier.py"
    )

ROOT = os.path.dirname(os.path.abspath(__file__))
PEOPLE = os.path.join(ROOT, "people")

# Repo-root files surfaced (and made editable) on the /_devtools page. These are
# the only paths outside people/ and inputs/ that /_open will act on, plus the
# dated quick-scrub logs matched by _SCRUB_LOG_RE.
DEVTOOL_OPENABLE = (
    ".promotion-scanlist.local.md",       # promote-upstream leak-scan term list
    "TODO.md",                         # tracked template roadmap ("upstream TODOs")
    "TODO.local.md",                   # local personal backlog ("local TODOs")
)

# quick-scrub-hitlist writes one diff log per run date at the repo root.
_SCRUB_LOG_RE = re.compile(r"\.temp-\d{8}-quick-scrub\.local\.md")

STYLE = """
<style>
  * { box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, sans-serif;
    max-width: 860px; margin: 40px auto; padding: 0 24px;
    background: #111; color: #ddd; line-height: 1.6;
  }
  h1 { color: #fff; margin-bottom: 4px; }
  h2 { color: #eee; margin-top: 2em; }
  h3 { color: #ccc; }
  a  { color: #7eb8f7; text-decoration: none; }
  a:hover { text-decoration: underline; }
  hr { border: none; border-top: 1px solid #222; margin: 2em 0; }
  blockquote {
    border-left: 3px solid #444; margin: 0; padding: 4px 16px; color: #999;
  }
  code {
    background: #1e1e1e; padding: 2px 6px; border-radius: 4px;
    font-size: 0.88em; color: #d19a66;
  }
  pre { background: #1e1e1e; padding: 14px; border-radius: 6px; overflow-x: auto; }
  pre code { padding: 0; color: inherit; }
  table { border-collapse: collapse; width: 100%; margin: 0; }
  th, td { border: 1px solid #333; padding: 7px 12px; text-align: left; vertical-align: top; }
  th { background: #1a1a1a; color: #ccc; }
  /* Per-table horizontal scroll: needed inside containers with clipped overflow */
  .table-scroll {
    overflow-x: auto;
    max-width: 100%;
    margin: 1em 0;
  }
  .nav { margin-bottom: 28px; font-size: 0.9em; color: #666; }
  .people-list { list-style: none; padding: 0; }
  .people-list li { margin: 10px 0; }
  .people-list a { font-size: 1.1em; display: inline-flex; align-items: center; gap: 11px; }
  /* Underline the name only: on the link itself it also strikes the avatar initial. */
  .people-list a:hover { text-decoration: none; }
  .people-list a:hover .person-name { text-decoration: underline; }

  /* Avatars — always circular. A square source image is clipped at render time,
     so a plain square drop-in is all that's needed. With no image file, a
     coloured circle bearing the person's initial is drawn instead. */
  .avatar {
    border-radius: 50%;
    object-fit: cover;
    flex: 0 0 auto;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    vertical-align: middle;
    background: #222;
    overflow: hidden;
  }
  .avatar-fallback { color: #fff; font-weight: 600; line-height: 1; }
  .avatar-sm { width: 28px; height: 28px; font-size: 0.8em; }
  .avatar-lg { width: 52px; height: 52px; font-size: 1.35em; }

  /* Person page: avatar sits on the H1's line. */
  .person-header { display: flex; align-items: center; gap: 14px; margin-bottom: 4px; }
  .person-header h1 { margin: 0; }

  /* Tab strip */
  .tab-strip {
    display: flex;
    border-bottom: 1px solid #2a2a2a;
    margin: 0 0 28px;
    position: sticky;
    top: 0;
    z-index: 10;
    background: #111;
  }
  .tab {
    background: none;
    border: none;
    border-bottom: 2px solid transparent;
    color: #666;
    cursor: pointer;
    font-size: 0.9em;
    letter-spacing: 0.02em;
    margin-bottom: -1px;
    padding: 8px 20px 9px;
    transition: color 0.12s, border-color 0.12s;
  }
  .tab:hover { color: #bbb; }
  .tab.active { color: #7eb8f7; border-bottom-color: #7eb8f7; }

  /* Tab content */
  .tab-content { display: none; }
  .tab-content.active { display: block; }

  /* Badge in tabs */
  .badge {
    background: #222;
    border-radius: 10px;
    color: #888;
    font-size: 0.8em;
    margin-left: 5px;
    padding: 1px 7px;
  }
  .tab.active .badge { background: #1a2c44; color: #7eb8f7; }

  /* Expand/collapse-all + edit controls (top-right of each tab) */
  .toggle-controls {
    font-size: 0.85em;
    margin-bottom: 4px;
    text-align: right;
  }
  /* Hit list / dossier: float the controls so they sit on the title's line
     instead of consuming a line of their own. The intro heading flows up beside. */
  .toggle-controls.floating {
    float: right;
    margin: 0.55em 0 0 16px;
  }
  .toggle-controls a { color: #888; margin-left: 16px; }
  .toggle-controls a:hover { color: #7eb8f7; }

  /* Inline edit icon (per tab + per log entry). The ✏️ glyph is an emoji, so
     desaturate it via filter (color has no effect); restore full colour on hover. */
  .edit-icon {
    text-decoration: none;
    opacity: 0.5;
    filter: grayscale(1);
    transition: opacity 0.12s, filter 0.12s;
  }
  .edit-icon:hover { opacity: 1; filter: none; text-decoration: none; }

  /* Collapsible blocks (log entries, hit list sections, ...) */
  .collapsible {
    position: relative;
    border-bottom: 1px solid #1c1c1c;
  }
  /* Per-entry edit icon, pinned top-right of the collapsible header row */
  .collapsible-edit {
    position: absolute;
    top: 15px;
    right: 2px;
    font-size: 0.95em;
  }
  .collapsible:last-child { border-bottom: none; }
  .collapsible-toggle {
    background: none;
    border: none;
    color: #ddd;
    cursor: pointer;
    display: flex;
    align-items: center;
    font-family: inherit;
    font-size: 1.05em;
    font-weight: 600;
    gap: 10px;
    padding: 14px 28px 14px 0;
    text-align: left;
    width: 100%;
  }
  .collapsible-toggle:hover { color: #7eb8f7; }
  .collapsible-arrow {
    color: #666;
    display: inline-block;
    font-size: 0.9em;
    transition: transform 0.15s;
  }
  .collapsible-toggle[aria-expanded="true"] .collapsible-arrow {
    transform: rotate(90deg);
    color: #7eb8f7;
  }
  .collapsible-body {
    max-height: 0;
    overflow: hidden;
    transition: max-height 0.25s ease-out;
    padding-left: 22px;
  }
  .collapsible-toggle[aria-expanded="true"] + .collapsible-body {
    max-height: 20000px;
    padding-bottom: 16px;
  }
  /* First child inside the body shouldn't get default top margin */
  .collapsible-body > :first-child { margin-top: 0; }

  /* Accent colour for expanded sub-content only. Scoped to .collapsible-body so
     the collapsed view (toggle buttons) stays a uniform colour. A single warm
     amber accent on table headers and bold/emphasis; headings keep their defaults.
     Matches the inline-code amber (#d19a66) so the two accents read as one. */
  .collapsible-body th,
  .collapsible-body strong { color: #d19a66; }

  /* Floating action bubbles (edit / inputs) */
  .fab {
    position: fixed;
    bottom: 28px;
    width: 44px;
    height: 44px;
    background: #7eb8f7;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
    line-height: 1;
    color: #111;
    text-decoration: none;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.5);
    opacity: 0.5;
    transition: opacity 0.15s;
  }
  .fab:hover { opacity: 1; text-decoration: none; }
  .fab-inputs { right: 28px; }
  .fab-devtools { right: 28px; }

  /* Developer shortcuts (/_devtools) */
  .devtools-intro { color: #888; font-size: 0.9em; margin-top: 0; }
  .devtools-links { list-style: none; padding-left: 0; }
  .devtools-links li { margin: 10px 0; }
  .devtool-disabled { opacity: 0.4; }
  .devtool-note { color: #666; font-size: 0.85em; }
  /* Task-list checkboxes — non-interactive (disabled), rendered in the TODO views */
  li.task { list-style: none; margin-left: -1.1em; }
  li.task input[type="checkbox"] { margin-right: 8px; vertical-align: middle; accent-color: #7eb8f7; }
  /* A ticked (checked) item is struck through and greyed across its whole line,
     incl. inline bold/code (the repo authors sub-bullets as siblings, not
     children, so the strike stays on the item's own line). */
  li.task.done, li.task.done strong, li.task.done code { color: #777; }
  li.task.done { text-decoration: line-through; }

  /* Roster dashboard (index) */
  .people-list li.person-row {
    margin: 0; padding: 12px 0; border-bottom: 1px solid #1c1c1c;
  }
  .person-line { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .person-line .badge { margin-left: 0; }
  .person-meta {
    color: #777; font-size: 0.82em; margin: 4px 0 0 39px; line-height: 1.5;
  }
  .person-meta > span { white-space: nowrap; }
  .person-meta .sep { color: #444; margin: 0 6px; }
  .person-meta .warn { color: #d19a66; }
  .person-meta .leave { color: #9fc79f; }
  .variant {
    border: 1px solid #333; border-radius: 10px; color: #999;
    font-size: 0.72em; padding: 0 8px; letter-spacing: 0.02em;
  }
  .person-header .variant { font-size: 0.8em; }
  .first-run {
    border: 1px dashed #333; border-radius: 8px; padding: 18px 22px; color: #aaa;
  }
  .first-run h2 { margin-top: 0; font-size: 1.15em; }
  .first-run ol { padding-left: 20px; }
  @media (max-width: 560px) {
    body { margin: 20px auto; padding: 0 16px; }
    .person-meta { margin-left: 0; }
    .tab { padding: 8px 12px 9px; }
  }
</style>
<script>
  function switchTab(name) {
    document.querySelectorAll('.tab').forEach(function(t) {
      t.classList.toggle('active', t.dataset.tab === name);
    });
    document.querySelectorAll('.tab-content').forEach(function(c) {
      c.classList.toggle('active', c.id === name);
    });
  }
  function toggleCollapsible(btn) {
    var expanded = btn.getAttribute('aria-expanded') === 'true';
    btn.setAttribute('aria-expanded', !expanded);
    syncToggleAllLabel(btn.closest('.tab-content'));
  }
  function toggleAllInTab(tabId) {
    var container = document.getElementById(tabId);
    if (!container) return;
    var toggles = container.querySelectorAll('.collapsible-toggle');
    if (toggles.length === 0) return;
    var anyCollapsed = Array.prototype.some.call(toggles, function(t) {
      return t.getAttribute('aria-expanded') === 'false';
    });
    Array.prototype.forEach.call(toggles, function(t) {
      t.setAttribute('aria-expanded', anyCollapsed ? 'true' : 'false');
    });
    syncToggleAllLabel(container);
  }
  function syncToggleAllLabel(container) {
    if (!container) return;
    var link = container.querySelector('.toggle-all');
    if (!link) return;
    var toggles = container.querySelectorAll('.collapsible-toggle');
    var anyCollapsed = Array.prototype.some.call(toggles, function(t) {
      return t.getAttribute('aria-expanded') === 'false';
    });
    link.textContent = anyCollapsed ? 'Expand all' : 'Collapse all';
  }
  // Auto-expand a collapsed block when browser find-in-page lands on a match
  // inside its hidden body. Cmd-F selects the matched text, which fires selectionchange.
  document.addEventListener('selectionchange', function() {
    var sel = window.getSelection();
    if (!sel || sel.rangeCount === 0 || sel.isCollapsed) return;
    var node = sel.anchorNode;
    if (!node) return;
    if (node.nodeType !== 1) node = node.parentElement;
    while (node && !(node.classList && node.classList.contains('collapsible'))) {
      node = node.parentElement;
    }
    if (!node) return;
    var btn = node.querySelector('.collapsible-toggle');
    if (btn && btn.getAttribute('aria-expanded') === 'false') {
      btn.setAttribute('aria-expanded', 'true');
      syncToggleAllLabel(node.closest('.tab-content'));
    }
  });
</script>
"""

MD_EXTS = ["tables", "fenced_code", "toc", "nl2br"]

_ATX_HEADING = re.compile(r"^\s{0,3}#{1,6}(?:\s|$)")
_TABLE_ROW = re.compile(r"^\s*\|")


def _normalize_md(text: str) -> str:
    """Insert a blank line before a heading that directly abuts a preceding table
    row. python-markdown's `tables` block processor only ends a table on a blank
    line, so a heading written straight under a table's last row - a common LLM
    authoring slip, since these files are edited almost entirely by skills - is
    otherwise swallowed as a one-cell trailing row rather than rendered as a
    heading. Narrow by design: it fires only when a `|`-led table row is
    immediately followed by an ATX heading, which is never intended as table
    content, so the rewrite can't change any well-formed document.
    """
    lines = text.split("\n")
    out: list[str] = []
    for i, line in enumerate(lines):
        if i and _ATX_HEADING.match(line) and _TABLE_ROW.match(lines[i - 1]):
            out.append("")
        out.append(line)
    return "\n".join(out)


def _md(text: str) -> str:
    html = markdown.markdown(_normalize_md(text), extensions=MD_EXTS)
    # Wrap tables in a horizontal-scroll container so they remain readable
    # inside parents that must clip overflow (e.g. .collapsible-body).
    html = html.replace("<table>", '<div class="table-scroll"><table>')
    html = html.replace("</table>", "</table></div>")
    return html


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


_TASK_ITEM_RE = re.compile(r"(<li>)(\s*<p>)?\s*\[([ xX]?)\]\s*")


def _todo_checkboxes(html: str) -> str:
    """Turn a GitHub-style task marker at the start of a list item - `[ ]`, `[]`,
    `[x]`, `[X]` - into a **disabled** (non-interactive) checkbox. Scoped to the
    TODO renders on /_devtools (passed as `_render_collapsible(body_transform=)`),
    not applied to `_md` generally, so literal `[ ]` text elsewhere is untouched."""
    def repl(m):
        p = m.group(2) or ""  # preserve a loose-list <p> wrapper if present
        done = m.group(3).lower() == "x"
        checked = " checked" if done else ""
        cls = "task done" if done else "task"
        return f'<li class="{cls}">{p}<input type="checkbox" disabled{checked}> '

    return _TASK_ITEM_RE.sub(repl, html)


def _latest_scrub_log() -> str | None:
    """Filename of the newest dated quick-scrub diff log at ROOT, or None. The
    YYYYMMDD date sorts lexically, so the greatest name is the latest run."""
    return max((n for n in os.listdir(ROOT) if _SCRUB_LOG_RE.fullmatch(n)), default=None)


def _safe_open_path(file: str) -> str | None:
    """Resolve `file` to a real path the viewer is allowed to hand to `open`, or
    None. Opens are restricted to: a person's folder (`people/*/...`), the shared
    `inputs/` drop-zone, and the specific repo-root developer files surfaced on
    /_devtools (DEVTOOL_OPENABLE and the dated quick-scrub logs). Everything else under ROOT (config, local
    settings, ...) stays off-limits, so a crafted or stale `/_open?file=` request
    can't reach it."""
    if not file:
        return None
    real = os.path.realpath(file)
    if not os.path.exists(real):
        return None
    allowed = (os.path.realpath(PEOPLE), os.path.realpath(os.path.join(ROOT, "inputs")))
    for root in allowed:
        if real == root or real.startswith(root + os.sep):
            return real
    if real in {os.path.realpath(os.path.join(ROOT, n)) for n in DEVTOOL_OPENABLE}:
        return real
    if os.path.dirname(real) == os.path.realpath(ROOT) and _SCRUB_LOG_RE.fullmatch(
        os.path.basename(real)
    ):
        return real
    return None


def _upstream_contributor() -> bool:
    """True iff `config.local.md` sets `Upstream contributor: yes`. Absent file or
    field → False (the documented default, matching CLAUDE.md's flag semantics).
    Tolerant of the markdown bold (`**Upstream contributor:**`)."""
    cfg = os.path.join(ROOT, "config.local.md")
    if not os.path.exists(cfg):
        return False
    try:
        text = _read(cfg)
    except OSError:
        return False
    m = re.search(r"Upstream contributor\**\s*:\s*\**\s*(\w+)", text, re.IGNORECASE)
    return bool(m and m.group(1).lower() == "yes")


def _display_name(slug: str) -> str:
    """Human-facing name for a person folder.

    Prefer the dossier's H1 (e.g. `# Alex Rivera - Dossier` -> "Alex Rivera"),
    stripping a trailing "- Dossier" / "— Dossier" suffix if present. This keeps
    the display name clean and self-chosen even when the folder slug carries a
    disambiguating suffix for routing (e.g. `alex-r`, `alex-c`). Falls back to
    the title-cased slug when there's no dossier or no usable H1.
    """
    dossier = os.path.join(PEOPLE, slug, "dossier.md")
    if os.path.exists(dossier):
        try:
            text = _read(dossier).lstrip()
        except OSError:
            text = ""
        first = text.split("\n", 1)[0].strip()
        if first.startswith("#"):
            name = first.lstrip("#").strip()
            head, sep, tail = name.rpartition(" - ")
            if not sep:
                head, sep, tail = name.rpartition(" — ")
            if sep and tail.strip().lower() == "dossier":
                name = head.strip()
            if name:
                return name
    return slug.replace("-", " ").title()


AVATAR_EXTS = ("png", "jpg", "jpeg", "webp", "gif")
_AVATAR_MIME = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "webp": "image/webp",
    "gif": "image/gif",
}


def _avatar_file(slug: str) -> str | None:
    """Path to a person's avatar image, or None. Convention (optional):
    people/<slug>/avatar.<ext> for ext in AVATAR_EXTS. Callers fall back to a
    generated initial circle when it's absent."""
    for ext in AVATAR_EXTS:
        p = os.path.join(PEOPLE, slug, f"avatar.{ext}")
        if os.path.exists(p):
            return p
    return None


def _avatar_color(name: str) -> str:
    """Deterministic, muted circle colour from a name - stable across runs
    (md5, so it doesn't depend on PYTHONHASHSEED)."""
    hue = hashlib.md5(name.encode("utf-8")).digest()[0] * 360 // 256
    return f"hsl({hue}, 42%, 45%)"


def _avatar_html(slug: str, display: str, size: str) -> str:
    """Circular avatar for `slug`: the image if present, else a coloured circle
    with the display name's first letter. `size` is a CSS class (avatar-sm |
    avatar-lg)."""
    path = _avatar_file(slug)
    if path:
        ver = int(os.path.getmtime(path))  # cache-bust when the file is replaced
        return f'<img class="avatar {size}" src="/{slug}/avatar?v={ver}" alt="">'
    initial = (display.strip()[:1] or "?").upper()
    return (
        f'<span class="avatar avatar-fallback {size}" '
        f'style="background:{_avatar_color(display)}">{initial}</span>'
    )


def _split_log_entry(text: str) -> tuple[str, str]:
    """Return (title, body_markdown). Strips the first H1 line off the top."""
    lines = text.lstrip().split("\n", 1)
    first = lines[0].lstrip("# ").strip() if lines else ""
    rest = lines[1].lstrip("\n") if len(lines) > 1 else ""
    return first, rest


def _split_by_h2(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Split markdown into (intro_md, [(section_title, section_body_md), ...]).

    Intro is everything before the first H2. Each section runs from one H2 up to
    the next. H3 headings stay inside their parent section.
    """
    intro: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    current_title: str | None = None
    current_body: list[str] = []
    for line in text.split("\n"):
        is_h2 = line.startswith("## ") and not line.startswith("### ")
        if is_h2:
            if current_title is not None:
                sections.append((current_title, current_body))
            current_title = line[3:].strip()
            current_body = []
        else:
            (current_body if current_title is not None else intro).append(line)
    if current_title is not None:
        sections.append((current_title, current_body))
    return (
        "\n".join(intro).strip(),
        [(t, "\n".join(b).strip()) for t, b in sections],
    )


def _open_commitment_counts(text: str) -> tuple[int, int]:
    """Return open commitments as ``(i_owe_them, they_owe_me)``.

    The hit-list schema keeps live commitments in two ordered H3 tables under
    ``Open commitments``: mine first, theirs second. Use that structural order
    rather than assuming the headings use first-person labels (an instance may
    say ``Alice owes Bob``). Count table body rows rather than looking at
    status text, so documented in-flight variants such as Deferred still count;
    placeholder rows in otherwise-empty tables do not.
    """
    open_body = next(
        (body for title, body in _split_by_h2(text)[1] if title.casefold() == "open commitments"),
        "",
    )
    counts = [0, 0]
    table_index = -1
    for line in open_body.splitlines():
        if re.match(r"^###\s+", line):
            table_index += 1
            continue
        if table_index not in (0, 1) or not line.lstrip().startswith("|"):
            continue
        first_cell = line.strip().strip("|").split("|", 1)[0].strip()
        if (
            not first_cell
            or first_cell.casefold() == "commitment"
            or first_cell.startswith("_(none")
            or re.fullmatch(r":?-{3,}:?", first_cell)
        ):
            continue
        counts[table_index] += 1
    mine, theirs = counts
    return mine, theirs


# Thresholds for the roster dashboard. They mirror daily-tend's trigger vocab
# (90-day review -> recommend deep-refresh; 3 weeks without a log entry -> watch)
# so the index and the pulse never disagree.
REVIEW_STALE_DAYS = 90
LOG_QUIET_DAYS = 21

_DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")


def _parse_date(text: str):
    """First YYYY-MM-DD in `text` as a date, or None."""
    m = _DATE_RE.search(text or "")
    if not m:
        return None
    try:
        return date.fromisoformat(m.group(1))
    except ValueError:
        return None


def _header_field(text: str, label: str) -> str | None:
    """Value of a `**Label:** value` header line (bold optional), or None."""
    m = re.search(
        rf"^\s*\**{re.escape(label)}\**\s*:\s*\**\s*(.+?)\s*$",
        text,
        re.IGNORECASE | re.MULTILINE,
    )
    return m.group(1).strip() if m else None


def _dossier_meta(slug: str) -> dict:
    """The dossier header fields the dashboard keys off. Missing -> None."""
    path = os.path.join(PEOPLE, slug, "dossier.md")
    meta = {"variant": None, "review": None, "review_raw": None}
    if not os.path.exists(path):
        return meta
    try:
        text = _read(path)
    except OSError:
        return meta
    head = "\n".join(text.split("\n")[:15])  # header block only
    meta["variant"] = _header_field(head, "Variant")
    raw = _header_field(head, "Last full review")
    meta["review_raw"] = raw
    meta["review"] = _parse_date(raw or "")
    return meta


def _latest_log_date(slug: str):
    """Date of the newest `log/YYYY-MM-DD-*.md` entry, or None."""
    files = glob.glob(os.path.join(PEOPLE, slug, "log", "*.md"))
    dates = [d for d in (_parse_date(os.path.basename(f)[:10]) for f in files) if d]
    return max(dates) if dates else None


def _table_rows(body: str) -> list[dict]:
    """Parse the first markdown table in `body` into dicts keyed by the
    lower-cased header cells. Separator and `_(none...)_` placeholder rows are
    skipped."""
    rows: list[dict] = []
    header: list[str] | None = None
    for line in body.splitlines():
        if not line.lstrip().startswith("|"):
            if header is not None and rows:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-{3,}:?", c) or not c for c in cells):
            continue
        if cells and cells[0].startswith("_(none"):
            continue
        rows.append(dict(zip(header, cells)))
    return rows


def _leave_rows(hitlist_text: str) -> list[dict]:
    """Rows of the hit list's `Leave & cover` table (see schemas/hit-list.md)."""
    for title, body in _split_by_h2(hitlist_text)[1]:
        if title.casefold().replace("and", "&").replace(" ", "") == "leave&cover":
            return _table_rows(body)
    return []


def _live_leave(hitlist_text: str) -> list[dict]:
    """Leave rows still in play: state Upcoming or Active (not Returned)."""
    return [
        r
        for r in _leave_rows(hitlist_text)
        if (r.get("state") or "").strip().casefold() in ("upcoming", "active")
    ]


def _archive_row_count(text: str) -> int:
    """Commitment rows in a hit-list archive file, across every batch/table."""
    count = 0
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        first = line.strip().strip("|").split("|", 1)[0].strip()
        if (
            not first
            or first.casefold() == "commitment"
            or first.startswith("_(none")
            or re.fullmatch(r":?-{3,}:?", first)
        ):
            continue
        count += 1
    return count


def _queued_topic_count(hitlist_text: str) -> int:
    """Topics queued for the next 1:1: top-level bullets with text in that
    section. Nested bullets are detail under a topic, and the template's empty
    `- ` placeholder isn't one."""
    for title, body in _split_by_h2(hitlist_text)[1]:
        if title.casefold() == "topics queued for next 1:1":
            return sum(1 for line in body.splitlines() if re.match(r"[-*]\s+\S", line))
    return 0


def _ago(d, today) -> str:
    days = (today - d).days
    if days <= 0:
        return "today"
    return "1d ago" if days == 1 else f"{days}d ago"


def _person_summary(slug: str, today=None) -> dict:
    """Everything the roster row needs, as plain data (tested directly)."""
    today = today or date.today()
    meta = _dossier_meta(slug)
    hit_path = os.path.join(PEOPLE, slug, "hit-list.md")
    hit_text = _read(hit_path) if os.path.exists(hit_path) else ""
    return {
        "variant": meta["variant"],
        "review": meta["review"],
        "review_raw": meta["review_raw"],
        "topics": _queued_topic_count(hit_text),
        "open": _open_commitment_counts(hit_text) if hit_text else (0, 0),
        "last_log": _latest_log_date(slug),
        "leave": _live_leave(hit_text),
        "today": today,
    }


def _is_direct_report(variant: str | None) -> bool:
    return not variant or variant.strip().casefold().startswith("direct")


def _summary_html(s: dict) -> str:
    """Render a _person_summary() as the muted one-line meta under a name."""
    today = s["today"]
    n = s["topics"]
    bits = [f'<span>{n} topic{"" if n == 1 else "s"} for 1:1</span>']

    if s["last_log"]:
        quiet = (today - s["last_log"]).days >= LOG_QUIET_DAYS
        cls = ' class="warn"' if quiet else ""
        bits.append(f'<span{cls}>last log {_ago(s["last_log"], today)}</span>')
    else:
        bits.append('<span class="warn">no log yet</span>')

    raw = (s["review_raw"] or "").casefold()
    if s["review"] is None or "seed" in raw or "awaiting" in raw:
        bits.append(
            '<span class="warn" title="Seed-only dossier: run deep-refresh-dossier">'
            "never reviewed</span>"
        )
    else:
        stale = (today - s["review"]).days >= REVIEW_STALE_DAYS
        cls = ' class="warn" title="Due a deep-refresh-dossier"' if stale else ""
        bits.append(f'<span{cls}>last reviewed {_ago(s["review"], today)}</span>')

    for r in s["leave"]:
        who = r.get("who") or "?"
        dates = r.get("dates") or ""
        state = (r.get("state") or "").strip()
        bits.append(f'<span class="leave">🏖 {who} off {dates} ({state})</span>')

    return '<div class="person-meta">' + '<span class="sep">·</span>'.join(bits) + "</div>"


def _open_badge(counts: tuple[int, int]) -> str:
    """The `mine : theirs` pill, shared by the roster and the Hit list tab."""
    mine, theirs = counts
    return f'<span class="badge" title="I owe them : they owe me">{mine} : {theirs}</span>'


def _variant_badge(variant: str | None) -> str:
    if _is_direct_report(variant):
        return ""
    return f'<span class="variant">{variant}</span>'


FIRST_RUN_HTML = """
<div class="first-run">
  <h2>No people yet</h2>
  <ol>
    <li>Drop anything you already have on the person (notes, transcripts) into
      <code>inputs/</code>.</li>
    <li>In Claude Code, say <em>"set up a new dossier for &lt;name&gt;"</em>. The
      <code>bootstrap-person</code> skill seeds their dossier and hit list.</li>
    <li>After each conversation, paste your notes and say <em>"co-process this for
      &lt;name&gt;"</em>.</li>
  </ol>
  <p>See the <a href="/_example">worked example</a> for the full shape, and
  <code>docs/alpha.md</code> if you're an alpha tester.</p>
</div>
"""


def _render_collapsible(
    title: str, body_md: str, edit_file: str = "", body_transform=None
) -> str:
    # The edit anchor is rendered *before* the toggle so the toggle stays the
    # immediate previous sibling of the body — the expand CSS relies on that
    # adjacency. It's absolutely positioned, so DOM order doesn't affect layout.
    edit = (
        f'<a class="edit-icon collapsible-edit" href="/_open?file={edit_file}" '
        'title="Open this entry in editor" '
        'onclick="fetch(this.href); return false;">✏️</a>'
        if edit_file
        else ""
    )
    # Optional post-render transform of the body HTML (e.g. task-list checkboxes
    # on the /_devtools TODO views). Left off everywhere else.
    body_html = _md(body_md)
    if body_transform:
        body_html = body_transform(body_html)
    return (
        '<div class="collapsible">'
        f'{edit}'
        '<button class="collapsible-toggle" aria-expanded="false" '
        'onclick="toggleCollapsible(this)">'
        f'<span class="collapsible-arrow">▸</span> {title}</button>'
        f'<div class="collapsible-body">{body_html}</div>'
        '</div>'
    )


def _controls_bar(
    edit_file: str = "", with_toggle_all: bool = False, floating: bool = False
) -> str:
    """Top-right control row for a tab: optional Expand all + edit pencil.

    floating=True lets the row sit on the title's line (hit list / dossier) rather
    than taking its own. The log tab keeps it in flow — a float there would collide
    with each entry's own right-pinned pencil.
    """
    bits = []
    if with_toggle_all:
        bits.append(
            '<a href="#" class="toggle-all" '
            "onclick=\"toggleAllInTab(this.closest('.tab-content').id); return false;\">"
            'Expand all</a>'
        )
    if edit_file:
        bits.append(
            f'<a class="edit-icon" href="/_open?file={edit_file}" '
            'title="Open backing file in editor" '
            'onclick="fetch(this.href); return false;">✏️</a>'
        )
    if not bits:
        return ""
    cls = "toggle-controls floating" if floating else "toggle-controls"
    return f'<div class="{cls}">{"".join(bits)}</div>'


def _page(title: str, body: str, back: bool = False) -> str:
    nav = '<p class="nav"><a href="/">← All people</a></p>' if back else ""
    return (
        f'<!DOCTYPE html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{title} — Human Intel</title>{STYLE}</head>"
        f"<body>{nav}{body}</body></html>"
    )


def render_index() -> str:
    # Convention: folders whose name starts with "_" (e.g. _example) are template
    # scaffolding / worked examples, not live people. Exclude them from the roster
    # so they are never treated as real reports. Dotfiles are excluded too.
    people = sorted(
        d
        for d in os.listdir(PEOPLE)
        if os.path.isdir(os.path.join(PEOPLE, d))
        and not d.startswith(".")
        and not d.startswith("_")
    )
    items = ""
    today = date.today()
    for p in people:
        dn = _display_name(p)
        summary = _person_summary(p, today)
        items += (
            '<li class="person-row"><div class="person-line">'
            f'<a href="/{p}">{_avatar_html(p, dn, "avatar-sm")}<span class="person-name">{dn}</span></a>'
            f'{_open_badge(summary["open"])}{_variant_badge(summary["variant"])}</div>'
            f"{_summary_html(summary)}</li>"
        )
    tools_fab = ""
    if _upstream_contributor() or os.path.exists(os.path.join(ROOT, "TODO.local.md")):
        tools_fab = (
            '<a class="fab fab-devtools" href="/_devtools" '
            'title="Developer shortcuts">🛠️</a>'
        )
    roster = f"<ul class='people-list'>{items}</ul>" if people else FIRST_RUN_HTML
    return _page("Human Intel", f"<h1>Human Intel</h1>{roster}{tools_fab}")


def render_devtools() -> str:
    """Developer shortcuts (/_devtools): quick /open links to the local dev files,
    plus inline, editable renders of the upstream + local TODO lists. Reached from
    the 🛠️ bubble on the index (shown when this is an upstream-contributor instance
    or a TODO.local.md is present)."""
    upstream = _upstream_contributor()

    def file_item(label: str, fname: str) -> str:
        path = os.path.join(ROOT, fname)
        if os.path.exists(path):
            return (
                f'<li><a href="/_open?file={path}" '
                'onclick="fetch(this.href); return false;">'
                f"{label}</a> <code>{fname}</code></li>"
            )
        return (
            f'<li class="devtool-disabled">{label} <code>{fname}</code> '
            '<span class="devtool-note">(not on disk)</span></li>'
        )

    links = (
        '<ul class="devtools-links">'
        + file_item(
            "Latest diffs from quick-scrub-hitlist",
            _latest_scrub_log() or ".temp-YYYYMMDD-quick-scrub.local.md",
        )
        + file_item("Promotion scanlist", ".promotion-scanlist.local.md")
        + "</ul>"
    )

    todos = ""
    # Upstream TODOs — only on an upstream-contributor instance.
    if upstream:
        up = os.path.join(ROOT, "TODO.md")
        exists = os.path.exists(up)
        todos += _render_collapsible(
            "Upstream TODOs",
            _read(up) if exists else "_`TODO.md` not on disk._",
            edit_file=up if exists else "",
            body_transform=_todo_checkboxes,
        )
    # Local TODOs — non-interactive if there's no TODO.local.md.
    local = os.path.join(ROOT, "TODO.local.md")
    if os.path.exists(local):
        todos += _render_collapsible(
            "Local TODOs", _read(local), edit_file=local, body_transform=_todo_checkboxes
        )
    else:
        todos += (
            '<div class="collapsible devtool-disabled">'
            '<div class="collapsible-toggle" style="cursor:default">'
            '<span class="collapsible-arrow">▸</span> Local TODOs '
            '<span class="devtool-note">(no TODO.local.md on disk)</span>'
            "</div></div>"
        )

    body = (
        "<h1>Developer shortcuts</h1>"
        '<p class="devtools-intro">Local dev &amp; maintenance surfaces for this '
        "instance. File links open in your editor; the TODO sections render inline, "
        "and their pencils open the source.</p>"
        + links
        + todos
    )
    return _page("Developer shortcuts", body, back=True)


def render_person(name: str) -> str:
    base = os.path.join(PEOPLE, name)
    title = _display_name(name)

    # Each tab carries its own top-right edit pencil (opening its backing file);
    # log entries additionally get a per-entry pencil. No floating edit bubble.

    # Hit list — tactical: open commitments, queued topics. H2 sections are collapsible.
    hitlist_path = os.path.join(base, "hit-list.md")
    hitlist_counts = (0, 0)
    if os.path.exists(hitlist_path):
        hitlist_md = _read(hitlist_path)
        hitlist_counts = _open_commitment_counts(hitlist_md)
        intro_md, sections = _split_by_h2(hitlist_md)
        parts = [
            _controls_bar(
                edit_file=hitlist_path, with_toggle_all=bool(sections), floating=True
            )
        ]
        if intro_md:
            parts.append(_md(intro_md))
        parts.extend(_render_collapsible(t, b) for t, b in sections)
        hitlist_html = "\n".join(p for p in parts if p) or "<p><em>Hit list is empty.</em></p>"
    else:
        hitlist_html = "<p><em>No hit list found.</em></p>"

    # Dossier — strategic: who they are, arc, strengths, growth edges. H2 sections collapsible.
    dossier_path = os.path.join(base, "dossier.md")
    if os.path.exists(dossier_path):
        intro_md, sections = _split_by_h2(_read(dossier_path))
        parts = [
            _controls_bar(
                edit_file=dossier_path, with_toggle_all=bool(sections), floating=True
            )
        ]
        if intro_md:
            parts.append(_md(intro_md))
        parts.extend(_render_collapsible(t, b) for t, b in sections)
        dossier_html = "\n".join(p for p in parts if p) or "<p><em>Dossier is empty.</em></p>"
    else:
        dossier_html = "<p><em>No dossier found.</em></p>"

    # Log — episodic, newest first, collapsible. Each entry edits its own file.
    log_dir = os.path.join(base, "log")
    log_count = 0
    log_html = "<p><em>No log entries yet.</em></p>"
    if os.path.isdir(log_dir):
        logs = sorted(
            [
                f
                for f in glob.glob(os.path.join(log_dir, "*.md"))
                if os.path.basename(f) != "README.md"
            ],
            reverse=True,
        )
        if logs:
            log_count = len(logs)
            entries = [
                _render_collapsible(*_split_log_entry(_read(lf)), edit_file=lf)
                for lf in logs
            ]
            log_html = _controls_bar(with_toggle_all=True) + "\n".join(entries)

    # Archive — closed rows deep-refresh-dossier moved out of the hit list.
    # One collapsible per batch (H2), newest first as written.
    archive_path = os.path.join(base, "hit-list-archive.md")
    archive_count = 0
    archive_html = ""
    if os.path.exists(archive_path):
        archive_md = _read(archive_path)
        archive_count = _archive_row_count(archive_md)
        intro_md, sections = _split_by_h2(archive_md)
        parts = [
            _controls_bar(
                edit_file=archive_path, with_toggle_all=bool(sections), floating=True
            )
        ]
        if intro_md:
            parts.append(_md(intro_md))
        parts.extend(_render_collapsible(t, b) for t, b in sections)
        archive_html = "\n".join(p for p in parts if p)

    archive_tab = (
        '<button class="tab" data-tab="archive" onclick="switchTab(\'archive\')">'
        f'Archive <span class="badge">{archive_count}</span></button>'
        if archive_html
        else ""
    )
    archive_div = (
        f'<div id="archive" class="tab-content">{archive_html}</div>' if archive_html else ""
    )
    variant = _dossier_meta(name)["variant"]

    inputs_path = os.path.join(ROOT, "inputs")

    body = f"""
<div class="person-header">{_avatar_html(name, title, "avatar-lg")}<h1>{title}</h1>{_variant_badge(variant)}</div>
<div class="tab-strip">
  <button class="tab active" data-tab="hitlist" onclick="switchTab('hitlist')">Hit list {_open_badge(hitlist_counts)}</button>
  <button class="tab"        data-tab="dossier" onclick="switchTab('dossier')">Dossier</button>
  <button class="tab"        data-tab="log"     onclick="switchTab('log')">Log{f' <span class="badge">{log_count}</span>' if log_count else ""}</button>
  {archive_tab}
</div>
<div id="hitlist" class="tab-content active">{hitlist_html}</div>
<div id="dossier" class="tab-content">{dossier_html}</div>
<div id="log"     class="tab-content">{log_html}</div>
{archive_div}
<a class="fab fab-inputs" href="/_open?file={inputs_path}"
   title="Open inputs/ folder in Finder"
   onclick="fetch(this.href); return false;">📥</a>
"""
    return _page(title, body, back=True)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def _send(self, status: int, html: str) -> None:
        body = html.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, data: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.strip("/")

        if path == "":
            self._send(200, render_index())

        elif path == "_open":
            # System route, `_`-prefixed: person slugs can never start with `_`
            # or `.` (roster convention), so this can't shadow a real person -
            # unlike a bare /open, which a person named "open" would collide with.
            file = parse_qs(parsed.query).get("file", [None])[0]
            real = _safe_open_path(file)
            if real:
                subprocess.run(["open", real])
                self._send(
                    200, _page("Opening…", "<p>Opening in editor.</p>", back=True)
                )
                return
            self._send(400, _page("Error", "<h1>Invalid or missing path.</h1>"))

        elif path == "_devtools":
            # System route, `_`-prefixed - can't shadow a real person slug.
            self._send(200, render_devtools())

        elif path.endswith("/avatar"):
            # Avatar is nested under the person's own namespace (/<slug>/avatar)
            # rather than a top-level /avatar/<slug>, so no reserved top-level
            # segment can shadow a person whose slug is "avatar".
            slug = path[: -len("/avatar")]
            f = _avatar_file(slug)
            if f:
                real = os.path.realpath(f)
                # Guard against slug path-traversal: the resolved file must sit
                # strictly inside people/ (trailing sep so a sibling like
                # `people-x` can't prefix-match).
                if real.startswith(os.path.realpath(PEOPLE) + os.sep) and os.path.isfile(real):
                    ext = real.rsplit(".", 1)[-1].lower()
                    with open(real, "rb") as fh:
                        self._send_bytes(
                            fh.read(), _AVATAR_MIME.get(ext, "application/octet-stream")
                        )
                    return
            self._send(404, _page("404", "<h1>404 — not found</h1>"))

        elif os.path.isdir(os.path.join(PEOPLE, path)):
            self._send(200, render_person(path))

        else:
            self._send(404, _page("404", "<h1>404 — not found</h1>"))


if __name__ == "__main__":
    # Port precedence: explicit CLI arg > PORT env var (set by the dev-server
    # harness when it assigns a free port) > 3000 default.
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", 3000))
    print(f"  Dossier viewer  →  http://localhost:{port}")
    print("  Ctrl-C to stop.")
    # Loopback only: dossiers are private and there is no login, so never listen
    # on the network.
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
