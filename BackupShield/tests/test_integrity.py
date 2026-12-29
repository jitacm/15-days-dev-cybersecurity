"""Integrity tests using isolated storage and synthetic content."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.backup import BackupError, create_backup, list_backups, restore_backup, verify_backup
from src.integrity import record_path


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        root = Path(workspace.name)
        self.source = root / "source"
        (self.source / "nested").mkdir(parents=True)
        (self.source / "note.txt").write_bytes(b"fictional training note")
        (self.source / "nested" / "data.txt").write_bytes(b"sample")
        self.backups = root / "backups"
        mocks = patch.multiple("src.backup", BACKUPS=self.backups,
                               RESTORED=root / "restored")
        mocks.start()
        self.addCleanup(mocks.stop)
        self.backup = create_backup(self.source)
        self.copy = self.backup / "source"

    def test_untouched_backup_matches(self):
        report = verify_backup(self.backup.name)
        self.assertTrue(report.intact)
        self.assertEqual(report.checked, 2)

    def test_reports_changed_missing_and_added_files(self):
        # Same length, so a size comparison alone would miss it.
        (self.copy / "note.txt").write_bytes(b"fictional training n0te")
        (self.copy / "nested" / "data.txt").unlink()
        (self.copy / "extra.txt").write_bytes(b"")
        report = verify_backup(self.backup.name)
        self.assertFalse(report.intact)
        self.assertEqual(report.changed, ["source/note.txt"])
        self.assertEqual(report.missing, ["source/nested/data.txt"])
        self.assertEqual(report.added, ["source/extra.txt"])

    def test_backup_without_record_is_not_judged(self):
        record_path(self.backup).unlink()
        self.assertIsNone(verify_backup(self.backup.name))

    def test_damaged_records_are_refused(self):
        digest = "0" * 64
        for text in ("", "not json", "[]", '{"algorithm": "sha256"}',
                     json.dumps({"algorithm": "md5", "files": {"a": digest}}),
                     json.dumps({"algorithm": "sha256", "files": {"a": 5}}),
                     json.dumps({"algorithm": "sha256", "files": {"a": "abc"}})):
            with self.subTest(text=text):
                record_path(self.backup).write_text(text)
                with self.assertRaises(BackupError):
                    verify_backup(self.backup.name)

    def test_verification_changes_nothing_and_restore_still_works(self):
        before = record_path(self.backup).read_bytes()
        verify_backup(self.backup.name)
        self.assertEqual(record_path(self.backup).read_bytes(), before)
        self.assertEqual(list_backups(), [self.backup])
        restored = restore_backup(self.backup.name)
        self.assertEqual([item.name for item in restored.iterdir()], ["source"])

    def test_failed_backup_leaves_no_record(self):
        before = sorted(self.backups.iterdir())
        with patch("src.backup.Path.rename", side_effect=OSError):
            with self.assertRaises(BackupError):
                create_backup(self.source)
        self.assertEqual(sorted(self.backups.iterdir()), before)

    def test_unknown_backup_is_refused(self):
        with self.assertRaises(BackupError):
            verify_backup("../source")

    @unittest.skipUnless(os.name == "posix", "Needs local symlink support")
    def test_file_replaced_by_link_is_reported(self):
        (self.copy / "note.txt").unlink()
        (self.copy / "note.txt").symlink_to(self.source / "note.txt")
        self.assertEqual(verify_backup(self.backup.name).changed, ["source/note.txt"])


if __name__ == "__main__":
    unittest.main()
