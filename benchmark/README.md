# Benchmark

`questions.jsonl` holds 45 questions over a pinned snapshot of English Wikivoyage's Philippines travel guides (686 articles, revision ids in `corpus/manifest.json`).

| Field | Meaning |
|---|---|
| `kind` | `lexical` (uses the article's exact terms, favors BM25), `paraphrase` (different words, favors vectors), or `unanswerable` |
| `file` | The article that answers the question (`null` if unanswerable) |
| `evidence` | A verbatim passage from that article. A retrieved chunk is a hit if it contains this passage, so labels do not depend on chunking. |

40 questions are answerable (21 lexical, 19 paraphrase). 5 are unanswerable (travel questions about places and topics the corpus does not cover) and test the "not in the sources" behavior.

```bash
python3 -I scripts/build_manifest.py   # only to refresh the manifest; the committed one is already pinned
python3 -I scripts/fetch_corpus.py     # download the pinned articles, about 15 minutes
python3 -I scripts/verify_questions.py # check every label against the corpus
```

## Known limits

- The questions were written from about 8 of the 686 articles. Other articles may also answer a question (for example, a general fare repeated in a city page). The checker confirms the evidence is unique to one article, but it cannot prove no unread article covers the same fact.
- Prices and fares are as of the pinned revisions and will differ from the live site.

## Freeze rule

The question set was written before any retrieval code existed. It is frozen once the first baseline is measured. After that, questions may only be added in a new file (`questions_v2.jsonl`), never edited, so the numbers stay comparable.
