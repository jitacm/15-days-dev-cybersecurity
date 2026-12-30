import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.email_parser import EmailParser
from src.lookalike import decode_host, imitated_domain, one_edit_apart
from src.models import EmailRecord
from src.reporter import export
from src.risk_engine import RiskEngine
from src.utils import ROOT, read_json

TRUSTED = {"example.com", "example.org"}
LETTERS = "characters that look alike"
INSIDE = "the trusted name placed inside another domain"
SPELLING = "a one-character spelling change"


class DomainTests(unittest.TestCase):
    def test_imitations_name_the_domain_and_the_trick(self):
        cases = {
            "examp1e.com": ("example.com", LETTERS),
            "exarnple.org": ("example.org", LETTERS),
            "EXAMP1E.COM": ("example.com", LETTERS),
            "mail.examp1e.com": ("example.com", LETTERS),
            "ex\u0430mple.com": ("example.com", LETTERS),
            "xn--exmple-4nf.com": ("example.com", LETTERS),
            "ex\u00e1mple.com": ("example.com", LETTERS),
            "example.com.login.test": ("example.com", INSIDE),
            "www.example.org.verify.test": ("example.org", INSIDE),
            "exmple.com": ("example.com", SPELLING),
            "examplee.com": ("example.com", SPELLING),
            "exmaple.com": ("example.com", SPELLING),
            "exanple.com": ("example.com", SPELLING),
        }
        for host, expected in cases.items():
            with self.subTest(host=host):
                self.assertEqual(expected, imitated_domain(host, TRUSTED))

    def test_ordinary_domains_do_not_match(self):
        for host in (
            "",
            "example.com",
            "Example.COM",
            "example.com.",
            "mail.example.com",
            "example.net",
            "sample.com",
            "unrelated.net",
            "com",
            "192.0.2.10",
            "xn--.com",
            "xn--a-b-c-9999999999.com",
        ):
            with self.subTest(host=host):
                self.assertIsNone(imitated_domain(host, TRUSTED))

    def test_short_and_single_label_names_skip_the_spelling_rule(self):
        self.assertIsNone(imitated_domain("abd.test", {"abc.test"}))
        self.assertIsNone(imitated_domain("intranet", {"intranets"}))

    def test_no_trusted_domains(self):
        self.assertIsNone(imitated_domain("example.com", set()))

    def test_helpers(self):
        self.assertEqual("ex\u0430mple.com", decode_host("XN--exmple-4nf.com"))
        self.assertTrue(one_edit_apart("abcd", "abdc"))
        self.assertFalse(one_edit_apart("abcd", "abcd"))
        self.assertFalse(one_edit_apart("abcd", "badc"))
        self.assertFalse(one_edit_apart("abcd", "abcdef"))


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.rules = read_json(ROOT / "config/rules.json")
        self.engine = RiskEngine(self.rules)

    def indicators(self, **fields):
        fields.setdefault("sender", "notice@example.com")
        result = self.engine.analyze(EmailRecord(**fields))
        return {finding.indicator for finding in result["findings"]}, result

    def test_imitation_scores_above_an_ordinary_outside_domain(self):
        _, ordinary = self.indicators(sender="a@unrelated.net")
        keys, imitation = self.indicators(sender="a@examp1e.com")
        self.assertEqual({"unexpected_sender", "lookalike_sender"}, keys)
        self.assertEqual(("LOW", 12), (ordinary["severity"], ordinary["score"]))
        self.assertEqual(("MEDIUM", 37), (imitation["severity"], imitation["score"]))

    def test_reply_address_is_checked_once(self):
        keys, _ = self.indicators(reply_to="a@exarnple.com")
        self.assertEqual({"reply_mismatch", "lookalike_reply"}, keys)
        keys, _ = self.indicators(sender="a@examp1e.com", reply_to="b@examp1e.com")
        self.assertNotIn("lookalike_reply", keys)

    def test_unicode_link_is_invalid_and_an_imitation(self):
        keys, _ = self.indicators(links=[("", "https://ex\u0430mple.com/x")])
        self.assertEqual({"invalid_url", "lookalike_url"}, keys)

    def test_repeated_links_count_once(self):
        links = [("", f"https://examp1e.com/{n}") for n in range(5)]
        keys, result = self.indicators(links=links)
        self.assertEqual({"unexpected_url", "lookalike_url"}, keys)
        self.assertEqual(40, result["score"])

    def test_label_without_scheme(self):
        cases = [
            ("www.example.com", "https://example.org/", True),
            ("example.com/help", "https://example.org/", True),
            ("www.unrelated.net", "https://example.org/", True),
            ("www.example.com", "https://example.com/", False),
            ("example.com/help", "https://www.example.com/help", False),
            ("report.pdf", "https://example.org/files/1", False),
            ("Visit example.com today", "https://example.org/", False),
            ("Read more", "https://example.org/", False),
        ]
        for label, target, expected in cases:
            with self.subTest(label=label, target=target):
                keys, _ = self.indicators(links=[(label, target)])
                self.assertEqual(expected, "display_mismatch" in keys)

    def test_weight_comes_from_the_rules(self):
        self.rules["weights"]["lookalike_sender"] = 0
        _, result = self.indicators(sender="a@examp1e.com")
        self.assertEqual(12, result["score"])

    def test_report_leaves_out_the_imitating_domain(self):
        source = ROOT / "data/samples/review_required/lookalike-sender.eml"
        result = self.engine.analyze(EmailParser().parse(source))
        with TemporaryDirectory() as folder:
            report = export(result, Path(folder))
            text = (report / "analysis.json").read_text(encoding="utf-8")
            csv_text = (report / "findings.csv").read_text(encoding="utf-8")
        self.assertNotIn("examp1e", text + csv_text)
        descriptions = [row["description"] for row in json.loads(text)["findings"]]
        self.assertIn(
            f"Sender domain imitates example.com using {LETTERS}.", descriptions
        )


if __name__ == "__main__":
    unittest.main()
