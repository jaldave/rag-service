"""Check that every labeled question points at a real passage in the pinned corpus.

For each answerable question, `evidence` must appear verbatim (whitespace-normalized)
in `file`. A retrieved chunk counts as a hit if it contains that evidence, so labels
do not depend on how the corpus is chunked.

Unanswerable questions must have no label, and their key terms must not appear
anywhere in the corpus.

Usage: python scripts/verify_questions.py
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus" / "temporal-docs"
QUESTIONS = ROOT / "benchmark" / "questions.jsonl"

# Terms that would make an "unanswerable" question answerable if the corpus mentioned them.
UNANSWERABLE_TERMS = {
    "u01": ["Airflow"],
    "u02": ["RabbitMQ"],
    "u03": ["founded", "co-founder"],
    "u04": ["MongoDB"],
    "u05": ["Raspberry"],
}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def main() -> int:
    if not CORPUS.exists():
        print("Corpus missing. Run scripts/fetch_corpus.sh first.")
        return 2

    questions = [json.loads(line) for line in QUESTIONS.read_text().splitlines() if line.strip()]
    corpus_text = {p: normalize(p.read_text()) for p in CORPUS.rglob("*") if p.is_file()}
    errors: list[str] = []

    ids = [q["id"] for q in questions]
    if len(ids) != len(set(ids)):
        errors.append("duplicate question ids")

    for q in questions:
        qid = q["id"]
        if q["kind"] == "unanswerable":
            if q["file"] or q["evidence"]:
                errors.append(f"{qid}: unanswerable question must not have a label")
            for term in UNANSWERABLE_TERMS.get(qid, []):
                hits = [str(p.relative_to(CORPUS)) for p, t in corpus_text.items() if term.lower() in t.lower()]
                if hits:
                    errors.append(f"{qid}: term {term!r} appears in the corpus ({hits[0]}), may be answerable")
            continue

        path = CORPUS / q["file"]
        if not path.exists():
            errors.append(f"{qid}: file not in corpus: {q['file']}")
            continue
        evidence = normalize(q["evidence"])
        if evidence not in corpus_text[path]:
            errors.append(f"{qid}: evidence not found verbatim in {q['file']}")
        total = sum(evidence in t for t in corpus_text.values())
        if total > 1:
            errors.append(f"{qid}: evidence appears in {total} files, label is ambiguous")

    answerable = [q for q in questions if q["kind"] != "unanswerable"]
    kinds: dict[str, int] = {}
    for q in questions:
        kinds[q["kind"]] = kinds.get(q["kind"], 0) + 1
    print(f"{len(questions)} questions ({len(answerable)} answerable): {kinds}")

    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("All labels verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
