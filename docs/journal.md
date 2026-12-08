# Build journal

One dated entry per milestone: what I planned, what happened, what I decided, and the number that drove it. Wrong turns stay in.

## 2026-12-08: Plan written

- **Planned:** write the plan before any code.
- **Happened:** `PLAN.md` committed as the first commit: claim, scope, non-goals, stack, milestones, risks.
- **Decided:** build the benchmark (labeled questions) before any retrieval, so the baseline is measured honestly. Default to Ollama so the repo runs offline; Gemini is an optional second run.
- **Number:** none yet.

## 2026-12-08: Corpus and questions

- **Planned:** pick the corpus and write the labeled question set before any retrieval code.
- **Happened:** pinned the Temporal docs at commit `f1601ac` and kept 147 language-agnostic files (concepts, best practices, troubleshooting, references, glossary). I left out the per-SDK guides (`develop/`, 393 files) because the same concept is repeated in 8 languages, which would make "which page is the right answer" ambiguous. I read about 25 of the files and wrote 46 questions from them: 19 lexical, 22 paraphrase, 5 unanswerable. The drafts were written with an AI assistant and checked against the corpus by script.
- **Decided:** label each question with the file plus a verbatim evidence passage, not a chunk id. A chunk counts as a hit if it contains the passage, so the same labels work for every chunking strategy I test later. `scripts/verify_questions.py` checks every label against the corpus.
- **Wrong turns:** 40 of 41 answerable labels verified on the first run. One was ambiguous because `glossary.md` repeats the definition of a Command word for word, so I replaced the question rather than loosen the check. Two of the five "unanswerable" questions (Helm chart, Cloud SLA) used terms that do appear in the corpus, so they were not safely unanswerable and I replaced them. Note that the glossary will duplicate other definitions too, which could make a correct retrieval look like a miss if only `file` were scored. Matching on the evidence passage avoids that.
- **Number:** 46 questions, 41 answerable, all labels verified. No retrieval has been run yet.
- **Next:** repo skeleton, Compose file, ingestion, vector-only baseline, then the first recall@k measurement.

## 2026-12-08: Pivot from Temporal docs to Wikivoyage Philippines

- **Planned:** benchmark on the Temporal docs (46 questions, all labels verified, already pushed).
- **Happened:** I asked the project owner to review the questions. They don't know Temporal, so they could not judge the questions or the answers, and a reader of the repo would not relate to it either. We looked at other corpora (AI tool docs, a company handbook, public laws, career data) and chose English Wikivoyage's Philippines guides, with Gemini as the main model.
- **Decided:** pin by revision id from a committed manifest instead of committing the text, because the text is CC BY-SA and Wikivoyage pages change daily. 686 articles (at least 2,000 bytes each) from `Category:Philippines` and its subcategories, plus the country article, 5.3 MB of plain text. Questions are labeled the same way as before (article plus a verbatim evidence passage), so the checker and the freeze rule carry over. Philippines because the owner and likely readers know it and can judge answers.
- **Wrong turns:** the first full download took 16 minutes, mostly waiting on the largest city pages, and the converter initially had no error handling, so any API failure would have lost the run. It finished cleanly this time, and the script skips files already downloaded so a rerun resumes. I also dropped the Temporal fetch script and file list; they remain in git history (commit `5368e3f`).
- **Number:** 45 questions (40 answerable: 21 lexical, 19 paraphrase; 5 unanswerable), all labels verified. The questions came from reading about 8 of the 686 articles, so other articles may overlap; see `benchmark/README.md`. No retrieval has been run yet.
- **Next:** project skeleton, Compose file, ingestion with chunking, and the vector-only baseline.
