# Plan

Written before any code. Status of each item is tracked in [journal.md](journal.md), and the final "plan versus actual" is at the bottom of this file.

## Problem

Most RAG demos are judged by eye: ask a question, the answer looks fine, ship it. Nobody can say whether a change to chunking, embeddings or search made retrieval better or worse.

## Claim

Every retrieval change in this service is measured with recall@k on a labeled question set, and the numbers are published, including the changes that did not help.

## Scope

- Ingest a public corpus: the Philippines travel guides on English Wikivoyage, about 690 articles pinned by revision id (chosen because anyone can judge whether an answer is right, and the long-tail details are not memorized by models).
- Configurable chunking, embedding, and indexing.
- Hybrid retrieval: BM25 plus vector search, merged with reciprocal rank fusion.
- Optional cross-encoder reranker over the top ~20 results.
- Answers with citations to chunks. If the sources do not contain the answer, the service says so.
- HTTP API (FastAPI): `/ingest`, `/query`, `/health`. Plus a small CLI.
- Benchmark harness: 40 to 60 hand-written questions, each labeled with the chunk(s) that answer it. Reports recall@k, MRR, p50 latency, and answer faithfulness per configuration.

## Non-goals

- No web UI, auth, multi-tenancy, or streaming.
- One corpus only.
- No fine-tuning of any model.
- Not a general-purpose RAG framework. It is one service with one benchmark.

## Stack

| Piece | Choice | Why (to be defended in an ADR) |
|---|---|---|
| Language / API | Python, FastAPI, Pydantic | Same as `agent-eval-harness` |
| Store | Postgres with pgvector and full-text search | One `docker compose up`, closest to production |
| Embeddings | Ollama `nomic-embed-text` (default), Gemini embeddings (optional) | Default runs offline with no key and no rate limit over ~3,000 chunks |
| Generation and judge | Gemini free tier (primary), Ollama (offline fallback) | Gemini is the stronger model and a different family from the local ones |
| Reranker | Small cross-encoder via sentence-transformers | Local, no key |
| Tests / CI | pytest, GitHub Actions, offline mock provider | CI runs without a model |

## Architecture

```mermaid
flowchart LR
    D[Corpus: Wikivoyage Philippines] --> C[Chunk]
    C --> E[Embed]
    E --> I[(Postgres: pgvector + FTS)]
    Q[Question] --> B[BM25]
    Q --> V[Vector search]
    I --> B
    I --> V
    B --> F[Reciprocal rank fusion]
    V --> F
    F --> R[Rerank top 20]
    R --> A[Answer with citations]
    A --> O[Response]
```

## Milestones

1. **Skeleton and baseline:** repo, Compose file, ingestion, vector-only search, mock provider, CI.
2. **Benchmark first:** write the labeled question set and the recall@k harness, then record the baseline number before changing anything.
3. **BM25, then hybrid:** measure each step against the baseline.
4. **Reranker:** measure recall@k gain against latency cost.
5. **Chunking experiments:** fixed size versus structure-aware, measured.
6. **Answers and citations:** generation, "not in the sources" behavior, faithfulness check.
7. **API, README, ADRs, CI badge, demo recording.**
8. **Case study page** on the portfolio site, last, once the numbers exist.

## Results table (to be filled in)

| Configuration | recall@5 | MRR | p50 latency |
|---|---|---|---|
| Vector only | | | |
| BM25 only | | | |
| Hybrid (RRF) | | | |
| Hybrid + rerank | | | |

## Risks

1. **Labeling bias:** if I write the questions after seeing the retrieved chunks, recall@k is inflated. Mitigation: write and label the questions before building any retrieval, and freeze the set before the first measurement.
2. **Free-tier limits:** Gemini quota or model changes can break a run or make it unreproducible. Mitigation: Ollama stays as an offline fallback, and every Gemini run records the model name and date.
3. **Scope creep:** the temptation to add a UI, a second corpus, or streaming. Mitigation: the non-goals above; anything new goes to a "later" list, not the build.

## Decisions to record as ADRs

1. Chunking strategy, with measured difference.
2. Embedding model choice.
3. pgvector versus a dedicated vector store.
4. Why hybrid, with BM25-only, vector-only and hybrid numbers side by side.
5. Whether the reranker is worth its latency.

## Plan versus actual

To be filled in at the end. Surprises and changes of direction are logged as they happen in [journal.md](journal.md).

Changes so far:

- **Corpus changed from the Temporal docs to Wikivoyage Philippines (2026-12-08).** The Temporal docs were already fetched and had 46 labeled questions, but the project owner does not know Temporal, so could not judge the questions or answers, and a reader would not relate to it either. The Temporal work stays in git history.
- **Gemini became the primary generation model** (it was the optional second run). Embeddings stay local with Ollama.
