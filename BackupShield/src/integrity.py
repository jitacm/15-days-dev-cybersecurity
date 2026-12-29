"""SHA-256 records that show whether a backup changed after it was made."""

import hashlib
import json
import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path

BLOCK = 1024 * 1024
UNSUPPORTED = "link or special file"


@dataclass(frozen=True)
class IntegrityReport:
    """Relative paths that differ from the record."""

    checked: int
    changed: list[str]
    missing: list[str]
    added: list[str]

    @property
    def intact(self) -> bool:
        return not (self.changed or self.missing or self.added)


def record_path(snapshot: Path) -> Path:
    """Keep the record beside the snapshot so its contents stay a plain copy."""
    return snapshot.with_name(snapshot.name + ".sha256.json")


def file_digest(path: Path) -> str:
    """Hash in blocks so large files do not fill memory."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(BLOCK):
            digest.update(block)
    return digest.hexdigest()


def scan(root: Path) -> dict[str, str]:
    """Map each relative path to its digest without following links."""
    found = {}

    def walk_error(error: OSError) -> None:
        raise error

    for directory, dirs, files in os.walk(root, followlinks=False,
                                          onerror=walk_error):
        for name in dirs + files:
            item = Path(directory) / name
            mode = item.lstat().st_mode
            if stat.S_ISDIR(mode):
                continue
            found[item.relative_to(root).as_posix()] = (
                file_digest(item) if stat.S_ISREG(mode) else UNSUPPORTED)
    return found


def write_record(contents: Path, record: Path) -> None:
    """Save digests of contents. Never replace an existing record."""
    data = {"algorithm": "sha256", "files": scan(contents)}
    with record.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, sort_keys=True)


def read_record(record: Path) -> dict[str, str]:
    """Return the recorded digests or raise ValueError if they are unusable."""
    data = json.loads(record.read_text(encoding="utf-8"))
    files = data.get("files") if isinstance(data, dict) else None
    if not isinstance(files, dict) or data.get("algorithm") != "sha256":
        raise ValueError("Unexpected record layout.")
    for digest in files.values():
        if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Unexpected digest in record.")
    return files


def compare(snapshot: Path, record: Path) -> IntegrityReport:
    """Compare a snapshot with its record without changing either one."""
    expected = read_record(record)
    actual = scan(snapshot)
    return IntegrityReport(
        checked=len(expected),
        changed=sorted(path for path in expected.keys() & actual.keys()
                       if expected[path] != actual[path]),
        missing=sorted(expected.keys() - actual.keys()),
        added=sorted(actual.keys() - expected.keys()),
    )
