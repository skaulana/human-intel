#!/usr/bin/env python3
"""Unit tests for serve_dossier.py — stdlib `unittest` only, no extra deps.

Run:
    .venv/bin/python -m unittest test_serve_dossier      # or: .venv/bin/python -m unittest discover

Covers the pure logic helpers (display name, avatars, markdown splitting, and the
open-path guard). The HTTP handler / routing is exercised by hand via the dev
server; these tests lock in the string/path logic that's easiest to regress while
iterating. Reading serve_dossier requires `markdown` (the dev server's one
dependency) to be importable, same as running the server - hence the repo-local
venv (see docs/dev-server.md).
"""

import os
import shutil
import tempfile
import unittest

import serve_dossier as sd


class _TempPeople(unittest.TestCase):
    """Base: point serve_dossier at a throwaway ROOT/people tree per test."""

    def setUp(self):
        self._root, self._people = sd.ROOT, sd.PEOPLE
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        sd.ROOT = self.tmp
        sd.PEOPLE = os.path.join(self.tmp, "people")
        os.makedirs(sd.PEOPLE)

    def tearDown(self):
        sd.ROOT, sd.PEOPLE = self._root, self._people

    def _mk(self, slug, dossier=None, avatar=None):
        d = os.path.join(sd.PEOPLE, slug)
        os.makedirs(d, exist_ok=True)
        if dossier is not None:
            with open(os.path.join(d, "dossier.md"), "w", encoding="utf-8") as f:
                f.write(dossier)
        if avatar:
            with open(os.path.join(d, avatar), "wb") as f:
                f.write(b"\x89PNG\r\n")
        return d


class DisplayNameTests(_TempPeople):
    def test_h1_with_dossier_suffix(self):
        self._mk("alex-r", "# Alex Rivera - Dossier\n\nbody")
        self.assertEqual(sd._display_name("alex-r"), "Alex Rivera")

    def test_h1_emdash_suffix(self):
        self._mk("p", "# Sam — Dossier\n")
        self.assertEqual(sd._display_name("p"), "Sam")

    def test_h1_without_suffix(self):
        self._mk("p", "# Bob\n")
        self.assertEqual(sd._display_name("p"), "Bob")

    def test_h1_preserves_hyphenated_name(self):
        # Display is read from the H1, so a hyphenated name survives even when the
        # slug is a hyphenated disambiguator (jin-yang-l -> "Jin-Yang Liu"). The
        # slug's hyphens are never what's shown - contrast test_fallback_* below.
        self._mk("jin-yang-l", "# Jin-Yang Liu - Dossier\n")
        self.assertEqual(sd._display_name("jin-yang-l"), "Jin-Yang Liu")

    def test_h1_hyphenated_name_without_suffix(self):
        self._mk("p", "# Anne-Marie O'Brien\n")
        self.assertEqual(sd._display_name("p"), "Anne-Marie O'Brien")

    def test_leading_blank_lines_before_h1(self):
        self._mk("p", "\n\n# Dana - Dossier\n")
        self.assertEqual(sd._display_name("p"), "Dana")

    def test_fallback_when_no_dossier(self):
        self._mk("nodoss")
        self.assertEqual(sd._display_name("nodoss"), "Nodoss")

    def test_fallback_titlecases_slug(self):
        # no folder at all -> title-cased slug with hyphens as spaces
        self.assertEqual(sd._display_name("multi-word-slug"), "Multi Word Slug")


class AvatarTests(_TempPeople):
    def test_file_found_and_ext_priority(self):
        self._mk("p", avatar="avatar.png")
        self.assertTrue(sd._avatar_file("p").endswith("avatar.png"))

    def test_file_none_when_absent(self):
        self._mk("p")
        self.assertIsNone(sd._avatar_file("p"))

    def test_color_is_deterministic_and_hsl(self):
        c1 = sd._avatar_color("Rowan")
        c2 = sd._avatar_color("Rowan")
        self.assertEqual(c1, c2)
        self.assertTrue(c1.startswith("hsl("))

    def test_color_spreads_across_names(self):
        names = ["Alex", "Blair", "Casey", "Dana", "Eli", "Frankie", "Gray", "Harper"]
        colors = {sd._avatar_color(n) for n in names}
        self.assertGreater(len(colors), 1)  # not all collapsed to one hue

    def test_html_uses_image_when_present(self):
        self._mk("p", avatar="avatar.png")
        html = sd._avatar_html("p", "Pat", "avatar-sm")
        self.assertIn("<img", html)
        self.assertIn("/p/avatar", html)  # nested route
        self.assertNotIn("avatar-fallback", html)

    def test_html_falls_back_to_initial(self):
        self._mk("p")
        html = sd._avatar_html("p", "Pat", "avatar-lg")
        self.assertIn("avatar-fallback", html)
        self.assertIn(">P<", html)
        self.assertIn("avatar-lg", html)

    def test_html_fallback_handles_empty_name(self):
        self._mk("p")
        html = sd._avatar_html("p", "", "avatar-sm")
        self.assertIn(">?<", html)


class SplitTests(unittest.TestCase):
    def test_split_by_h2(self):
        intro, secs = sd._split_by_h2("intro line\n\n## A\nbody a\n\n## B\nbody b\n")
        self.assertEqual(intro, "intro line")
        self.assertEqual([t for t, _ in secs], ["A", "B"])
        self.assertIn("body a", dict(secs)["A"])

    def test_split_by_h2_keeps_h3_inside_section(self):
        _, secs = sd._split_by_h2("## A\n### sub\nx\n")
        self.assertEqual(secs[0][0], "A")
        self.assertIn("### sub", secs[0][1])

    def test_split_by_h2_no_headings(self):
        intro, secs = sd._split_by_h2("just prose\nmore prose")
        self.assertEqual(secs, [])
        self.assertIn("just prose", intro)

    def test_split_log_entry(self):
        title, body = sd._split_log_entry("# 2026-05-11 Seed\n\ncontent here")
        self.assertEqual(title, "2026-05-11 Seed")
        self.assertIn("content here", body)


class OpenCommitmentCountTests(_TempPeople):
    def test_counts_each_direction_and_ignores_completed_rows(self):
        hitlist = """## Open commitments
### Alice owes Bob
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| Send notes | 2026-08-01 | 2026-08-02 | Open |
### Bob owes Alice
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| Review draft | 2026-08-01 | 2026-08-02 | Open |
| Confirm date | 2026-08-01 | 2026-08-02 | Deferred |
## Completed commitments
### Alice owed Bob
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| Old task | 2026-07-01 | 2026-07-02 | Done |
"""
        self.assertEqual(sd._open_commitment_counts(hitlist), (1, 2))

    def test_direction_does_not_depend_on_first_person_pronouns(self):
        hitlist = """## Open commitments
### Alice owes Bob
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| Send notes | 2026-08-01 | 2026-08-02 | Open |
### Bob owes Alice
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| Review draft | 2026-08-01 | 2026-08-02 | Open |
| Confirm date | 2026-08-01 | 2026-08-02 | Open |
"""
        self.assertEqual(sd._open_commitment_counts(hitlist), (1, 2))

    def test_empty_placeholders_count_as_zero(self):
        hitlist = """## Open commitments
### I owe Alex
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| _(none open)_ | | | |
### Alex owes me
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| _(none open)_ | | | |
"""
        self.assertEqual(sd._open_commitment_counts(hitlist), (0, 0))

    def test_person_page_always_shows_directional_badge(self):
        person = self._mk("alex", "# Alex - Dossier\n")
        with open(os.path.join(person, "hit-list.md"), "w", encoding="utf-8") as f:
            f.write("""## Open commitments
### I owe Alex
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| Mine | 2026-08-01 | 2026-08-02 | Open |
### Alex owes me
| Commitment | First flagged | Last touched | Status |
|---|---|---|---|
| Theirs one | 2026-08-01 | 2026-08-02 | Open |
| Theirs two | 2026-08-01 | 2026-08-02 | Open |
""")
        html = sd.render_person("alex")
        self.assertIn('Hit list <span class="badge" title="I owe them : they owe me">1 : 2</span>', html)

    def test_person_page_shows_zero_badge_without_hit_list(self):
        self._mk("alex", "# Alex - Dossier\n")
        html = sd.render_person("alex")
        self.assertIn('Hit list <span class="badge" title="I owe them : they owe me">0 : 0</span>', html)


class NormalizeMdTests(unittest.TestCase):
    """A heading written directly under a table's last row (no blank line) must
    still render as a heading. python-markdown's `tables` processor would
    otherwise swallow it as a trailing one-cell row - the common LLM authoring
    slip these files are prone to."""

    def test_blank_line_inserted_before_heading_after_table_row(self):
        text = "| a | b |\n|---|---|\n| 1 | 2 |\n### Next\n| c | d |\n|---|---|\n| 3 | 4 |"
        self.assertIn("| 1 | 2 |\n\n### Next", sd._normalize_md(text))

    def test_heading_renders_outside_table_end_to_end(self):
        html = sd._md("| a | b |\n|---|---|\n| 1 | 2 |\n### Owes\n| c | d |\n|---|---|\n| 3 | 4 |")
        self.assertIn("<h3", html)  # rendered as a heading
        self.assertNotIn("Owes</td>", html)  # not swallowed as a table cell

    def test_well_formed_document_is_unchanged(self):
        text = "| a | b |\n|---|---|\n| 1 | 2 |\n\n### Already spaced\ntext"
        self.assertEqual(sd._normalize_md(text), text)

    def test_heading_not_following_a_table_is_untouched(self):
        text = "some prose\n### Heading\nmore"
        self.assertEqual(sd._normalize_md(text), text)

    def test_hash_inside_a_table_cell_does_not_trigger(self):
        # The line after the table row starts with '|', not '#', so it's a table
        # row (with a '#'-containing cell), not a heading - leave it alone.
        text = "| a |\n|---|\n| x |\n| #tag |"
        self.assertEqual(sd._normalize_md(text), text)


class SafeOpenPathTests(_TempPeople):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(sd.PEOPLE, "rowan", "log"))
        os.makedirs(os.path.join(sd.ROOT, "inputs"))
        self.person_file = os.path.join(sd.PEOPLE, "rowan", "dossier.md")
        with open(self.person_file, "w", encoding="utf-8") as f:
            f.write("# Rowan - Dossier\n")
        self.secret = os.path.join(sd.ROOT, "config.local.md")
        with open(self.secret, "w", encoding="utf-8") as f:
            f.write("secret")

    def test_allows_file_in_person_folder(self):
        self.assertEqual(
            sd._safe_open_path(self.person_file), os.path.realpath(self.person_file)
        )

    def test_allows_inputs_dir(self):
        inputs = os.path.join(sd.ROOT, "inputs")
        self.assertEqual(sd._safe_open_path(inputs), os.path.realpath(inputs))

    def test_blocks_repo_root_secret(self):
        self.assertIsNone(sd._safe_open_path(self.secret))

    def test_blocks_traversal_out_of_people(self):
        self.assertIsNone(
            sd._safe_open_path(os.path.join(sd.PEOPLE, "..", "config.local.md"))
        )

    def test_blocks_nonexistent(self):
        self.assertIsNone(sd._safe_open_path(os.path.join(sd.PEOPLE, "rowan", "nope.md")))

    def test_blocks_empty(self):
        self.assertIsNone(sd._safe_open_path(""))


class UpstreamContributorTests(_TempPeople):
    def _cfg(self, body):
        with open(os.path.join(sd.ROOT, "config.local.md"), "w", encoding="utf-8") as f:
            f.write(body)

    def test_absent_file_is_false(self):
        self.assertFalse(sd._upstream_contributor())

    def test_yes_colon_inside_bold(self):
        self._cfg("- **Upstream contributor:** yes\n")
        self.assertTrue(sd._upstream_contributor())

    def test_yes_colon_outside_bold(self):
        self._cfg("- **Upstream contributor**: yes\n")
        self.assertTrue(sd._upstream_contributor())

    def test_no_is_false(self):
        self._cfg("- **Upstream contributor:** no\n")
        self.assertFalse(sd._upstream_contributor())

    def test_missing_field_is_false(self):
        self._cfg("- **Name:** Tester\n")
        self.assertFalse(sd._upstream_contributor())


class DevtoolOpenPathTests(_TempPeople):
    def test_allows_devtool_files_when_present(self):
        for name in sd.DEVTOOL_OPENABLE:
            p = os.path.join(sd.ROOT, name)
            with open(p, "w", encoding="utf-8") as f:
                f.write("x")
            self.assertEqual(sd._safe_open_path(p), os.path.realpath(p), name)

    def test_blocks_allowlisted_name_when_absent(self):
        # allowlisted but not on disk → None (matches the greyed-out UI link)
        self.assertIsNone(sd._safe_open_path(os.path.join(sd.ROOT, "TODO.md")))

    def _touch(self, *parts):
        p = os.path.join(sd.ROOT, *parts)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").close()
        return p

    def test_allows_dated_scrub_log(self):
        p = self._touch(".temp-20260116-quick-scrub.local.md")
        self.assertEqual(sd._safe_open_path(p), os.path.realpath(p))

    def test_blocks_other_temp_files_and_nested_scrub_logs(self):
        for parts in (
            (".temp-20260116-other-topic.local.md",),
            (".temp-quick-scrub.local.md",),
            ("docs", ".temp-20260116-quick-scrub.local.md"),
        ):
            self.assertIsNone(sd._safe_open_path(self._touch(*parts)), parts)

    def test_latest_scrub_log_picks_newest_date(self):
        self.assertIsNone(sd._latest_scrub_log())
        for d in ("20251231", "20260116", "20260109"):
            self._touch(f".temp-{d}-quick-scrub.local.md")
        self._touch(".temp-20260301-other-topic.local.md")
        self.assertEqual(sd._latest_scrub_log(), ".temp-20260116-quick-scrub.local.md")
        self.assertIn(".temp-20260116-quick-scrub.local.md", sd.render_devtools())

    def test_still_blocks_config_local_md(self):
        p = os.path.join(sd.ROOT, "config.local.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write("secret")
        self.assertIsNone(sd._safe_open_path(p))


class DevtoolsPageTests(_TempPeople):
    # The `.fab-devtools` CSS class is always in the stylesheet, so key the bubble
    # presence off the anchor href, not the class name.
    BUBBLE = 'href="/_devtools"'

    def test_index_bubble_absent_by_default(self):
        self.assertNotIn(self.BUBBLE, sd.render_index())

    def test_index_bubble_shows_with_local_todo(self):
        open(os.path.join(sd.ROOT, "TODO.local.md"), "w").close()
        self.assertIn(self.BUBBLE, sd.render_index())

    def test_index_bubble_shows_for_upstream_contributor(self):
        with open(os.path.join(sd.ROOT, "config.local.md"), "w", encoding="utf-8") as f:
            f.write("- **Upstream contributor:** yes\n")
        self.assertIn(self.BUBBLE, sd.render_index())

    def test_devtools_greys_absent_files_and_omits_upstream(self):
        html = sd.render_devtools()
        self.assertIn("devtool-disabled", html)          # file links greyed
        self.assertNotIn("Upstream TODOs", html)         # upstream section omitted
        self.assertIn("no TODO.local.md on disk", html)  # local non-interactive

    def test_devtools_renders_todos_when_present(self):
        with open(os.path.join(sd.ROOT, "config.local.md"), "w", encoding="utf-8") as f:
            f.write("- **Upstream contributor:** yes\n")
        with open(os.path.join(sd.ROOT, "TODO.md"), "w", encoding="utf-8") as f:
            f.write("# Upstream\n- [ ] item\n")
        with open(os.path.join(sd.ROOT, "TODO.local.md"), "w", encoding="utf-8") as f:
            f.write("# Local\n- [ ] mine\n")
        html = sd.render_devtools()
        self.assertIn("Upstream TODOs", html)   # toggle present when contributor
        self.assertIn("Local TODOs", html)
        self.assertNotIn("no TODO.local.md on disk", html)  # interactive, not greyed

    def test_devtools_task_markers_become_disabled_checkboxes(self):
        with open(os.path.join(sd.ROOT, "config.local.md"), "w", encoding="utf-8") as f:
            f.write("- **Upstream contributor:** yes\n")
        with open(os.path.join(sd.ROOT, "TODO.md"), "w", encoding="utf-8") as f:
            f.write("- [ ] open item\n- [x] done item\n- [] bare unchecked\n")
        html = sd.render_devtools()
        self.assertIn('<input type="checkbox" disabled>', html)          # unchecked
        self.assertIn('<input type="checkbox" disabled checked>', html)  # [x] → checked
        self.assertEqual(html.count('<input type="checkbox" disabled'), 3)  # one per line
        self.assertNotIn("[ ]", html)  # literal markers converted, not left as text
        self.assertNotIn("[x]", html)

    def test_todo_checkboxes_helper_is_not_wired_into_plain_md(self):
        # The conversion is scoped to the TODO views; plain _md leaves markers as text.
        self.assertIn("[ ]", sd._md("- [ ] literal"))
        self.assertNotIn('type="checkbox"', sd._md("- [ ] literal"))

    def test_checked_items_get_done_class_for_strikethrough(self):
        with open(os.path.join(sd.ROOT, "config.local.md"), "w", encoding="utf-8") as f:
            f.write("- **Upstream contributor:** yes\n")
        with open(os.path.join(sd.ROOT, "TODO.md"), "w", encoding="utf-8") as f:
            f.write("- [ ] open\n- [x] done\n")
        html = sd.render_devtools()
        self.assertIn('<li class="task done"><input type="checkbox" disabled checked>', html)
        self.assertIn('<li class="task"><input type="checkbox" disabled>', html)
        # the unchecked item is not marked done (would read as `disabled>` with no checked)
        self.assertNotIn('<li class="task done"><input type="checkbox" disabled>', html)


if __name__ == "__main__":
    unittest.main()


class RosterDashboardTests(_TempPeople):
    """Index summary line, leave parsing, archive tab and first-run state."""

    HIT = (
        "# Alice - Hit list\n\n## Open commitments\n\n### I owe Alice\n\n"
        "| Commitment | First flagged | Last touched | Status |\n|---|---|---|---|\n"
        "| Send deck | 2026-11-01 | 2026-11-20 | Open |\n\n"
        "### Alice owes me\n\n"
        "| Commitment | First flagged | Last touched | Status |\n|---|---|---|---|\n"
        "| _(none open)_ | | | |\n\n"
        "## Leave & cover\n\n"
        "| Who | Dates | State | Cover owner | Handover status | Stated |\n"
        "|---|---|---|---|---|---|\n"
        "| Alice | 2026-12-21 → 2027-01-02 | Upcoming | Bob | Not started | 2026-11-30 |\n"
        "| Me | 2026-08-01 → 2026-08-10 | Returned | Carl | Confirmed | 2026-07-01 |\n\n"
        "## Completed commitments\n"
    )

    def _hit(self, slug, text):
        with open(os.path.join(sd.PEOPLE, slug, "hit-list.md"), "w", encoding="utf-8") as f:
            f.write(text)

    def _log(self, slug, name):
        d = os.path.join(sd.PEOPLE, slug, "log")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, name), "w").close()

    def test_live_leave_skips_returned_rows(self):
        rows = sd._live_leave(self.HIT)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["who"], "Alice")
        self.assertEqual(rows[0]["cover owner"], "Bob")

    def test_leave_heading_variants(self):
        text = self.HIT.replace("## Leave & cover", "## Leave and cover")
        self.assertEqual(len(sd._live_leave(text)), 1)

    def test_no_leave_section(self):
        self.assertEqual(sd._live_leave("# X\n\n## Open commitments\n"), [])

    def test_summary_fields(self):
        self._mk(
            "alice",
            "# Alice - Dossier\n\n**Variant:** direct report\n"
            "**Last full review:** 2026-08-01\n**Last input processed:** 2026-11-30\n",
        )
        self._hit("alice", self.HIT)
        self._log("alice", "2026-11-30-weekly-1on1.md")
        self._log("alice", "README.md")
        s = sd._person_summary("alice", sd.date(2026, 12, 2))
        self.assertEqual(s["open"], (1, 0))
        self.assertEqual(s["last_log"], sd.date(2026, 11, 30))
        self.assertEqual(s["review"], sd.date(2026, 8, 1))
        html = sd._summary_html(s)
        self.assertIn("0 topics for 1:1", html)
        self.assertIn("last log 2d ago", html)
        self.assertIn('class="warn" title="Due a deep-refresh-dossier">last reviewed 123d ago', html)
        self.assertIn("🏖 Alice off 2026-12-21 → 2027-01-02 (Upcoming)", html)
        self.assertNotIn("Carl", html)  # returned leave is not shown

    def test_seed_only_review_reads_never_reviewed(self):
        self._mk("p", "# P\n\n**Last full review:** 2026-09-08 (seed only, awaiting first audit)\n")
        html = sd._summary_html(sd._person_summary("p", sd.date(2026, 12, 2)))
        self.assertIn("never reviewed", html)
        self.assertIn("no log yet", html)

    def test_topic_count_is_top_level_bullets_in_the_1on1_queue(self):
        text = (
            "# X\n\n## Topics queued for next 1:1\n\n- **One:** a\n  - nested detail\n"
            "- **Two:** b\n- \n\n## Topics queued for next development chat\n\n- other queue\n"
        )
        self.assertEqual(sd._queued_topic_count(text), 2)
        self.assertEqual(sd._queued_topic_count("# X\n"), 0)

    def test_index_shows_open_pill_and_singular_topic(self):
        self._mk("alice", "# Alice - Dossier\n")
        self._hit("alice", self.HIT + "\n## Topics queued for next 1:1\n\n- **Deck:** ask\n")
        html = sd.render_index()
        self.assertIn('title="I owe them : they owe me">1 : 0</span>', html)
        self.assertIn("1 topic for 1:1", html)
        self.assertNotIn(" KB", html)

    def test_variant_badge_only_for_non_direct_reports(self):
        self.assertEqual(sd._variant_badge("direct report"), "")
        self.assertEqual(sd._variant_badge(None), "")
        self.assertIn("stakeholder", sd._variant_badge("stakeholder"))

    def test_first_run_card_when_roster_empty(self):
        os.makedirs(os.path.join(sd.PEOPLE, "_example"))
        html = sd.render_index()
        self.assertIn("No people yet", html)
        self.assertIn('href="/_example"', html)

    def test_roster_hides_first_run_card(self):
        self._mk("alice", "# Alice - Dossier\n")
        html = sd.render_index()
        self.assertNotIn("No people yet", html)
        self.assertIn("person-meta", html)

    def test_archive_tab_appears_with_row_count(self):
        self._mk("alice", "# Alice - Dossier\n")
        with open(os.path.join(sd.PEOPLE, "alice", "hit-list-archive.md"), "w") as f:
            f.write(
                "# Alice - Hit-list archive\n\n## Archived 2026-12-02 (deep refresh)\n\n"
                "### I owed Alice\n\n| Commitment | First flagged | Last touched | Status |\n"
                "|---|---|---|---|\n| A | 2026-01-01 | 2026-02-01 | Done |\n"
                "| B | 2026-01-01 | 2026-02-01 | Done |\n\n### Alice owed me\n\n"
                "| Commitment | First flagged | Last touched | Status |\n|---|---|---|---|\n"
                "| _(none yet)_ | | | |\n"
            )
        html = sd.render_person("alice")
        self.assertIn('data-tab="archive"', html)
        self.assertIn('Archive <span class="badge">2</span>', html)

    def test_no_archive_tab_without_file(self):
        self._mk("alice", "# Alice - Dossier\n")
        self.assertNotIn('data-tab="archive"', sd.render_person("alice"))
