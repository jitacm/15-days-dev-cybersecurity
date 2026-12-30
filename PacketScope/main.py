"""PacketScope offline capture CLI."""

from src.analyzer import TrafficAnalyzer
from src.pcap_parser import CaptureParser
from src.reporter import charts, export
from src.ui import run
from src.utils import ROOT, read_json, report_dir


def load(path):
    settings = read_json(ROOT / "config/settings.json")
    return TrafficAnalyzer(
        settings["interval_seconds"], settings["packet_threshold"]
    ).analyze(CaptureParser().parse(path))


def summary(result):
    return {**result["summary"], "note": result["note"]}


if __name__ == "__main__":
    run(
        "PacketScope",
        "See the flow, not the payload",
        "Offline packet metadata and traffic analysis.",
        ROOT / "data/samples/campus.pcap",
        load,
        [
            ("Load Offline Capture", None),
            ("View Capture Summary", summary),
            ("View Protocol Distribution", lambda r: r["protocols"]),
            ("View Communication Summary", lambda r: r["communications"]),
            ("Analyze Traffic Timeline", lambda r: r["timeline"]),
            (
                "Review Unusual Traffic Volume",
                lambda r: [
                    t for t in r["timeline"] if t["status"] == "REVIEW REQUIRED"
                ],
            ),
            ("Generate Charts", None),
        ],
        export,
        summary,
        actions={7: lambda r: charts(r, report_dir())},
    )
