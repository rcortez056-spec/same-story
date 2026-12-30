"""Pull the claims (prices, versions, counts) out of a page, with line numbers."""

import html
import re
from dataclasses import dataclass

COUNT_WORDS = ("tests", "demos", "agents", "certifications", "users", "downloads")


@dataclass(frozen=True)
class Claim:
    kind: str
    value: str
    file: str
    line: int


def _blank(match):
    # Remove text but keep its line breaks, so line numbers stay right.
    return "\n" * match.group(0).count("\n") or " "


def visible_text(text, is_html):
    """Drop what a visitor does not read as a claim: code samples, tags, links."""
    text = re.sub(r"<!--.*?-->", _blank, text, flags=re.S)
    text = re.sub(r"<(script|style|pre)\b.*?</\1\s*>", _blank, text, flags=re.S | re.I)
    if not is_html:
        text = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", _blank, text, flags=re.S | re.M)
        text = re.sub(r"\]\([^)\n]*\)", "]", text)
    text = re.sub(r"</?[A-Za-z][^<>]*>", _blank, text)
    text = re.sub(r"https?://\S+", " ", text)
    return html.unescape(text)


NUMBER = r"\d{1,3}(?:,\d{3})+|\d+"
PRICE = re.compile(rf"(?:US)?\$[ \t]?((?:{NUMBER})(?:\.\d\d)?)(?![\d.]*[ \t]?(?:million|billion|[kKMB]\b|limit|budget|cap\b))")
VERSION = re.compile(r"(?<![\w.])(?:v|[Vv]ersion[ \t]+)(\d+\.\d+(?:\.\d+)?)(?![\w])")
PYTHON = re.compile(r"\bPython[ \t]+(\d\.\d+)[ \t]*(?:\+|or[ \t]+(?:newer|later|higher))", re.I)


def _money(raw):
    value = raw.replace(",", "")
    if value.endswith(".00"):
        value = value[:-3]
    return "$" + value


def scan(name, text, count_words=COUNT_WORDS, plans=()):
    lines = visible_text(text, name.lower().endswith((".html", ".htm"))).split("\n")
    counts = [
        (word, re.compile(rf"(?<![\w.$])({NUMBER})\+?[ \t]+(?:[A-Za-z-]+[ \t]+)?{re.escape(word)}\b", re.I))
        for word in count_words
    ]
    claims = []
    for number, line in enumerate(lines, 1):
        def add(kind, value):
            claims.append(Claim(kind, value, name, number))

        prices = list(PRICE.finditer(line))
        named = [p for p in plans if re.search(rf"\b{re.escape(p)}\b", line, re.I)]
        for match in prices:
            # One plan name and one price on a line: tie them together.
            if len(named) == 1 and len(prices) == 1:
                add(f"{named[0]} price", _money(match.group(1)))
            else:
                add("price", _money(match.group(1)))
        for match in VERSION.finditer(line):
            add("version", match.group(1))
        for match in PYTHON.finditer(line):
            add("Python needed", match.group(1) + "+")
        for word, pattern in counts:
            for match in pattern.finditer(line):
                add(f"number of {word}", match.group(1).replace(",", ""))
    return claims
