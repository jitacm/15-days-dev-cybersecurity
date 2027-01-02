"""Read synthetic case manifests and events without modifying evidence."""

import csv
import re
from datetime import datetime, timezone
from pathlib import Path

from .models import Event, Evidence
from .utils import input_file, read_json


def local_reference(base: Path, value: str) -> Path:
    """Reject absolute paths, path traversal and symlinks escaping a case."""
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ValueError("Case reference must be a relative path inside the case.")
    resolved = (base / relative).resolve()
    if not resolved.is_relative_to(base.resolve()):
        raise ValueError("Case reference escapes its directory.")
    return resolved


def normalize_timestamp(value: str) -> str:
    """Normalize timezone-aware ISO-8601 timestamps to UTC."""
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Event timestamp requires an explicit timezone.")
    return stamp.astimezone(timezone.utc).isoformat(timespec="microseconds")


class CaseParser:
    """Validate and load local case metadata."""

    def parse(self, path: Path) -> tuple:
        path = input_file(path, {".json"})
        case = read_json(path)
        if (
            not isinstance(case, dict)
            or not isinstance(case.get("case_id"), str)
            or not case["case_id"]
        ):
            raise ValueError("Case requires a nonempty case_id.")
        evidence = []
        ids = set()
        if not isinstance(case.get("evidence"), list) or not case["evidence"]:
            raise ValueError("Case requires evidence entries.")
        for entry in case["evidence"]:
            identifier, relative, digest = entry["id"], entry["path"], entry["sha256"]
            if not isinstance(identifier, str) or not identifier or identifier in ids:
                raise ValueError("Evidence IDs must be unique nonempty strings.")
            if not re.fullmatch(r"[a-fA-F0-9]{64}", digest):
                raise ValueError(
                    "Expected SHA-256 must contain 64 hexadecimal characters."
                )
            ids.add(identifier)
            evidence.append(
                Evidence(
                    identifier,
                    relative,
                    digest.lower(),
                    local_reference(path.parent, relative),
                )
            )
        event_path = input_file(local_reference(path.parent, case["events"]), {".csv"})
        events = []
        with event_path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if not {"timestamp", "evidence", "category", "description"}.issubset(
                reader.fieldnames or []
            ):
                raise ValueError("Invalid event CSV header.")
            for row in reader:
                if row["evidence"] not in ids:
                    raise ValueError("Event refers to unknown evidence.")
                if not all(
                    isinstance(row[k], str)
                    for k in ("timestamp", "category", "description")
                ):
                    raise ValueError("Event contains missing columns.")
                events.append(
                    Event(
                        normalize_timestamp(row["timestamp"]),
                        row["evidence"],
                        row["category"],
                        row["description"],
                    )
                )
        ledger_path = input_file(
            local_reference(path.parent, case["custody"]), {".json"}
        )
        ledger = read_json(ledger_path)
        if not isinstance(ledger, list):
            raise ValueError("Custody ledger must be a list.")
        return (
            case["case_id"],
            evidence,
            sorted(events, key=lambda e: e.timestamp),
            ledger,
        )
