# Skills checklist: a PM building with Claude and Claude Code

What a PM needs to build an LLM product with Claude and Claude Code, checked against this project. Written Nov 11, 2026, before Ask AI; reviewed Dec 4, 2026, after the Ask AI test run and the demo design (plan 4.6).

Status: ✅ used (with evidence) · 🟡 partly · ❌ not yet used. "Dec 4" marks a status that changed in the review.

## 1. Building Claude into a product (LLM application skills)

| Skill | Status | Evidence in this project |
|---|---|---|
| Deciding where AI belongs and where it doesn't | ✅ | Listing check is rule-based; clustering uses a free local embedding model; Ask AI counts come from the database through a tool, never from the model (Dec 4) |
| Prompt iteration | ✅ deep | Classifier `classify-v1` → `v4`; summary `summarize-v1` → `v6` with the v5 regression and rollback; Ask AI answer prompt `ask-v0` → `v5.5`, one question type per round (Dec 4) |
| Structured output | ✅ | JSON output, categories only from the frozen list, unknown category retried once then filed under "Other" |
| Evaluation design | ✅ deep | Dev / test split; run-to-run noise measured; confidence intervals; one change per round. Ask AI adds golden questions (35 dev, 57 test), a rubric revised from the owner's reading of dev answers (v0 → v3), code checks before the judge, a test set run once (Dec 4) |
| Stronger model as labeler or judge, calibrated first | ✅ | Opus labeler kappa 0.98; Opus summary judge 84% agreement (bar 85%), adopted with the gap recorded; Opus drafts Ask AI answer keys, owner reviewed dev keys (all kept) and spot-checked 10 test keys. Caveat: the owner did not review the Ask AI judge's scores (Dec 4) |
| Model choice: quality vs cost | ✅ | Summaries: Sonnet vs Haiku, Haiku chosen; Ask AI: Haiku vs Gemini 3.8 Flash on the same prompt, Haiku kept (Faithful 90% vs 83%). Haiku vs Sonnet for Ask AI not run (Dec 4) |
| Few-shot experiments | ✅ | C3 / C3a tried and rejected (model copied example labels onto look-alike reviews) |
| Embeddings and clustering | ✅ | Category list built from clustered problem snippets |
| Human correction layer | ✅ | `data/label_overrides.csv` (who, why, date) on top of model results; demo answers corrected by hand with the generated text kept |
| **Retrieval (RAG)** | 🟡 Dec 4 | Built and tested, then dropped with a reason: help-center RAG pilot (top-5 relevance 44% / 40%, passages rebuilt by section) replaced by a written background brief in every prompt; reviews (~25,000 tokens) go into the prompt whole. A real retrieval system was not shipped, because the data fits in one prompt |
| **Tool use (function calling)** | ✅ new, Dec 4 | Read-only `count_reviews` tool (v1 → v6): numbers, shares and trend wording come from code; lesson: whatever a tool returns must already be reader-facing wording |
| **Self-check step** | ✅ new, Dec 4 | A second Haiku call checks each answer against its cited reviews, with code guards (numbers, IDs, structure, length): Faithful 73% → 98% on dev, 93% on test |
| **Prompt-injection safety** | 🟡 Dec 4 | Ask AI tested with planted hostile reviews: 4/4 dev, 12/12 test, no prompt revealed; the public demo allows only pre-generated answers. The classifier and summarizer were never tested with a hostile review |
| **API cost features** | 🟡 Dec 4 | Batch API used for most Ask AI judging (half price); stored results so re-runs never pay twice. Prompt caching not used anywhere |
| **Tracing and experiment tracking** | ✅ new, Dec 4 | Opik: datasets and experiments for classification, summaries and Ask AI, all past runs uploaded |
| Monitoring after launch | 🟡 Dec 4 | `src/monthly_refresh.py` reruns the count tool self-test and writes a report each month, which found late-arriving reviews (August +62, October +32). No quality check on new months' AI output |

## 2. Claude Code as a work tool

| Skill | Status | Evidence in this project |
|---|---|---|
| Spec before code | ✅ | `docs/PRD.md`, `docs/PRD-ask-ai.md` (written section by section to a template) |
| Long-lived context in CLAUDE.md and memory | ✅ | Decision log in CLAUDE.md, `docs/design-standards.md`, memory files |
| Plan first, one step at a time, commit each step | ✅ | About 390 commits |
| Handling secrets safely | ✅ | Keys in `.env` (Anthropic, Opik, Gemini), never printed |
| Subagent for an independent review | ✅ | Design reviews Nov 7 and Dec 3, 2026 |
| Prototype first, verify in a browser | ✅ | Design canvas, edge-case boards, Chrome checks; a standalone test link for outside testers (Dec 4) |
| **Packaging a repeated workflow as one command** | ✅ Dec 4 | `src/monthly_refresh.py --month YYYY-MM`: backup, fetch, classify, translate, summarize, export, self-test, report ($0.025 for November 2026) |
| **MCP connectors** | ✅ Dec 4 | Artifacts (design canvas, Claude Docs for owner comments), Claude in Chrome for checks |
| **Automated tests** | 🟡 Dec 4 | The count tool's self-test checks it against dashboard numbers; code checks run on every Ask AI answer. Still no `tests/` folder for the pipeline code |
| Scheduling, hooks | ❌ | The monthly refresh is run by hand |
| AI review of AI-written code (`/code-review`) | ❌ | Not used |

## 3. PM judgment

Still the strongest part of the project. Added since Nov 11: a public demo limited to suggested questions for security and budget; dropping RAG when the pilot didn't support it; lowering targets with a recorded reason before the test run (Faithful 95% → 90%, refusals 100% → 95%) instead of after; accepting the judge without review and recording it as such, not as agreement.

## Gaps left (Dec 4, 2026)

For the owner to decide which, if any, to close before the site build. Each with a rough cost.

1. **Prompt caching on Ask AI**: the brief plus 141 reviews (~27,000 tokens) is the same in every call. One experiment (plan 3.7): cost and speed with and without caching on the dev questions. About 30 min of Claude's time, under $0.50, a measured saving for interviews.
2. **Injection test on the classifier**: 5–10 hostile reviews run through `classify-v4`. Cheap (under $0.05), closes the "only Ask AI was tested" gap.
3. **Quality check on new months**: after each refresh, compare the new month's problem rate and category mix with earlier months and flag outliers in the refresh report. About 1 hour; no model cost.
4. **Code tests**: a small `tests/` folder for the count tool, periods and masking. About 1 hour; matters mainly if a reviewer opens the repo.
5. **`/code-review` once on the repo** before it goes public. Cheap; may find bugs.
6. Scheduling the monthly refresh: only worth it once the site is live.

## Review log

| Date | Reviewed by | Changes |
|---|---|---|
| Nov 11, 2026 | Owner and Claude | First version, before Ask AI |
| Dec 4, 2026 | Claude drafted, owner to review | After Ask AI: RAG, injection, cost features and monitoring to partly; tool use, self-check, tracing, one-command workflow and MCP added as used; 6 gaps left |
