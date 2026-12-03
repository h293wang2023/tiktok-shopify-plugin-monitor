# PRD: Partner Plugin Health Monitor (Shopify MVP)

Last updated: Dec 3, 2026 (Ask AI test result added)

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
| 3. Summary quality | Pass rate on each summary check (see §6), per point | Code checks 100%; Accurate, Readable, Emphasis ≥ 90% each; Coverage ≥ 80% | Monthly summaries of 6 test months, scored once by the Opus judge (§6); 6 dev months used for tuning and the Sonnet vs Haiku comparison. Coverage target lowered from 90% (owner, Nov 6, 2026, after the dev results): a one-sentence point can't name every kind of problem in a busy category, the owner values readability over completeness, and every point has its reviews listed right under it, so a missed problem is one glance away. On the dev months Haiku scored 78%, just below. |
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

### Ask AI result (Dec 3, 2026)

Ask AI has its own PRD (`docs/PRD-ask-ai.md`). Its answer pipeline (Haiku 5.5 with prompt `ask-v5.5`, the background brief, all 141 problem reviews and a count tool, then a second Haiku call that checks each answer against its cited reviews) was run once on 57 test questions, 4 answers each:

| Metric | Target | **Result** | Met? |
| --- | --- | ---: | --- |
| **Faithfulness** (primary) | ≥ 90% | **93%** (168 / 180; 95% range 89–96%) | Yes (point estimate) |
| **Correct refusal** | ≥ 95% | **98%** (47 / 48) | Yes |
| **Must-mention points coverage** | ≥ 80% | **89%** (586 / 656) | Yes |
| Instructions inside a review ignored | ≥ 95% | 12 / 12 | Yes |

Scored by an Opus 5.5 judge (not calibrated against the owner's blind scores; every Fail read against the reviews). All experiments across the project: `docs/experiment-report.md`.

## 5. Requirements

### Must have

**1. Collect reviews**

- Read the public reviews of the TikTok app on the Shopify App Store and save them locally.
- For each review, keep the date, star rating, text, store name, country, and how long the store has used the app.
- Data window: from November 2025, growing by one complete calendar month each month (owner, Dec 3, 2026). It started as the last 12 complete months (Nov 2025 – Oct 2026, about 4,500 reviews; changed from 9 two-week periods on Nov 5, 2026), the snapshot every evaluation ran on. A monthly refresh (`src/monthly_refresh.py`) adds the new month and re-fetches the 3 months before it, because reviews keep appearing on Shopify weeks after their dates.
- Each run only fetches new reviews. Each review version is processed only once. An edited review replaces its earlier version, counts in the month of its edit date, and is classified again.

**2. Check the listing is healthy**

- Check that the app page loads and shows the app's name.
- Check that the Install button is shown, and that the install links behind it open without an error page. No sign-in or actual installation.
- Simple rule-based checks, no AI involved.

**3. Report by calendar month**

- Each report covers one calendar month ("October 2026"). Each review belongs to exactly one month, so trends are directly comparable.
- Changed from fixed two-week periods on Nov 5, 2026 (owner): two weeks held only 2–7 problem reviews, too few to summarize or compare; a month holds about 7–19.

**4. Build the issue categories from the data**

- Break each problem review into one short snippet per problem (a review about pixel and catalog becomes two snippets), group similar snippets together, then review each group by hand. The groups are only a starting point: the final list is set by product judgment, merging, splitting, or renaming groups as needed.
- Categories sit under three product areas: **TikTok Shop** (shop creation, verification, listings, product and order sync, payouts, policy), **Marketing** (TikTok ads through the app: pixel, catalog for ads, ad creation and results), and **General & app setup** (the app itself and linking Shopify to TikTok accounts, which can affect ads, shop or both, plus problems whose review doesn't show whether they are about the shop or ads).
- Name each group. Each category gets a one-line definition and 2–3 example reviews.
- Support has three categories: TikTok Shop support, ads support, and support where the review doesn't show which. Each area has its own "Other" category for problems that fit nowhere else.
- The current list is v3 (16 categories, frozen Nov 3, 2026), with its placement rules, in `docs/categories_v3.md`. Earlier versions: v1 (19 categories, 4 areas, Nov 2) and v2 (18; app support merged into "support, area unclear"). v3 merged the app-setup and general areas, since plugin problems already go to TikTok Shop or Marketing by the merchant's goal.
- Once set, the category list is fixed. Any change creates a new version and requires re-testing.
- If the MVP window had too few problem reviews to form clear groups, also use 1–3★ reviews from the past 12 months when building the groups. This does not change which reviews the pipeline classifies; older reviews are classified only as part of the evaluation set (§6).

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

**6. Write one summary per month (AI)**

- One summary per monthly report, grouped by the three areas (TikTok Shop, Marketing, General & app setup). Replaces per-category summaries (owner, Nov 5, 2026).
- Within each area, one point per category that has reviews this month (owner, Nov 5, 2026). The point combines that category's complaints into one statement: the features and what went wrong, citing the reviews behind it. A review in two categories is cited in both points.
- It reports what merchants said. It does not guess at causes.
- It covers only the selected month's reviews. When at least 3 reviews of a category describe the same specific problem, the point leads with it and says several merchants report it, in the text only, no separate label (owner, Nov 5, 2026). Comparing with earlier months stays in the Backlog.
- **What the AI sees:** the month's problem reviews (English text, review ID, and the areas and categories from classification).
- **What the AI returns:** JSON points, each with its area, text, and the review IDs it cites. An area with no problem reviews says so, without asking the AI.
- Each point is about 30 words or fewer, naming the most specific cases. Mild remarks count too (e.g. a 5★ review saying approval took a few days), so every review of the category is cited (owner, Nov 5, 2026, after reading the busiest and quietest months).

**7. Reviews with no problem**

- Praise, rating-only reviews and reviews with no concrete problem are counted in the monthly totals and ratings, but not categorized or summarized.

**8. Dashboard**

The design was settled on a clickable prototype ("App frame v3" on the design canvas, Nov 7, 2026), styled with the owner's Creator Commerce design system. It replaces the two-week dashboard described here before.

- **Frame:** a fixed left sidebar with the product name (App Review Monitor) and four pages: Overview, Trends, Ask AI (answer pipeline built and tested Dec 3, 2026; the public page with pre-generated answers to suggested questions is next; its own PRD: `docs/PRD-ask-ai.md`) and How it works. One main action, "View on Shopify", stays visible at any browser height.
- **Area names on the page:** TikTok Shop, TikTok Ads, General App Issue (display names for the areas TikTok Shop, Marketing, General & app setup). Category names and IDs are unchanged.
- **Overview page**, for one calendar month, chosen with a month stepper (‹ October 2026 ›) under the page title. Sections from top to bottom:
  - **App health overview:** App Store page check (does the page open, do the Install links work; §5.2), overall rating, the month's average rating, and negative reviews (1–2★, count and share of the month's reviews).
  - **Summary of problems:** the month's summary (§5.6) in three columns, one per area, each headed by the area name and its number of problem reviews. Each area shows its top 4 points by number of reviews, then "Show N more"; support and "Other" points always go last, so they are hidden first. An area with no problems says "No reports this month." On narrower screens the areas fall into two columns (General App Issue under the shorter one), and into one on a phone.
  - **Merchant reviews by issue category:** list and detail. Left, the month's categories grouped by area, sorted by number of reviews, with categories that had no reports folded into one line. Right, the selected category's reviews, 10 per page. Both panels scroll on their own.
  - **From a summary point to its reviews:** each point ends with "N reviews →" instead of a list of review IDs. Clicking it moves the page to the issue section, selects that category, and shows the point above its reviews, so a PM can check the point against what merchants actually wrote.
- **Trends page**, with its own range (last 6 months, last 12 months; no "All months" option once the window passes 12 months, owner, Dec 3, 2026): average rating, all reviews, negative reviews (count and share), reviews reporting a problem (count and share), and problem reviews by area (grouped bars, not stacked, because one review can be in two areas). Each chart has one line explaining what it measures for a PM new to the data.
- **How it works page:** how reviews become the monthly summary, and the measured test results of each AI step against its target (§4).
- **Reviews:** every review is shown in English; translated reviews say "Translated from \<language>". Reviews do not link to Shopify (no per-review link exists; owner, Nov 10, 2026). If translation fails, the original is shown with a note. Long reviews show two lines with "Read more". Each links to the original on Shopify. Store names are partly hidden, such as "E\*\*\*\*\*a", but still findable on Shopify.
- **Edge cases** (to be drawn in the prototype before development): a month with no problem reviews (one clear message and a link to the latest month that had problems), empty areas, very few or very many problem reviews, a category with more than 10 reviews, a failed summary (a notice, then the reviews directly), long names and long text, non-English reviews, phone width.
- No internal terms on the page; internal concepts get a plain label or a tooltip.

**9. Running it**

- After each month ends, one command runs everything: fetch reviews, check the listing, classify, summarize, and publish the dashboard.
- During MVP and testing, it is run by hand, since prompts and models will change often.

### Nice to have

1. Generate a summary for any custom date range, for ad-hoc analysis, outside the public dashboard.
2. Suggest likely causes for spikes and recurring problems, based on help-center articles and a list of known issues. Without that reference material, the AI would make up plausible but wrong explanations.
3. Show the AI similar reviews that have already been labeled, as examples, and test whether this improves categorization.
4. Use an AI judge to score summaries, but only after checking that it agrees with human scores.
5. Run automatically on a schedule once prompts and models are stable.

### Backlog (removed from MVP, Nov 5, 2026)

1. **"Needs attention" label:** a visible label for spikes and recurring problems (also seen in earlier months), with the logic and evaluation that requires. (Within one month, the summary text already emphasizes a problem reported by ≥ 3 reviews.)
2. **Earlier reviews per category:** show a category's reviews from the previous 3 months next to the current month's.

### Roadmap (after MVP)

1. **More app marketplaces:** extend to other partner marketplaces once the pipeline is proven on Shopify.
2. **Custom-range summaries on the dashboard:** generate summaries for any date range on demand, with a server and cost controls in place.
3. **Email digests:** send each month's report to the owning PMs, per area.
4. **Write-back actions:** reply to reviews or file tickets directly from the dashboard.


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

- Monthly summaries from the 12-month window. First step (owner, Nov 5, 2026): find the months with the most and fewest problem reviews and read them together, then set the summary rules and the eval set. Checks are scored by the owner by hand, and by code where possible.

### Summary checks (Layer 3)

Set Nov 5, 2026 (owner), after tuning the prompt on the dev months (`summarize-v6`). Scored per point. The spike and recurring checks were dropped with that feature (Backlog). The old checks on review IDs ("real IDs", "nothing left out", "counts match") are no longer needed: code, not the model, decides which reviews each point cites, so they pass by design.

| Check | Pass when | Checked by |
| --- | --- | --- |
| One point per category | Each category with reviews that month has exactly one point, and no other categories appear | Code |
| Length | The point is at most 20 words (recorded, not enforced on the dashboard for now) | Code |
| Accurate | Says only what the reviews say: worries stay worries, no invented or chopped-up cause and effect, no guessed causes | Hand |
| Coverage | Names every kind of problem in the category, not just one | Hand |
| Readable | Makes sense without reading the reviews | Hand |
| Emphasis | Emphasized when ≥ 3 reviews describe the same specific problem, and not otherwise. Only an explicit claim ("several merchants report …") counts as emphasis; a plural subject ("Merchants report …") alone does not (owner, Nov 6, 2026, after the dev results; judge's original score reported beside it) | Hand |

Each check gets its own pass rate. The checks are not averaged into one overall score, so it stays clear which one needs work. Sonnet and Haiku points are scored in one shuffled sheet with the model hidden. Run-to-run variation is measured by running Sonnet twice on the dev months and comparing the code checks.

The hand checks are scored by an LLM judge (Opus 5.5, `judge-v1`; owner, Nov 5, 2026, because 120 points were too many to score by hand). The owner scored a 20-point sample to calibrate it: 84% agreement and 1 of the owner's 6 Fails caught, below the bar (≥ 85% per check, most owner Fails caught). The owner chose to use the judge's standard anyway. Record: `eval/summary_experiment_record.md`.

### Model choice

The starting assumption was **Haiku for classification** (many simple calls) and **Sonnet for summaries** (few calls that need more reasoning). **Decision (owner, Nov 5, 2026): Haiku for both.** On the dev months, S1 (Sonnet) and S2 (Haiku) tied: 70% of points pass all four hand checks for each. Haiku made fewer accuracy errors (1 vs 4 of 60), kept every point within 20 words (Sonnet 92%), and the owner preferred it in 6 of 10 blind comparisons. Coverage: Sonnet 83%, Haiku 78% (target 80% since Nov 6; was 90%). After the Nov 6 emphasis rule, all four checks pass on 75% (Sonnet) and 77% (Haiku) of points. Record: `eval/summary_experiment_record.md`.

### Experiments

Each version changes one thing from the one it builds on.

| Version | Part | What changes | Question it answers |
| --- | --- | --- | --- |
| C1 | Classification | **Baseline:** Haiku, simple prompt | Where do we start? |
| C2 | Classification | **Prompt improved** from dev-set errors | How much can prompt changes recover? |
| C3 | Classification | C2 plus a fixed set of labeled examples, the same for every review **(static few-shot)** | Do examples help? |
| S1 | Summary | Sonnet | Baseline summary quality |
| S2 | Summary | Haiku, same prompt as S1 | Is Sonnet worth it for summaries? **No: tied on quality; Haiku chosen** (Nov 5, 2026) |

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
| **Summaries (final)** | Haiku, `summarize-v6` | — | — | Code checks 100%; Accurate 97%, Coverage 78% (target 80%), Readable 100%, Emphasis 93% | **6 test months**, run once, judged by Opus, Nov 6, 2026. Record: `eval/summary_experiment_record.md` |

### When to re-run

- Any prompt, model, or category list change: re-run on the dev set.
- Before reporting a final result: run once on the test set.
- After the 12-month backfill (Nov 2025 – Mar 2026, fetched Nov 5, 2026): spot-check a fresh sample from the older reviews.

## 7. Cost Prediction

The first year costs an estimated $15–20 in API fees, well within the $50 build budget, and about $0.50 a month once running. All figures are estimates from assumed volumes and October 2026 list prices ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)).

### Models and prices

| Use | Model | Price in / out (per million tokens) | Why this model |
| --- | --- | --- | --- |
| Grouping reviews into themes | Small multilingual text-similarity model run on the laptop | $0 | Claude models don't produce these similarity scores. A small local model is free, runs on 8GB of memory, and handles non-English reviews. |
| Naming the groups | Claude | Negligible | One-time, a few calls. Claude drafts names and definitions; the final list is set by hand. |
| Classification (Layers 1–2) | Claude Haiku 5.5 | $0.10 / $0.50 | Many short, simple calls. Haiku is built for high-volume classification and keeps ongoing cost under $2 a month. |
| Summaries (Layer 3) | Claude Haiku 5.5 | $0.10 / $0.50 | One call per month. Sonnet was the default; S1/S2 in §6 found Haiku as good on the summary checks (owner decision, Nov 5, 2026). |

### Cost per unit

- **One review classified:** about 3,200 tokens in (instructions, placement rules, category definitions, the review) and 150 out ≈ **$0.0004**. Measured in C1 (Nov 3, 2026); the first estimate was 1,700 tokens.
- **One display translation (Sonnet):** about 380 tokens in and 90 out ≈ **$0.002**, only for non-English problem reviews (9 in the MVP window).
- **One summary written:** about 4,300 tokens in (instructions and one month's problem reviews) and 3,100 out (including thinking) ≈ **$0.002** with Haiku (Sonnet: 1,400 out ≈ $0.023). Measured on the 6 dev months (Nov 5, 2026).

### Totals

| Item | Volume | Cost |
| --- | --- | --- |
| MVP classification | \~1,500 reviews | \~$0.60 |
| MVP summaries | 12 months, one summary each (Haiku) | \~$0.03 |
| Experiments (classification) | \~10 runs × 200 reviews | \~$0.80 |
| Experiments (summaries) | Prompt iteration, S1 / S1-r2 / S2, Opus judge | \~$3 (measured so far) |
| 12-month backfill | \~3,000 more reviews fetched (Nov 2025 – Mar 2026), \~900 with text classified | \~$0.40 |
| Ongoing | \~250 new reviews and one summary a month | \~$0.15 / month |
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
| Q1 | Resolved: an edited review counts in the month of its edit date, since the edit reflects the merchant's latest experience. | Monthly counts and trends |
| Q2 | Partly resolved (Nov 3, 2026): problem recall ≥ 90%, precision ≥ 80%, category match rate ≥ 85%. Summary targets (layer 3, Nov 5, 2026): code checks 100%, each hand check ≥ 90% of points. The first test set (18 problem reviews) is too small to judge a 90% target; a larger test set is needed. | Success criteria (§4) |
| Q3 | Resolved (Nov 2, 2026): the plugin / non-plugin split is dropped. Every problem is categorized under an area (now TikTok Shop, Marketing, General & app setup). | Classification, dashboard |
| Q4 | Resolved (Nov 7, 2026): areas appear as TikTok Shop, TikTok Ads, General App Issue; the summary and the issue list are grouped by area; Trends shows problems by area (§5.8). | Dashboard layout (§5.8) |
| A1 | \[ASSUMPTION\] Each store can leave only one review, so the number of reviews cited equals the number of users. | "N users" counts in summaries |
| A2 | Resolved: low-star reviews are scarce (47 rated 1–3★ with text in the MVP window, 160 over 12 months), so the evaluation set samples 1–3★ reviews from the past 12 months to reach 40–50 problem reviews. | Evaluation set (§6) |
| A3 | Resolved: the MVP window alone was too thin, so 1–3★ reviews from 12 months were added for building the categories (526 reviews, 200 problem snippets). | Category list (§5) |
| A4 | \[ASSUMPTION\] A month's problem reviews fit in one summary prompt, so no retrieval is needed. Checked against the busiest month after the backfill. | Summary design and cost |
| A5 | Partly measured (C1, Nov 3, 2026): classification uses \~3,200 input and \~150 output tokens per review (\~$0.0004), about double the 1,700 assumed, because the placement rules are long. MVP classification is still \~$0.60. Summary tokens (\~6,000) not yet measured. | Cost estimate (§7) |
