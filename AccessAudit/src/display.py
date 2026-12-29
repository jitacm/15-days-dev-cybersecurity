"""Terminal presentation helpers."""


def safe_text(value: str) -> str:
    """Escape control characters in filenames before displaying them."""
    return "".join(
        char if char.isprintable() else repr(char)[1:-1]
        for char in value
    )


def show_results(results: list[dict]) -> None:
    if not results:
        print("No inspectable entries.")

    for row in results:
        print(
            f"\n{safe_text(row['name'])} | "
            f"{row['kind']} | {row['mode']}"
        )

        for warning in row["warnings"]:
            print(f"  REVIEW: {warning}")

        for recommendation in row.get("recommendations", []):
            print(f"  SUGGESTION: {recommendation}")

        print(f"  {row['note']}")


def show_summary(summary: dict[str, int]) -> None:
    print("\nSCAN SUMMARY")
    for key, count in summary.items():
        print(f"{key.replace('_', ' ').title():<22} {count}")
