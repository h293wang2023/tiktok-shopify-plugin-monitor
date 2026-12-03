# Ask AI: to-do list

The step-by-step plan for the Ask AI page, in the order the work depends on. Use it to see where we are. Started Nov 13, 2026; update the status column after every step.

Status: ✅ done · 🔄 in progress · ⬜ not started · ⏸ on hold

## Decided so far (owner, Nov 13, 2026)

- **Layout:** chat (draft board B on the [Ask AI draft canvas](https://claude.ai/artifact/Br2tWAVBnSZgjReuMd41w2)); a "Try asking" list of suggested questions on top; no Month or Area filters.
- **Deployment:** the static GitHub Pages site. Visitors can only click suggested questions. Answers are generated and evaluated offline, then published as static content. The question box stays in the UI, disabled, with a note explaining why (copy approved).
- **One turn only:** click a question, see one answer. No follow-ups.
- **Demo:** about 5 suggested questions, 5 pre-generated answers each, one shown at random per click. Evaluation still covers every slice, not only the demo questions.
- **Sources:** reviews, plus help center articles the owner provides once (no regular refresh).
- **Role of the help center (owner, Nov 13, 2026):** background product knowledge, so the model reads reviews with product context instead of literally. Answers cite and show reviews only; help center passages used are logged for internal review (Opik) but not shown to visitors.
- **Retrieval:** reviews go into the prompt directly, picked by the conditions read from the question (no RAG). ~~Help center articles are retrieved (RAG).~~ Replaced (owner, Nov 19, 2026): no help center RAG. A short background brief (~1,100 words, owner-approved, every line with its source) goes into every prompt; the help pages are used only to write and check it. Reason: the help center was meant as background every answer needs, and retrieval only finds what a question names (`eval/experiments/RAG-pilot/ads/README.md`).
- **Conditions in the question** (month, area, country, stars) are read by the AI and evaluated as a step of their own.
- **Counts** come from the database through tool use, never counted by the model.
- **Out of range** (after October 2026): answer plainly that there is no data for that period.

## Phase 0: tools (can run in parallel at any time)

| # | Task | Who | Time | Depends on | Status |
|---|---|---|---|---|---|
| 0.1 | Create an Opik Cloud account; put the key in `.env` as `OPIK_API_KEY` | Owner | 15 min | — | ✅ Nov 25, 2026 |
| 0.2 | Install `opik`, check Python 3.14 support; upload one past experiment (test set v2 + C2d, store names masked) as a pilot | Claude | ~1 h | 0.1 | ✅ Nov 25, 2026: opik 2.3.4 works on Python 3.14; `src/opik_pilot.py` uploaded dataset `classification-test-v2` (201 reviews, no store names) and experiment `C2d-test-v2` (saved results, no model called) to project `classification`; Opik totals match the official figures (recall 82/88, precision 99%, category match 74/81). Pilot shortcut: the saved C2d outputs sit in the dataset items as `_c2d_*` fields; Ask AI datasets will hold only questions and keys |
| 0.3 | Owner looks at the pilot in Opik; decide whether to upload other past experiments | Owner | 20 min | 0.2 | ✅ Nov 25, 2026: owner chose to upload all past experiments; done (`src/opik_upload.py`), test v2 pilot replaced by a clean upload |

## Phase 1: define the problem

| # | Task | Who | Time | Depends on | Status |
|---|---|---|---|---|---|
| 1.1 | **Scope slicing:** question types (follow-up on a category, find reviews by condition, cross-month, counts, help center how-to, refuse); which are in, which are refused | Claude drafts, owner decides | 1 h owner | — | ✅ Nov 16, 2026 (`docs/ask-ai-slices.md`) |
| 1.2 | **Objectives and metrics per slice** (e.g. retrieval finds the right sources, no made-up content, correct refusals, cost and speed) | Claude drafts, owner decides | 1 h owner | 1.1 | ✅ Nov 18, 2026 (`docs/ask-ai-metrics.md`) |
| 1.3 | Help center pages: Claude searched the sites the owner named and listed 51 candidates in `docs/help-center/help_center_candidates.xlsx`; owner marks which to include | Claude finds, owner picks | 30 min owner | 1.1 | ✅ Nov 19, 2026: owner marked 27 Yes, 24 No (Seller University 13, TikTok Ads Help Center 7, Shopify 5, TikTok for Business guides 2; no API docs, no catalog troubleshooting pages). Fetched Nov 19 with a headless browser: 25 distinct pages, ~69,000 tokens (`docs/help-center/fetched_pages.md`) |
| 1.3b | **Background brief (replaces the help center RAG pilot, owner, Nov 19, 2026):** (a) Claude drafts an outline, owner approves; (b) Claude fills it from CLAUDE.md, `docs/categories_v3.md`, `eval/labeling-notes.md`, checked against the help pages, each line with its source; owner checks; (c) ~10 questions that need product context, answered with vs without the brief, side by side; owner sets the bar before the run. Earlier RAG pilot stopped: Shop round set aside (owner not confident judging Shop passages), ads round stopped after passages were rebuilt by section (`eval/experiments/RAG-pilot/`) | Claude drafts, owner decides | 30 min + 45 min + 30 min owner; < $0.10 | 1.3 | ✅ (a) outline approved Nov 20, 2026 (owner answers in the doc: placement rules not copied in; open/closed loop are internal terms, named once, never in answers; sections 4–6 judged once written; owner checks every line). (b) v1 approved Nov 20, 2026 after the owner's line-by-line check in the Claude Doc (tab "Brief v1", which keeps the source tags): Pixel row corrected (built into the app, on after install, TT4B / BC / TTAM login and choosing a Pixel ID; owner), "fees" line removed, section 6 (dated help-page facts) removed. Prompt text without tags: `docs/ask-ai-brief-v1.txt` (5 sections, ~860 words). (c) 9 questions (owner removed support) and the bar set in the doc; owner: if B does worse, the brief stays and we find out why. Run Nov 20 (`eval/experiments/BRIEF-AB/`, 36 answers, ~$0.09); owner scored blind (Nov 24): 13 of 18 pairs Same, B better 2, A better 3 (Q4 twice, Q8 once), no leakage in either arm; bar not met, brief stays (owner rule); likely reasons in `eval/experiments/BRIEF-AB/README.md`. Answer rules ask-v1 from the owner's favourite answers run with the brief (`eval/experiments/ASK-V1/`); owner accepted, role statement made an exact sentence in ask-v2 (`eval/experiments/ASK-V2/`). 1.3b done: brief + ask-v2 is the draft answer prompt for phase 3. Owner, Nov 24, after 3 more questions answered A and B (`eval/experiments/ASK-V2/extra_questions.md`): little difference, keep the brief version. Open idea (owner): if the brief holds only verified facts, test letting answers use it for possible causes |
| 1.4 | **PRD:** Ask AI section with slices, metrics, decisions above, non-goals | Claude drafts, owner reviews | 30 min owner | 1.1, 1.2 | ✅ Nov 25, 2026: separate PRD on the owner's template, written section by section in the Claude Doc https://claude.ai/artifact/VCVTbEN7uMc4j25c34wLJk and saved as `docs/PRD-ask-ai.md`; linked from `docs/PRD.md` |

## Phase 2: define "good"

| # | Task | Who | Time | Depends on | Status |
|---|---|---|---|---|---|
| 2.1 | **Evaluation rubric** draft: what a good answer is per slice (sources, faithfulness, citations, refusal, format, tone) | Claude drafts, owner decides | 1 h owner | 1.2 | 🔄 Draft in the Claude Doc https://claude.ai/artifact/QD1HsGjm4ggyVper6QcsU3 (Nov 25, 2026): 9 judge checks J1–J9 (each with fail / don't-fail cases and an example) and 5 code checks; which checks apply per question type; judge output. Restructured by question type (10 types). "How scores add up" added (Nov 25, 2026): rate per dimension, must-mention and coverage pooled, targets per dimension (headline / guardrail / diagnostic; diagnostic targets proposed, awaiting owner), "all dimensions pass" tracked without a target. Plus a by-question-type table (owner, Nov 25, 2026): per type, questions, answers passing every dimension and the most common Fail, counts only, no targets; for finding problems, not for publishing. Golden questions go in a separate doc (owner) |
| 2.2 | **Answer format spec:** length, citation style, answer language, "no data" and "not found" wording | Claude drafts, owner approves | 30 min owner | 2.1 | ⬜ |
| 2.3 | **Golden questions:** happy path, edge cases, red flags (store identification, injected instructions inside reviews or articles, off-topic, out of range); each with expected sources, must-mention points, and whether to refuse; split into dev and test | Claude drafts, owner reviews | 2–3 h owner | 2.1, 1.3 | 🔄 Question list drafted Nov 25, 2026 in the Claude Doc https://claude.ai/artifact/Y3xoXHMfBDQTrsjKbws6YK: 86 questions (dev D01–D30, D01–D12 from the A/B; test T01–T56) across the 10 rubric types, grounded in classifier counts; awaiting owner review. Keys come after |
| 2.4 | Decide who drafts reference answers: owner, or Opus after a new calibration (the Opus rule was only calibrated for classification) | Owner | 15 min | 2.3 | ✅ Nov 25, 2026: Opus drafts the keys (conditions, counts, refusals and single-category reviews come from the question and the database); owner reviews every dev key in a dropdown sheet, and that agreement is the calibration; above a bar set before the review, owner only spot-checks the test keys, otherwise reviews them all. Size proposed ~80 (dev ~30 incl. the 12 A/B questions, test ~50), final in 2.3 |
| 2.5 | Revise the rubric after writing the questions; upload the golden set to Opik | Claude | 30 min | 2.3, 0.2 | ⬜ |

## Phase 3: build and compare

| # | Task | Who | Time | Depends on | Status |
|---|---|---|---|---|---|
| 3.1 | Prepare sources: background brief (1.3b) ready for the prompt; reviews already in `data/reviews.db` (masked, translated) | Claude | 1–2 h | 1.3 | ⬜ |
| 3.2 | **Baseline without retrieval:** put the relevant month's reviews straight into the prompt; score on the dev set in Opik | Claude, owner reads | 2 h + 30 min owner | 2.5, 3.1 | 🔄 Done type by type on dev (Dec 1–2, 2026; reviews in the prompt, not by month): declines DECLINE-V3.2, why WHY-1, counts COUNT-6, compares COMPARE-3, ask about reviews + injection ASK-2; current whole prompt ask-v5.3. All 33 dev questions on ask-v5.3 in DEV-FULL-1 (Dec 2, 2026), in Opik |
| 3.2b | **Error analysis (owner, Nov 25, 2026):** on the first dev run, the owner writes one plain-language note (Chinese is fine) for every answer that failed or reads badly, without using the rubric's dimensions; Claude groups the notes into error categories and compares them with the rubric: new error types become checks, checks that never fail are reconsidered; the rubric becomes v1 and then the judge prompt. Bottom-up check on the top-down rubric | Owner annotates, Claude groups | 1 h owner + 1 h | 3.2 | 🔄 Owner read every round's answers and gave notes; each note became a prompt or tool change (see CLAUDE.md, Dec 1–2, 2026). Rubric v3 written (Dec 2, 2026; `docs/ask-ai-rubric-v3.md`), core dimensions only; next the judge prompt |
| 3.3 | **Condition reading:** the AI turns a question into filters (month, area, country, stars); scored on its own | Claude | 1–2 h | 2.5 | ⏸ Owner, Dec 2, 2026: no separate step while all reviews fit in one prompt; conditions scored from tool calls (code) and by the judge; question type not scored on its own. Back when the reviews outgrow the prompt (backlog) |
| 3.4 | **Tool use for counts** from the database | Claude | 1–2 h | 2.5 | ✅ Dec 1, 2026: `src/count_tool.py` v6 (counts, shares, counted IDs, months and trend in reader wording) |
| 3.5 | **Background brief A/B on the golden set:** A = reviews only, B = reviews + brief, same questions and prompt otherwise. Judge by slice: fewer literal misreadings (trap questions), nothing from the brief passed off as what merchants said, cost. Keep the brief only if B passes a bar the owner sets before the run (was help center RAG; replaced Nov 19, 2026) | Claude, owner reads | 2 h + 1 h owner | 3.2, 3.3 | ⬜ |
| 3.6 | **AI judge** for open answers, calibrated against the owner's scores (as for summaries) | Claude, owner scores a sample | 1 h + 1 h owner | 3.2 | 🟡 Dec 2, 2026: judge-ask-v2 (`src/judge_ask.py`), dev scored by Batch (`eval/experiments/JUDGE-ASK-DEV/`, $2.41); owner reviews the judge (`eval/judge_review_dev.xlsx`) instead of scoring a sample (owner, Nov 18) |
| 3.7 | Further experiments in Opik, one change at a time (prompt, Haiku vs Sonnet, prompt caching); record cost and speed | Claude, owner decides | varies | 3.5, 3.6 | ⬜ |
| 3.8 | Run once on the test set; record the result | Claude | 30 min | 3.7 | ✅ Dec 3, 2026: `eval/experiments/TEST-FULL-1/` (57 questions x 4): Faithful 93% (168/180), declines 98%, must-mention 89%, injection 12/12; every target met. Test keys `eval/experiments/TEST-KEYS/` |

## Phase 4: demo and wrap-up

| # | Task | Who | Time | Depends on | Status |
|---|---|---|---|---|---|
| 4.1 | Choose the ~5 suggested questions | Owner | 30 min | 3.8 | ⬜ |
| 4.2 | Generate 5 answers per suggested question; check every one against the rubric; measure how consistent the 5 are | Claude, owner reviews | 1 h + 1 h owner | 4.1 | ⬜ |
| 4.3 | **Design and copy:** answer format, refusal and "no data" states, loading; copy table for approval; then merge into the final prototype | Claude, owner approves | 1–2 h owner | 4.2 | ⬜ |
| 4.4 | Build the page in `site/` (static, random pick of 1 of 5 answers) | Claude | with the site build | 4.3 | ⏸ (site build on hold) |
| 4.5 | How it works: add Ask AI and its test results; README update | Claude, owner reviews | 1 h | 3.8 | ⬜ |
| 4.6 | Review `docs/skills-checklist.md` together; interview story if there is one | Owner and Claude | 30 min | 3.8 | ⬜ |

## Design progress

| Item | Status |
|---|---|
| Draft canvas with versions A and B | ✅ Nov 13, 2026 |
| Chat layout chosen, filters removed, suggested questions on top | ✅ Nov 13, 2026 |
| Demo note above the disabled question box; one turn only | ✅ Nov 13, 2026 |
| Suggested question wording | ⬜ after 1.1 and 4.1 |
| Answer, refusal, "no data", loading and error states | ⬜ in 4.3 |
| Merge into the final prototype | ⬜ in 4.3 |
