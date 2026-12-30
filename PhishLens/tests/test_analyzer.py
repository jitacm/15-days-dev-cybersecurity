import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.email_parser import EmailParser
from src.reporter import export
from src.risk_engine import RiskEngine
from src.utils import ROOT, read_json


class EmailTests(unittest.TestCase):
    def setUp(self):
        self.engine = RiskEngine(read_json(ROOT / "config/rules.json"))

    def test_all_sample_expectations(self):
        base = ROOT / "data/samples"
        expected = read_json(base / "expected_findings.json")
        for path in sorted(base.glob("*/*")):
            with self.subTest(path=path.name):
                email = EmailParser().parse(path)
                result = self.engine.analyze(email)
                keys = {f.indicator for f in result["findings"]}
                self.assertEqual(set(expected[path.name]), keys)
                if path.parent.name == "normal":
                    self.assertFalse(keys)
                self.assertLessEqual(result["score"], 100)

    def test_private_report_and_no_overwrite(self):
        source = ROOT / "data/samples/review_required/reply-mismatch.eml"
        original = source.read_bytes()
        result = self.engine.analyze(EmailParser().parse(source))
        with TemporaryDirectory() as folder:
            a = export(result, Path(folder))
            b = export(result, Path(folder))
            self.assertNotEqual(a, b)
            self.assertNotIn("reply@example.org", (a / "analysis.json").read_text())
        self.assertEqual(source.read_bytes(), original)

    def test_missing_file(self):
        with self.assertRaises(ValueError):
            EmailParser().parse(Path("absent.eml"))

    def test_url_structures_and_score_cap(self):
        from src.models import EmailRecord

        email = EmailRecord(
            sender="invalid",
            reply_to="invalid",
            subject="Urgent account suspension verification required unexpected payment",
            body="personal information",
            links=[
                ("https://example.org/a", "https://example.org/b"),
                ("", "http:///missing"),
                ("", "http://example.net/path"),
            ],
            attachments=["sample.pdf.exe"],
        )
        result = self.engine.analyze(email)
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["severity"], "HIGH")
        self.assertTrue(
            {"display_mismatch", "invalid_url", "http_url"}.issubset(
                {finding.indicator for finding in result["findings"]}
            )
        )
