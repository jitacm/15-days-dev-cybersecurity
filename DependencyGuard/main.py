"""DependencyGuard application entry point."""

from src.analyzer import DependencyAnalyzer
from src.manifest_parser import ManifestParser
from src.reporter import export
from src.ui import run
from src.utils import ROOT, read_json


def load(path):
    settings = read_json(ROOT / "config/settings.json")
    catalog = read_json(ROOT / settings["catalog"])
    return DependencyAnalyzer(catalog).analyze(ManifestParser().parse(path))


def summary(data):
    return {**data["summary"], "note": data["note"]}


if __name__ == "__main__":
    run(
        "DependencyGuard",
        "Know your declared dependencies",
        "Local fictional package advisory comparison.",
        ROOT / "data/samples/requirements-review.txt",
        load,
        [
            ("Load Local Manifest", None),
            ("View Dependency Inventory", lambda d: d["dependencies"]),
            (
                "Review Advisory Matches",
                lambda d: [
                    f for f in d["findings"] if f["indicator"].startswith("EDU-")
                ],
            ),
            (
                "Review Declaration Quality",
                lambda d: [
                    f
                    for f in d["findings"]
                    if f["indicator"]
                    in {"unsupported", "conditional", "unpinned", "duplicate"}
                ],
            ),
            (
                "Review Reference Versions",
                lambda d: [
                    f for f in d["findings"] if f["indicator"] == "older_reference"
                ],
            ),
            ("View Severity Distribution", lambda d: d["severity"]),
            ("View Full Analysis", lambda d: {**summary(d), "findings": d["findings"]}),
        ],
        export,
        summary,
    )
