"""Parse local email metadata without extracting attachments or opening links."""

import re
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from html.parser import HTMLParser
from pathlib import Path

from .models import EmailRecord
from .utils import input_file

URL = re.compile(r"https?://[^\s<>\"']*", re.I)


class LinkParser(HTMLParser):
    """Collect anchor destination and visible text, without rendering HTML."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.current = None
        self.text = []
        self.visible = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current = dict(attrs).get("href", "")
            self.text = []

    def handle_data(self, data):
        self.visible.append(data)
        if self.current is not None:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.current is not None:
            self.links.append(("".join(self.text).strip(), self.current))
            self.current = None


class EmailParser:
    """Extract bounded email information using the standard library."""

    def parse(self, path: Path) -> EmailRecord:
        path = input_file(path, {".eml", ".txt"})
        if path.stat().st_size > 5 * 1024 * 1024:
            raise ValueError("Email exceeds the 5 MiB educational input limit.")
        msg = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
        raw = str(msg.get("From", ""))
        name, sender = parseaddr(raw)
        if raw and not sender:
            sender = raw
        reply = str(msg.get("Reply-To", ""))
        record = EmailRecord(
            name,
            sender,
            parseaddr(reply)[1] or reply,
            str(msg.get("To", "")),
            str(msg.get("Subject", "")),
            str(msg.get("Date", "")),
        )
        if any(getattr(header, "defects", ()) for header in msg.values()):
            record.defects.append("Malformed header")
        fragments = []
        for part in msg.walk():
            if part.defects:
                record.defects.extend(type(d).__name__ for d in part.defects)
            if part.is_multipart():
                continue
            filename = part.get_filename()
            if filename or part.get_content_disposition() == "attachment":
                record.attachments.append(filename or "(unnamed)")
                continue
            kind = part.get_content_type()
            if kind not in {"text/plain", "text/html"}:
                continue
            try:
                content = part.get_content()
            except (LookupError, UnicodeError, ValueError):
                record.defects.append("Unreadable text part")
                continue
            if not isinstance(content, str):
                continue
            if kind == "text/html":
                parser = LinkParser()
                parser.feed(content)
                parser.close()
                record.links.extend(parser.links)
                fragments.append(" ".join(parser.visible))
            else:
                fragments.append(content)
        record.body = "\n".join(fragments)
        record.links.extend(("", u.rstrip(".,);]")) for u in URL.findall(record.body))
        # A destination with an anchor is kept once per distinct anchor/destination.
        anchored = {target for label, target in record.links if label}
        record.links = list(
            dict.fromkeys(
                (label, target)
                for label, target in record.links
                if label or target not in anchored
            )
        )
        return record
