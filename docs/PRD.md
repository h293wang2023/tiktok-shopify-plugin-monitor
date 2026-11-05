# PRD: Partner Plugin Health Monitor (Shopify MVP)

Last updated: Nov 3, 2026

## 1. Background

TikTok extends its ads and commerce products to merchants through plugins published in partner app marketplaces, such as the Shopify App Store. Each plugin is co-developed by TikTok's engineering teams and the partner. After launch, the plugin moves into a steady-state phase, where merchant feedback becomes the main signal of how the integration performs in the field.

On Shopify alone, the TikTok plugin has accumulated 15,962 public reviews (4.8★ average, October 2026). These reviews contain detailed, first-hand reports on setup, catalog sync, pixel tracking, and ads workflows. At this volume, reading them systematically is not practical, and Shopify's built-in AI summary is written for merchants evaluating the app rather than for the product team. LLMs now make it affordable to read every review, extract specific product issues, and track them over time.

## 2. Problem Statement

Ads PMs responsible for partner plugins have no systematic view of the feedback merchants leave in app marketplaces. Product issues typically reach them through customer support, sales, or solution engineers during merchant conversations, so the product team responds to issues rather than anticipating them.

- Once a plugin reaches steady state, the teams that built it naturally move on to new priorities, and ongoing health monitoring is not yet a dedicated function. Plugin issues are therefore surfaced mainly through customer support tickets, sales feedback, and solution engineering escalations.
- The Shopify plugin has 15,962 reviews, including about 650 rated 3★ or below, with new reviews arriving weekly, more than can be read by hand.

## 3. Target User

|  |  |
| --- | --- |
| **Primary user** | TikTok Ads PM responsible for business or product areas related to partner plugins |
| **Secondary user** | Partnership BD, assessing partner integration health ahead of partner conversations |
| **Not for** | Merchants; support agents handling individual cases; partner-side engineers |

**Current workaround:** Issues reach the PM through escalations from customer support, sales, and solution engineers. Public reviews are read occasionally and informally.

## 4. Success Metrics

This project measures model quality rather than business outcomes. Targets are set after the v1 baseline is measured. The detailed checks behind each metric are in §6.

| Layer | Metric | Target | How it's measured |
| --- | --- | --- | --- |
| 1. Problem detection | Recall (primary); precision (floor) on "does this review report a problem?" | ≥ 90% / ≥ 80% | Hand-labeled eval set, sampled to include ≥ 40–50 reviews that report a problem |
| 2. Category match rate | Among reviews both the human and the model call a problem: share where every area the human tagged (TikTok Shop, Marketing, General & app setup) got at least one of the model's categories, i.e. every team that should see the review does | ≥ 85% | Same eval set; category-level scores kept as diagnostics |
| 3a. Pattern detection | Correctly flags a **spike** (≥ 2 reviews with the same problem in the current period) and a **recurring issue** (a current problem also seen ≥ 2 times in the previous 6 periods) | ≥ \[TBD\]% | 15–20 hand-labeled category-periods, including periods with spikes and recurring issues |
| 3b. Summary quality | Pass rate on each of 5 checks (see §6) | ≥ \[TBD\]% each | Same sample; 3 checks by code, 2 by hand |
| Guardrail | Ongoing API cost | ≤ $2/month | API billing |

### Metric definitions (layers 1–2)

Each review in the evaluation set has a human label (does it report a problem; which
categories) and a model label. Categories belong to three areas: TikTok Shop (S1–S8),
Marketing (M1–M3), General & app setup (A1–A3, G1, G3).

| Metric | Question it answers | Calculation |
| --- | --- | --- |
| **Problem recall** (primary) | Of the reviews that report a problem, how many did the model find? | Reviews both call a problem ÷ reviews the human calls a problem |
| **Problem precision** (floor) | Of the reviews the model calls a problem, how many really are? | Reviews both call a problem ÷ reviews the model calls a problem |
| **Category match rate** | When both agree a review reports a problem, did the model put it in every area the human did, so every team that should see it does? | Among reviews both call a problem: a review counts as a match if, for every area the human tagged, the model tagged at least one category in that area. Rate = matching reviews ÷ reviews both call a problem |

**Category match rate, worked example.** The human tags S4 + S7 + A3 (areas: TikTok Shop,
General & app setup). If the model tags S4 + S7, the review does not match: General & app
setup got nothing. If the model tags S1 + A2, it matches: both areas got a category, even
though the exact categories differ. Extra categories in other areas do not count against a
match. Reviews the model misses entirely are counted by problem recall, not here.

**Diagnostics, not targets:** exact category match rate and per-category recall and
precision are still reported by `src/score.py` to find error patterns.

**Why recall comes first:** a missed problem is never seen by the PM, while a false alarm can be dismissed in seconds by opening the source review.

### Final classification result (Nov 4, 2026)

Final classifier **C2d**: `claude-haiku-5-5`, prompt `classify-v4` (generated from
`docs/categories_v3.md`), no examples, default effort. Run once on **test set v2**: 201
reviews never used for categories, tuning or the dev set, 88 of which report a problem.
Labels drafted by Opus 5.5 and reviewed by the owner (159 reviewed, 9 changed). Scoring rules:
for rules 8 and 9 (tag both when the system is unclear) either category counts; A3 is not
scored (both fixed before the run); support categories S7, M3 and G1 count as one (added by
the owner after the run and adopted as the official rule, Nov 4).

| Metric | Target | **Result** | 95% CI | Met? |
| --- | --- | ---: | --- | --- |
| **Problem recall** (primary) | ≥ 90% | **93.2%** (82 / 88) | 85.9–96.8% | Yes (point estimate) |
| **Problem precision** | ≥ 80% | **98.8%** (82 / 83) | 93.5–99.8% | Yes |
| **Category match rate** | ≥ 85% | **91.4%** (74 / 81) | 83.2–95.8% | Yes |

Related metrics (diagnostic):

| Metric | Result |
| --- | --- |
| Problem detection counts | 82 found, 6 missed, 1 false alarm, 112 correctly no problem |
| Problem detection accuracy / F1 | 96.5% / 95.9% |
| Category labels recall / precision | 80% / 87% |
| Exact category match (both call a problem) | 54 / 82 (66%) |
| By area, recall / precision | TikTok Shop 92% / 98%, General & app setup 84% / 91%, Marketing 82% / 90% |
| Category match rate under the rules fixed before the run (without the support group) | 90.1% (73 / 81), CI 81.7–94.9% |
| First test set (80 reviews, 18 problems, Nov 3) | Recall 89% (CI 67–97%), precision 94%, category match rate 94% |
| Test v1 + v2 pooled recall | 92% (98 / 106), CI 86–96% |
| Cost of the run | $0.085 for 201 reviews |

Limits: 92% of the test set's problem reviews are older than 12 months, so the MVP window's
recent mix is underrepresented; the has-problem labels are almost all Opus's, and Opus and
Haiku errors correlate, so problems both models miss would not show. Main known weaknesses:
short or general complaints and feature requests are sometimes filtered out (rule 1
boundary), and some support complaints are dropped (3 reviews). Full report:
`eval/classification_experiment_report.md`.

## 5. Requirements

### Must have

**1. Collect reviews**

- Read the public reviews of the TikTok app on the Shopify App Store and save them locally.
- For each review, keep the date, star rating, text, store name, country, and how long the store has used the app.
- MVP scope: the most recent 9 two-week periods (about 18 weeks, \~1,500 reviews), so the latest 3 periods each have 3 months of history to compare against.
- Each run only fetches new reviews. Each review version is processed only once. An edited review replaces its earlier version, counts in the period of its edit date, and is classified again.

**2. Check the listing is healthy**

- Check that the app page loads and shows the app's name.
- Check that the Install button is shown, and that the install links behind it open without an error page. No sign-in or actual installation.
- Simple rule-based checks, no AI involved.

**3. Report on fixed two-week periods**

- Each period runs from a Monday to the Sunday two weeks later. Periods never overlap.
- Each review belongs to exactly one period, so trends are directly comparable.

**4. Build the issue categories from the data**

- Break each problem review into one short snippet per problem (a review about pixel and catalog becomes two snippets), group similar snippets together, then review each group by hand. The groups are only a starting point: the final list is set by product judgment, merging, splitting, or renaming groups as needed.
- Categories sit under three product areas: **TikTok Shop** (shop creation, verification, listings, product and order sync, payouts, policy), **Marketing** (TikTok ads through the app: pixel, catalog for ads, ad creation and results), and **General & app setup** (the app itself and linking Shopify to TikTok accounts, which can affect ads, shop or both, plus problems whose review doesn't show whether they are about the shop or ads).
- Name each group. Each category gets a one-line definition and 2–3 example reviews.
- Support has three categories: TikTok Shop support, ads support, and support where the review doesn't show which. Each area has its own "Other" category for problems that fit nowhere else.
- The current list is v3 (16 categories, frozen Nov 3, 2026), with its placement rules, in `docs/categories_v3.md`. Earlier versions: v1 (19 categories, 4 areas, Nov 2) and v2 (18; app support merged into "support, area unclear"). v3 merged the app-setup and general areas, since plugin problems already go to TikTok Shop or Marketing by the merchant's goal.
- Once set, the category list is fixed. Any change creates a new version and requires re-testing.
- If the MVP window (the latest 18 weeks) has too few problem reviews to form clear groups, also use 1–3★ reviews from the past 12 months when building the groups. This does not change which reviews the pipeline classifies; older reviews are classified only as part of the evaluation set (§6).

**5. Classify each review (AI)**

- **Step 1:** Does the review report a concrete problem? A problem must be specific enough to give a PM a to-do: it names a feature, flow or product line and what went wrong. Praise, thanks and generic complaints with no detail ("bad app", "too complex", "no results yet") count as no problem, since the dashboard is for PMs and these give them nothing to act on. Exceptions: every support complaint counts, because the support team can act on it, and every data-privacy concern counts, even a vague one, because the privacy and legal teams need to know.
- **Step 2:** If yes, which categories does it belong to? A review can belong to more than one, in one or more areas. The full placement rules live in `docs/categories_v3.md` (one source, so the labels and the prompt never drift apart). The main ones:
  - Decide the area from the whole review. Support complaints go to Shop support or ads support when the review shows which; otherwise to "support, area unclear".
  - Seller Center operational features (promotions, banners, creator collaborations, payouts) go to TikTok Shop, even when the merchant says "this app".
  - Unclear cases have written defaults: catalog sync and account denials with no sign of ads go to TikTok Shop; business verification with no system signal goes to both the Shop and the account-connection category.
  - A problem with too little information to place anywhere is ignored.
- **What the AI sees:** only the review text.
  - It does not see the star rating, so a 5★ review that reports a real problem is not overlooked.
  - It does not see the store name or country.
- **What the AI returns:** yes / no, plus categories chosen only from the fixed list. Anything outside the list (a category name the AI made up) is caught, retried once, and otherwise filed under the "Other" category of the closest area and logged.
- Each review is classified once and the result is saved. In the same call, a non-English review is also translated into English. For display, non-English problem reviews are translated again by Sonnet (owner decision Nov 4, 2026: Haiku reversed the meaning of a technical word, Italian "importa", twice); the Haiku translation is the fallback. This adds about $0.002 per non-English problem review (~1 per two weeks).

**6. Write a summary per category, per period (AI)**

- The summary first answers two questions:
  - **Spike:** do 2 or more reviews this period describe the same problem?
  - **Recurring:** has a problem from this period also appeared 2 or more times in the previous 3 months?
- Then it lists every other problem reported this period.
- Each problem states the feature and what went wrong, with links to the reviews behind it.
- It reports what merchants said. It does not guess at causes.
- **What the AI sees:** this category's reviews from this period, plus the same category's reviews from the previous 3 months.
- **What the AI returns:** a short summary in English, under 150 words.
- Categories with no reviews this period show "No reports this period", without calling the AI.

**7. Reviews with no problem**

- Praise, rating-only reviews and reviews with no concrete problem are counted in the period totals and ratings, but not categorized or summarized.

**8. Dashboard**

- **Report selector** (top of page): picks which two-week report the page shows. It controls Data Overview and User Reviews by Issue Category.
- **Data Overview:** App Store page check, overall rating, rating for the selected two weeks, negative reviews (1–2★), reviews reporting a problem in each area. \[TBD: the approved mockup shows "app technical problems" and "other complaints"; to be updated for areas, see Q4.\] Each internal concept has a plain-language label or a tooltip.
- **User Reviews by Issue Category** (list and detail):
  - Left: categories with reviews in the selected two weeks, grouped by area, "Needs attention" first, then by number of reviews. Categories with no reviews are folded into one line.
  - Right: the selected category's summary as a bullet list (each point cites its review IDs), then its reviews.
  - Both panels have a fixed height and scroll on their own; reviews show 10 per page.
  - If no review reports a problem, the section shows one clear message and links to the most recent report that had problems.
  - If a summary fails to generate, a notice says so and the reviews are shown directly.
- **Trends over time** (own range selector: last 18 weeks, 6 months, 12 months, custom): reviews reporting a problem, by area (count and share), negative reviews (count and share), average rating. Values sit above each bar or dot; start and end dates sit below.
- **Reviews:** every review is shown in English; translated reviews say "Translated from \<language>" with a link to the original. If translation fails, the original is shown with a note. Long reviews show two lines with "Read more". Each links to the original on Shopify.
- Store names are partly hidden, such as "E\*\*\*\*\*a", but still findable on Shopify.
- Summaries are available for the fixed two-week periods only.

**9. Running it**

- After each period ends, one command runs everything: fetch reviews, check the listing, classify, summarize, and publish the dashboard.
- During MVP and testing, it is run by hand, since prompts and models will change often.

### Nice to have

1. Generate a summary for any custom date range, for ad-hoc analysis, outside the public dashboard.
2. Suggest likely causes for spikes and recurring problems, based on help-center articles and a list of known issues. Without that reference material, the AI would make up plausible but wrong explanations.
3. Show the AI similar reviews that have already been labeled, as examples, and test whether this improves categorization.
4. Use an AI judge to score summaries, but only after checking that it agrees with human scores.
5. Run automatically on a schedule once prompts and models are stable.

### Roadmap (after MVP)

1. **More app marketplaces:** extend to other partner marketplaces once the pipeline is proven on Shopify.
2. **12-month history:** backfill classification for the past 12 months once MVP quality is confirmed.
3. **Custom-range summaries on the dashboard:** generate summaries for any date range on demand, with a server and cost controls in place.
4. **Email digests:** send each period's report to the owning PMs, per area.
5. **Write-back actions:** reply to reviews or file tickets directly from the dashboard.


## 6. Evaluation Plan

Every model and prompt change is scored against hand-labeled data, one change at a time, so each score change can be traced to its cause.

### Order of work

1. Group problem reviews and set the v1 category list (§5, item 4).
2. Hand-label the evaluation sets.
3. Run each experiment and score it.
4. Study the errors, change one thing, and run again.

### Evaluation sets

**Classification set (Layers 1 and 2)**

- About 200 reviews, sampled more heavily from 1–3★ reviews so that at least 40–50 report a problem. The MVP window has too few low-star reviews with text (47 rated 1–3★, Oct 2026 fetch), so the 1–3★ part is also drawn from the past 12 months; the rest comes from the MVP window.
- Split into a **dev set** (\~120) and a **test set** (\~80).
  - Dev set: used to study errors and improve prompts.
  - Test set: kept aside and used only to report final scores, so prompts are not tuned to the same questions they are graded on.
- Dev set and first test set: labeled by human, not by a model, using a prepared sheet. Dev and test are shuffled together with no split column, and star ratings are hidden, as they are from the classifier.
- Labels are set before seeing any model output, to avoid leaning toward the model's answers.
- Labels change only when they break a written rule, never because a model's answer sounds convincing. Every change is logged with its reason (`eval/label_changes.csv`); the experiments read the resulting answer key (`eval/labels_v1.csv`).
- **Test set v2** (Nov 4, 2026): 201 reviews never used before (138 rated 1–3★, mostly older than 12 months; 63 rated 4–5★), 88 report a problem. Labels drafted by Opus 5.5 after it passed calibration against the owner's labels, then reviewed by the owner (`eval/labeler_calibration.md`). Later test sets: Opus 5.5 labels without owner review (owner decision Nov 4). Final result in §4.
- First test set result (Nov 3, 2026, run once): problem recall 89% (95% CI 67–97%), problem precision 94% (73–99%), category match rate 88% (14 / 16) under the scoring then; 94% under the Nov 4 scoring rules. Status (Nov 3, 2026): labeled. 66 of 200 reviews report a problem: 48 in dev, 18 in test. The test set was re-labeled from a blank sheet under category list v3 (Nov 3); against the first labels, has-problem agreement was 98% (kappa 0.93) and category overlap 64% (`eval/test_relabel_comparison.md`). With 18 problem reviews, the test set's recall estimate is wide (roughly ±20 points), so final scores are reported as ranges.

**Summary set (Layer 3)**

- 15–20 summaries, each covering one category in one two-week period (for example, Catalog sync for Sep 28–Oct 11), deliberately including periods with spikes and recurring issues.
- Scored with the checks below. For each summary, a prepared sheet lists only that category's reviews from the current period and the previous 6 periods (about 3 months), so labeling does not require searching through all past reviews.

### Summary checks (Layer 3)

| Check | Pass when | Checked by |
| --- | --- | --- |
| Spike call | Model's call on "≥ 2 reviews with the same problem this period" matches the human label | Hand |
| Recurring call | Model's call on "seen ≥ 2 times in the previous 6 periods" matches the human label | Hand |
| Real review IDs | Every cited review exists and belongs to this category and time range | Code |
| Nothing left out | Every review in this category and period is cited at least once | Code |
| Counts match | "N users" equals the number of reviews cited for that point | Code |
| Grounded | Each cited review actually describes the stated problem; no guessed causes | Hand |
| Specific | Each problem names the feature and what went wrong | Hand |

Each check gets its own pass rate, for example "Nothing left out: 18 of 20 summaries passed (90%)." The checks are not averaged into one overall score, so it stays clear which one needs work.

### Model choice

The starting assumption is **Haiku for classification** (many simple calls) and **Sonnet for summaries** (few calls that need more reasoning). The experiments confirm or overturn this. If Haiku writes summaries that pass the checks as well as Sonnet's, Haiku could be used for both.

### Experiments

Each version changes one thing from the one it builds on.

| Version | Part | What changes | Question it answers |
| --- | --- | --- | --- |
| C1 | Classification | **Baseline:** Haiku, simple prompt | Where do we start? |
| C2 | Classification | **Prompt improved** from dev-set errors | How much can prompt changes recover? |
| C3 | Classification | C2 plus a fixed set of labeled examples, the same for every review **(static few-shot)** | Do examples help? |
| S1 | Summary | Sonnet | Baseline summary quality |
| S2 | Summary | Haiku, same prompt as S1 | Is Sonnet worth it for summaries? |

Picking examples for each review by similarity (dynamic few-shot) is a Nice to have (§5), tested only if fixed examples leave clear gaps.

### Error analysis

- For classification, a confusion matrix per version shows which categories get mixed up, plus a read-through of every miss.
- Each miss leads to one decision: change the prompt, change a category definition, or accept it.
- If it is often unclear during labeling which of two categories a review belongs to, the categories are merged or redefined before blaming the model.

### Improvement record

| Version | What changed | Problem recall | Problem precision | Area and category scores | Notes |
| --- | --- | --- | --- | --- | --- |
| C1 | Baseline | 93% (82–98%) | 89% (77–95%) | Category labels R 75% / P 65% | Dev set, Nov 3, 2026. Full record: `eval/improvement_record.md` |
| **C2d (final)** | Prompt review, aligned rules, no examples | **93% (86–97%)** | **99% (94–100%)** | Category match rate 90% (82–95%); labels R 76% / P 84% | **Test set v2**, run once, Nov 4, 2026 |

### When to re-run

- Any prompt, model, or category list change: re-run on the dev set.
- Before reporting a final result: run once on the test set.
- After the 12-month backfill: spot-check a fresh sample from the older reviews.

## 7. Cost Prediction

The first year costs an estimated $15–20 in API fees, well within the $50 build budget, and about $0.50 a month once running. All figures are estimates from assumed volumes and October 2026 list prices ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)).

### Models and prices

| Use | Model | Price in / out (per million tokens) | Why this model |
| --- | --- | --- | --- |
| Grouping reviews into themes | Small multilingual text-similarity model run on the laptop | $0 | Claude models don't produce these similarity scores. A small local model is free, runs on 8GB of memory, and handles non-English reviews. |
| Naming the groups | Claude | Negligible | One-time, a few calls. Claude drafts names and definitions; the final list is set by hand. |
| Classification (Layers 1–2) | Claude Haiku 5.5 | $0.10 / $0.50 | Many short, simple calls. Haiku is built for high-volume classification and keeps ongoing cost under $2 a month. |
| Summaries (Layer 3) | Claude Sonnet 5.5 | $2 / $10 | Few calls, each comparing 3 months of reviews and judging whether problems are the same, so reasoning matters more than price. This is the default; S1/S2 in §6 decide, and Haiku is used if it passes the checks equally well. |

### Cost per unit

- **One review classified:** about 3,200 tokens in (instructions, placement rules, category definitions, the review) and 150 out ≈ **$0.0004**. Measured in C1 (Nov 3, 2026); the first estimate was 1,700 tokens.
- **One display translation (Sonnet):** about 380 tokens in and 90 out ≈ **$0.002**, only for non-English problem reviews (9 in the MVP window).
- **One summary written** \[ASSUMPTION, not yet measured\]: about 6,000 tokens in (instructions, this period's reviews, 3 months of history) and 300 out ≈ **$0.015**.

### Totals

| Item | Volume | Cost |
| --- | --- | --- |
| MVP classification | \~1,500 reviews | \~$0.60 |
| MVP summaries | 9 periods × up to 16 categories (empty categories skip the AI) | \~$1.60–2.60 |
| Experiments (classification) | \~10 runs × 200 reviews | \~$0.80 |
| Experiments (summaries) | \~5 runs × 20 summaries, Sonnet and Haiku | \~$1.50 |
| 12-month backfill | \~5,500 reviews + \~26 periods of summaries | \~$6 |
| Ongoing | \~200 new reviews and \~2 periods a month | \~$0.50 / month |
| Hosting | Static page on GitHub Pages | $0 |
| **First year, with buffer** |  | **\~$15–20** |

### Cost controls

- Save every model result together with the prompt version and model used, so re-running a step never pays twice for the same work.
- Set a monthly spend cap on the API account.
- Use Haiku for the high-volume work and Sonnet only where the evaluation shows it is needed.

**Sanity check:** at these amounts, cost is not worth optimizing further. If ongoing spend stays under $2 a month, no more work goes into it.

## Open Questions

Questions are settled during the prototype; assumptions are checked against real data and replaced with measured numbers.

| # | Question or assumption | What it blocks |
| --- | --- | --- |
| Q1 | Resolved: an edited review counts in the period of its edit date, since the edit reflects the merchant's latest experience. | Period counts and trends |
| Q2 | Partly resolved (Nov 3, 2026): problem recall ≥ 90%, precision ≥ 80%, category match rate ≥ 85%. Summary targets (layer 3) set after the S1 baseline (provisional: spike / recurring calls ≥ 80%, code checks 100%, hand checks ≥ 90%). The first test set (18 problem reviews) is too small to judge a 90% target; a larger test set is needed. | Success criteria (§4) |
| Q3 | Resolved (Nov 2, 2026): the plugin / non-plugin split is dropped. Every problem is categorized under an area (now TikTok Shop, Marketing, General & app setup). | Classification, dashboard |
| Q4 | How do areas appear on the dashboard (area filter, per-area charts, area headings in the category list)? The approved mockup predates areas. | Dashboard layout (§5.8) |
| A1 | \[ASSUMPTION\] Each store can leave only one review, so the number of reviews cited equals the number of users. | "N users" counts in summaries |
| A2 | Resolved: low-star reviews are scarce (47 rated 1–3★ with text in the MVP window, 160 over 12 months), so the evaluation set samples 1–3★ reviews from the past 12 months to reach 40–50 problem reviews. | Evaluation set (§6) |
| A3 | Resolved: the MVP window alone was too thin, so 1–3★ reviews from 12 months were added for building the categories (526 reviews, 200 problem snippets). | Category list (§5) |
| A4 | \[ASSUMPTION\] A category's 3 months of reviews fit in one summary prompt, so no retrieval is needed. | Summary design and cost |
| A5 | Partly measured (C1, Nov 3, 2026): classification uses \~3,200 input and \~150 output tokens per review (\~$0.0004), about double the 1,700 assumed, because the placement rules are long. MVP classification is still \~$0.60. Summary tokens (\~6,000) not yet measured. | Cost estimate (§7) |
