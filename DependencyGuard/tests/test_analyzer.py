import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.analyzer import DependencyAnalyzer
from src.manifest_parser import ManifestParser
from src.reporter import export
from src.utils import ROOT, read_json


class DependencyTests(unittest.TestCase):
    def setUp(self):
        self.engine = DependencyAnalyzer(
            read_json(ROOT / "data/samples/advisories.json")
        )

    def test_review_manifest(self):
        result = self.engine.analyze(
            ManifestParser().parse(ROOT / "data/samples/requirements-review.txt")
        )
        indicators = {f["indicator"] for f in result["findings"]}
        self.assertTrue(
            {
                "EDU-2026-001",
                "EDU-2026-002",
                "unpinned",
                "conditional",
                "duplicate",
                "unsupported",
            }.issubset(indicators)
        )
        self.assertEqual(result["summary"]["declarations"], 8)

    def test_reference_boundary(self):
        result = self.engine.analyze(
            ManifestParser().parse(ROOT / "data/samples/requirements-reference.txt")
        )
        self.assertFalse(result["findings"])

    def test_inventory_report(self):
        source = ROOT / "data/samples/inventory.json"
        before = source.read_bytes()
        result = self.engine.analyze(ManifestParser().parse(source))
        self.assertIn("EDU-2026-001", {f["indicator"] for f in result["findings"]})
        with TemporaryDirectory() as folder:
            destination = export(result, Path(folder))
            self.assertTrue((destination / "inventory.csv").is_file())
        self.assertEqual(source.read_bytes(), before)

    def test_url_never_evaluated(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "requirements.txt"
            path.write_text("example @ https://example.org/demo.whl")
            row = ManifestParser().parse(path)[0]
            self.assertIsNone(row.version)
            self.assertTrue(row.issue)

    def test_exact_advisory_boundary(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "requirements.txt"
            path.write_text("campus-parser==2.2")
            results = self.engine.analyze(ManifestParser().parse(path))
            self.assertNotIn(
                "EDU-2026-001", {f["indicator"] for f in results["findings"]}
            )
