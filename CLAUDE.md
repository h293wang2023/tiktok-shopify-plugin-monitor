# CLAUDE.md — TikTok Shopify Plugin Health Monitor

Read `docs/PRD.md` first. It is the source of truth for what to build and why. This file covers how to work and decisions not spelled out in the PRD.

## About the owner

- Former TikTok Ads PM building this as a job-search portfolio project to practice LLM application skills (clustering, prompt iteration, model comparison, evals).
- Not an engineer. Claude Code writes the code; the owner makes product decisions.
- Talk to the owner in **Chinese**, in plain language. Explain technical terms briefly when they first come up.
- All code, comments, file contents, model prompts and model outputs are in **English**.

## How to work

- Before any multi-step task, state the plan in a few lines and wait for approval. For small, clearly scoped tasks, just do them.
- One step at a time. After each step, say what changed and what the owner should check.
- After finishing each step, update Current status and commit.
- When a decision is a product judgment (category boundaries, thresholds, what the dashboard shows), ask; do not decide silently.
- Never invent data, labels or metrics. Hand labels for evaluation come from the owner only, never from a model.

## Environment

- Project folder: `~/Claude/Projects/tiktok-shopify-plugin-monitor` (macOS, 8GB RAM, Python 3.14).
- Always use the project virtual environment `.venv`. Install packages into it with `pip`. If a package does not support Python 3.14, say so and propose recreating `.venv` with Python 3.12.
- The API key is in `.env` as `ANTHROPIC_API_KEY`, loaded with `python-dotenv`. **Never print, log or display the key.** Never write it anywhere else.
- Git: commit freely with clear messages, but **do not push**. The owner pushes from GitHub Desktop.
- Keep `.env`, `.venv/`, `.DS_Store` and `data/*.db` out of git.

## Technical decisions

**Models**
- Classification (Layers 1–2) and splitting reviews into problem snippets: `claude-haiku-5-5`.
- Period summaries (Layer 3): `claude-sonnet-5-5` by default; experiment S2 tests whether Haiku is good enough.
- Clustering embeddings: a small **multilingual** sentence-transformers model run locally (free; reviews include non-English text). Claude does not produce embeddings.
- Do not use any other vendor's models.

**Data source**
- Reviews: `https://apps.shopify.com/tiktok/reviews?sort_by=newest&page=N` (10 reviews per page, newest first). Listing: `https://apps.shopify.com/tiktok`.
- ~15,960 reviews total; recently ~7/day (~100 per two-week period).
- Each review shows date, store name, country, "time using the app", and text. Edited reviews show an "Edited <date>" date. Star ratings are not in the visible text; parse them from the page HTML.
- Fetch politely (delay between requests), public pages only, no sign-in.

**Storage and processing**
- SQLite database in `data/`.
- Store every model result with the model name and prompt version, so re-runs never pay twice for the same work.
- Each store can leave one review; an edited review replaces the old version, counts in the period of its edit date, and is re-classified.

**Periods**
- Fixed, non-overlapping two-week periods, Monday to Sunday, from a fixed anchor Monday.
- MVP scope: the most recent 9 periods (~18 weeks, ~1,500 reviews). Recurrence looks back over the previous 6 periods.

**Category list (taxonomy)**
1. Use Haiku to split each problem review into short snippets, one per problem; drop praise.
2. Embed the snippets locally and cluster them (HDBSCAN or k-means).
3. Use Claude to draft a name and definition for each cluster.
4. The owner reviews, merges, splits and renames, and freezes the v1 list. Always include "Other plugin issue". Add a product-area layer only if there are more than 12 categories.
- If the MVP window has too few problem reviews, also use 1–3★ reviews from the past 12 months for clustering only.

**Model input and output**
- Classification sees only the review text and an ID (no star rating, store name or country). It returns JSON: `is_plugin_issue`, categories chosen only from the frozen list, and for non-English reviews the source language and an English translation (same call, no extra cost). An unknown category is retried once, then filed under "Other plugin issue" and logged.
- Summaries return JSON items, each with type (`spike` / `recurring` / `isolated`), text, and the review IDs it cites. Under 150 words. No guessed causes.

**Dashboard** (follows the approved mockup; full description in PRD §5.8)
- Static HTML in `site/`, published later with GitHub Pages.
- Store names are masked except the first and last letter (e.g. "E*****a").
- Page order: report selector (top) → Data Overview → User Reviews by Issue Category → Trends over time. The report selector controls the two sections directly below it; Trends has its own range selector (last 18 weeks, 6 months, 12 months, custom). No other date controls.
- Copy: no internal terms on the page ("period", "layer", "recall", etc.). Show real start and end dates instead of period names. Internal concepts get a plain label or a tooltip. No captions that repeat the title or chart.
- Issue section uses a list-and-detail layout:
  - Left: categories that have reviews in the selected report, "Needs attention" first (spike or recurring merged into this one label), then by review count. Categories with no reviews are folded into one line ("No reports in these 2 weeks: …").
  - Right: the selected category's summary as bullets, each citing its review IDs, then its reviews.
  - Both panels have a fixed height and scroll on their own; reviews show 10 per page.
- Charts: value printed above each bar or dot; start and end dates under each bar. App technical problems and negative reviews each get two charts (count and share). No decorative mini bars, no "latest" highlighting.
- Reviews are always shown in English. The classification call also returns an English translation for non-English reviews; show "Translated from <language>" with a link to the original. If translation is missing, show the original with a note. Long reviews show two lines plus "Read more". Every review links to Shopify.
- Edge states to build: no technical problems in the selected report (one clear message plus a link to the latest report that had problems), very few reviews, many categories and reviews, a failed summary (notice, then the reviews directly), long names and long text.

## Evaluation (see PRD §6)

- Classification eval set: ~200 reviews, oversampling 1–3★ so there are ≥ 40–50 plugin issues. The 1–3★ part is drawn from the past 12 months (the MVP window alone has too few); the rest from the MVP window. Split into dev (~120) and test (~80). Never tune prompts on the test set.
- Experiments, changing one thing at a time: C1 Haiku baseline → C2 improved prompt → C3 fixed few-shot examples; S1 Sonnet summaries vs S2 Haiku summaries.
- Record every run (version, change, scores, notes) in `eval/`.

## Folder layout

```
docs/   PRD and design notes
src/    code: fetch, classify, summarize, build dashboard
data/   SQLite database
eval/   label sheets, experiment results, improvement record
site/   generated dashboard
```

## Current status

- Done: PRD, engineering setup (venv, `anthropic` and `python-dotenv` installed, API key tested with Haiku), dashboard mockup (list-and-detail layout approved), review fetch (`src/fetch_reviews.py`, 1,848 reviews in `data/reviews.db`; period anchor Monday 2026-01-05, MVP window Jun 8 – Oct 11, 2026) and data stats (`src/stats.py` → `docs/data-stats.md`).
- Data findings: only ~30% of reviews have text; the MVP window has 68 reviews rated 1–3★ (47 with text), and the 12-month clustering pool has 160 1–3★ reviews with text.
- Category list in progress: test set held out (`eval/test_set_ids.csv`, 80 reviews, excluded from clustering); problem snippets extracted with Haiku (`src/extract_snippets.py`, prompt `snippets-v2`, 526 reviews → 200 snippets); embedded and clustered (`src/cluster_snippets.py`; HDBSCAN found no usable structure, so k-means with k=12, run `kmeans-k12`); names drafted with Sonnet (`src/name_clusters.py`, prompt `names-v1`); review page built (`src/build_taxonomy_review.py` → `docs/taxonomy-review-kmeans-k12.html`).
- Owner decision (Nov 2, 2026): drop the plugin / non-plugin split. Categories now sit under product areas: Marketing (ads, pixel, catalog for ads), TikTok Shop (shop creation, verification, listings, sync, payouts), App & account setup (app itself and account linking, affects both), and General (no context, e.g. support with no topic, counted once). Support complaints are not merged into one category: support with context goes into the categories of its area (Marketing, TikTok Shop, or App & account setup for app and connection problems), support with no context goes to General. Catalog sync with no context defaults to TikTok Shop. An account or application denial with no sign of ads (e.g. "denied the first time, have your documents clear") defaults to TikTok Shop (likely shop review, less likely an Ads Manager account). A problem with too little information to place anywhere is ignored, not categorized. PRD not updated yet: the owner first checks the re-run.
- Re-run by area: areas assigned per snippet with Haiku (`src/assign_areas.py`, prompt `areas-v2`: Shop 118, setup 55, general 16, marketing 11); clustered within each area (k = 7 / 4 / 2 / 2); names drafted with Sonnet (`names-v2`); review page `docs/taxonomy-review-by-area.html`.
- v1 category list drafted for owner review: `docs/categories_v1_draft.md` (Shop 8, App & account setup 4, Marketing 5, General 3 categories; 4 open questions).
- Next: owner edits the draft and answers its open questions; then freeze `docs/categories_v1.md` and update PRD and CLAUDE.md for the area model.
