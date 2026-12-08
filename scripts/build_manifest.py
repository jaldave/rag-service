"""Build the corpus manifest: every Philippines page on English Wikivoyage, pinned by revision id.

Walks Category:Philippines and its subcategories through the MediaWiki API, then records each
article's title, page id, revision id and size. The manifest (corpus/manifest.json) is committed,
so the corpus can be re-fetched exactly even after the live pages change.

Usage: python3 -I scripts/build_manifest.py
"""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://en.wikivoyage.org/w/api.php"
HEADERS = {"User-Agent": "rag-service-portfolio/0.1 (https://github.com/jaldave/rag-service)"}
ROOT_CATEGORY = "Category:Philippines"
MIN_SIZE_BYTES = 2000  # skip stubs and redirects-in-disguise
EXTRA_TITLES = ["Philippines"]  # the country article itself sits outside its own category
MANIFEST = Path(__file__).resolve().parent.parent / "corpus" / "manifest.json"


def call(**params: str) -> dict:
    params["format"] = "json"
    request = urllib.request.Request(f"{API}?{urllib.parse.urlencode(params)}", headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)
    time.sleep(0.2)  # be polite to the API
    return data


def crawl_categories() -> dict[str, int]:
    """Return {title: pageid} for all articles under the root category."""
    pages: dict[str, int] = {}
    queue, done = [ROOT_CATEGORY], set()
    while queue:
        category = queue.pop(0)
        if category in done:
            continue
        done.add(category)
        data = call(action="query", list="categorymembers", cmtitle=category, cmlimit="500", cmtype="page|subcat")
        for member in data["query"]["categorymembers"]:
            if member["ns"] == 14:
                queue.append(member["title"])
            elif member["ns"] == 0:
                pages[member["title"]] = member["pageid"]
    print(f"{len(done)} categories, {len(pages)} articles")
    return pages


def add_revisions(pages: dict[str, int]) -> list[dict]:
    """Look up the current revision id and size of each page, 50 titles at a time."""
    titles = sorted(set(pages) | set(EXTRA_TITLES))
    entries = []
    for i in range(0, len(titles), 50):
        batch = titles[i : i + 50]
        data = call(action="query", titles="|".join(batch), prop="revisions", rvprop="ids|size")
        for page in data["query"]["pages"].values():
            revision = page.get("revisions", [{}])[0]
            if not revision:
                continue
            entries.append(
                {"title": page["title"], "pageid": page["pageid"], "revid": revision["revid"], "size": revision["size"]}
            )
    return sorted(entries, key=lambda e: e["title"])


def main() -> None:
    entries = [e for e in add_revisions(crawl_categories()) if e["size"] >= MIN_SIZE_BYTES]
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n")
    total_kb = sum(e["size"] for e in entries) // 1024
    print(f"Kept {len(entries)} articles of at least {MIN_SIZE_BYTES} bytes, {total_kb} KB of wikitext")
    for entry in sorted(entries, key=lambda e: -e["size"])[:15]:
        print(f"  {entry['size'] // 1024:>4} KB  {entry['title']}")


if __name__ == "__main__":
    main()
