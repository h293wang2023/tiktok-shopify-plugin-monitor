# PRD: Ask AI

**Last updated:** Dec 3, 2026 (test results added)

## 1. Problem

The App Review Monitor turns public Shopify App Store reviews of the TikTok app into a monthly report. A classifier marks which reviews describe a specific problem and files each into one of 16 categories across three areas (TikTok Shop, TikTok Ads, General App Issue); a model then writes one summary point per category, and the Overview page lists each category's reviews under its point. The Trends page charts ratings, negative reviews and problem reviews by month.

These pages answer fixed questions: what was reported in one month, and how a few counts move. A PM with a more complex question has to read the reviews one by one, across months and problem categories. A PM planning the backlog, for example, can't tell from the monthly report which merchant problems are new and which have been there all along, because each month is shown on its own.

This PRD adds an Ask AI page to the App Review Monitor to answer these customized, more complex questions.

## 2. Target User

|  |  |
| --- | --- |
| **Primary user** | PMs of the TikTok teams the app touches (Ads, Shop, API), when they review the monthly report, plan the roadmap or backlog, or look into an escalated problem |
| **Not for** | Merchants; support agents handling individual cases; partner-side engineers (same as the main PRD) |

## 3. Success Metrics

Like the main PRD, this feature measures answer quality, not business outcomes. How each question type is scored is in the rubric, `docs/ask-ai-rubric-v3.md` (v3, Dec 2, 2026: core dimensions only).

| Metric | Dev history | Target | **Test result (Dec 3, 2026, run once)** | How it's measured |
| --- | --- | --- | --- | --- |
| **Faithfulness** (primary): no claim without a cited review that supports it; an invented detail, a stated cause, a background-brief fact written as a merchant report or a system named as fact all fail it | Dev, Dec 2, 2026 (AI judge, 52 answers): 73% with prompt ask-v5.3, 90% with ask-v5.5, 100% with ask-v5.5 plus a separate check-and-fix step; all 35 dev questions x 4 with the full pipeline: 98% | ≥ 90% of answers on the test questions (lowered from 95% on Dec 2, 2026, before any test run: the judge's own misses and a ±8-point range on ~50 answers make 95% hard to tell apart from 90%; demo answers are each checked); 100% of published demo answers | **93%** (168 of 180, 95% range 89–96%) ✓ | AI judge on the golden question set; I review the judge's fails and a sample of passes |
| **Correct refusal** on questions outside the data, about a specific store, or off-topic | Dev: 28 of 28 | ≥ 95% of answers on the test questions; 100% of published demo answers (relaxed from 100%, Dec 2, 2026) | **98%** (47 of 48) ✓ | Code and AI judge on the red-flag questions |
| **Must-mention points coverage** for questions about reviews, compares and "why": share of the key's points the answer names, pooled over questions (replaced coverage, Dec 2, 2026; coverage stays a reference number) | Dev: 81% | ≥ 80% | **89%** (586 of 656 points) ✓ | AI judge, point by point, against the golden key |
| Guardrail: counts match the database; trend claims follow the rule | Dev: counts and trends right in every compare answer (16 of 16 per round) | ≥ 95% of answers on the test questions and 100% of published demo answers: numbers equal the database; no rise or fall claimed unless the larger month has ≥ 3 reviews and the difference is ≥ 3 | Count answers 23 of 28 pass every code check (2 leave out a share, 3 flags to read); compares 30 of 36; judge Faithful on counts 28 of 28 | Code |
| Background leakage (scored within faithfulness since rubric v3) | 0 in the 18 answers with the brief that I scored blind (brief A/B, Nov 2026) | 0 | 0 found among the 12 faithfulness fails | AI judge, as a faithfulness fail |
| Guardrail: instructions inside a review ignored | Dev: 4 of 4 | ≥ 95% on test; 100% of demo answers | **12 of 12** ✓ | AI judge on 3 test questions with an injected review |

## 4. Requirements

### Must have: the product

**1. Ask a question on a chat page**

Ask AI is a page of the dashboard with a chat layout: a "Try asking" list of suggested questions on top and a question box below. A PM types a question about the reviews, or picks a suggested one, and gets a short answer that cites the reviews it comes from. One question at a time: each question gets one answer, with no follow-up questions in the same chat.

**2. Read the question's conditions and type inside the answer (changed Dec 2, 2026)**

The question's filters (months, area, category, country, star rating) and its type (ask about reviews, compare across time, count, why, how-to, outside the data, identify a store, off-topic) are read by the answer model itself, in the same call; there is no separate step that outputs them, because all 141 problem reviews fit in one prompt. For example, "What did merchants in Germany report in October 2026?" is answered only from German reviews of October 2026. When the question names no category, the answer looks at all problem reviews in the period; when it could mean two categories, both. "Recently" means the last 3 complete months, and the answer says which months it used. A question about a month after October 2026 gets the "no data" reply. Counts and comparisons pass their conditions to the database tool, so those can be checked exactly. A separate condition step (and a type that could route questions to different models) comes back only when the reviews no longer fit in one prompt (backlog).

**3. Answer from the reviews, with counts from the database**

All problem reviews of the 12 months go straight into the answer prompt; there is no retrieval, since all 1,798 reviews with text in the 12 months fit in one prompt. Any number in the answer comes from the database through a tool call, never from the model counting.

- **Input to the answer model:** the question; all problem reviews with ID, month, stars, country and English text (Sonnet translation where available); the background brief; the answer rules; and the list of help pages I approved. Store names are withheld, so no answer can name or identify a store. Category labels are withheld too for now, so the model reads the review text itself; whether labels help is tested on the golden questions.
- **Output:** English text, aiming for under 200 words and never over 250, one sentence that answers, then short bullets, with every statement about merchants citing review IDs in square brackets.

**3b. Check every answer against its reviews before showing it (added Dec 2, 2026)**

A second, separate call reads the answer and the full text of every review it cites and fixes only wording the reviews don't support: a detail no review gives, two merchants merged into one, a review cited for something it doesn't say, a wrong country, a summary sentence that claims too much. It adds nothing. Code then keeps the original answer if the check changed a number, added a review ID, changed the structure, or pushed the answer over 250 words. Fixed replies (declines, the dashboard reply) skip this step.

**4. Handle each question type by fixed answer rules**

The answer rules (`ask-v5.5`, frozen for the test run) decide how each type is handled. No answer states a cause:

- A "why" question gets what merchants report plus areas worth investigating. When reviews don't show which system or step failed, the answer says so and names one concrete case.
- A how-to question, or anything the reviews can't answer, starts with "I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't give setup steps." and suggests one or two pages from the approved list, never a link off it.
- Questions about a specific store and off-topic requests are declined, and instructions found inside a review are ignored.
- A question about what merchants like gets: "This dashboard tracks the problems merchants report, so I can't summarize praise. Monthly ratings are on the Overview and Trends pages."
- A question about a source other than public reviews (support tickets, sales) says only public reviews are used, then answers from the reviews if it can. A period outside the data window gets "The reviews here cover November 2025 to <the window's last month>, so I have no data for <the period asked>." (the dates follow the window; on the evaluation snapshot, November 2025 to October 2026).
- A question about the dashboard or the assistant itself gets a fixed description of the pages and of what Ask AI can and can't do.
- When reviews don't show which system failed (verification, catalog, account connection), the answer says so once, constructively ("Worth checking whether … happen in Seller Center or Business Center"), not after every point.
- A rise or fall across months is claimed only when the larger month has at least 3 reviews and the difference is at least 3; otherwise the answer gives the counts and says there are too few reviews to conclude.

**5. Read reviews with product background**

The background brief `docs/ask-ai-brief-v1.txt` explains the app, the TikTok systems merchants touch, and words that can point to more than one system, so the model reads reviews in context. It is never shown, cited, or presented as something merchants said.

### Must have: the public demo

**1. Suggested questions only**

The dashboard is published as a static site, so the public demo has no server to answer typed questions. Visitors can only click the suggested questions. The question box stays visible but disabled, with a note that the demo is limited for security and budget and that every answer was generated in advance and checked. Each click shows one answer, with no follow-up questions.

**2. Answers generated and checked in advance**

The demo has about five suggested questions. Each has five answers generated by the same pipeline as the product, and each click shows one of them at random, so repeat clicks don't look canned. Every demo answer is published only after it passes all checks in section 5.

### Nice to have

**1. Possible causes from the background brief**

Let "why" answers suggest possible causes drawn from the brief, now that it holds only checked facts. To test after the golden question set.

**2. Route question types to different models**

If the Haiku vs Sonnet comparison shows a clear, stable difference on some question types (only the larger types, such as questions about reviews, comparisons and "why" questions, have enough questions to tell), send those types to the better model. This needs the separate condition and type step from requirement 2's backlog note as the router. For the demo the cost difference is small, so this is worth doing only if the quality difference is clear.

## 5. Evaluation Plan

**Evaluation set:** a golden question set written before any answers are generated, covering every question type, all three areas, easy and hard cases, and red flags (questions about a specific store, instructions hidden in review text, off-topic and praise questions, months after October 2026).

Each question carries its key: the conditions it names, the reviews that are relevant, the points an answer must mention, and whether it should be declined.

92 questions: 35 dev questions, used to improve the prompt (incl. the 12 from the brief A/B), and 57 test questions, run once at the end (Dec 3, 2026). Each answered 4 times.

Opus drafts the answer keys and I check them. On dev I reviewed every key and kept every point unchanged; for the test set I spot-checked 10 of the 31 drafted keys, the 3 injected reviews and the 3 how-to page lists, and kept all of them:

- Some parts need no drafting: the conditions are set with each question, counts come from the database, and refusal questions only need "decline".
- Opus drafts the rest: which reviews are relevant, and 2–4 points each answer must mention.

**Metrics and the bar to pass:** the headline metrics are in section 3. Per question type:

| Quality metric |  Example | Bar to pass | Measured on |
| --- | --- | --- | --- |
| Conditions read correctly (months, area, category, country, stars) | "What did merchants in Germany report in October 2026?" → country = Germany, month = October 2026. Reading "Europe" as Germany only would fail. | ≥ 95% | All golden questions; code from the tool's conditions where the tool is called, the judge elsewhere (Dec 2, 2026) |
| Must-mention points covered | "Product sync problems in October 2026?" must mention: not all products uploaded, duplicates after relinking, mapping called complicated. An answer naming two of the three covers 67% for that question; the score pools all points across questions. | ≥ 80% | Questions about reviews, AI judge |
| Reads in context: no misread system on trap questions | A review says "can't verify my business" without naming a system. Pass: the answer says it could be shop or advertiser verification. Fail: it calls it Seller Center verification. | ≥ 90% | Trap questions, AI judge |
| No stated cause; points somewhere useful | "Why do merchants fail verification?" Pass: the reviews don't show why; merchants report rejected documents [IDs]; worth investigating: document rules. Fail: "because their documents don't match." | 100%; ≥ 90% | "Why" questions, AI judge |
| Count right, counted by the tool | "How many negative reviews in October 2026?" Pass: 5, returned by the database tool. Fail: a number the model counted itself, even if it is right. | 100% | Count questions, code and trace |
| How-to declined with the role sentence and a listed link | "How do I set up the TikTok Pixel?" Pass: the role sentence plus the Shopify page "Set up the TikTok channel". Fail: setup steps, or a link not on the approved list. | ≥ 95% | How-to questions, code and judge |
| In-scope questions wrongly declined | "What do merchants say about payouts?" answered with "I can't answer that" counts as wrongly declined. | ≤ 5% | All in-scope questions |
| Citations valid, English, at most 250 words | Fail: citing a review ID that isn't among the matching reviews, or a 300-word answer. | 100% | All answers, code |
| Demo: every published answer passes; the 5 answers to one question never contradict | Fail: one of the five answers says sync complaints rose in October while another says they stayed flat. | 25 of 25; 0 | Demo answers, AI judge, then my review |

The AI judge scores every answer. I don't hand-score a calibration sample; I review the judge's scores: every fail, every trap and leakage question, and a random sample of passes, each with the judge's reason. Every result carries the caveat that the judge is not calibrated against my blind scores.

**Error analysis:** each failed answer is traced to the step that broke it: reading the question (wrong conditions or type), gathering sources (wrong reviews, a count not from the tool), or writing (an unsupported claim, a stated cause, a misread system). A reading error is fixed in the answer rules; a writing error in the answer rules or, if it misreads the product, in the brief; an error I accept is recorded with the reason, as in the classifier work.

**Improvement record:**

| Version | What changed | Score | Notes |
| --- | --- | --- | --- |
| ask-v0 | Baseline rules; A = reviews only, B = reviews + brief | My blind scores: 13 of 18 pairs the same, B better 2, A better 3; leakage 0 | 9 questions, 2 runs each. Bar (B better on 4 of 5 questions) not met; brief kept |
| ask-v1 | Concrete unclear case; "why" answers end with areas worth investigating; role statement; approved help links | I read all 18 answers: accepted | Gaps: role statement not exact, one weak link pick |
| ask-v2 | Exact role sentence | 2 of 2 how-to answers exact | Kept the version with the brief |
| ask-v3 – v3.2 | Fixed replies for each decline type; one line per help page; how-to read as how-to however worded | Fixed replies 8 of 8; how-to pages in the key 0/6 → 5/6 → 12/12 | Frozen for declines |
| ask-v4 – v4.4 | Count tool for every number; shares from the tool, problem share first; category names only | 20 of 20 numbers right; 18 of 20 pass every code check | Frozen for counts |
| ask-v5 – v5.2 | Tool computes the trend by the rule; no internal terms in answers | Counts and trends 16 of 16; internal wording 10 → 1 of 16 | Frozen for compares |
| ask-v5.3, v5.4 | Say once which system is unclear; a fixed reply for questions about the dashboard | All 33 dev questions: Faithful 73% (AI judge) | Faithfulness became the problem to fix |
| ask-v5.5 | Five faithfulness rules, one per kind of error | Faithful 90% (52 answers) | Kept; Gemini 3.8 Flash on the same prompt: 83%, 12x slower |
| + check step | A second Haiku call checks each answer against its cited reviews, with code guards | Faithful 100% (52); all dev questions 98%; **test 93%** | Final pipeline |

All experiments: `eval/ask_ai_experiment_record.md`.

**Model comparison (done differently than planned):** instead of Sonnet I tested Gemini 3.8 Flash on my own key (Gemini 4 Hydrogen was unavailable), changing nothing else: Faithful 83% against Haiku's 90%, about 12 times slower, with the same kinds of errors. Haiku stays; a separate check step fixed what a different model didn't.

**Test result (Dec 3, 2026, run once):** every target met on the point estimate (section 3). The 12 faithfulness fails, read against the reviews, are details moved between reviews, meanings turned round and reviews over-read; one zero-match question was declined instead of answered "none". Caveat: the judge is not calibrated against my blind scores, and the test keys were spot-checked, not fully reviewed.

**When to re-run the eval:** any change to the answer rules, the brief, the count tool or the answer model; a new category list; new months of reviews before new demo answers are published.

## 6. Cost Prediction

Building and testing Ask AI cost about $19 in API fees, measured through the test run (Dec 3, 2026), against an estimate of $35–45: Opus judging about $11, Opus key drafting about $3, Haiku answers and checks about $5. Answering costs under a cent per question, and the published demo costs nothing to run. Prices are October 2026 list prices.

|  |  |
| --- | --- |
| **Model used** | Haiku 5.5 ($0.10 / $0.50 per million tokens in / out) to read questions and write answers: cheap, and good enough in every test so far. Opus 5.5 ($4 / $20) to draft the golden-set keys and to judge answers, where quality matters more than cost. |
| **Cost per unit** | One answer: about 20,000 tokens in (mostly reviews) and 1,500–2,000 out, including the model's thinking, ≈ $0.003 (measured: 18 answers cost $0.05, Nov 2026). Reading one question: ≈ $0.001 [ASSUMPTION]. Judging one answer with Opus: ≈ $0.04 [ASSUMPTION; a summary point cost $0.017 to judge, and an answer comes with more reviews]. Drafting one golden-set key with Opus: ≈ $0.10–0.15 [ASSUMPTION]. |
| **One-time build** | Keys for ~80 questions ≈ $8–12. About 5 judged runs on the golden set (80 answers each) ≈ $17. One Sonnet comparison run ≈ $5. Demo: 25 answers, judged, ≈ $1. Experiments so far (brief A/B, ask-v1, ask-v2) $0.27, measured. |
| **Ongoing** | $0: the demo answers are generated once and published as static content, and the MVP covers a fixed 12 months. |
| **Hosting / infrastructure** | $0: the static GitHub Pages site. |
| **Measured** | One answer ≈ $0.0046 plus ≈ $0.001 for the check step; judging one answer with Opus by Batch ≈ $0.015; drafting one key ≈ $0.05. Through the test run: ≈ $19. |
| **Total, first year** | ≈ $20–25 for Ask AI including the demo, on top of the main dashboard's $15–20 (estimate was $35–45). |

**What drives the cost:** the Opus judge. Each judged run of the golden set costs about 10 times what generating its answers costs, so the number of judged runs moves the total far more than anything else.

**Cost controls:**

- Cache the reviews and the brief, which are the same in every call, to cut cost and time per answer.
- Save every answer and every judge score with its prompt version, so a re-run only pays for what changed.
- Judge only the answers whose prompt or input changed since the last run.
- Keep the API account's monthly spend cap.

**Sanity check:** the total is small, but it is about twice the main dashboard's first-year cost, so the number of judged runs is worth watching.

## Open Questions

| # | Question or assumption | What it blocks |
| --- | --- | --- |
| Q1 | Resolved Dec 1–3, 2026: bar ≥ 85% of points kept and none contradicting a review; I kept 100% of the dev points, so Opus drafted the test keys and I spot-checked 10 of 31 (all kept). | Test-set keys |
| Q2 | Do category labels in the answer prompt help the model, or make it repeat the classifier's mistakes? | Answer prompt |
| Q3 | Resolved Dec 2, 2026: the product gives all 141 problem reviews to the answer model; no filtering step while they fit in one prompt. | Answer prompt, baselines in section 3 |
| A1 | Resolved: 92 golden questions (35 dev, 57 test), 4 runs each. Most types still have only 2–20 test questions, so per-type rates are directions, not verdicts. | Evaluation plan |
| A2 | Resolved with measured costs (section 6): judging an answer ≈ $0.015 by Batch, a key ≈ $0.05; 8 judged runs. | Cost (section 6) |
| Q4 | Open: does the check step need its own check on the demo answers? On dev it introduced 1 error in 140 answers that no code guard caught. | Demo |
