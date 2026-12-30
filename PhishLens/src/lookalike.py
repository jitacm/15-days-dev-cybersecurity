"""Offline comparison of domains that imitate a trusted domain."""

import unicodedata

# Letters from other alphabets that look like a Latin letter in most fonts.
FOREIGN = str.maketrans(
    {
        "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x",
        "і": "i", "ј": "j", "ѕ": "s", "ԁ": "d", "һ": "h", "ӏ": "l", "ɡ": "g",
        "α": "a", "ο": "o", "ρ": "p", "ν": "v", "ι": "i", "ı": "i",
    }
)  # fmt: skip
# Digits and letter pairs that are easy to misread. "i" and "l" share one form
# because "I", "l" and "1" look the same in many fonts.
SIMILAR = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "i": "l"})
PAIRS = (("rn", "m"), ("vv", "w"))
MIN_TYPO_LENGTH = 5


def decode_host(host: str) -> str:
    """Return a lowercase host with punycode labels shown as readable text."""
    labels = []
    for label in host.lower().rstrip(".").split("."):
        if label.startswith("xn--"):
            try:
                label = label[4:].encode("ascii").decode("punycode")
            except (UnicodeError, ValueError, OverflowError):
                pass  # Malformed punycode is compared as written.
        labels.append(label)
    return ".".join(labels)


def skeleton(host: str) -> str:
    """Reduce a host to a form that is equal for names that look the same."""
    text = unicodedata.normalize("NFKD", decode_host(host).casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.translate(FOREIGN).translate(SIMILAR)
    for pair, letter in PAIRS:
        text = text.replace(pair, letter)
    return text


def one_edit_apart(first: str, second: str) -> bool:
    """True when one insertion, deletion, change or neighbour swap separates them."""
    if first == second or abs(len(first) - len(second)) > 1:
        return False
    if len(first) > len(second):
        first, second = second, first
    start = 0
    while start < len(first) and first[start] == second[start]:
        start += 1
    if len(first) < len(second):
        return first[start:] == second[start + 1 :]
    return first[start + 1 :] == second[start + 1 :] or (
        first[start : start + 2] == second[start : start + 2][::-1]
        and first[start + 2 :] == second[start + 2 :]
    )


def is_trusted(host: str, trusted: set[str]) -> bool:
    """True for a trusted domain or one of its real subdomains."""
    host = host.lower().rstrip(".")
    return any(host == domain or host.endswith("." + domain) for domain in trusted)


def imitated_domain(host: str, trusted: set[str]) -> tuple[str, str] | None:
    """Return (trusted domain, trick) when the host imitates a trusted domain."""
    if not host or is_trusted(host, trusted):
        return None
    labels = decode_host(host).split(".")
    for domain in sorted(trusted):
        expected = domain.split(".")
        size = len(expected)
        ending = ".".join(labels[-size:])
        if len(labels) >= size and skeleton(ending) == skeleton(domain):
            return domain, "characters that look alike"
        if any(
            labels[start : start + size] == expected
            for start in range(len(labels) - size)
        ):
            return domain, "the trusted name placed inside another domain"
        if (
            len(labels) >= size > 1
            and len(expected[0]) >= MIN_TYPO_LENGTH
            and labels[-size + 1 :] == expected[1:]
            and one_edit_apart(labels[-size], expected[0])
        ):
            return domain, "a one-character spelling change"
    return None
