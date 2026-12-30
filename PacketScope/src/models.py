"""Capture metadata and exclusive protocol classification."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PacketRecord:
    number: int
    timestamp: float
    source: str
    destination: str
    protocol: str
    source_port: int | None
    destination_port: int | None
    length: int
