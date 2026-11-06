# CLAUDE.md — TikTok Shopify Plugin Health Monitor

Read `docs/PRD.md` first. It is the source of truth for what to build and why. This file covers how to work and decisions not spelled out in the PRD.

## About the owner

- Former TikTok Ads PM building this as a job-search portfolio project to practice LLM application skills (clustering, prompt iteration, model comparison, evals).
- Not an engineer. Claude Code writes the code; the owner makes product decisions.
- Talk to the owner in **Chinese**, in plain language. Explain technical terms briefly when they first come up.
- All code, comments, file contents, model prompts and model outputs are in **English**.

## How to work

- The owner's main goal is learning, not speed. Don't race ahead or draft everything for the owner to click through. After producing something the owner should understand (a prompt, a metric, a design choice), stop and ask them to read it closely, and point out what to look for and why it is the way it is (e.g. "read the first prompt; why is it this long?").
- For every new task, say where it sits in the whole project and what role it plays.
- Give a rough time estimate for each task (owner time and waiting time). At major milestones, lay out the timeline for the rest of the project.
- Before any multi-step task, state the plan in a few lines and wait for approval. For small, clearly scoped tasks, just do them.
- One step at a time. After each step, say what changed and what the owner should check.
- After finishing each step, update Current status and commit.
- When a decision is a product judgment (category boundaries, thresholds, what the dashboard shows), ask; do not decide silently.
- Never invent data, labels or metrics. Evaluation labels come from the owner or from a labeler model the owner approved: hand labels; labels drafted by a stronger model that passed calibration against the owner's labels and were then reviewed by the owner (test set v2, owner decision Nov 3, 2026); or, for test sets after v2, labels from Opus 5.5 with no owner review (owner decision Nov 4, 2026, based on the calibration and the test v2 review in `eval/labeler_calibration.md`). Record for every label set who drafted it and how it was reviewed. Unreviewed Opus labels are valid only with the prompt and category list they were calibrated on (`classify-v4`, `docs/categories_v3.md`); a new category version or labeler prompt needs a new calibration. The classifier being evaluated never drafts its own answer key.
- Interview stories: when the project produces a case worth telling in a job interview (a pivot, a failed approach and what replaced it, a product judgment call, a measured improvement), ask the owner whether to add it to `docs/interview-stories.md`. Each case there has a timeline, its place in the project, Chinese and English versions (STAR plus a 2-minute spoken version), and likely follow-up questions. Use real project numbers only; mark unmeasured results as such. This file is the one exception to "file contents in English": it is bilingual by design.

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
- ~15,960 reviews total; recently ~7/day (~220–580 per month in 2026).
- Each review shows date, store name, country, "time using the app", and text. Edited reviews show an "Edited <date>" date. Star ratings are not in the visible text; parse them from the page HTML.
- Fetch politely (delay between requests), public pages only, no sign-in.
- Product context (owner): the TikTok Shopify app is a low-frequency connector that syncs data and links TikTok Business Center, Ads Manager and TikTok accounts; neither team maintains it much. Merchants then work in TikTok Shop Seller Center (promotions, banners, creator collaborations, payouts, verification) or Ads Manager. Reviews on the plugin page often describe the whole TikTok Shop journey, and merchants don't say which system failed.

**Storage and processing**
- SQLite database in `data/`.
- Store every model result with the model name and prompt version, so re-runs never pay twice for the same work.
- Each store can leave one review; an edited review replaces the old version, counts in the period of its edit date, and is re-classified.

**Periods**
- Reports are calendar months (owner, Nov 5, 2026; two-week periods held only 2–7 problem reviews). Each review counts in the month of its date (edit date if edited).
- MVP scope: the last 12 complete months (Nov 2025 – Oct 2026). No recurrence lookback (spike / recurring moved to the PRD backlog).
- `src/periods.py` still holds the old two-week periods; the classifier and fetcher take explicit dates (`--from` / `--to`, `--since`) for monthly work.

**Category list (taxonomy)**
1. Use Haiku to split each problem review into short snippets, one per problem; drop praise.
2. Embed the snippets locally and cluster them (HDBSCAN or k-means).
3. Use Claude to draft a name and definition for each cluster.
4. The owner reviews, merges, splits and renames, and freezes the list.
- If the MVP window has too few problem reviews, also use 1–3★ reviews from the past 12 months for clustering only.
- **v3 is frozen** in `docs/categories_v3.md` (16 categories, 3 areas, Nov 3, 2026; v1 had 19 in 4 areas, v2 merged A4 into G1, v3 merged the App & account setup and General areas and A5/G2 into G3). It is the source of truth for category IDs, definitions and placement rules. Any change creates a new version and requires re-running the classification evaluation.
- No plugin / non-plugin split. Every problem goes to one of three areas, each with its own categories and its own "Other": **TikTok Shop** (shop creation, verification, listings, sync, payouts, policy), **Marketing** (ads, pixel, catalog for ads), **General & app setup** (the app itself and account linking, which affect both, plus problems with no context to tell the area). Support: S7 Shop, M3 ads, G1 when the review doesn't show which.

**Model input and output**
- Classification sees only the review text and an ID (no star rating, store name or country). It returns JSON: `has_problem`, category IDs chosen only from the frozen list (`docs/categories_v3.md`), and for non-English reviews the source language and an English translation (same call, no extra cost). An unknown category is retried once, then filed under the "Other" category of the closest area and logged. Placement rules from `docs/categories_v3.md` go into the prompt.
- One summary per month, grouped by area, covering only that month's problem reviews. Within each area, one point per category that has reviews that month, combining that category's complaints (owner, Nov 5, 2026); a review in two categories is cited in both. Returns JSON points, each with its category, text, and the review IDs it cites. No guessed causes. Each point about 30 words or fewer (about two lines), naming the most specific cases; mild remarks (e.g. a 5★ "approval took a few days") are included, so every review of the category is cited; when ≥ 3 reviews of a category describe the same specific problem, the point leads with it and says several merchants report it, in the text only (owner, Nov 5, 2026).

**Dashboard** (mockup v2, Nov 5, 2026: board "Proposal v2 — monthly report, real data (October 2026)" on the design canvas; PRD §5.8 still describes the older two-week version and must be updated once the owner approves the mockup)
- Static HTML in `site/`, published later with GitHub Pages.
- Store names are masked except the first and last letter (e.g. "E*****a").
- **Reports are calendar months** ("October 2026"); the report selector at the top steps month by month. A month has ~7–19 problem reviews versus 2–7 per two weeks. Periods section and PRD (§5.1, §5.3, §5.6, §6, §7) updated Nov 5.
- **Area names on the page:** TikTok Shop, TikTok Ads, General App Issue (display names for the v3 areas Shop, Marketing, General & app setup). Used everywhere on the page; category names and IDs unchanged. This resolves PRD Q4.
- **Page order:** report selector → Data Overview → User Feedback Summary → User Reviews by Issue Category → Trends over time. The report selector controls the first three sections; Trends has its own range selector (last 6 months, last 12 months, custom). No other date controls.
- **Data Overview:** four cards: App Store page check, overall rating, rating for the selected month (with change from the previous month), negative reviews (1–2★, count and share).
- **User Feedback Summary:**
  - Under the title, one line explains the section: specific problems merchants raised, picked out by AI as worth the product team's attention; a review counts when it points to a clear, actionable issue, not just general complaints or praise.
  - Three columns, one per area. Each column: a card with the area name and its number of problem reviews this month, and directly below it that area's summary points. No overall total. An area with no reviews says "No reports this month."
  - Similar reports are merged into one point. Each area shows its top 5 points by number of reviews, then "Show N more"; areas expand independently. Each point is at most two lines.
  - Summary uses only the selected month's reviews, about 200 words at most; no spike or recurring labels for now (backlog).
- **User Reviews by Issue Category:** list and detail.
  - Left: one column grouped by area. Each area starts with a full-width colored band (TikTok Shop blue `#1F5F99` with white text, TikTok Ads yellow `#E0A040` and General App Issue gray `#9AA19B` with dark text) showing the area name and review count; below it the area's categories with reviews this month, sorted by count; categories with none folded into one gray line.
  - Right: the selected category's reviews. Clicking a category on the left switches the right panel; no scrolling down to find reviews.
  - Both panels have a fixed height and scroll on their own; on a phone they stack. Reviews show 10 per page. No "Needs attention" label and no earlier-reviews view for now (backlog).
- **Trends over time** (one bar or dot per month; value above each bar or dot): all reviews; reviews reporting a problem (count and share); reviews reporting a problem by area (grouped bars, not stacked, because one review can be in two areas); negative reviews (count and share); average rating. Months not yet fetched show as dashed placeholder bars. No decorative mini bars, no "latest" highlighting.
- Copy: no internal terms on the page ("period", "layer", "recall", etc.). Internal concepts get a plain label or a tooltip. No captions that repeat the title or chart.
- Reviews are always shown in English. Non-English problem reviews (the ones the dashboard shows) are translated by Sonnet (`src/translate_reviews.py --window-run`, prompt `translate-v2`; owner decision Nov 4, 2026, after Haiku's classification-call translation again reversed the meaning of Italian "importa"). The Haiku translation from the classification call is the fallback. Show "Translated from <language>" with a link to the original. If translation is missing, show the original with a note. Long reviews show two lines plus "Read more". Every review links to Shopify.
- Edge states to build: no reported problems in the selected month (one clear message plus a link to the latest report that had problems), very few reviews, a month with many problems (see above), many categories and reviews, a failed summary (notice, then the reviews directly), long names and long text.
- **Before development: a full clickable prototype, every path drawn, not only the happy path** (owner, Nov 5; mockup v2 has almost no edge cases). For User Feedback Summary and User Reviews by Issue Category, show at least: a month with no problem reviews at all; one or two areas empty while others have reviews; a month with very few reviews (1–2); a month with many problem reviews and many points (long summary, "Show N more" expanded and collapsed); an area with many categories; a category with many reviews (paging); a failed summary; long category names and long review text; non-English reviews; phone width. Clicks, scrolling and expanding must work so the owner can judge them.
- **Open, decide before development:** how summary points link to their reviews. Option on the canvas: "31 reviews" as a link that opens those reviews in the issue section, instead of listing every review ID. The owner can't judge clicks and scrolling from a static mockup, so build a small clickable version of the summary and issue sections first and decide on that. Copy and remaining details are also revised then.

## Evaluation (see PRD §6)

- Classification eval set: ~200 reviews, oversampling 1–3★ so there are ≥ 40–50 reviews that report a problem. The 1–3★ part is drawn from the past 12 months (the MVP window alone has too few); the rest from the MVP window. Split into dev (~120) and test (~80). Never tune prompts on the test set.
- Headline metrics (owner, Nov 3): problem recall (primary), problem precision, and **category match rate** (among reviews both call a problem, share where every area the owner tagged got at least one model category). Category-level recall / precision are diagnostics only. `src/score.py` reports all.
- Experiments, changing one thing at a time: C1 Haiku baseline → C2 improved prompt → C3 fixed few-shot examples; S1 Sonnet summaries vs S2 Haiku summaries (monthly summaries; the owner scores the hand checks).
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
- Category list done: test set held out (`eval/test_set_ids.csv`, 80 reviews, never used for categories or prompt tuning); snippets extracted with Haiku (`src/extract_snippets.py`, `snippets-v2`, 526 reviews → 200 snippets); areas assigned with Haiku (`src/assign_areas.py`, `areas-v2`); clustered within each area (`src/cluster_snippets.py`, k-means); names drafted with Sonnet (`src/name_clusters.py`, `names-v2`); owner review page `docs/taxonomy-review-by-area.html`; v1 frozen Nov 2, 2026, revised to v3 on Nov 3 (`docs/categories_v3.md`). PRD updated for the area model.
- Evaluation set built: dev set drawn (`src/make_dev_set.py` → `eval/dev_set_ids.csv`, 70 rated 1–3★ + 50 rated 4–5★, no overlap with test). Non-English reviews translated for labeling only (`src/translate_reviews.py`; Haiku mistranslated technical words, e.g. Italian "importa" as "matters" instead of "imports", so the sheet uses Sonnet, prompt `translate-v2`). Label sheet `eval/label_sheet_v1.xlsx` (`src/build_label_sheet.py`): all 200 dev + test reviews shuffled, no split column, star ratings hidden, dropdowns for has-problem and up to 3 categories.
- Open: Data was fetched Oct 15, 2026; the period windows move with today's date, so re-run `src/fetch_reviews.py` before running the pipeline on the MVP window. Before the dashboard relies on translations from the Haiku classification call, check them against the Sonnet translations in the `translations` table (Haiku mistranslated technical phrasing during eval prep).
- Labeling done (Nov 2, 2026): `eval/label_sheet_v1.xlsx` exported by `src/export_labels.py` to `eval/labels_v1.csv` (the answer key experiments read). After post-labeling changes (`eval/label_changes.csv`), 66 of 200 reviews report a problem: dev 48, test 18 (test re-labeled Nov 3). 1 marked Unsure. The test set's 16 problem reviews make its recall estimate wide (roughly ±20 points); report the range.
- Boundary difficulties the owner hits are logged in `eval/labeling-notes.md` (verification: Seller Center vs Business Center; catalog: shop vs ads; UI: plugin vs Seller Center), with the rules decided so far; the decided rules are written into `docs/categories_v3.md` (dated clarification, Nov 2). Unclear cases tagged in both places: business verification with no system signal (S1 + A1) and a "catalog" with no shop or ads signal (S4 + M1, rule 8 revised Nov 3); product sync without "catalog" wording defaults to S4.
- C1 done (Nov 3, 2026): `src/classify.py` (prompt `classify-v1`, generated from what is now `docs/categories_v3.md`) and `src/score.py`; record in `eval/experiments/C1/` and `eval/improvement_record.md`. Dev: problem recall 93%, precision 89%; category labels recall 75%, precision 65%. Haiku still mistranslates "importa".
- C2a done (Nov 3, 2026): prompt `classify-v2` after the owner's prompt review (rules numbered; category list v3). Dev: problem recall 94%, precision 90%; category labels 74% / 64%, flat against C1 rescored on the same answer key (92% / 94%, 74% / 68%). S1 improved; A3 and G1 over-applied; S7 recall still 50%. Record in `eval/experiments/C2/`.
- Lesson recorded: C1 → C2a changed categories, labels and prompt together, so it can't attribute any change. From C2a on: categories (v3) and answer key frozen, C2a is the clean baseline, one prompt change per round, and run-to-run noise should be measured (re-run the same prompt) before trusting small differences.
- Noise measured and C2b done (Nov 3): the C2a prompt re-run twice moves ±2–3 points (recall 90–94%, precision 90–96%). C2b (prompt `classify-v3`, rules 11/A3/M2 aligned with rule 1): recall 92%, precision 98%, category 71% / 65%; mostly within noise, precision and A3 over-use slightly better. `src/classify.py` can now re-run a saved prompt (`--prompt-file`, `--prompt-version`, `--repeat`).
- Owner reviewed all C2b category errors (Nov 3): 16 dev labels changed with rule reasons (rule 8 revised: unclear "catalog" → S4 + M1). Rescored on the new key: C2b recall 92%, precision 98%, category 84% / 91% (C2a range 80–84% / 87–90%). Dev scores now flatter the model because labels moved toward it; the blind test-set re-label is the fair check. Answer key: 64 problem reviews (dev 48, test 16).
- C2c not run (Nov 3): owner accepted the 3 recurring misses rather than widen rule 1 (complexity risk). Old rule 9 removed (denials follow the verification rule, now rule 9); 12 rules. Report: `eval/classification_experiment_report.md` (C1 → C2b on the current answer key; layer 1 flat at 92% recall, category scores up but flattered by dev label changes). Interview cases 4 (confounding, noise, self-consistency) and 5 (rule conflicts, pruning) added.
- C3 done (Nov 3): 8 examples (C3) and 4 owner-chosen examples (C3a) both did worse than C2d on category recall (79% / 80% vs 85%); examples fixed some S7 misses but the model copied example labels onto look-alike reviews. **Final classifier: C2d** (prompt `classify-v4`, generated from `docs/categories_v3.md`, no examples).
- **Test-set result (Nov 3, final):** C2d run once on 80 test reviews: problem recall 89% (95% CI 67–97%), precision 94% (73–99%); category labels 75% / 71% (dev 85% / 91%). Policy: test set read, not used to change the prompt; later improvements need a new test set from fresh reviews. Record: `eval/experiments/C2d-test/`.
- Targets set (Nov 3, PRD §4): problem recall ≥ 90%, precision ≥ 80%, category match rate ≥ 85%; summary targets provisional until S1. C2d's test recall (89%) is just below 90%, but the first test set has only 18 problem reviews (95% CI 67–97%), too small to judge. Owner wants a larger test set (~100 problem reviews) from reviews never used for categories or tuning.
- Test set v2 started (Nov 3): refetched (`src/fetch_reviews.py --lowstar-since 2024-11-04`; database now 2,267 reviews, backup `data/reviews_backup_2026-11-03.db`). `src/test_v2_pool.py` → `docs/test-v2-pool.md`: 138 unused 1–3★ reviews with text (131 dated Sep 2024 – Dec 2025, i.e. older than the dev set; only 2 new since Oct 15) and 63 unused 4–5★. Estimated ~90 problem reviews if all are used. Owner to decide: use this pool or fetch further back; whether to calibrate Opus as a labeler first.
- Test set v2 drawn (`src/make_test_v2_set.py` → `eval/test_v2_set_ids.csv`, all 201 unused reviews with text: 138 rated 1–3★, 128 of them older than 12 months; 63 rated 4–5★). `src/classify.py` refuses to run the classifier on it until `eval/labels_test_v2.csv` exists; `--model` / `--effort` added for the labeler.
- Labeler calibration (Nov 3, `eval/labeler_calibration.md`, runs `L1-dev` / `L1-test`, $3.19): Opus 5.5 with the classifier prompt. Has-problem kappa 0.98 / 0.97 (pass, owner self 0.93); category match rate 87% / 89% (just below the 90% bar; no better than Haiku). Its 2 layer-1 disagreements are the same calls Haiku makes. Owner to decide how Opus is used for test v2.
- Test v2 labeling plan (owner, Nov 3): hybrid. Opus drafted all 201 (`L1-test-v2`, $3.37; 89 problems). Review sheet `eval/review_sheet_test_v2.xlsx` (`src/build_review_sheet_v2.py`): "1 Check problems" = 70 Opus no-problem reviews (all 50 rated 1–3★ + 20 random of 62 rated 4–5★), "2 Check categories" = 89 Opus problems; pre-filled, stars hidden. The other 42 keep Opus's label. `src/export_labels_test_v2.py` → `eval/labels_test_v2.csv` with `label_source` per review.
- Scoring change (owner, Nov 4): for rules 8 and 9 (tag both S4 + M1 / S1 + A1 when the system is unclear), either category of the pair counts as the full answer in `src/score.py`; the classifier prompt and labeling still tag both. All runs rescored: C2d dev category match rate 96% (was 91%), test unchanged at 88%; conclusions unchanged. Owner keeps tagging both in the test v2 sheet.
- Scoring change 2 (owner, Nov 4): A3 not scored (too easy to read into complaints that never state it); removed from key and model answer in `src/score.py` (`NOT_SCORED`), A3's own diagnostic line kept, classifier and labeling unchanged. C2d now: dev category match rate 93% (40/43), test 94% (15/16).
- Test v2 done (Nov 4): owner reviewed the sheet (9 of 159 labels changed, none of the 70 Opus no-problem reviews flipped to Yes); `eval/labels_test_v2.csv`, 88 problem reviews. `src/score.py` reads it for set test_v2 with by-stratum breakdowns. C2d run once (`eval/experiments/C2d-test-v2/`, $0.085): problem recall 93% (82/88, CI 86–97%), precision 99%, category match rate 91.4% (74/81, official; 90.1% under pre-run rules). All PRD targets met on the point estimate. Caveats: 92% of problems older than 12 months; key's has-problem labels nearly all Opus's. Weakness: S7 recall 64% (support filed as G1). Scoring change 3 (owner, after the test v2 run): S7, M3 and G1 count as one support group (`SUPPORT_GROUP` in `src/score.py`); only test v2 changed (category match rate 91%, owner adopted 91.4% as the official figure, 90.1% pre-run reported beside it), S7 recall 80%.
- Labeler decision (owner, Nov 4): future test sets use Opus 5.5 labels without owner review (option B); recorded in `eval/labeler_calibration.md` with the risks (blind category agreement 87% on dev, below the 90% bar; Opus and Haiku errors correlate).
- Milestone 5 started (Nov 4): refetched (database 3,476 reviews; backup `data/reviews_backup_2026-11-04.db`). Fetch now goes back over the MVP window plus the 6 earlier periods used for recurrence (`RECURRENCE_PERIODS` in `src/periods.py`; owner chose to classify them). MVP window Jun 22 – Oct 25, 2026; lookback Mar 30 – Jun 21. C2d classified all 959 reviews with text in Mar 30 – Oct 25 (`src/classify.py --set window`, run `data/runs/window-2026-11-04/`, $0.27). MVP window: 1,599 reviews, 493 with text, 41 report a problem (25 Shop, 1 Marketing, 21 General); review volume falls from ~250 to 80 per period. Report for owner: `docs/window-classification.md` (`src/window_report.py`).
- Translation check: 8 of 9 non-English problem reviews in the window match the Sonnet reference; Haiku again mistranslated Italian "importa" (2393695: "no longer matters" instead of "no longer imports"), which also put the review in G3. Owner decided (Nov 4): the dashboard shows Sonnet translations for non-English problem reviews (~$0.002 each, ~$0.05/year); Haiku's is the fallback.
- Dashboard mockup v2 done (Nov 5, 2026): monthly reports, three areas with display names, User Feedback Summary, grouped list-and-detail issue section, monthly trends; recorded in the Dashboard section above (resolves PRD Q4). PRD §5.8 still describes two-week reports; update it once the owner approves the mockup.
- PRD updated for monthly reports (Nov 5, 2026): 12-month MVP, one monthly summary grouped by area, spike / recurring and earlier-reviews-per-category moved to a Backlog section, summary checks to be revised after reading real months.
- Milestone 6 (summaries) started (Nov 5): 12-month backfill done (`src/fetch_reviews.py --since 2025-11-01 --newest-only`; database 6,235 reviews; backup `data/reviews_backup_2026-11-05.db`). C2d classified all 1,798 reviews with text in Nov 2025 – Oct 2026 (run `data/runs/window-2026-11-05/`, ~$0.30; 7 rate-limited calls retried). 142 problem reviews (Shop 75, Marketing 12, General 87); 7–20 per month. Busiest month Jun 2026 (20), quietest Sep 2026 (7, tied with Oct). Report: `docs/monthly-problems.md` (`src/month_report.py`). Owner read Jun and Sep and set the summary rules (one point per category, ~30 words, mild remarks included). Summary months split (`eval/summary_months.csv`): dev Nov 2025, Jan, Mar, Jun, Aug, Sep 2026 (68 problem reviews); test Dec 2025, Feb, Apr, May, Jul, Oct 2026 (74), test run once at the end. Sonnet display translations added for the 12 months (14 new). `src/summarize.py` written; prompt iterated on dev months with owner feedback (Sonnet, ~$0.25 so far): v1 retold reviews (too long) → v2 one sentence ≤15 words but kept only one problem → v3 "overall issue, including kinds", unrelated complaints listed without implied causal links → v4 single-review categories summarized, not retold. Owner accepted that a multi-category review may leak details into another point. v4 run on all 6 dev months (`eval/experiments/S1-try-v4/`); the 3+ emphasis fired twice (Jan 2026 S1, S4). Owner reads v4 next.
