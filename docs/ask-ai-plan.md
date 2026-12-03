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
| 2.1 | **Evaluation rubric** draft: what a good answer is per slice (sources, faithfulness, citations, refusal, format, tone) | Claude drafts, owner decides | 1 h owner | 1.2 | ✅ Rubric v3 (Dec 2, 2026; `docs/ask-ai-rubric-v3.md` and the "Rubric v3" tab of the Claude Doc https://claude.ai/artifact/QD1HsGjm4ggyVper6QcsU3): 11 core dimensions, at most 3 judged per question type; earlier drafts v0–v2 in the doc's version history |
| 2.2 | **Answer format spec:** length, citation style, answer language, "no data" and "not found" wording | Claude drafts, owner approves | 30 min owner | 2.1 | ✅ Covered by the answer rules (ask-v5.5: length under 200 words, fail over 250; review IDs after each statement; English; fixed replies a–g) and the code checks; the page shows IDs as numbered citations (Ask AI board B) |
| 2.3 | **Golden questions:** happy path, edge cases, red flags (store identification, injected instructions inside reviews or articles, off-topic, out of range); each with expected sources, must-mention points, and whether to refuse; split into dev and test | Claude drafts, owner reviews | 2–3 h owner | 2.1, 1.3 | ✅ 92 golden questions (dev 35, test 57) in the Claude Doc https://claude.ai/artifact/Y3xoXHMfBDQTrsjKbws6YK; dev keys reviewed by the owner round by round; test keys drafted by Opus, 10 spot-checked by the owner (Dec 3, 2026; `eval/experiments/TEST-KEYS/`) |
| 2.4 | Decide who drafts reference answers: owner, or Opus after a new calibration (the Opus rule was only calibrated for classification) | Owner | 15 min | 2.3 | ✅ Nov 25, 2026: Opus drafts the keys (conditions, counts, refusals and single-category reviews come from the question and the database); owner reviews every dev key in a dropdown sheet, and that agreement is the calibration; above a bar set before the review, owner only spot-checks the test keys, otherwise reviews them all. Size proposed ~80 (dev ~30 incl. the 12 A/B questions, test ~50), final in 2.3 |
| 2.5 | Revise the rubric after writing the questions; upload the golden set to Opik | Claude | 30 min | 2.3, 0.2 | ✅ Rubric revised to v3 from the dev rounds; golden sets in Opik (`ask-ai-golden-dev`, `ask-ai-golden-test`) |

## Phase 3: build and compare

| # | Task | Who | Time | Depends on | Status |
|---|---|---|---|---|---|
| 3.1 | Prepare sources: background brief (1.3b) ready for the prompt; reviews already in `data/reviews.db` (masked, translated) | Claude | 1–2 h | 1.3 | ✅ Background brief `docs/ask-ai-brief-v1.txt` (Nov 20, 2026) in every prompt; all 141 problem reviews in the prompt |
| 3.2 | **Baseline without retrieval:** put the relevant month's reviews straight into the prompt; score on the dev set in Opik | Claude, owner reads | 2 h + 30 min owner | 2.5, 3.1 | ✅ Done type by type on dev (Dec 1–2, 2026): declines DECLINE-V3.2, why WHY-1, counts COUNT-6, compares COMPARE-3, ask about reviews + injection ASK-2; all dev questions in DEV-FULL-1 (ask-v5.3) and DEV-FULL-2 (ask-v5.5 + check step), in Opik |
| 3.2b | **Error analysis (owner, Nov 25, 2026):** on the first dev run, the owner writes one plain-language note (Chinese is fine) for every answer that failed or reads badly, without using the rubric's dimensions; Claude groups the notes into error categories and compares them with the rubric: new error types become checks, checks that never fail are reconsidered; the rubric becomes v1 and then the judge prompt. Bottom-up check on the top-down rubric | Owner annotates, Claude groups | 1 h owner + 1 h | 3.2 | ✅ Owner read every round's answers and gave notes; each note became a prompt or tool change (CLAUDE.md, Dec 1–2, 2026); rubric v3 and the judge prompt written from them |
| 3.3 | **Condition reading:** the AI turns a question into filters (month, area, country, stars); scored on its own | Claude | 1–2 h | 2.5 | ⏸ Owner, Dec 2, 2026: no separate step while all reviews fit in one prompt; conditions scored from tool calls (code) and by the judge; question type not scored on its own. Back when the reviews outgrow the prompt (backlog) |
| 3.4 | **Tool use for counts** from the database | Claude | 1–2 h | 2.5 | ✅ Dec 1, 2026: `src/count_tool.py` v6 (counts, shares, counted IDs, months and trend in reader wording) |
| 3.5 | **Background brief A/B on the golden set:** A = reviews only, B = reviews + brief, same questions and prompt otherwise. Judge by slice: fewer literal misreadings (trap questions), nothing from the brief passed off as what merchants said, cost. Keep the brief only if B passes a bar the owner sets before the run (was help center RAG; replaced Nov 19, 2026) | Claude, owner reads | 2 h + 1 h owner | 3.2, 3.3 | ✅ Run as the 9-question A/B in 1.3b (`eval/experiments/BRIEF-AB/`, Nov 20–24, 2026): 13 of 18 pairs the same, bar not met; brief kept by the owner's rule. A full-golden-set A/B was not run |
| 3.6 | **AI judge** for open answers, calibrated against the owner's scores (as for summaries) | Claude, owner scores a sample | 1 h + 1 h owner | 3.2 | 🟡 judge-ask-v3 (`src/judge_ask.py`), Opus by Batch: dev (`JUDGE-ASK-DEV`, `JUDGE-FULL-2`) and test (`JUDGE-TEST-1`); checked by Claude against the reviews (every test Fail read). Open: owner review of the judge (`eval/judge_review_dev.xlsx`) instead of scoring a sample (owner, Nov 18) |
| 3.7 | Further experiments in Opik, one change at a time (prompt, Haiku vs Sonnet, prompt caching); record cost and speed | Claude, owner decides | varies | 3.5, 3.6 | 🟡 Done: prompt ask-v5.5 (Faithful 73% → 90%), Gemini 3.8 Flash on the same prompt (83%, not used), Haiku check-and-fix step with code guards (→ 100% on the same drafts, 98% on the full dev run); records in `eval/ask_ai_experiment_record.md`. Not run: Haiku vs Sonnet, prompt caching |
| 3.8 | Run once on the test set; record the result | Claude | 30 min | 3.7 | ✅ Dec 3, 2026: `eval/experiments/TEST-FULL-1/` (57 questions x 4): Faithful 93% (168/180), declines 98%, must-mention 89%, injection 12/12; every target met. Test keys `eval/experiments/TEST-KEYS/` |

## Phase 4: demo and wrap-up

| # | Task | Who | Time | Depends on | Status |
|---|---|---|---|---|---|
| 4.1 | Choose the ~5 suggested questions | Owner | 30 min | 3.8 | ✅ Dec 3, 2026: owner picked 12 from the golden list with answers (`docs/ask-ai-demo-candidates-answers.md`), Claude chose 6: D36 opening question reworded "Hi! What can you help me with?", D34, D14, T29 (owner swapped in for T26: a rise from 1 to 5 is too few), T35, D05 (ads, added by owner) |
| 4.2 | Generate 5 answers per suggested question; check every one against the rubric; measure how consistent the 5 are | Claude, owner reviews | 1 h + 1 h owner | 4.1 | 🔄 D36 done (owner, Dec 3, 2026): generated, not fixed, in a livelier voice; prompt `ask-v5.6-demo-b` (`src/demo_round.py`: reply g as a fact list naming all four pages, what Ask AI adds over Overview and Trends, one suggested demo question); 5 answers accepted, run 1 shortened by Claude (`eval/experiments/DEMO-1/demo_answers.json`). Version c (owner, Dec 3): fixed periods (D34 "in Q3 2026", T29 and D05 "in 2026", regenerated once Nov and Dec 2026 are loaded; T35 unchanged and not regenerated), opening reply without dates. 5 drafts each + check step + code checks + Opus judge, failed answers replaced (`demo_round.py extra`) until 5 per question pass; reading file `eval/experiments/DEMO-1/answers.md`. D34: 3 answers had the wrong share of all reviews, corrected by hand (owner). Owner reads and edits them in the Claude Doc https://claude.ai/artifact/7uc6iuZHVMc4TnwVdceZXY; edits copied back to `demo_answers.json` T29 removed by the owner (Dec 3, 2026: three months tie for the fewest); demo now D36 + 5 questions (D34, D14, T35, D05). |
| 4.3 | **Design and copy:** answer format, refusal and "no data" states, loading; copy table for approval; then merge into the final prototype. Decided (owner, Dec 3, 2026): page names in an answer (Overview, Trends, How it works) are rendered by the page as in-site links, same tab, no ↗; the answer text is not changed. Drawn Dec 3, 2026 on the draft canvas (`src/build_askai_boards.py`): start, loading, error, opening answer, answer with citations, and Q3 both ways (replace vs stack, clickable); no refusal states (owner). Q3: stack (Q3b, owner, Dec 3, 2026). Awaiting owner: copy table | Claude, owner approves | 1–2 h owner | 4.2 | 🔄 |
| 4.4 | Build the page in `site/` (static, random pick of 1 of 5 answers) | Claude | with the site build | 4.3 | ⏸ (site build on hold) |
| 4.5 | How it works: add Ask AI and its test results; README update | Claude, owner reviews | 1 h | 3.8 | 🟡 README updated with Ask AI and its test results (Dec 3, 2026); How it works page not designed yet |
| 4.6 | Review `docs/skills-checklist.md` together; interview story if there is one | Owner and Claude | 30 min | 3.8 | ⬜ |

## Design progress

| Item | Status |
|---|---|
| Draft canvas with versions A and B | ✅ Nov 13, 2026 |
| Chat layout chosen, filters removed, suggested questions on top | ✅ Nov 13, 2026 |
| Demo note above the disabled question box; one turn only | ✅ Nov 13, 2026 |
| Suggested question wording | ⬜ after 1.1 and 4.1 |
| Answer, loading and error states (no refusal states, owner) | 🔄 drawn, awaiting owner |
| Merge into the final prototype | ⬜ in 4.3 |
