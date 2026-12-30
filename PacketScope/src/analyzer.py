"""Summarize capture activity in single-count protocol and time buckets."""

from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import asdict
from math import floor

from .models import PacketRecord


class TrafficAnalyzer:
    def __init__(self, interval: int, threshold: int):
        if (
            type(interval) is not int
            or type(threshold) is not int
            or interval < 1
            or threshold < 1
        ):
            raise ValueError("Interval and threshold must be positive integers.")
        self.interval, self.threshold = interval, threshold

    def analyze(self, packets: Iterable[PacketRecord]) -> dict:
        rows = [asdict(p) for p in packets]
        if not rows:
            raise ValueError("No packets to analyze.")
        start = min(p["timestamp"] for p in rows)
        end = max(p["timestamp"] for p in rows)
        duration = end - start
        protocols = Counter(p["protocol"] for p in rows)
        pairs = defaultdict(lambda: {"packets": 0, "bytes": 0, "protocols": Counter()})
        bins = defaultdict(lambda: [0, 0])
        total_bytes = sum(p["length"] for p in rows)
        for row in rows:
            pair = pairs[row["source"], row["destination"]]
            pair["packets"] += 1
            pair["bytes"] += row["length"]
            pair["protocols"][row["protocol"]] += 1
            bucket = floor((row["timestamp"] - start) / self.interval)
            bins[bucket][0] += 1
            bins[bucket][1] += row["length"]
        communications = [
            {
                "source": a,
                "destination": b,
                "packets": v["packets"],
                "bytes": v["bytes"],
                "protocols": dict(v["protocols"]),
            }
            for (a, b), v in sorted(
                pairs.items(), key=lambda pair: (-pair[1]["packets"], pair[0])
            )
        ]
        timeline = [
            {
                "start_s": k * self.interval,
                "packets": v[0],
                "bytes": v[1],
                "threshold": self.threshold,
                "status": "REVIEW REQUIRED"
                if v[0] > self.threshold
                else "INFORMATIONAL",
            }
            for k, v in sorted(bins.items())
        ]
        return {
            "summary": {
                "packets": len(rows),
                "captured_bytes": total_bytes,
                "duration_s": round(duration, 6),
                "average_packet_bytes": round(total_bytes / len(rows), 3),
                "average_bytes_per_second": round(total_bytes / duration, 3)
                if duration
                else None,
                "unique_endpoints": len(
                    {p[k] for p in rows for k in ("source", "destination")}
                    - {"unknown"}
                ),
                "most_frequent_protocol": protocols.most_common(1)[0][0],
                "interval_seconds": self.interval,
            },
            "protocols": [
                {"protocol": k, "packets": v} for k, v in sorted(protocols.items())
            ],
            "communications": communications,
            "timeline": timeline,
            "metadata": rows,
            "note": "Volume is context-dependent; observations are not attack conclusions.",
        }
