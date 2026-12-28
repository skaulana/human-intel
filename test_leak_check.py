"""Unit tests for leak_check.py. Stdlib only:
    python3 -m unittest test_leak_check
"""

import contextlib
import io
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import leak_check as lc

# Made-up values are split up in this file so that `leak_check.py --tracked` stays clean.
UID = "U07" "REALID42"


class LeakCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.people = os.path.join(self.tmp, "people")
        os.makedirs(os.path.join(self.people, "alex-r"))
        os.makedirs(os.path.join(self.people, "_example"))
        with open(os.path.join(self.people, "alex-r", "dossier.md"), "w") as f:
            f.write(
                f"# Alex Rivera - Dossier\n\n- **Slack handle:** @alex.rivera (user ID `{UID}`)\n"
                f"- **Email:** alex@{'acme'}.test\n"
            )
        with open(os.path.join(self.people, "_example", "dossier.md"), "w") as f:
            f.write("# Alice - Dossier\n")

    def _scan(self, text, terms=None):
        terms = terms if terms is not None else lc.GENERIC + lc.roster_terms(self.people)
        return [(label, m) for _, label, m in lc.scan_text(text, lc.compile_terms(terms))]

    def test_roster_name_parts_and_ids_are_caught(self):
        hits = self._scan(f"Rivera said {UID} and @alex.rivera were fine")
        found = {m for _, m in hits}
        self.assertIn("Rivera", found)
        self.assertIn(UID, found)
        self.assertIn("@alex.rivera", found)

    def test_word_boundaries(self):
        # "alexander" must not match the roster word "alex"
        self.assertFalse([h for h in self._scan("alexander the great") if h[0].startswith("roster")])

    def test_underscore_folders_are_not_roster(self):
        self.assertFalse(self._scan("Alice went to the shops"))

    def test_generic_email_but_not_example_domain(self):
        self.assertTrue(self._scan("mail bob@" "corp.io", lc.GENERIC))
        self.assertFalse(self._scan("mail bob@example.com", lc.GENERIC))

    def test_links_and_home_paths(self):
        found = {label for label, _ in self._scan(
            "see https://" "acme.slack.com/archives/C1 and /Us" "ers/someone/x", lc.GENERIC
        )}
        self.assertIn("slack link", found)
        self.assertIn("home path", found)

    def test_list_terms_ignores_comments(self):
        path = os.path.join(self.tmp, "terms.txt")
        with open(path, "w") as f:
            f.write("# org names\nwidgetco  # the company\n\n\\bzed\\b\n")
        self.assertEqual(
            lc.list_terms(path, "x"), [("x", "widgetco"), ("x", "\\bzed\\b")]
        )

    def test_bad_regex_falls_back_to_literal(self):
        hits = self._scan("cost is (50", [("x", "(50")])
        self.assertEqual(hits, [("x", "(50")])

    def test_documented_placeholder_is_not_a_leak(self):
        self.assertFalse(self._scan("user ID `U01ABCDEFGH`", lc.GENERIC))

    def test_surviving_names_catches_people_without_a_folder(self):
        source = "## Live threads with me\n- Raised the Falcon plan with Jordan's team; the plan slipped\n"
        sample = "## Live threads with me\n- Raised the Project X plan with Jordan's team in May\n"
        found, _ = lc.surviving_names(source, sample)
        self.assertIn("Jordan", found)
        self.assertNotIn("Falcon", found)  # replaced in the sample
        self.assertNotIn("Live", found)  # schema heading
        self.assertNotIn("May", found)

    def test_surviving_names_ignores_words_also_used_in_lower_case(self):
        self.assertEqual(lc.surviving_names("Draft sent. The draft is late.", "Draft done"), ([], []))

    def test_surviving_names_splits_line_openers_from_likely_names(self):
        source = "- Debriefed with Jordan\n- Debriefed again\n"
        self.assertEqual(lc.surviving_names(source, source), (["Jordan"], ["Debriefed"]))

    def test_surviving_names_keeps_names_that_are_also_ordinary_words(self):
        source = ("- Ask the Rockets team. She joined Rockets in May, and Rockets liked it; rockets are loud\n"
                  "- Raised with Jo, and with Will once; it will wait\n")
        likely, _ = lc.surviving_names(source, source)
        self.assertIn("Rockets", likely)
        self.assertIn("Jo", likely)

    def test_own_terms_read_from_config(self):
        path = os.path.join(self.tmp, "config.local.md")
        with open(path, "w") as f:
            f.write(f"- **Name:** Priya\n- **Slack handle:** @priya.r\n- **Slack user ID:** {UID}\n")
        found = {m for _, m in self._scan("Priya wrote from @priya.r", lc.own_terms(path))}
        self.assertEqual(found, {"Priya", "@priya.r"})
        self.assertEqual(lc.own_terms(os.path.join(self.tmp, "none.md")), [])

    def test_secrets_are_caught_and_masked(self):
        for text in (
            "gh" "p_abcdefghijklmnopqrstuvwxyz0123",
            "AKI" "AABCDEFGHIJKLMNOP",
            "-----BEGIN RSA PRIV" "ATE KEY-----",
            'api_key = "' "9f8e7d6c5b4a3f2e1d" '"',
            "pass" "word: hunter2hunter2",
        ):
            hits = self._scan(text, lc.GENERIC)
            self.assertTrue(hits, text)
            self.assertIn(hits[0][0], lc.SECRET_LABELS)
            self.assertNotIn(hits[0][1], lc.show(*hits[0]))

    def test_prose_about_secrets_is_not_a_leak(self):
        for text in ("obvious secrets (`token`, `api_key`)", "Token: whichever one you were given", "secret = load_secret_from_env"):
            self.assertFalse(self._scan(text, lc.GENERIC), text)

    def test_slack_channel_ids(self):
        self.assertTrue(self._scan("posted in C0" "9AB12CD3E", lc.GENERIC))

    def test_review_list_skips_schema_and_placeholder_words(self):
        source = "- Told the Manager about Product and Slack in Q1 with Jordan\n"
        self.assertEqual(lc.surviving_names(source, source)[0], ["Jordan"])

    def test_vocab_holds_no_first_names_used_in_the_docs(self):
        self.assertFalse(lc.VOCAB & {"alex", "alice", "bob", "carl", "grace", "jordan", "mark", "max", "will"})

    def test_outside_links_leaves_out_examples_and_localhost(self):
        text = "[a](https://example.com/x) http://localhost:3000 https://docs.example.org/y (https://" "docs.python.org/3)."
        self.assertEqual(lc.outside_links(text), {"https://" "docs.python.org/3"})

    def _main(self, *argv, root=None):
        out = io.StringIO()
        with mock.patch.object(lc, "ROOT", root or self.tmp), contextlib.redirect_stdout(out):
            code = lc.main(list(argv))
        return code, out.getvalue()

    def _repo(self):
        repo = os.path.join(self.tmp, "repo")
        os.makedirs(repo)
        git = lambda *a: subprocess.run(
            ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, capture_output=True
        )
        git("init", "-q")
        for name, text in ((".gitignore", "*.local.md\npeople/\n"), ("doc.md", "Hello\n"), ("x.local.md", "Rivera\n")):
            with open(os.path.join(repo, name), "w") as f:
                f.write(text)
        git("add", "-A")
        git("commit", "-qm", "seed")
        return repo, git

    def test_tracked_scans_new_files_but_not_ignored_ones(self):
        repo, _ = self._repo()
        shutil.copytree(self.people, os.path.join(repo, "people"))
        code, out = self._main("--tracked", root=repo)
        self.assertEqual(code, 0, out)
        with open(os.path.join(repo, "new.md"), "w") as f:
            f.write("met Rivera\n")
        code, out = self._main("--tracked", root=repo)
        self.assertEqual(code, 1)
        self.assertIn("new.md:1", out)

    def test_worktree_takes_names_from_the_main_checkout(self):
        repo, git = self._repo()
        shutil.copytree(self.people, os.path.join(repo, "people"))
        tree = os.path.join(self.tmp, "tree")
        git("worktree", "add", "-q", tree)
        with open(os.path.join(tree, "doc.md"), "a") as f:
            f.write("Rivera\n")
        code, out = self._main("--tracked", root=tree)
        self.assertEqual(code, 1)
        self.assertIn("Names came from", out)

    def test_license_is_skipped_until_it_changes(self):
        repo, git = self._repo()
        shutil.copytree(self.people, os.path.join(repo, "people"))
        path = os.path.join(repo, "LICENSE")
        with open(path, "w") as f:
            f.write("Copyright (c) Rivera\n")
        git("add", "LICENSE")
        git("commit", "-qm", "license")
        code, out = self._main("--tracked", root=repo)
        self.assertEqual(code, 0, out)
        self.assertIn("Skipped LICENSE", out)
        self.assertEqual(self._main(path, root=repo)[0], 1)  # named outright
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        with open(path, "a") as f:
            f.write("and others\n")
        self.assertEqual(self._main("--tracked", root=repo)[0], 1)  # edited
        git("commit", "-qam", "edit")
        self.assertEqual(self._main("--tracked", root=repo)[0], 1)  # committed, not yet on origin/main

    def test_new_license_is_scanned(self):
        repo, git = self._repo()
        shutil.copytree(self.people, os.path.join(repo, "people"))
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        with open(os.path.join(repo, "LICENSE"), "w") as f:
            f.write("Copyright (c) Rivera\n")
        self.assertEqual(self._main("--tracked", root=repo)[0], 1)

    def test_says_so_when_names_were_not_checked(self):
        repo, _ = self._repo()
        code, out = self._main("--tracked", root=repo)
        self.assertEqual(code, 0)
        self.assertIn("names were NOT checked", out)

    def test_needs_paths_or_tracked(self):
        for argv in ([], ["--tracked", "x.md"]):
            with self.assertRaises(SystemExit) as e, contextlib.redirect_stderr(io.StringIO()):
                lc.main(argv)
            self.assertEqual(e.exception.code, 2)

    def test_clean_text(self):
        self.assertFalse(self._scan("Person A agreed to send Colleague B the draft by Friday."))


if __name__ == "__main__":
    unittest.main()
