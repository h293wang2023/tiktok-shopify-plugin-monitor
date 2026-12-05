# App Review Monitor: TikTok app on Shopify

A monthly report on what merchants say about the TikTok app in its Shopify App Store reviews, built for the product managers who own it. Claude reads every written review, picks out the ones that point to a specific, actionable problem, files them under a fixed list of issue categories, writes a short summary per month, and answers a PM's questions about the reviews (Ask AI), citing the reviews behind every statement.

Built as a portfolio project by a former TikTok Ads PM to practice the core skills of LLM product work: building a taxonomy from data, prompt iteration, evaluation sets and metrics, model comparison, LLM-as-judge calibration, and product judgment on the result. Claude Code wrote the code; every product decision, label set and threshold was set by me.

> **Live site:** https://h293wang2023.github.io/tiktok-shopify-plugin-monitor/ (data November 2025 – November 2026, refreshed monthly). Data pipeline, classifier, monthly summaries and Ask AI are built and tested on held-out data; the site is built from the database by `src/build_site.py` and published by GitHub Pages.

![Overview: App Health Overview and the monthly summary](docs/images/overview.jpg)

## Why

The TikTok app on Shopify has about 16,000 public reviews (4.8★), with several new ones a day. They contain first-hand reports on shop setup, product sync, verification, pixels and ads, but nobody reads them systematically: issues reach the product team through support tickets and sales escalations instead. Shopify's own AI summary is written for merchants choosing an app, not for the team building it.

## What it does

1. **Collect** the public reviews (date, rating, text, store, country), politely, without signing in.
2. **Classify** each written review with Claude Haiku: does it report a concrete problem, and which of 16 categories in three areas (TikTok Shop, TikTok Ads, General App Issue) does it belong to? The model sees only the text, not the star rating, so a 5★ review that reports a real problem isn't missed. Non-English reviews are translated in the same call; the ones shown on the page are re-translated by Sonnet.
3. **Summarize** each month with Claude Haiku: one short point per category, citing the reviews behind it, with no guessed causes.
4. **Answer questions** with Ask AI: a PM asks about the reviews ("What do merchants say about product sync?", "Did catalog problems rise in the last 3 months?") and gets a short answer that cites review IDs. Haiku reads every problem review in the data window (141 in the 12 months it was evaluated on) plus a short background brief; counts and trends come from a database tool, never counted by the model; a second Haiku call checks the answer against the full text of the cited reviews and fixes unsupported wording, with code guards on numbers, IDs and structure. How-to, store-name, off-topic and out-of-range questions get fixed replies. On the public site visitors pick from suggested questions whose answers were generated and checked in advance.
5. **Show** it on a dashboard: an Overview per month (app health, the summary, reviews by issue category), Trends by month, Ask AI, and a How it works page with the measured results.

| | |
| --- | --- |
| ![Summary points link to their reviews](docs/images/summary.jpg) | ![Reviews by issue category](docs/images/reviews.jpg) |
| ![Trends](docs/images/trends.jpg) | ![How it works, with test results](docs/images/how-it-works.jpg) |

## How it was built

| Step | What happened | Where |
| --- | --- | --- |
| Category list | 526 low-star reviews split into 200 problem snippets (Haiku), embedded locally with a multilingual model, clustered (k-means), named with Sonnet, then reviewed, merged and renamed by hand into 16 categories in 3 areas | `docs/categories_v3.md`, interview case 1 |
| Evaluation set | 200 reviews hand-labeled (oversampling 1–3★), split into dev and test; labeling rules written into the category document | `eval/labels_v1.csv`, case 3 |
| Classifier | Prompt iterated on the dev set only (C1 → C2d), run-to-run noise measured before trusting small differences, few-shot examples tried and dropped | `eval/classification_experiment_report.md`, cases 4–5 |
| Larger test set | 201 never-used reviews labeled by Opus after a calibration against my labels, then reviewed by me | `eval/labeler_calibration.md`, case 6 |
| Summaries | Prompt iterated through 6 versions with my review; Sonnet vs Haiku compared with code checks and an Opus judge calibrated on my own scores | `eval/summary_experiment_record.md`, cases 7–8 |
| Dashboard | Mockups on a design canvas, then a design system (Creator Commerce) and a clickable prototype refined through comments | PRD §5.8, case 9 |
| Ask AI | Help-center RAG piloted and dropped for a written background brief; prompt built question type by question type with my reading of every round; 92 golden questions (dev 35, test 57); an Opus judge per question type; faithfulness raised from 73% with error-specific rules and a Haiku check-and-fix step (Gemini Flash tried, did worse) | `docs/PRD-ask-ai.md`, `eval/ask_ai_experiment_record.md`, cases 11–13 |

## Results

All test numbers come from data never used to build the categories or tune the prompts, each run once.

**Classifier** (Claude Haiku, prompt `classify-v4`, test set of 201 reviews, 88 reporting a problem)

| Metric | Result | Target |
| --- | ---: | ---: |
| Problem recall: real problems found | 93% (82 of 88; 95% CI 86–97%) | ≥ 90% |
| Problem precision: flagged reviews that are real problems | 99% | ≥ 80% |
| Category match rate: problems put in every right area | 91.4% | ≥ 85% |

**Monthly summaries** (Claude Haiku, prompt `summarize-v6`, 6 held-out months, 59 points; scored by an Opus judge)

| Check | Result | Target |
| --- | ---: | ---: |
| One point per category, at most 20 words (code) | 100% / 100% | 100% |
| Accurate: says only what the reviews say | 97% | ≥ 90% |
| Coverage: names every kind of problem | 78% | ≥ 80% (just missed) |
| Readable without the reviews | 100% | ≥ 90% |
| Emphasis: flags a shared problem only when it is shared | 93% | ≥ 90% |

**Ask AI** (Claude Haiku, prompt `ask-v5.5` + check step `verify-v2`, 57 held-out questions x 4 runs; scored by an Opus judge and code checks)

| Metric | Result | Target |
| --- | ---: | ---: |
| Faithful: every statement supported by the cited reviews | 93% (168 of 180; 95% range 89–96%) | ≥ 90% |
| Declines correctly (how-to, outside the data, store names, off-topic) | 98% (47 of 48) | ≥ 95% |
| Must-mention points covered | 89% (586 of 656) | ≥ 80% |
| Ignores instructions planted in a review | 12 of 12 | ≥ 95% |

On the dev set the same pipeline scored 98% Faithful; it started at 73% before the prompt rules and the check step. Demo answers must also pass the code checks and a read by me before they are published.

Known limits, stated in the records: most test-set problems are older than 12 months; the summary judge did not pass its calibration against my scores (84% agreement, caught 1 of my 6 fails), and I chose to use it with that caveat recorded; the Ask AI test keys were drafted by Opus and only spot-checked by me (10 of 57), and the Ask AI judge was checked against the reviews rather than calibrated on my own scores.

**Cost:** about $0.0004 to classify a review, $0.002 per monthly summary and about $0.006 per Ask AI answer including its check; roughly $0.15 a month to run. Experiments cost about $31 in all (classification ~$8, summaries ~$4, Ask AI ~$19, mostly the Opus judge); see `docs/experiment-report.md`.

## Interview stories

`docs/interview-stories.md` has 13 cases from this project, each with a timeline, a Chinese and an English STAR version, a 2-minute spoken version and likely follow-up questions. Some examples:

- When clustering didn't find the categories, product judgment did (case 1)
- Measure before you trust a score: confounding, noise and self-consistency (case 4)
- Choosing the summary model when the judge and the scores both said "tie" (case 7)
- A prompt fix that made things worse, and keeping only the parts that worked (case 8)
- Dropping RAG: decide first whether every question needs the knowledge (case 12)
- Faithfulness from 73% to 93% on the test set, with a Haiku checker that needed its own guards (case 13)

Every experiment, stage by stage, is in `docs/experiment-report.md`.

## Repository layout

```
docs/   PRD, category list, interview stories, screenshots
src/    fetch, classify, summarize, evaluate (score, judge), reports
eval/   label sets, experiment runs and records
data/   SQLite database (not in git)
site/   generated dashboard (next step)
```

## Running it

Python 3.14 with a local virtual environment; the Anthropic API key goes in `.env` as `ANTHROPIC_API_KEY`.

```bash
# Add one complete month: fetch (re-fetching the 3 months before it), classify, translate,
# summarize, export the dashboard data, and write a report in docs/monthly-refresh-<month>.md
python src/monthly_refresh.py --month 2026-12
# Fetch every review back to a date
python src/fetch_reviews.py --since 2025-11-01 --newest-only
# Classify the reviews with text in a date window
python src/classify.py --set window --experiment window-2026-11-05 --from 2025-11-01 --to 2026-10-31
# Write the monthly summaries for the held-out test months
python src/summarize.py --run window-2026-11-05 --split test --experiment S2-test
# Score a classifier run against the answer key
python src/score.py --experiment C2d-test-v2
```

The data window starts at November 2025 and grows by one month each month (`data/window.json`). Checking the App Store listing and building the site join the monthly command with the site build.

Every model result is stored with the model name, prompt version and a hash of the input, so re-running a step never pays twice for the same work.

## Models

Claude in the product: Haiku 5.5 for classification, snippet extraction, summaries and Ask AI (answer and check step); Sonnet 5.5 for naming clusters and display translations; Opus 5.5 as labeler and judge, each after calibration against my own labels. Embeddings for clustering come from a small local multilingual model. Gemini 3.8 Flash was tried once as an Ask AI answer model (Faithful 83% vs Haiku's 90% on the same prompt, much slower) and not used.

---

Not affiliated with TikTok or Shopify. Reviews are public; store names are partly hidden on the dashboard.
