"""Typed metadata and explainable indicator records."""

from dataclasses import dataclass, field


@dataclass
class EmailRecord:
    sender_name: str = ""
    sender: str = ""
    reply_to: str = ""
    recipient: str = ""
    subject: str = ""
    date: str = ""
    body: str = ""
    attachments: list[str] = field(default_factory=list)
    links: list[tuple[str, str]] = field(default_factory=list)
    defects: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Finding:
    indicator: str
    component: str
    description: str
    points: int
    action: str
