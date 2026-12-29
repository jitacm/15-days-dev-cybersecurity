"""BackupShield starter CLI."""

from pathlib import Path

from src.backup import (BackupError, backup_storage_summary, create_backup,
                        list_backups, restore_backup)
from src.display import show_backups

ROOT = Path(__file__).resolve().parent
MENU = """
1. Create backup
2. Back up sample folder
3. List backups
4. Restore backup to a new folder
5. Show storage usage summary
6. Exit
"""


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
                backups = list_backups()
                show_backups(backups)
                if not backups:
                    continue
                selected = input("Backup number: ").strip()
                if not selected.isascii() or not selected.isdecimal() or len(selected) > 10:
                    print("Invalid backup number.")
                    continue
                number = int(selected)
                if not 1 <= number <= len(backups):
                    print("Invalid backup number.")
                    continue
                result = restore_backup(backups[number - 1].name)
                print(f"Restored copy: restored/{result.name}")
            elif choice == "5":
                count, files, size = backup_storage_summary()
                print("Completed backups:", count)
                print("Regular files:", files)
                print(f"Total apparent size: {size:,} bytes")
                print("Note: apparent size is the sum of file lengths, not allocated disk space.")
            elif choice == "6":
                print("Goodbye.")
                return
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
