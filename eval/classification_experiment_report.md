# Classification experiments: report (C1 → C2b)

Date: Nov 3, 2026. Scope: the review classifier (PRD §5.5, layers 1–2), dev set only.
The test set has not been run; it is kept for the final score.

## 1. Setup

| Item | Value |
| --- | --- |
| Task | For each review: does it report a problem (layer 1), and which of 16 categories it belongs to (layer 2, multi-label) |
| Model | `claude-haiku-5-5`, default effort, structured output (category IDs constrained to the list) |
| Input | Review ID and text only (no star rating, store name or country) |
| Dev set | 120 reviews (70 rated 1–3★ from 12 months, 50 rated 4–5★ from the MVP window); 48 report a problem |
| Answer key | Owner's hand labels (`eval/labels_v1.csv`), final version; all runs below are scored against it |
| Category list | v3 (`docs/categories_v3.md`): 3 areas, 16 categories, 12 placement rules |
| Cost | About $0.05 per run of 120 reviews (~3,200 input tokens per review) |

Metrics: **recall** = share of the owner's labels the model also gave (the primary metric:
a missed problem never reaches the PM); **precision** = share of the model's labels the
owner also gave. Layer 1 is per review; layer 2 counts every category label.

## 2. What each run changed

| Run | Prompt | What changed |
| --- | --- | --- |
| **C1** | `classify-v1` | Baseline: prompt generated from category list v1 (19 categories, 4 areas), rules not numbered, no examples |
| **C2a** | `classify-v2` | Owner's prompt review, several changes at once: data-privacy exception, verification signals corrected (only Business Center / Ads Manager count as ads signals), support routing (S7 / M3 / G1), category list v3, rules numbered |
| **C2a-r2, C2a-r3** | `classify-v2` | Nothing: the same C2a prompt re-run to measure run-to-run noise |
| **C2b** | `classify-v3` | One change: rule 11, A3 and M2 aligned with rule 1 (general "too complex" complaints filtered unless they come with a specific problem; "no results yet" is not an ad complaint) |
| C2c | — | Not run. Widening rule 1 for 3 recurring misses was rejected: a more complex rule risks new errors |

## 3. Results (dev, current answer key)

| Run | Problem recall | Problem precision | Category recall | Category precision | Exact category match |
| --- | ---: | ---: | ---: | ---: | ---: |
| C1 | 92% (80–97%) | 96% (86–99%) | 76% | 84% | 31 / 44 |
| C2a | 92% (80–97%) | 90% (78–96%) | 84% | 87% | 34 / 44 |
| C2a-r2 | 90% (78–96%) | 96% (85–99%) | 80% | 90% | 33 / 43 |
| C2a-r3 | 94% (83–98%) | 94% (83–98%) | 80% | 89% | 34 / 45 |
| **C2b** | **92% (80–97%)** | **98% (88–100%)** | **84%** | **91%** | **35 / 44** |

Ranges in brackets are 95% confidence intervals. For reference, C1 scored against the
original answer key (before any label revisions) was 93% / 89% on problems and 75% / 65%
on categories.

**Noise band** (same prompt, three runs): problem recall 90–94%, precision 90–96%,
category recall 80–84%, category precision 87–90%.

### By area (C1 → C2b, recall / precision)

| Area | Labels | C1 | C2b |
| --- | ---: | --- | --- |
| TikTok Shop | 29 | 79% / 89% | 83% / 96% |
| General & app setup | 27 | 78% / 88% | 85% / 89% |
| Marketing | 4 | 100% / 100% | 100% / 100% |

### By category (C1 → C2b, recall / precision; labels in brackets)

| Category | C1 | C2b | Note |
| --- | --- | --- | --- |
| S1 Seller verification (13) | 62% / 80% | 77% / 100% | Largest gain; corrected verification signals |
| S4 Product sync (7) | 86% / 75% | 86% / 86% | |
| S7 Shop support (7) | 71% / 83% | 71% / 100% | |
| A1 Account connection (14) | 79% / 85% | 71% / 91% | Recall slightly down |
| A2 App errors (4) | 50% / 67% | 75% / 75% | |
| A3 Setup complexity (3) | 67% / 33% | 100% / 50% | Still over-applied (6 predicted) |
| G1 Support, area unclear (8) | 88% / 100% | 100% / 89% | |
| G3 Other general (4) | 25% / 100% | 75% / 100% | |
| S2, S3, S5, S6, S8, M1, M2 (2–5 each) | unchanged | unchanged | Too few labels to read |

### C2b errors by area (category labels within each area)

| Area | Labels | Recall | Precision | Main issue |
| --- | ---: | ---: | ---: | --- |
| TikTok Shop | 44 | 84% | 97% | Missed labels |
| General & app setup | 33 | 82% | 82% | Missed and extra labels |
| Marketing | 4 | 100% | 100% | Too few to read |

- **TikTok Shop misses:** S1 on verification with no system signal (1999701, 2154909; rule 9
  says tag S1 + A1, the model tagged neither) and on "seller storefront" read as account
  linking (1977651); S7 dropped or sent to G1 when a review's main problem is in the shop and
  support comes up in passing (2051727, 2362561).
- **General & app setup misses:** 3 of 6 are the accepted misses (2192202, 2288779,
  2295675); 2 are the A1 half of the same no-signal verification reviews; 1 is new (2153666,
  setup blocked by a missing field: A3 tagged, A1 missed).
- **General & app setup extras:** A3 on "complex identification process" (1999701), two
  accepted differences (2373926, 2352792), and single A1, A2, G1 extras (the G1 is 2362561,
  which should be S7).
- **Actionable patterns:** (1) the model does not apply "tag both when the system is unclear"
  (rule 9); (2) shop problem + support complaint loses S7; (3) "complex" still pulls toward
  A3. The rules for (1) and (2) already exist, so examples (C3) are the natural next lever.
  Several reviews cause errors in two areas at once, so fixing one helps both.

Most categories have fewer than 10 dev labels; one review moves a score by 10–50 points.
Treat per-category numbers as indicative only.

## 4. What we can and can't conclude

1. **Problem detection (layer 1) has not changed.** Recall is 92% in C1 and C2b, inside the
   noise band. Precision rose from 96% to 98%: one review, also within noise.
2. **Category scores went up (76% / 84% → 84% / 91%), but the gain is overstated.**
   - C1 → C2a changed the categories, the rules and the prompt together, so no single
     change can be credited.
   - In the C2b error review, the owner changed 15 dev labels after reading C2b's
     disagreements, 13 of them toward the model's answer (each tied to a written rule the
     first label had missed). Labels that moved toward C2b's own outputs flatter C2b on dev.
   - C2b's category scores sit at or just above the top of the noise band.
3. **The one controlled change (C2b vs C2a) had a small, real effect:** A3 over-use fell
   and 2186082 (flagged in all three C2a runs) was fixed; everything else stayed within noise.
4. **The fair measure is the test set**, re-labeled blind under v3 and never used for
   tuning. It will be run once on the final prompt.

## 5. Error analysis: what the runs taught

| Finding | Effect | Decision |
| --- | --- | --- |
| Rule 11 and A3 told the model to tag general "too complex" complaints, while rule 1 said to filter them | 4 false alarms in C2a | Rules aligned (C2b) |
| Old rule 9 (denials → Shop) conflicted with rule 10 (verification, no signal → both) | Would give one review two answers | Rule 9 removed; denials follow the verification rule |
| A category definition used two reviews the owner had labeled "no problem" as examples | Model followed the definition (2 false alarms in C1) | Owner kept the examples and aligned the labels |
| A4 (app support) had no labels and attracted 2 wrong predictions | Noise, longer prompt | Merged into G1 (category list v2) |
| Several C2a "errors" flipped between runs of the same prompt | A single run overstated some patterns | Measure noise; trust errors that repeat |
| 3 reviews missed in all 4 runs: a short reinstall problem, a feature request, a resolved confusion | Recall ceiling of ~92% under current rule 1 | Accepted (C2c not run) |
| 2373926 ("tedious stuff already on my website") read as S4 duplicate data entry | 1 disagreement | Accepted as a reasonable reading |

## 6. Answer key reliability

- 34 logged label changes (30 dev, 4 test), each with a reason (`eval/label_changes.csv`).
- The test set was re-labeled from a blank v3 sheet. Against the first labels: has-problem
  agreement 98% (Cohen's kappa 0.93); category overlap 64% (mixes rule changes between
  the two labelings and judgment drift on fuzzy boundaries).
- Implication: layer-1 scores are trustworthy; layer-2 targets should not assume
  near-perfect agreement is possible.

## 7. Final result on the test set

After C3 and C3a (fixed few-shot examples) did not beat it, C2d (prompt `classify-v4`, no
examples) was chosen as the final classifier and run once on the 80 test reviews
(`eval/experiments/C2d-test/`):

| Metric | Dev | Test |
| --- | ---: | ---: |
| Problem recall | 92% | 89% (95% CI 67–97%) |
| Problem precision | 100% | 94% (95% CI 73–99%) |
| Category recall / precision | 85% / 91% | 75% / 71% |

Category match rate (share of problem reviews where every team that should see the review gets it): dev 91%, test 88% (14 / 16; misses 2275649 and 2292667). Problem detection carries over to unseen reviews. Category scores fall by 10–20 points,
which reflects tuning and label drift on dev; on the test set they sit close to the owner's
own agreement between two labelings (64% overlap). Policy: the test set was read but not
used to change the prompt; later improvements need a new test set from fresh reviews.

## 8. Next steps (superseded list below kept for history)

1. Decide whether to run C3 (fixed few-shot examples) or freeze C2b.
2. Run the chosen prompt once on the test set (80 reviews, 18 problem reviews) and report
   scores with ranges.
3. Set target scores (PRD Q2) using the test result and the self-consistency numbers.
4. Before the dashboard uses Haiku's translations, compare them with the Sonnet reference
   (Haiku mistranslated "importa" in every run).
