"""Typed evidence and timestamped event records."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Evidence:
    identifier: str
    relative_path: str
    expected_sha256: str
    path: Path


@dataclass(frozen=True)
class Event:
    timestamp: str
    evidence: str
    category: str
    description: str
