# Labeler calibration: Opus 5.5 against the owner's labels

Nov 3, 2026. Question: can a stronger model draft the labels for test set v2, so the owner
reviews instead of labeling from scratch?

## Setup

- Labeler: `claude-opus-5-5`, effort high, the same prompt as the final classifier
  (`classify-v4`, generated from `docs/categories_v3.md`, no examples). Runs `L1-dev` and
  `L1-test` in `eval/experiments/`. Cost $3.19 for 200 reviews.
- Answer key: the owner's labels (`eval/labels_v1.csv`).
- Pass criteria (owner, Nov 3), set against the owner's own consistency between two
  labelings of the test set (has-problem kappa 0.93, category match rate 94%):
  has-problem kappa ≥ 0.85 and category match rate ≥ 90%.
- The test set is the cleaner check: in the C2b error review the owner moved 13 dev labels
  toward Haiku's answers, which can make any model look different on dev.

## Results

Rescored Nov 4 with the either-or rule for rules 8 and 9 (`src/score.py`): when the
key has both S4 + M1 or both S1 + A1, either one counts. Before it, Opus dev was 87% (41/47)
and Haiku dev 91% (40/44); 2044895 (unclear "catalog") now counts as correct for both.
Then rescored without A3 (owner, Nov 4; see `src/score.py`). Before that, Opus was 89% / 89%
and Haiku 96% / 88% (dev / test). The calibration decision was made on the earlier numbers
("just below" on both sets); it still holds, since dev stays below the bar.

| Measure | Opus, dev (120) | Opus, test (80) | Haiku C2d, dev | Haiku C2d, test | Criterion |
| --- | ---: | ---: | ---: | ---: | --- |
| Problem recall | 98% (47/48) | 100% (18/18) | 92% | 89% | — |
| Problem precision | 100% | 95% (18/19) | 100% | 94% | — |
| Has-problem kappa | 0.98 | 0.97 | — | — | ≥ 0.85: **pass** |
| Category match rate | 87% (40/46) | 94% (17/18) | 93% (40/43) | 94% (15/16) | ≥ 90%: dev below, test above |
| Category labels R / P | 84% / 92% | 82% / 76% | 87% / 94% | 76% / 70% | diagnostic |

## Findings

1. **Problem detection: Opus agrees with the owner more than the owner agrees with
   themself.** It disagreed on 2 of 200 reviews: 2295675 (resolved confusion, owner Yes)
   and 2150599 (general "can't fix anything", owner No). Haiku makes the same call on both.
2. **Errors are correlated with Haiku.** On those 2 reviews Opus does not catch Haiku's
   mistake; it repeats it. Opus does catch Haiku's other misses (Haiku missed 4 problems on
   dev and 2 on test, Opus 1 and 0). Checking only reviews where the two models disagree
   would therefore miss shared errors.
3. **Categories: Opus is not better than Haiku.** Its misses are the known boundary
   cases: dropping a secondary tag (A3, A2, G3), a verification complaint with no system signal tagged
   G1 only (rule 9 says S1 + A1, 1999701). Category disagreement reflects ambiguity in the
   categories more than model strength.

## Decision

Hybrid scheme (owner, Nov 3):

- Opus drafts every label for test set v2 (`L1-test-v2`, $3.37, 89 problems of 201).
- The owner checks has-problem on every review Opus called no-problem rated 1–3 stars (50)
  plus 20 random ones rated 4–5 stars, and checks categories on all 89 Opus problems
  (`eval/review_sheet_test_v2.xlsx`).
- The other 42 (4–5 stars, Opus no-problem) keep Opus's label, marked `opus_not_reviewed`
  in `eval/labels_test_v2.csv`.
- Reason: Opus passes on has-problem, so the owner's time goes where shared model errors
  hide (low-star reviews called no-problem) and to categories, where Opus is not better
  than Haiku.

## Outcome of the owner's review (Nov 4)

- 159 reviewed, 9 changed (6%): 1 has-problem flip (1724172, Opus Yes → owner No), 8
  category edits (mostly adding a missing category: A1, S1, S4, M3, A2; removing S8 twice).
- Of the 70 reviews Opus called no-problem (50 rated 1–3★, 20 rated 4–5★), the owner
  flipped none. No evidence of problems both models miss, though anchoring can't be ruled out.
- Final key: `eval/labels_test_v2.csv`, 88 problem reviews; `label_source` per review
  (150 owner_confirmed, 9 owner_changed, 42 opus_not_reviewed).

