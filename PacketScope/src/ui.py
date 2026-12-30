"""Simple cross-platform terminal presentation and navigation."""

import argparse
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from .utils import display, table

CONSOLE = Console(markup=False, highlight=False)
THEMES = {
    "PhishLens": "bright_cyan",
    "PacketScope": "bright_green",
    "DependencyGuard": "bright_magenta",
    "ForensicTrail": "cyan",
    "FirewallLab": "bright_yellow",
}


def notice(message, style=""):
    """Print a status message with literal, sanitized text."""
    CONSOLE.print(Text(display(message), style=style))


def show(value) -> None:
    """Render a report view as text and tables."""
    if isinstance(value, list):
        table(value, CONSOLE)
    elif isinstance(value, dict):
        for key, item in value.items():
            if isinstance(item, list):
                CONSOLE.print(Text(f"\n{display(key)}", style="bold"))
                table(item, CONSOLE) if all(
                    isinstance(row, dict) for row in item
                ) else notice(item)
            else:
                notice(f"{display(key)}: {display(item)}")
    else:
        notice(value)


def run(
    title, tagline, description, default, load, views, export, summary, actions=None
) -> None:
    """Handle command flags and interactive navigation; never execute inputs."""
    parser = argparse.ArgumentParser(description=description)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--input", type=Path, help="Local input path")
    group.add_argument("--sample", action="store_true", help="Analyze packaged sample")
    parser.add_argument(
        "--export", action="store_true", help="Save report with batch mode"
    )
    args = parser.parse_args()
    if args.input or args.sample:
        try:
            data = load(args.input or default)
            show(summary(data))
            if args.export:
                notice(f"SUCCESS | Reports: {export(data)}", "green")
        except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
            parser.exit(2, f"ERROR | {display(exc)}\n")
        return
    if args.export:
        parser.error("--export requires --input or --sample")
    data = None
    actions = actions or {}
    while True:
        CONSOLE.print(
            Panel(
                Text(f"{tagline}\n{description}"),
                title=title,
                border_style=THEMES[title],
            )
        )
        print("1. " + views[0][0])
        for index, (label, _) in enumerate(views[1:], 2):
            print(f"{index}. {label}")
        print(f"{len(views) + 1}. Export Report")
        print(f"{len(views) + 2}. Exit")
        try:
            choice = int(input("Select an option: ").strip())
            if choice == len(views) + 2:
                print("INFO | Session closed.")
                return
            if choice == 1:
                raw = input(f"Local path [Enter for {default.name}]: ").strip()
                data = None
                data = load(Path(raw) if raw else default)
                notice("SUCCESS | Input loaded and analyzed.", "green")
            elif not 2 <= choice <= len(views) + 1:
                notice("ERROR | Unknown menu option.", "red")
            elif data is None:
                notice("REVIEW REQUIRED | Load an input first.", "yellow")
            elif choice == len(views) + 1:
                if input("Generate a new local report? [y/N]: ").lower() == "y":
                    notice(f"SUCCESS | Reports: {export(data)}", "green")
            elif choice in actions:
                notice(f"SUCCESS | {actions[choice](data)}", "green")
            else:
                show(views[choice - 1][1](data))
        except (EOFError, KeyboardInterrupt):
            print("\nINFO | Session closed.")
            return
        except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
            notice(f"ERROR | {display(exc)}", "red")
