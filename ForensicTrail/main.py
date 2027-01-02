"""ForensicTrail case review entry point."""

from src.analyzer import CaseAnalyzer
from src.evidence_parser import CaseParser
from src.reporter import export
from src.ui import run
from src.utils import ROOT


def load(path):
    return CaseAnalyzer().analyze(CaseParser().parse(path))


def summary(result):
    return {**result["summary"], "note": result["note"]}


if __name__ == "__main__":
    run(
        "ForensicTrail",
        "Evidence integrity and chronology",
        "Read-only synthetic case review.",
        ROOT / "data/samples/case/case.json",
        load,
        [
            ("Load Case Manifest", None),
            ("View Case Summary", summary),
            ("Verify Evidence Integrity", lambda d: d["integrity"]),
            ("Review Custody Chain", lambda d: d["custody"]),
            ("View UTC Timeline", lambda d: d["timeline"]),
            ("View Event Categories", lambda d: d["categories"]),
            (
                "Review Integrity Exceptions",
                lambda d: {
                    "evidence": [r for r in d["integrity"] if r["status"] != "MATCH"],
                    "custody": [r for r in d["custody"] if r["status"] != "MATCH"],
                },
            ),
        ],
        export,
        summary,
    )
