"""Export only indicator metadata, not message body, addresses or URLs."""

from dataclasses import asdict
from pathlib import Path

from .utils import ROOT, report_dir, write_csv, write_json


def export(result: dict, base: Path = ROOT / "reports") -> Path:
    destination = report_dir(base)
    rows = [asdict(finding) for finding in result["findings"]]
    write_json(destination / "analysis.json", {**result, "findings": rows})
    write_csv(
        destination / "findings.csv",
        rows,
        ["indicator", "component", "description", "points", "action"],
    )
    return destination
