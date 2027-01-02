"""Read-only SHA-256 integrity and custody-chain verification."""

import hashlib
import json
from pathlib import Path

from .evidence_parser import normalize_timestamp
from .models import Evidence

GENESIS = "0" * 64


def file_digest(path: Path) -> str:
    """Hash a regular file in bounded blocks."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(65536):
            digest.update(chunk)
    return digest.hexdigest()


def entry_digest(entry: dict) -> str:
    """Hash a canonical JSON record excluding the stored entry digest."""
    fields = {key: value for key, value in entry.items() if key != "entry_hash"}
    canonical = json.dumps(
        fields, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class IntegrityVerifier:
    def verify(self, evidence: list[Evidence]) -> list[dict]:
        rows = []
        for entry in evidence:
            actual = ""
            try:
                if not entry.path.is_file():
                    raise ValueError("Evidence missing or not a regular file.")
                actual = file_digest(entry.path)
                status = (
                    "MATCH" if actual == entry.expected_sha256 else "REVIEW REQUIRED"
                )
                detail = (
                    "Hash matches reference."
                    if status == "MATCH"
                    else "Hash differs from reference."
                )
            except (OSError, ValueError):
                status, detail = "REVIEW REQUIRED", "Evidence unavailable for hashing."
            rows.append(
                {
                    "id": entry.identifier,
                    "path": entry.relative_path,
                    "expected_sha256": entry.expected_sha256,
                    "observed_sha256": actual,
                    "status": status,
                    "detail": detail,
                }
            )
        return rows

    def verify_ledger(self, entries: list, evidence_ids: set[str]) -> list[dict]:
        previous = GENESIS
        previous_time = ""
        chain_valid = True
        rows = []
        for index, entry in enumerate(entries, 1):
            reasons = []
            if not isinstance(entry, dict):
                reasons.append("Entry is not an object.")
                entry = {}
            fields = (
                "timestamp",
                "evidence",
                "actor",
                "action",
                "previous_hash",
                "entry_hash",
            )
            if any(not isinstance(entry.get(k), str) or not entry[k] for k in fields):
                reasons.append("Required custody fields are missing.")
            try:
                stamp = normalize_timestamp(entry.get("timestamp", ""))
                if previous_time and stamp < previous_time:
                    reasons.append("Ledger timestamps are out of order.")
                previous_time = stamp
            except (ValueError, TypeError):
                stamp = ""
                reasons.append("Invalid timestamp.")
            if entry.get("evidence") not in evidence_ids:
                reasons.append("Unknown evidence ID.")
            if entry.get("previous_hash") != previous:
                reasons.append("Previous hash does not match.")
            expected = entry_digest(entry)
            if entry.get("entry_hash") != expected:
                reasons.append("Entry digest mismatch.")
            if not chain_valid:
                reasons.append("Earlier chain entry requires review.")
            chain_valid = chain_valid and not reasons
            rows.append(
                {
                    "entry": index,
                    "timestamp": stamp,
                    "evidence": entry.get("evidence", ""),
                    "action": entry.get("action", ""),
                    "status": "MATCH" if chain_valid else "REVIEW REQUIRED",
                    "detail": " ".join(reasons) if reasons else "Chain link verified.",
                }
            )
            previous = entry.get("entry_hash", "")
        if not entries:
            rows.append(
                {
                    "entry": 0,
                    "timestamp": "",
                    "evidence": "",
                    "action": "",
                    "status": "REVIEW REQUIRED",
                    "detail": "No custody records.",
                }
            )
        return rows
