# RAG pilot, ads round (Marketing + A1)

Questions: `questions.csv` (5, on M1, M2 and A1). Haiku rewrites: `queries.csv` (prompt `rewrite-v1`; Q2 and Q3 break its 15-word limit).

## Passages v2 (Nov 19, 2026)

The first ads sheet (37 passages, key kept as `relevance_key_chunks_v1.csv`) was never marked. The owner found its passages
too messy to judge: they started mid-sentence or mid-FAQ (an answer without its question), lost the section they belonged
to, and held page furniture (sign-up boxes). Cause: the fetch kept only plain lines, so passages were cut every ~180 words
regardless of sections.

Fix:
- `src/fetch_help_pages.py` keeps headings as Markdown marks and removes buttons and forms (old pages in table `help_pages_v1`).
- `src/help_chunks.py` cuts by section. Each passage starts with "Page › Section › Subsection"; short neighbouring sections
  under the same heading share a passage (a FAQ question stays with its answer); sections over 300 words are split into
  parts that repeat the heading; navigation, sign-up and "Related content" sections are dropped. On TikTok for Business
  guides h3 is treated as the main section level (their h2 intro box would otherwise parent the whole page).
- Result: 320 passages (was 229), median 139 words (was 187). Old passages in table `help_chunks_v1`.

The sheet `eval/rag_pilot_relevance_ads.xlsx` was rebuilt on the new passages (38 to mark; same questions and queries,
no new API calls).

## Stopped (owner, Nov 19, 2026)

The owner read the rebuilt passages and judged that passage retrieval can't work for this use, so the sheet was never
marked. Reason: the help center was meant as background knowledge that every answer needs, so the model reads reviews
with product context. Retrieval only finds a passage when the question shares its words ("what did merchants complain
about most?" retrieves nothing useful), and the raw pages are long, partly dated and written for merchants doing setup.
Replacement: a short background brief written from the owner's product knowledge and the category rules, checked against
the help pages, put into every prompt, and tested with vs without on about 10 questions (`docs/ask-ai-plan.md` 1.3b).
Code (`src/help_chunks.py`, `src/rag_pilot.py`) and tables (`help_chunks`, `help_pages`) are kept as the record.
Lesson: decide first whether the knowledge is needed by every question (put it in the prompt) or by a few (retrieve it).
