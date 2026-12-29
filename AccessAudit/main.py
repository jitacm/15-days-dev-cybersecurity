"""AccessAudit starter CLI."""

from pathlib import Path

from src.auditor import AuditError, scan_directory, summarize
from src.display import show_results, show_summary

ROOT = Path(__file__).resolve().parent
MENU = """
1. Scan directory
2. Scan sample directory
3. View latest summary
4. Exit
"""


def main() -> None:
    print("AccessAudit | File Permission Security Analyzer")
    print("Read-only local audit. Inspect only authorized directories.")
    print("Warnings require review; they are not proof of vulnerability.")
    latest = None
    while True:
        try:
            print(MENU)
            choice = input("Choose: ").strip()
            if choice in ("1", "2"):
                latest = None
                if choice == "1":
                    raw = input("Directory path: ").strip()
                    if not raw:
                        print("Enter a directory path.")
                        continue
                    try:
                        path = Path(raw).expanduser()
                    except RuntimeError:
                        # pathlib raises this when "~" or "~name" has no home.
                        print("Scan failed: unable to resolve the home directory.")
                        continue
                else:
                    path = ROOT / "samples"
                results, skipped = scan_directory(path)
                latest = summarize(results, skipped)
                show_results(results)
                show_summary(latest)
            elif choice == "3":
                if latest is None:
                    print("Run a successful scan first.")
                else:
                    show_summary(latest)
            elif choice == "4":
                print("Goodbye.")
                return
            else:
                print("Invalid choice.")
        except (AuditError, OSError, ValueError) as error:
            print(f"Scan failed: {error}" if isinstance(error, AuditError)
                  else "Scan failed: check the path and permissions.")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return


if __name__ == "__main__":
    main()
