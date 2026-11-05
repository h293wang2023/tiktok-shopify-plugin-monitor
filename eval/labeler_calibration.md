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

## Opus as judge on test set v2: Opus drafts vs the owner's reviewed labels (Nov 4)

Run `L1-test-v2` scored against `eval/labels_test_v2.csv` (current scoring rules), on the 159
reviews the owner reviewed (the 42 unreviewed ones would agree with Opus by construction).

| Measure | Blind calibration (dev / test v1) | **Reviewed, test v2** | Owner vs self |
| --- | ---: | ---: | ---: |
| Has-problem kappa | 0.98 / 0.97 | **0.99** (158 / 159 agree) | 0.93 |
| Problem recall / precision | 98% / 100%, 100% / 95% | **100% / 99%** (88 / 88; 1 false alarm) | — |
| Category match rate | 87% / 94% | **95% (83 / 87)** | 94% |
| Exact category match, no scoring rules | — | 80 / 88 | — |

Reading:
- The reviewed numbers are not a blind comparison. The owner edited Opus's pre-filled
  answers, so they measure how often the owner overrode Opus, and anchoring pushes them up.
  The blind calibration is still the fair test of whether Opus can replace the owner.
- Both point the same way for has-problem: Opus agrees with the owner more than the owner
  agrees with themself, and none of the 70 Opus no-problem reviews was flipped.
- For categories, blind agreement (87% on dev) was below the owner's self-consistency (94%);
  the reviewed figure (95%) matches it, but anchoring can explain the gap.
- This comparison was done after C2d was run on test v2 (the owner's labels were final before
  that run, so neither result affects the other); it should have come first.

## Decision for later test sets (owner, Nov 4)

Option B: Opus 5.5 labels future test sets on its own, with no owner review. Options
considered: A (Opus for has-problem, owner reviews categories), B (Opus for everything),
C (a 20-review blind check of anchoring first).

Conditions and known risks, recorded with the decision:
- Valid only with the calibrated setup: prompt `classify-v4`, `docs/categories_v3.md`, effort
  high. A new category version or labeler prompt needs a new calibration.
- Categories: blind agreement with the owner was 87% on dev (bar 90%, owner self-consistency
  94%); the 95% on test v2 was anchored. Category scores on Opus-labeled test sets may be
  off by several points in either direction.
- Correlated errors: problems Opus and Haiku both miss won't show, so classifier recall
  measured against Opus labels may be overstated.
- Every result scored against Opus-only labels says so in its report.

