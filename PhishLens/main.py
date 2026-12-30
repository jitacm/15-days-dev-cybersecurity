"""PhishLens command-line application."""

from dataclasses import asdict

from src.email_parser import EmailParser
from src.reporter import export
from src.risk_engine import RiskEngine
from src.ui import run
from src.utils import ROOT, read_json


def load(path):
    email = EmailParser().parse(path)
    engine = RiskEngine(read_json(ROOT / "config/rules.json"))
    return email, engine, engine.analyze(email)


def rows(items):
    return [asdict(item) for item in items]


def summary(data):
    return {**data[2], "findings": rows(data[2]["findings"])}


def email_summary(data):
    email = data[0]
    return {
        "sender": email.sender,
        "sender name": email.sender_name,
        "reply-to": email.reply_to,
        "recipient": email.recipient,
        "subject": email.subject,
        "date": email.date,
        "body characters": len(email.body),
        "attachments": len(email.attachments),
        "URLs": len(email.links),
        "parser findings": len(email.defects),
    }


def safe_reference(value: str) -> str:
    """Show any URL-like anchor reference as inert text."""
    return value.replace(":", "[:]").replace(".", "[.]")


def url_review(data):
    return {
        "references": [
            {"label": safe_reference(label), "destination": safe_reference(url)}
            for label, url in data[0].links
        ],
        "findings": rows(data[1].urls(data[0])),
    }


def attachment_review(data):
    return {
        "attachment names": [{"filename": name} for name in data[0].attachments],
        "findings": rows(data[1].attachments(data[0])),
    }


if __name__ == "__main__":
    run(
        "PhishLens",
        "Review before you trust",
        "Local explainable email security review.",
        ROOT / "data/samples/review_required/reply-mismatch.eml",
        load,
        [
            ("Load Email", None),
            ("View Email Summary", email_summary),
            ("Analyze Sender Information", lambda d: rows(d[1].sender(d[0]))),
            ("Analyze Message Content", lambda d: rows(d[1].content(d[0]))),
            ("Review URLs", url_review),
            ("Review Attachment Names", attachment_review),
            ("Run Complete Analysis", summary),
        ],
        lambda d: export(d[2]),
        summary,
    )
