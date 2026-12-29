"""Local copy-based backups and non-overwriting restores."""

import os
import shutil
import stat
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKUPS = ROOT / "backups"
RESTORED = ROOT / "restored"


class BackupError(Exception):
    """Safe, readable error shown by the CLI."""


def safe_store(root: Path) -> Path:
    """Require a normal directory, not a link to another location."""
    if root.is_symlink():
        raise BackupError("Storage directory must not be a symbolic link.")
    try:
        root.mkdir(mode=0o700, exist_ok=True)
        if not root.is_dir():
            raise BackupError("Storage location is not a directory.")
    except OSError as exc:
        raise BackupError("Unable to prepare storage directory.") from exc
    return root.resolve()


def contains(parent: Path, child: Path) -> bool:
    """Return whether child is the same path as or inside parent."""
    return child == parent or parent in child.parents


def check_tree(source: Path) -> None:
    """Accept regular files/directories only; refuse links and special files."""
    mode = source.lstat().st_mode
    if stat.S_ISLNK(mode):
        raise BackupError("Symbolic links are not supported.")
    if stat.S_ISREG(mode):
        return
    if not stat.S_ISDIR(mode):
        raise BackupError("Only regular files and directories are supported.")

    def walk_error(error: OSError) -> None:
        raise error

    for directory, dirs, files in os.walk(source, followlinks=False, onerror=walk_error):
        for name in dirs + files:
            item = Path(directory) / name
            item_mode = item.lstat().st_mode
            if not (stat.S_ISREG(item_mode) or stat.S_ISDIR(item_mode)):
                raise BackupError("Folder contains a link or special file.")


def copy_item(source: Path, destination: Path) -> None:
    """Copy a preflighted item into a new, empty container."""
    if source.is_dir():
        shutil.copytree(source, destination, copy_function=shutil.copy2)
    else:
        shutil.copy2(source, destination)


def create_backup(source: Path) -> Path:
    """Create a timestamped snapshot containing one file or folder."""
    work = None
    try:
        if source.is_symlink():
            raise BackupError("Symbolic links are not supported.")
        source = source.resolve(strict=True)
        backups = safe_store(BACKUPS)
        restored = safe_store(RESTORED)
        for storage in (backups, restored):
            if contains(source, storage) or contains(storage, source):
                raise BackupError("Source cannot contain or be inside project storage.")
        check_tree(source)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        work = Path(tempfile.mkdtemp(prefix=f"pending_{timestamp}_", dir=backups))
        copy_item(source, work / source.name)
        target = backups / work.name.replace("pending_", "backup_", 1)
        if target.exists() or target.is_symlink():
            raise BackupError("Backup name collision; retry.")
        work.rename(target)
        return target
    except BackupError:
        if work is not None and work.exists():
            shutil.rmtree(work, ignore_errors=True)
        raise
    except (OSError, ValueError, RuntimeError) as exc:
        if work is not None and work.exists():
            shutil.rmtree(work, ignore_errors=True)
        raise BackupError("Backup failed. Check the path, access and free space.") from exc


def list_backups() -> list[Path]:
    """List completed backup folders, excluding pending work and links."""
    backups = safe_store(BACKUPS)
    try:
        return sorted(
            (path for path in backups.iterdir()
             if path.name.startswith("backup_") and not path.is_symlink()
             and path.is_dir()),
            key=lambda path: path.name,
            reverse=True,
        )
    except OSError as exc:
        raise BackupError("Unable to list backups.") from exc


def backup_storage_summary() -> tuple[int, int, int]:
    """Return backup count, regular-file count and apparent bytes.

    File contents are never opened. Symlinks and special files are excluded;
    byte totals reflect logical file sizes, not allocated disk blocks.
    """
    backup_count = 0
    file_count = 0
    total_bytes = 0
    try:
        for snapshot in list_backups():
            backup_count += 1
            for directory, dirs, files in os.walk(snapshot, followlinks=False):
                dirs[:] = [name for name in dirs
                           if not (Path(directory) / name).is_symlink()]
                for name in files:
                    item = Path(directory) / name
                    info = item.lstat()
                    if stat.S_ISREG(info.st_mode):
                        file_count += 1
                        total_bytes += info.st_size
    except OSError as exc:
        raise BackupError("Unable to calculate backup storage usage.") from exc
    return backup_count, file_count, total_bytes


def restore_backup(name: str) -> Path:
    """Copy one listed backup to a new, uniquely named restoration folder."""
    work = None
    try:
        matches = [path for path in list_backups() if path.name == name]
        if len(matches) != 1:
            raise BackupError("Backup not found.")
        snapshot = matches[0]
        items = list(snapshot.iterdir())
        if len(items) != 1:
            raise BackupError("Backup folder has an invalid structure.")
        check_tree(items[0])
        destination_root = safe_store(RESTORED)
        work = Path(tempfile.mkdtemp(prefix="restore_", dir=destination_root))
        copy_item(items[0], work / items[0].name)
        return work
    except BackupError:
        if work is not None and work.exists():
            shutil.rmtree(work, ignore_errors=True)
        raise
    except (OSError, ValueError, RuntimeError) as exc:
        if work is not None and work.exists():
            shutil.rmtree(work, ignore_errors=True)
        raise BackupError("Restore failed. Check access and free space.") from exc
