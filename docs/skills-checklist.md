# Skills checklist: a PM building with Claude and Claude Code

What a PM needs to build an LLM product with Claude and Claude Code, checked against this project. Written Nov 11, 2026, before Ask AI. **Review again with the owner once Ask AI is done**, and update the status of each gap.

Status: ✅ used (with evidence) · ❌ not yet used.

## 1. Building Claude into a product (LLM application skills)

| Skill | Status | Evidence in this project |
|---|---|---|
| Deciding where AI belongs and where it doesn't | ✅ | Listing check is rule-based; clustering uses a free local embedding model, not Claude |
| Prompt iteration | ✅ deep | Classifier `classify-v1` → `v4`; summary `summarize-v1` → `v6`, including the v5 regression and rollback |
| Structured output | ✅ | JSON output, categories only from the frozen list, unknown category retried once then filed under "Other" |
| Evaluation design | ✅ deep | Dev / test split; run-to-run noise measured (±2–3 points); confidence intervals on small test sets; "one change per round" lesson after C1 → C2a |
| Stronger model as labeler or judge, calibrated first | ✅ | Opus labeler kappa 0.98 (`eval/labeler_calibration.md`); Opus summary judge agreed with the owner on 84% (bar 85%), adopted by owner decision with the gap recorded |
| Model choice: quality vs cost | ✅ | Summaries: Sonnet vs Haiku, Haiku chosen (`eval/summary_experiment_record.md`); every run's cost recorded |
| Few-shot experiments | ✅ | C3 / C3a tried and rejected (model copied example labels onto look-alike reviews) |
| Embeddings and clustering | ✅ | Category list built from clustered problem snippets |
| Human correction layer | ✅ | `data/label_overrides.csv` (who, why, date) applied on top of model results; model output untouched |
| **Retrieval (RAG)** | ❌ | Not built. Planned via Ask AI |
| **Prompt-injection safety** | ❌ | Review text is written by strangers and goes straight into prompts; never tested with a hostile review ("ignore the rules above…") |
| **API cost features** | ❌ | No prompt caching (the ~3,200-token classifier prompt is mostly fixed rules, a good fit); no Batch API (about half price for non-urgent jobs). Total spend is small, so results are unaffected, but interviewers may ask |
| Monitoring after launch | ❌ | No plan yet for spotting quality drift on new months |

## 2. Claude Code as a work tool

| Skill | Status | Evidence in this project |
|---|---|---|
| Spec before code | ✅ | `docs/PRD.md` is the source of truth |
| Long-lived context in CLAUDE.md and memory | ✅ | Decision log in CLAUDE.md, `docs/design-standards.md`, memory files |
| Plan first, one step at a time, commit each step | ✅ | Git history |
| Handling secrets safely | ✅ | Key in `.env`, never printed |
| Subagent for an independent review | ✅ | Design review, Nov 7, 2026 (`docs/design-review-2026-11-07.md`) |
| Prototype first, verify in a browser | ✅ | Design canvas, edge-case boards, checks in Chrome |
| **Automated tests** | ❌ | No `tests/` folder; the scoring scripts are evaluations, not code tests |
| **Packaging a repeated workflow as a command or skill** | ❌ | "One command runs the month" (PRD §5.9) not built yet |
| **Scheduling, hooks, MCP connectors** | ❌ | Not used |
| AI review of AI-written code (`/code-review`) | ❌ | Not used |

## 3. PM judgment

The strongest part of the project and the richest source of interview stories: setting success metrics and targets; admitting the first test set was too small (18 problem reviews) and building v2; lowering the Coverage target with a recorded reason; never letting the model under test draft its own answer key; the portfolio disclaimer.

## Gaps worth closing (suggested Nov 11, 2026)

1. **Retrieval and Q&A evaluation through Ask AI** — the biggest gap and the most common AI PM interview topic.
2. **A prompt-injection test** — a few hostile reviews run through the classifier; cheap, and a risk a PM should raise unprompted.
3. **The monthly run as one command, with prompt caching** — shows the step from experiment to a running product, with a measured saving.

## Review log

| Date | Reviewed by | Changes |
|---|---|---|
| Nov 11, 2026 | Owner and Claude | First version, before Ask AI |
