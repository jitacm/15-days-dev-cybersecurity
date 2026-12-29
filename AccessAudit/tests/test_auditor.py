"""Starter regression tests with isolated, fictional files."""

import os
import tempfile
import unittest
from pathlib import Path

from src.auditor import (
    AuditError,
    scan_directory,
    summarize,
    recommendations_for,
)


class AuditTests(unittest.TestCase):
    def test_direct_children_and_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "notes.txt").write_text("sample")
            (root / "team").mkdir()
            (root / "team" / "nested.txt").write_text("sample")
            rows, skipped = scan_directory(root)
            summary = summarize(rows, skipped)
            self.assertEqual(summary["files"], 1)
            self.assertEqual(summary["directories"], 1)
            self.assertEqual(skipped, 0)

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(scan_directory(Path(directory)), ([], 0))

    def test_missing_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(AuditError):
                scan_directory(Path(directory) / "missing")

    @unittest.skipUnless(os.name == "posix", "POSIX mode bits")
    def test_warn_world_writable_without_modifying(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fiction.txt"
            path.write_text("fiction")
            path.chmod(0o666)
            rows, skipped = scan_directory(Path(directory))
            self.assertEqual(skipped, 0)
            self.assertTrue(any("Other users" in item for item in rows[0]["warnings"]))
            self.assertEqual(path.stat().st_mode & 0o777, 0o666)
            self.assertEqual(path.read_text(), "fiction")

    @unittest.skipUnless(os.name == "posix", "Needs local symlink support")
    def test_link_not_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "target.txt").write_text("sample")
            (root / "shortcut").symlink_to(root / "target.txt")
            rows, _ = scan_directory(root)
            link = next(row for row in rows if row["name"] == "shortcut")
            self.assertEqual(link["kind"], "link")
            self.assertEqual(link["warnings"], [])

    def test_security_recommendations(self):
        warnings = [
            "Other users can write (review whether intended)",
            "Group can write (review group membership)",
            "Set-user-ID bit is present (review necessity)",
            "Set-group-ID bit is present (review necessity)",
        ]

        recommendations = recommendations_for(warnings)

        self.assertEqual(len(recommendations), 4)
        self.assertTrue(
            any("local user" in item for item in recommendations)
        )
        self.assertTrue(
            any("group member" in item for item in recommendations)
        )

    def test_unknown_warning_has_no_recommendation(self):
        self.assertEqual(
            recommendations_for(["Unknown warning"]),
            [],
        )
if __name__ == "__main__":
    unittest.main()
