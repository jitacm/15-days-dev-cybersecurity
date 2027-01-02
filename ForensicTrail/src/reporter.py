"""Generate metadata-only evidence and timeline reports."""

from pathlib import Path

from .utils import ROOT, report_dir, write_csv, write_json


def export(result, base: Path = ROOT / "reports") -> Path:
    folder = report_dir(base)
    # Do not copy free-text event descriptions into exported reports.
    redacted = {
        **result,
        "timeline": [
            {k: v for k, v in row.items() if k != "description"}
            for row in result["timeline"]
        ],
    }
    write_json(folder / "case_summary.json", redacted)
    write_csv(
        folder / "integrity.csv",
        result["integrity"],
        ["id", "path", "expected_sha256", "observed_sha256", "status", "detail"],
    )
    write_csv(
        folder / "custody.csv",
        result["custody"],
        ["entry", "timestamp", "evidence", "action", "status", "detail"],
    )
    write_csv(
        folder / "timeline.csv",
        redacted["timeline"],
        ["timestamp", "evidence", "category"],
    )
    return folder
