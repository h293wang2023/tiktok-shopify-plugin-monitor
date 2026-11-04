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

| Measure | Opus, dev (120) | Opus, test (80) | Haiku C2d, dev | Haiku C2d, test | Criterion |
| --- | ---: | ---: | ---: | ---: | --- |
| Problem recall | 98% (47/48) | 100% (18/18) | 92% | 89% | — |
| Problem precision | 100% | 95% (18/19) | 100% | 94% | — |
| Has-problem kappa | 0.98 | 0.97 | — | — | ≥ 0.85: **pass** |
| Category match rate | 87% (41/47) | 89% (16/18) | 91% (40/44) | 88% (14/16) | ≥ 90%: **just below** (test: 1 review short) |
| Category labels R / P | 83% / 87% | 78% / 72% | 85% / 91% | 75% / 71% | diagnostic |

## Findings

1. **Problem detection: Opus agrees with the owner more than the owner agrees with
   themself.** It disagreed on 2 of 200 reviews: 2295675 (resolved confusion, owner Yes)
   and 2150599 (general "can't fix anything", owner No). Haiku makes the same call on both.
2. **Errors are correlated with Haiku.** On those 2 reviews Opus does not catch Haiku's
   mistake; it repeats it. Opus does catch Haiku's other misses (Haiku missed 4 problems on
   dev and 2 on test, Opus 1 and 0). Checking only reviews where the two models disagree
   would therefore miss shared errors.
3. **Categories: Opus is not better than Haiku.** Its misses are the known boundary
   cases: dropping a secondary tag (A3, A2, G3), an unclear "catalog" tagged M1 only
   (rule 8 says S4 + M1, 2044895), a verification complaint with no system signal tagged
   G1 only (rule 9 says S1 + A1, 1999701). Category disagreement reflects ambiguity in the
   categories more than model strength.

## Decision

Pending (owner).
