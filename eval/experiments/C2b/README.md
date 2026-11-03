# C2b: rules 1, 11, A3 and M2 aligned (one change)

- **Date:** Nov 3, 2026
- **What changed from C2a:** only the conflict fix. Rule 11 and A3 no longer tag general
  "too complex / too many steps" complaints as A3 (filtered under rule 1 unless they come
  with a specific problem); M2 counts only explicit poor ad performance, not "no results
  yet". Prompt `classify-v3`, hash `4dfce18efe96`. Same model, effort, answer key and set.
- **Noise check first:** the C2a prompt (saved `eval/experiments/C2/prompt.txt`, same hash
  `df2093b9eaa5`) was re-run twice unchanged as `C2a-r2` and `C2a-r3`.
- **Cost:** about $0.14 for the three runs.

## Results (dev, 120 reviews, 48 with a problem)

| Run | Problem recall | Problem precision | Category R / P | Exact match | A3 predicted (2 labeled) |
| --- | ---: | ---: | --- | ---: | ---: |
| C2a | 92% | 90% | 72% / 64% | 24 / 44 | 10 |
| C2a-r2 (same prompt) | 90% | 96% | 70% / 67% | 25 / 43 | 7 |
| C2a-r3 (same prompt) | 94% | 94% | 74% / 70% | 28 / 45 | 7 |
| **C2b** | **92%** | **98%** | **71% / 65%** | **22 / 44** | **6** |

**Noise:** with no change at all, the same prompt moves about ±2 points on problem recall,
±3 on precision, ±2–3 on category scores, and 7–10 on A3 predictions.

## Reading

- Problem recall and category scores for C2b sit inside the noise range: no measurable
  change.
- Problem precision (98%) is just above the C2a range (90–96%): a small gain, one review
  beyond the range; suggestive, not proven.
- A3 over-use dropped to 6, just below the range (7–10).
- The five targeted false alarms: 2186082 was flagged in all three C2a runs and is fixed in
  C2b (the clearest effect). 2204720, 2262987 and 2369348 were already flipping between runs
  of the same C2a prompt, so C2a's original errors on them were partly chance. 2373926 is
  still flagged (S4 + A3): the model reads "makes you do tedious stuff that's already on my
  website" as duplicate data entry, which S4's definition includes ("extra product data to
  re-enter"). Owner reviewed it: label stays No, the disagreement is accepted as a
  reasonable reading (no rule or label change).
- The three earlier misses (2192202, 2288779, 2295675) are missed in all four runs, as
  predicted: C2b did not target them.

**Lesson:** a single run can mislead. Several "errors" analyzed in C2a were not stable.
From here, compare against the noise range, and prefer patterns that repeat across runs.
