# C2d on the test set (final score)

## Policy, agreed before the run (Nov 3, 2026)

- Run the final classifier (C2d, prompt `classify-v4`, saved as
  `eval/experiments/C2d/prompt.txt`) once on the 80 test reviews.
- Read the scores and the broad error patterns, but do not change the prompt or rules
  based on test-set errors.
- Any later improvement is validated on a new test set drawn from freshly fetched reviews
  (after Oct 15, 2026), labeled blind by the owner.

## Result (Nov 3, 2026; 80 test reviews, 18 with a problem; cost ~$0.03)

| Metric | Dev (C2d) | **Test (C2d)** |
| --- | ---: | ---: |
| Problem recall | 92% (44 / 48) | **89% (16 / 18), 95% CI 67–97%** |
| Problem precision | 100% (44 / 44) | **94% (16 / 17), 95% CI 73–99%** |
| Category recall | 85% (81 labels) | **75% (36 labels)** |
| Category precision | 91% | **71%** |
| Exact category match | 35 / 44 | 7 / 16 |

By area (recall / precision): TikTok Shop 81% / 74% (21 labels), General & app setup
69% / 64% (13), Marketing 50% / 100% (2).

## Reading

- **Problem detection holds:** 89% recall and 94% precision on unseen reviews, close to dev.
- **Categories drop by 10–20 points vs dev,** as expected: dev labels had moved toward the
  model during error review, and the prompt was tuned on dev. Test category agreement (75% /
  71%) is close to the owner's own consistency between two labelings (64% overlap).
- **One long review weighs heavily:** 2066730 got 4 extra categories (A1, S1, S3, S5), about a
  third of all extra labels in a 36-label set.
- **Error patterns (read, not acted on, per the policy):** A1 / A2 confusion on connection
  and loading problems (1920571, 1923163: the same boundary the owner's two labelings
  disagreed on); 2 missed problems (1928436, 1931813); 1 false alarm (2150599, a general
  complaint with "can't help you fix anything"); S8 vs S6 on "financial discipline" (2316315).
