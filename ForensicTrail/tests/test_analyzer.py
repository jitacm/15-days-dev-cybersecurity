import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.analyzer import CaseAnalyzer
from src.evidence_parser import CaseParser, local_reference
from src.reporter import export
from src.utils import ROOT


class CaseTests(unittest.TestCase):
    def analyze(self, name):
        return CaseAnalyzer().analyze(
            CaseParser().parse(ROOT / "data/samples/case" / name)
        )

    def test_valid_case(self):
        result = self.analyze("case.json")
        self.assertEqual(result["summary"]["evidence_requiring_review"], 0)
        self.assertEqual(result["summary"]["custody_requiring_review"], 0)
        stamps = [row["timestamp"] for row in result["timeline"]]
        self.assertEqual(stamps, sorted(stamps))

    def test_review_case(self):
        result = self.analyze("case-review.json")
        self.assertEqual(result["summary"]["evidence_requiring_review"], 1)
        self.assertEqual(result["summary"]["custody_requiring_review"], 2)

    def test_path_escape(self):
        with self.assertRaises(ValueError):
            local_reference(Path.cwd(), "../other.txt")

    def test_export_privacy(self):
        result = self.analyze("case.json")
        with TemporaryDirectory() as folder:
            destination = export(result, Path(folder))
            self.assertNotIn("description", (destination / "timeline.csv").read_text())
            self.assertTrue((destination / "integrity.csv").is_file())

    def test_timezone_normalization_and_rejection(self):
        from src.evidence_parser import normalize_timestamp

        self.assertEqual(
            normalize_timestamp("2026-12-30T10:00:00+05:30"),
            "2026-12-30T04:30:00.000000+00:00",
        )
        with self.assertRaises(ValueError):
            normalize_timestamp("2026-12-30T10:00:00")
