# C2d on test set v2 (final score, larger test set)

## Policy (agreed Nov 3, 2026, before the run)

- Run the final classifier (C2d, prompt `classify-v4`, saved as
  `eval/experiments/C2d/prompt.txt`) once on test set v2, only after the answer key was final.
- Scoring rules fixed before the run (Nov 4): either-or pairs for rules 8 and 9, A3 not
  scored (see `src/score.py`).
- Read the scores and error patterns; do not change the prompt or rules based on them.

## Answer key

- 201 reviews never used for categories, tuning, dev or the first test set
  (`eval/test_v2_set_ids.csv`): 138 rated 1–3★ (128 older than 12 months), 63 rated 4–5★.
- Drafted by Opus 5.5 (`L1-test-v2`), reviewed by the owner (`eval/review_sheet_test_v2.xlsx`,
  Nov 4): 159 reviewed, 42 high-star no-problem reviews kept Opus's label unreviewed.
- Owner changed 9 of 159 reviewed labels (6%): 1 has-problem flip (Yes → No, 1724172), 8
  category edits. None of the 70 reviews Opus called no-problem was flipped to Yes.
- 88 reviews report a problem: 81 rated 1–3★ older than 12 months, 4 in the last 12 months,
  2 after Oct 15, 1 rated 4–5★.

## Result (Nov 4, 2026; cost ~$0.085)

| Metric | Target | Test v1 (18 problems) | **Test v2 (88 problems)** |
| --- | --- | ---: | ---: |
| Problem recall | ≥ 90% | 89% (16 / 18), CI 67–97% | **93% (82 / 88), CI 86–97%** |
| Problem precision | ≥ 80% | 94% (16 / 17), CI 73–99% | **99% (82 / 83), CI 94–100%** |
| Category match rate | ≥ 85% | 94% (15 / 16), CI 72–99% | **91.4% (74 / 81), CI 83–96%** (pre-run rules 90.1%, 73 / 81) |
| Category R / P (diagnostic) | — | 76% / 70% | 80% / 87% (76% / 84% before the support group) |
| Exact category match | — | 8 / 16 | 52 / 82 |

Test v1 and v2 pooled: problem recall 92% (98 / 106), CI 86–96%.

Precision on reviewed labels only (excluding the 42 unreviewed): unchanged, 99% (the one
false alarm is a reviewed label).

By area, category labels (recall / precision): TikTok Shop 90% / 98% (61), General & app
setup 83% / 88% (36), Marketing 80% / 80% (10).

By stratum: 1–3★ older than 12 months: recall 75 / 81, category match 67 / 74. All other
strata together: recall 7 / 7, category match 6 / 7 (too few to read).

## Reading

- **All three targets met on the point estimate.** The recall interval (86–97%) still
  reaches below 90%, so "meets 90%" is likely but not certain.
- **Missed problems repeat the known rule-1 boundary:** short or general complaints and
  feature requests (1551448 "needs a better sync system", 1799298 "still not sure if it is
  connected", 1853022 "We need TikTok Shop in Canada", 1657799 German "weird invoices",
  1790871 setup issue never resolved). One is a plain miss: 1681777 ("errors all the time,
  things never sync correctly").
- **Support routing was the main category weakness:** S7 recall 64% (16 / 25). When the shop
  context is implicit the model files support under G1 (G1 precision 56%) or drops it. Same
  pattern as on dev (S7 50% in C2a).
- **Support group (owner, Nov 4, decided after this run was scored):** S7, M3 and G1 count as
  one support category. 6 reviews counted as support matches (1621644, 1645328, 1694693,
  1706125, 1835692, 1854316). Category match rate 91% (74 / 81, CI 83–96%; 1854316 now
  reached). The owner adopted this as the official figure (Nov 4); 90.1% is the pre-run score. S7 now 80%
  recall (16 / 20); the 3 remaining misses dropped support entirely (1605463, 1870845,
  1905564).
- **The example the owner discussed while labeling** (1694693, "target audience buys
  garbage… support is a joke"): the model read "target audience / investment" as an ads
  complaint (M2) and support as G1; the owner chose S2 + S7 from the shop context.

## Caveats

- **Distribution:** 92% of problem reviews are older than 12 months; the MVP window (recent
  reviews) is underrepresented. The by-stratum split has too few recent problems to compare.
- **Answer key drafted by a model:** has-problem labels are almost entirely Opus's (the owner
  flipped 1 of 159). Opus and Haiku errors were shown to correlate in calibration, so errors
  both make on the same review would not show up here; recall may be slightly overstated.
- **Anchoring:** the owner reviewed pre-filled labels. Low change rate (6%) can mean Opus was
  right or that the draft anchored the review; the data can't tell these apart.
