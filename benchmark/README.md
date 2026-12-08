# Benchmark

`questions.jsonl` holds 46 questions over a pinned snapshot of the Temporal documentation (commit `f1601ac`, MIT licensed, 147 files listed in `corpus/files.txt`).

| Field | Meaning |
|---|---|
| `kind` | `lexical` (uses the doc's exact terms, favors BM25), `paraphrase` (different words, favors vectors), or `unanswerable` |
| `file` | The doc that answers the question (`null` if unanswerable) |
| `evidence` | A verbatim passage from that file. A retrieved chunk is a hit if it contains this passage, so labels do not depend on chunking. |

41 questions are answerable (19 lexical, 22 paraphrase). 5 are unanswerable and test the "not in the sources" behavior.

```bash
./scripts/fetch_corpus.sh            # download the pinned corpus into corpus/temporal-docs
python3 scripts/verify_questions.py  # check every label against the corpus
```

## Freeze rule

The question set was written before any retrieval code existed. It is frozen once the first baseline is measured. After that, questions may only be added in a new file (`questions_v2.jsonl`), never edited, so the numbers stay comparable.
