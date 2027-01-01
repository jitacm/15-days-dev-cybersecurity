"""Export local comparison findings and inventory."""

from pathlib import Path

from .utils import ROOT, report_dir, write_csv, write_json


def export(result, base: Path = ROOT / "reports") -> Path:
    destination = report_dir(base)
    write_json(destination / "analysis.json", result)
    write_csv(
        destination / "findings.csv",
        result["findings"],
        ["package", "severity", "indicator", "detail", "action"],
    )
    write_csv(
        destination / "inventory.csv",
        result["dependencies"],
        ["line", "name", "specification", "version", "marker", "issue"],
    )
    return destination
