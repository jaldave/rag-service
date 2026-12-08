"""Download the benchmark corpus: Wikivoyage Philippines articles at the revisions in corpus/manifest.json.

Each article is fetched by revision id (so the text never changes), converted from rendered HTML to
plain text, and written to corpus/wikivoyage/<slug>.txt with a short header naming its source.

Wikivoyage text is licensed CC BY-SA. The texts are not committed to this repo; each file's header
links to the exact revision, and corpus/ATTRIBUTION.md explains the license.

Usage: python3 -I scripts/fetch_corpus.py [--limit N]
"""

import argparse
import html
import json
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

API = "https://en.wikivoyage.org/w/api.php"
HEADERS = {"User-Agent": "rag-service-portfolio/0.1 (https://github.com/jaldave/rag-service)"}
ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "corpus" / "manifest.json"
OUT_DIR = ROOT / "corpus" / "wikivoyage"

BLOCK_TAGS = {"p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "table", "br", "dd", "dt", "dl"}
SKIP_TAGS = {"style", "script", "sup"}
SKIP_CLASSES = {"mw-editsection", "navbox", "mw-empty-elt", "noprint", "metadata", "mw-references-wrap", "toc", "thumb"}


class TextExtractor(HTMLParser):
    """Turn rendered article HTML into plain text, keeping headings as markdown-style lines."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.skip_depth = 0
        self.stack: list[bool] = []  # per open tag: does it start a skipped region?

    def handle_starttag(self, tag: str, attrs: list) -> None:
        classes = set((dict(attrs).get("class") or "").split())
        skip = tag in SKIP_TAGS or bool(classes & SKIP_CLASSES)
        if tag not in {"br", "img", "hr", "meta", "link", "input"}:
            self.stack.append(skip)
            self.skip_depth += skip
        if self.skip_depth:
            return
        if re.fullmatch(r"h[1-6]", tag):
            self.parts.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.parts.append("\n- ")
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"br", "img", "hr", "meta", "link", "input"} or not self.stack:
            return
        self.skip_depth -= self.stack.pop()
        if not self.skip_depth and tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.parts.append(data)

    def text(self) -> str:
        raw = html.unescape("".join(self.parts))
        raw = re.sub(r"[ \t\xa0]+", " ", raw)
        raw = re.sub(r" ?\n ?", "\n", raw)
        return re.sub(r"\n{3,}", "\n\n", raw).strip()


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def fetch_revision(revid: int) -> str:
    params = {"action": "parse", "oldid": revid, "prop": "text", "disableeditsection": "1", "format": "json"}
    request = urllib.request.Request(f"{API}?{urllib.parse.urlencode(params)}", headers=HEADERS)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)["parse"]["text"]["*"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None, help="only fetch the first N articles (for testing)")
    args = parser.parse_args()

    entries = json.loads(MANIFEST.read_text())[: args.limit]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for i, entry in enumerate(entries, 1):
        path = OUT_DIR / f"{slugify(entry['title'])}.txt"
        if path.exists():
            continue
        extractor = TextExtractor()
        extractor.feed(fetch_revision(entry["revid"]))
        header = (
            f"# {entry['title']}\n"
            f"Source: https://en.wikivoyage.org/w/index.php?title={urllib.parse.quote(entry['title'].replace(' ', '_'))}"
            f"&oldid={entry['revid']} (CC BY-SA)\n\n"
        )
        path.write_text(header + extractor.text() + "\n")
        time.sleep(0.2)
        if i % 50 == 0:
            print(f"{i}/{len(entries)}")

    files = list(OUT_DIR.glob("*.txt"))
    kb = sum(f.stat().st_size for f in files) // 1024
    print(f"{len(files)} articles, {kb} KB of plain text in {OUT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
