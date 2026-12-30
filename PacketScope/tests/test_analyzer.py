import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.analyzer import TrafficAnalyzer
from src.pcap_parser import CaptureParser
from src.reporter import export
from src.utils import ROOT


class CaptureTests(unittest.TestCase):
    def test_counts_and_volume(self):
        result = TrafficAnalyzer(5, 8).analyze(
            CaptureParser().parse(ROOT / "data/samples/campus.pcap")
        )
        self.assertEqual(result["summary"]["packets"], 30)
        self.assertEqual(sum(r["packets"] for r in result["protocols"]), 30)
        self.assertEqual(sum(r["packets"] for r in result["timeline"]), 30)
        self.assertEqual(
            sum(r["bytes"] for r in result["communications"]),
            result["summary"]["captured_bytes"],
        )
        self.assertEqual(
            {r["protocol"]: r["packets"] for r in result["protocols"]},
            {"TCP": 6, "UDP": 6, "ICMP": 6, "DNS": 6, "ARP": 6},
        )
        self.assertTrue(
            any(r["status"] == "REVIEW REQUIRED" for r in result["timeline"])
        )

    def test_invalid_captures(self):
        for name in ["empty.pcap", "truncated.pcap"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                list(CaptureParser().parse(ROOT / "data/samples" / name))

    def test_reports(self):
        source = ROOT / "data/samples/short.pcap"
        original = source.read_bytes()
        result = TrafficAnalyzer(5, 8).analyze(CaptureParser().parse(source))
        with TemporaryDirectory() as folder:
            destination = export(result, Path(folder))
            self.assertEqual(len(list(destination.glob("*.png"))), 4)
            self.assertTrue((destination / "packets.csv").is_file())
        self.assertEqual(source.read_bytes(), original)

    def test_bad_threshold(self):
        with self.assertRaises(ValueError):
            TrafficAnalyzer(0, 8)

    def test_single_timestamp(self):
        from src.models import PacketRecord

        result = TrafficAnalyzer(5, 8).analyze(
            [
                PacketRecord(
                    1, 1000.0, "192.0.2.1", "198.51.100.2", "TCP", 50000, 443, 60
                )
            ]
        )
        self.assertIsNone(result["summary"]["average_bytes_per_second"])
        self.assertEqual(result["summary"]["captured_bytes"], 60)
