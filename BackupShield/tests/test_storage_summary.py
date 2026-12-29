"""Storage analytics tests with isolated synthetic backup data."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.backup import backup_storage_summary, create_backup


class StorageSummaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.source = root / "source.txt"
        self.source.write_bytes(b"12345")
        self.backups = root / "backups"
        self.restored = root / "restored"
        patcher = patch.multiple("src.backup", BACKUPS=self.backups,
                                 RESTORED=self.restored)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_empty_storage_returns_zero_totals(self):
        self.assertEqual(backup_storage_summary(), (0, 0, 0))

    def test_summary_counts_regular_files_and_apparent_bytes(self):
        create_backup(self.source)
        folder = Path(self.temp.name) / "folder"
        folder.mkdir()
        (folder / "a.txt").write_bytes(b"123")
        (folder / "b.txt").write_bytes(b"1234567")
        create_backup(folder)
        self.assertEqual(backup_storage_summary(), (2, 3, 15))


if __name__ == "__main__":
    unittest.main()
