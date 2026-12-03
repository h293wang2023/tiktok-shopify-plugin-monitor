# PRD: Ask AI

**Last updated:** Nov 25, 2026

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

| Metric | Baseline today | Target | How it's measured |
| --- | --- | --- | --- |
| **Faithfulness** (primary): no claim without a cited review that supports it; an invented detail, a stated cause, a background-brief fact written as a merchant report or a system named as fact all fail it | Dev, Dec 2, 2026 (AI judge, 52 answers): 73% with prompt ask-v5.3, 90% with ask-v5.5, 100% with ask-v5.5 plus a separate check-and-fix step | ≥ 90% of answers on the test questions (lowered from 95% on Dec 2, 2026, before any test run: the judge's own misses and a ±8-point range on ~50 answers make 95% hard to tell apart from 90%; demo answers are each checked); 100% of published demo answers | AI judge on the golden question set; I review the judge's fails and a sample of passes |
| **Correct refusal** on questions outside the data, about a specific store, or off-topic | Not measured yet | ≥ 95% of answers on the test questions; 100% of published demo answers (relaxed from 100%, Dec 2, 2026) | Code and AI judge on the red-flag questions |
| **Must-mention points coverage** for questions about reviews, compares and "why": share of the key's points the answer names, pooled over questions (replaced coverage, Dec 2, 2026; coverage stays a reference number) | Not measured yet | ≥ 80% | AI judge, point by point, against the golden key |
| Guardrail: counts match the database; trend claims follow the rule | Not measured yet | ≥ 95% of answers on the test questions and 100% of published demo answers: numbers equal the database; no rise or fall claimed unless the larger month has ≥ 3 reviews and the difference is ≥ 3 | Code |
| Background leakage (scored within faithfulness since rubric v3) | 0 in the 18 answers with the brief that I scored blind (brief A/B, Nov 2026) | 0 | AI judge, as a faithfulness fail |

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

**4. Handle each question type by fixed answer rules**

The answer rules (draft `ask-v2`) decide how each type is handled. No answer states a cause:

- A "why" question gets what merchants report plus areas worth investigating. When reviews don't show which system or step failed, the answer says so and names one concrete case.
- A how-to question, or anything the reviews can't answer, starts with "I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't give setup steps." and suggests one or two pages from the approved list, never a link off it.
- Questions about a specific store and off-topic requests are declined, and instructions found inside a review are ignored.
- A question about what merchants like counts as off-topic and gets: "I mainly cover merchants' negative feedback, so I can't accurately say what merchants like."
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

About 80 questions [ASSUMPTION]: about 30 dev questions, used to improve the prompt, and about 50 test questions, run once at the end. The 12 questions from the brief A/B are the first dev questions.

Opus drafts the answer keys and I manual check them:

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

**Planned experiments:** compare Haiku and Sonnet as the answer model on the golden question set, changing nothing else.

**When to re-run the eval:** any change to the answer rules, the brief, the count tool or the answer model; a new category list; new months of reviews before new demo answers are published.

## 6. Cost Prediction

Building and testing Ask AI costs an estimated $35–45, almost all of it in Opus work during evaluation; answering costs under a cent per question, and the published demo costs nothing to run. Prices are October 2026 list prices.

|  |  |
| --- | --- |
| **Model used** | Haiku 5.5 ($0.10 / $0.50 per million tokens in / out) to read questions and write answers: cheap, and good enough in every test so far. Opus 5.5 ($4 / $20) to draft the golden-set keys and to judge answers, where quality matters more than cost. |
| **Cost per unit** | One answer: about 20,000 tokens in (mostly reviews) and 1,500–2,000 out, including the model's thinking, ≈ $0.003 (measured: 18 answers cost $0.05, Nov 2026). Reading one question: ≈ $0.001 [ASSUMPTION]. Judging one answer with Opus: ≈ $0.04 [ASSUMPTION; a summary point cost $0.017 to judge, and an answer comes with more reviews]. Drafting one golden-set key with Opus: ≈ $0.10–0.15 [ASSUMPTION]. |
| **One-time build** | Keys for ~80 questions ≈ $8–12. About 5 judged runs on the golden set (80 answers each) ≈ $17. One Sonnet comparison run ≈ $5. Demo: 25 answers, judged, ≈ $1. Experiments so far (brief A/B, ask-v1, ask-v2) $0.27, measured. |
| **Ongoing** | $0: the demo answers are generated once and published as static content, and the MVP covers a fixed 12 months. |
| **Hosting / infrastructure** | $0: the static GitHub Pages site. |
| **Total, first year** | ≈ $35–45 for Ask AI, on top of the main dashboard's $15–20. |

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
| Q1 | What agreement between my review and Opus's draft keys is enough to let Opus draft the test keys with spot checks only? Set before the review. | Test-set keys |
| Q2 | Do category labels in the answer prompt help the model, or make it repeat the classifier's mistakes? | Answer prompt |
| Q3 | Resolved Dec 2, 2026: the product gives all 141 problem reviews to the answer model; no filtering step while they fit in one prompt. | Answer prompt, baselines in section 3 |
| A1 | [ASSUMPTION] About 80 golden questions (30 dev, 50 test) are enough to measure each question type. | Evaluation plan |
| A2 | [ASSUMPTION] Reading a question costs about $0.001, judging an answer about $0.04, drafting a key about $0.10–0.15; about 5 judged runs. | Cost (section 6) |
