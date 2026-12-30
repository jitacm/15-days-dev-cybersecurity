"""Independent local rules and educational weighted aggregation."""

import re
from pathlib import PurePath
from urllib.parse import urlsplit

from .lookalike import imitated_domain, is_trusted
from .models import EmailRecord, Finding

ADDRESS = re.compile(
    r"^[^\s@<>]+@(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,63}$", re.I
)
# A label such as "www.example.com/help" that a reader takes for an address.
BARE_ADDRESS = re.compile(
    r"^((?:[a-z0-9-]+\.)+[a-z]{2,63})(?::\d+)?(?:[/?#]\S*)?$", re.I
)
HOST = re.compile(r"^(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,63}$", re.I)


class RiskEngine:
    """Apply configurable weights and return explanations, not definitive verdicts."""

    def __init__(self, rules: dict):
        self.rules = rules
        if not isinstance(rules, dict):
            raise ValueError("Rules must be a JSON object.")
        if not isinstance(rules["expected_domains"], list) or any(
            not isinstance(domain, str) for domain in rules["expected_domains"]
        ):
            raise ValueError("Expected domains must be a list.")
        if not isinstance(rules["weights"], dict) or any(
            type(n) is not int or n < 0 for n in rules["weights"].values()
        ):
            raise ValueError("Weights must be non-negative integers.")
        if type(rules["max_url_length"]) is not int or rules["max_url_length"] < 1:
            raise ValueError("URL length limit must be positive.")
        if not isinstance(rules["keywords"], dict) or any(
            not isinstance(phrases, list)
            or any(not isinstance(word, str) or not word for word in phrases)
            for phrases in rules["keywords"].values()
        ):
            raise ValueError("Keyword groups must contain nonempty strings.")
        if not isinstance(rules["review_extensions"], list) or any(
            not isinstance(extension, str) for extension in rules["review_extensions"]
        ):
            raise ValueError("Review extensions must be a list of strings.")

    def finding(
        self, key: str, component: str, description: str, action: str
    ) -> Finding:
        return Finding(key, component, description, self.rules["weights"][key], action)

    def trusted_domains(self) -> set[str]:
        return {domain.lower() for domain in self.rules["expected_domains"]}

    def shows_other_host(self, label: str, host: str) -> bool:
        """Detect a label without a scheme that names a different website.

        Only "www." labels and trusted domains count, so a label like
        "report.pdf" is not mistaken for an address.
        """
        match = BARE_ADDRESS.fullmatch(label)
        if not match:
            return False
        shown = match.group(1).lower()
        if not shown.startswith("www.") and not is_trusted(
            shown, self.trusted_domains()
        ):
            return False
        return shown.removeprefix("www.") != host.lower().removeprefix("www.")

    def sender(self, email: EmailRecord) -> list[Finding]:
        findings = []

        def add(key: str, description: str) -> None:
            findings.append(
                self.finding(
                    key,
                    "Sender",
                    description,
                    "Verify through a known contact channel.",
                )
            )

        domains = self.trusted_domains()
        if not email.sender:
            add("missing_sender", "Sender header missing.")
        elif not ADDRESS.fullmatch(email.sender):
            add(
                "invalid_sender",
                "Sender address does not match the expected address syntax.",
            )
        elif email.sender.rsplit("@", 1)[1].lower() not in domains:
            add(
                "unexpected_sender",
                "Sender domain is outside the configured organization list.",
            )
        if email.reply_to:
            if not ADDRESS.fullmatch(email.reply_to):
                add("invalid_reply", "Reply-To address format is unexpected.")
            elif (
                ADDRESS.fullmatch(email.sender)
                and email.sender.rsplit("@", 1)[1].lower()
                != email.reply_to.rsplit("@", 1)[1].lower()
            ):
                add("reply_mismatch", "Sender and Reply-To domains differ.")
        sender_host = email.sender.rpartition("@")[2]
        for key, header, address in (
            ("lookalike_sender", "Sender", email.sender),
            ("lookalike_reply", "Reply-To", email.reply_to),
        ):
            _, at, host = address.rpartition("@")
            if not at or (key == "lookalike_reply" and host == sender_host):
                continue
            imitation = imitated_domain(host, domains)
            if imitation:
                add(
                    key,
                    f"{header} domain imitates {imitation[0]} using {imitation[1]}.",
                )
        if email.defects:
            add("malformed", "Message parser reported one or more structural defects.")
        return findings

    def content(self, email: EmailRecord) -> list[Finding]:
        text = email.subject + "\n" + email.body
        return [
            self.finding(
                key,
                "Subject / body",
                f"Language matched the configured {key.replace('_', ' ')} indicator.",
                "Confirm the request independently before acting.",
            )
            for key, phrases in self.rules["keywords"].items()
            if any(
                re.search(r"\b" + re.escape(phrase) + r"\b", text, re.I)
                for phrase in phrases
            )
        ]

    def urls(self, email: EmailRecord) -> list[Finding]:
        findings = []
        # Report each rule once per message to avoid score inflation.
        keys = {}
        for label, target in email.links:
            try:
                parsed = urlsplit(target)
                host = parsed.hostname or ""
                _ = parsed.port
            except ValueError:
                host = ""
                parsed = None
            if (
                not parsed
                or parsed.scheme.lower() not in {"https", "http"}
                or not HOST.fullmatch(host)
            ):
                keys["invalid_url"] = (
                    "A link has an unsupported scheme or unexpected hostname structure."
                )
            else:
                if parsed.scheme.lower() != "https":
                    keys["http_url"] = "A link uses HTTP rather than HTTPS."
                if host.lower() not in {
                    d.lower() for d in self.rules["expected_domains"]
                }:
                    keys["unexpected_url"] = (
                        "A destination domain is outside the configured list."
                    )
                if parsed.username is not None or parsed.password is not None:
                    keys["invalid_url"] = (
                        "A URL contains unusual user-information syntax."
                    )
            imitation = imitated_domain(host, self.trusted_domains())
            if imitation:
                keys["lookalike_url"] = (
                    f"A link domain imitates {imitation[0]} using {imitation[1]}."
                )
            if len(target) > self.rules["max_url_length"]:
                keys["long_url"] = "A URL exceeds the configured length threshold."
            if label.lower().startswith(("http://", "https://")):
                try:
                    shown = urlsplit(label)
                    # Compare hostname, scheme, port, path and query; ignore fragment.
                    visible = (
                        shown.scheme.lower(),
                        shown.hostname,
                        shown.port,
                        shown.path or "/",
                        shown.query,
                    )
                    destination = (
                        (
                            parsed.scheme.lower(),
                            host,
                            parsed.port,
                            parsed.path or "/",
                            parsed.query,
                        )
                        if parsed
                        else None
                    )
                except ValueError:
                    visible, destination = None, ()
                if visible != destination:
                    keys["display_mismatch"] = (
                        "Visible URL differs from the actual destination."
                    )
            elif self.shows_other_host(label, host):
                keys["display_mismatch"] = (
                    "Visible address differs from the actual destination."
                )
        for key, description in keys.items():
            findings.append(
                self.finding(
                    key,
                    "URL",
                    description,
                    "Do not open the link; use a known official address.",
                )
            )
        return findings

    def attachments(self, email: EmailRecord) -> list[Finding]:
        keys = {}
        for name in email.attachments:
            suffixes = PurePath(name.lower()).suffixes
            if suffixes and suffixes[-1] in self.rules["review_extensions"]:
                keys["executable_name"] = (
                    "Attachment name ends with an executable-type extension."
                )
            if len(suffixes) > 1:
                keys["multiple_extensions"] = (
                    "Attachment name contains multiple extensions."
                )
            if (
                name == "(unnamed)"
                or name != name.strip()
                or any(c in name for c in "/\\\u202e")
            ):
                keys["filename_inconsistency"] = (
                    "Attachment filename contains unusual metadata."
                )
        return [
            self.finding(
                k, "Attachment", d, "Do not execute; confirm the expected document."
            )
            for k, d in keys.items()
        ]

    def analyze(self, email: EmailRecord) -> dict:
        findings = (
            self.sender(email)
            + self.content(email)
            + self.urls(email)
            + self.attachments(email)
        )
        score = min(100, sum(item.points for item in findings))
        level = "HIGH" if score >= 60 else "MEDIUM" if score >= 30 else "LOW"
        return {
            "score": score,
            "severity": level,
            "findings": findings,
            "note": "Educational indicators only; even a low score does not establish safety.",
        }
