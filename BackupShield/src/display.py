"""Simple presentation helpers."""

from pathlib import Path

from src.integrity import IntegrityReport


def printable(text: str) -> str:
    """Escape control characters that could disturb the terminal."""
    return "".join(char if char.isprintable() else repr(char)[1:-1]
                   for char in text)


def show_backups(backups: list[Path]) -> None:
    if not backups:
        print("No completed backups.")
    for number, backup in enumerate(backups, 1):
        # IDs are produced by the application; escape unexpected control text.
        print(f"{number}. {printable(backup.name)}")


def show_integrity(report: IntegrityReport | None) -> None:
    if report is None:
        print("No integrity record. This backup cannot be verified.")
        return
    for label, paths in (("Changed", report.changed), ("Missing", report.missing),
                         ("Added", report.added)):
        for path in paths:
            print(f"{label}: {printable(path)}")
    if report.intact:
        print(f"Backup matches its record. Files checked: {report.checked}")
    else:
        print("Backup does not match its record.")
