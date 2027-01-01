"""Dependency declaration and advisory result data models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Dependency:
    line: int
    name: str
    specification: str
    version: str | None
    marker: str
    issue: str = ""


@dataclass(frozen=True)
class Finding:
    package: str
    severity: str
    indicator: str
    detail: str
    action: str
