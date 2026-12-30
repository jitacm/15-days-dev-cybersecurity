"""Generate real PNG charts and structured packet metadata reports."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .utils import ROOT, report_dir, write_csv, write_json


def charts(result: dict, directory: Path) -> Path:
    """Draw exclusive protocol, volume and endpoint frequency charts."""

    def draw(filename, labels, values, xlabel, ylabel, title, numeric=False):
        fig, ax = plt.subplots(figsize=(9, 4.6), constrained_layout=True)
        ax.bar(
            labels,
            values,
            color="#008d73",
            width=result["summary"]["interval_seconds"] * 0.8 if numeric else 0.7,
        )
        ax.set(xlabel=xlabel, ylabel=ylabel, title=title)
        ax.grid(axis="y", alpha=0.2)
        if not numeric:
            ax.tick_params(axis="x", rotation=25)
        fig.savefig(directory / filename, dpi=130)
        plt.close(fig)

    protocols = result["protocols"]
    draw(
        "protocols.png",
        [r["protocol"] for r in protocols],
        [r["packets"] for r in protocols],
        "Exclusive protocol category",
        "Packets",
        "Protocol distribution",
    )
    for field, title in [
        ("packets", "Packet volume"),
        ("bytes", "Captured traffic volume"),
    ]:
        draw(
            f"{field}_timeline.png",
            [r["start_s"] for r in result["timeline"]],
            [r[field] for r in result["timeline"]],
            "Seconds from capture start",
            field.capitalize(),
            title,
            numeric=True,
        )
    group = result["communications"][:10]
    draw(
        "communications.png",
        [f"{r['source']} → {r['destination']}" for r in group],
        [r["packets"] for r in group],
        "Directed endpoint pair (top 10)",
        "Packets",
        "Communication frequency",
    )
    return directory


def export(result: dict, base: Path = ROOT / "reports") -> Path:
    directory = report_dir(base)
    write_json(
        directory / "analysis.json",
        {k: v for k, v in result.items() if k != "metadata"},
    )
    write_csv(
        directory / "packets.csv",
        result["metadata"],
        [
            "number",
            "timestamp",
            "source",
            "destination",
            "protocol",
            "source_port",
            "destination_port",
            "length",
        ],
    )
    charts(result, directory)
    return directory
