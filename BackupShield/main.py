"""BackupShield starter CLI."""

from pathlib import Path

from src.backup import (BackupError, create_backup, list_backups, restore_backup,
                        verify_backup)
from src.display import show_backups, show_integrity

ROOT = Path(__file__).resolve().parent
MENU = """
1. Create backup
2. Back up sample folder
3. List backups
4. Restore backup to a new folder
5. Exit
6. Verify backup integrity
"""


def choose_backup() -> str | None:
    """Show the numbered list and return the chosen backup ID."""
    backups = list_backups()
    show_backups(backups)
    if not backups:
        return None
    selected = input("Backup number: ").strip()
    if (selected.isascii() and selected.isdecimal() and len(selected) <= 10
            and 1 <= int(selected) <= len(backups)):
        return backups[int(selected) - 1].name
    print("Invalid backup number.")
    return None


def main() -> None:
    print("BackupShield | Local Backup Management")
    print("Use authorized files only. Backups are unencrypted local copies.")
    print("Restore always creates a separate folder.")
    while True:
        try:
            print(MENU)
            choice = input("Choose: ").strip()
            if choice in ("1", "2"):
                if choice == "1":
                    raw = input("File or folder path: ").strip()
                    if not raw:
                        print("Enter a file or folder path.")
                        continue
                    path = Path(raw).expanduser()
                else:
                    path = ROOT / "samples"
                result = create_backup(path)
                print(f"Backup created: backups/{result.name}")
            elif choice == "3":
                show_backups(list_backups())
            elif choice == "4":
                name = choose_backup()
                if name is not None:
                    result = restore_backup(name)
                    print(f"Restored copy: restored/{result.name}")
            elif choice == "5":
                print("Goodbye.")
                return
            elif choice == "6":
                name = choose_backup()
                if name is not None:
                    show_integrity(verify_backup(name))
            else:
                print("Invalid choice.")
        except BackupError as error:
            print(f"Error: {error}")
        except (OSError, ValueError, RuntimeError):
            print("Error: check the selected path and permissions.")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return


if __name__ == "__main__":
    main()
