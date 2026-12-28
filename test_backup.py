"""Unit tests for the pure helpers in export_backup.py / restore_backup.py.

Stdlib-only, like the scripts themselves:
    python3 -m unittest test_backup
"""

import unittest
from datetime import datetime

from export_backup import stamp_last_backup
from restore_backup import backup_age_note


class StampLastBackup(unittest.TestCase):
    def test_rewrites_only_the_value(self):
        cfg = "# Config\n\n- **Name:** Alice\n- **Last backup:** 2026-07-21 - via export\n- **Timezone:** UTC\n"
        out = stamp_last_backup(cfg, "2026-12-02")
        self.assertEqual(
            out,
            "# Config\n\n- **Name:** Alice\n- **Last backup:** 2026-12-02 - via export\n- **Timezone:** UTC\n",
        )

    def test_never_becomes_a_date(self):
        self.assertEqual(
            stamp_last_backup("- **Last backup:** never\n", "2026-12-02"),
            "- **Last backup:** 2026-12-02\n",
        )

    def test_bold_after_colon_variant(self):
        self.assertEqual(
            stamp_last_backup("**Last backup**: never\n", "2026-12-02"),
            "**Last backup**: 2026-12-02\n",
        )

    def test_disabled_is_left_alone(self):
        cfg = "- **Last backup:** disabled\n"
        self.assertEqual(stamp_last_backup(cfg, "2026-12-02"), cfg)

    def test_missing_field_is_appended(self):
        self.assertEqual(
            stamp_last_backup("- **Name:** Alice", "2026-12-02"),
            "- **Name:** Alice\n- **Last backup:** 2026-12-02\n",
        )

    def test_idempotent(self):
        once = stamp_last_backup("- **Last backup:** never\n", "2026-12-02")
        self.assertEqual(stamp_last_backup(once, "2026-12-02"), once)


class BackupAgeNote(unittest.TestCase):
    NOW = datetime(2026, 12, 2, 9, 0)

    def test_today(self):
        self.assertEqual(
            backup_age_note("2026-12-02T08:00:00", self.NOW), "Backup taken 2026-12-02 (today)."
        )

    def test_recent_has_no_warning(self):
        self.assertNotIn("⚠", backup_age_note("2026-11-25T08:00:00", self.NOW))

    def test_old_backup_warns(self):
        note = backup_age_note("2026-07-21T08:00:00", self.NOW)
        self.assertIn("134 days ago", note)
        self.assertIn("⚠", note)

    def test_unparseable(self):
        self.assertIn("unknown", backup_age_note("", self.NOW))


if __name__ == "__main__":
    unittest.main()
