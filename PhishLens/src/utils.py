"""Shared local input, presentation and output helpers."""

import csv
import json
import re
import unicodedata
from pathlib import Path
from tempfile import mkdtemp

from rich.console import Console
from rich.table import Table
from rich.text import Text

ROOT = Path(__file__).resolve().parents[1]


def input_file(value: str | Path, suffixes: set[str]) -> Path:
    """Validate a readable regular input file without modifying it."""
    path = Path(value).expanduser()
    if not path.is_file() or path.suffix.lower() not in suffixes:
        raise ValueError(f"Expected a readable {', '.join(sorted(suffixes))} file.")
    with path.open("rb"):
        pass
    return path


def read_json(path: Path):
    """Read a local JSON document."""
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def display(value: object, limit: int = 3000) -> str:
    """Render untrusted data without terminal control characters or live URLs."""
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", str(value))
    text = "".join(" " if unicodedata.category(c) in {"Cc", "Cf"} else c for c in text)
    text = re.sub(
        r"(?i)https?://[^\s<>]+",
        lambda m: m.group().replace("://", "[:]//").replace(".", "[.]"),
        text,
    )
    return text if len(text) <= limit else text[: limit - 3] + "..."


def table(rows: list[dict], console: Console | None = None) -> None:
    """Show safe text with wrapping; never interpret untrusted data as markup."""
    console = console or Console(markup=False, highlight=False)
    if not rows:
        console.print("INFORMATIONAL | No records in this view.")
        return
    columns = list(rows[0])
    view = Table(show_lines=True, header_style="bold", expand=True)
    for key in columns:
        view.add_column(key.replace("_", " ").title(), overflow="fold")
    colors = {
        "HIGH": "bold red",
        "MEDIUM": "yellow",
        "LOW": "green",
        "REVIEW REQUIRED": "bold yellow",
        "INFORMATIONAL": "cyan",
        "ALLOW": "green",
        "DENY": "red",
        "MATCH": "green",
    }
    for row in rows:
        values = [display(row.get(key, "")) for key in columns]
        view.add_row(*(Text(value, style=colors.get(value, "")) for value in values))
    console.print(view)


def report_dir(base: Path = ROOT / "reports") -> Path:
    """Allocate a fresh report folder, never overwriting a previous report."""
    base.mkdir(parents=True, exist_ok=True)
    return Path(mkdtemp(prefix="run-", dir=base))


def write_json(path: Path, data: object) -> None:
    """Write a machine-readable report."""
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=True)
        stream.write("\n")


def csv_safe(value: object) -> object:
    """Neutralize spreadsheet formula prefixes in untrusted strings."""
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    """Export selected fields with spreadsheet injection mitigation."""
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: csv_safe(row.get(key, "")) for key in fields})
