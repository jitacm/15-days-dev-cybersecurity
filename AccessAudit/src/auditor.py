"""Read-only, non-recursive inspection of local filesystem mode bits."""

import os
import stat
from pathlib import Path


class AuditError(Exception):
    """An actionable scan error."""


def audit_entry(path: Path) -> dict:
    """Inspect mode bits without following links or modifying a file."""
    metadata = path.lstat()
    mode = metadata.st_mode
    if stat.S_ISLNK(mode):
        return {"name": path.name, "kind": "link", "mode": "-",
                "warnings": [], "note": "Symbolic link: not followed."}
    if stat.S_ISDIR(mode):
        kind = "directory"
    elif stat.S_ISREG(mode):
        kind = "file"
    else:
        return {"name": path.name, "kind": "special", "mode": "-",
                "warnings": [], "note": "Special file: not inspected."}

    warnings = []
    if os.name == "posix":
        if mode & stat.S_IWOTH:
            warnings.append("Other users can write (review whether intended)")
            if kind == "directory" and not mode & stat.S_ISVTX:
                warnings.append("No sticky bit: others may delete or rename files here")
        if mode & stat.S_IWGRP:
            warnings.append("Group can write (review group membership)")
        if kind == "file" and mode & stat.S_ISUID:
            warnings.append("Set-user-ID bit is present (review necessity)")
        if kind == "file" and mode & stat.S_ISGID:
            warnings.append("Set-group-ID bit is present (review necessity)")
        note = "POSIX mode bits only; not a complete access decision."
    else:
        note = "Mode bits are approximate on this OS; ACLs are not evaluated."
    return {"name": path.name, "kind": kind, "mode": stat.filemode(mode),
            "warnings": warnings, "note": note}


def scan_directory(directory: Path) -> tuple[list[dict], int]:
    """Scan direct children only, counting inaccessible entries separately."""
    if directory.is_symlink() or not directory.is_dir():
        raise AuditError("Select an existing, non-symlink directory.")
    try:
        entries = sorted(directory.iterdir(), key=lambda path: path.name.casefold())
    except (OSError, ValueError) as exc:
        raise AuditError("Unable to list the directory.") from exc
    results = []
    skipped = 0
    for entry in entries:
        try:
            results.append(audit_entry(entry))
        except OSError:
            skipped += 1
    return results, skipped


def summarize(results: list[dict], skipped: int) -> dict[str, int]:
    """Produce counts from the latest completed scan."""
    return {
        "files": sum(row["kind"] == "file" for row in results),
        "directories": sum(row["kind"] == "directory" for row in results),
        "links_or_special": sum(row["kind"] in ("link", "special") for row in results),
        "review_entries": sum(bool(row["warnings"]) for row in results),
        "unreadable": skipped,
    }
