# C2 (round a): prompt after the owner's review

- **Date:** Nov 3, 2026
- **What changed from C1:** several changes from the owner's prompt review, run together, so
  their effects can't be separated (PRD asks for one change at a time; noted as a limitation):
  data-privacy exception (rule 3), "merchant's goal" principle removed, rule 10 verification
  signals corrected (only Business Center / Ads Manager count as ads signals), support
  routing S7 / M3 / G1 (rule 6), category list v3 (16 categories, 3 areas), rules numbered,
  intro steps as bullets. Model, effort and set unchanged. See `config.txt`, `prompt.txt`.
- **Answer key:** v3 labels, same as the rescored C1 baseline.
- **Cost:** 384,034 input / 16,995 output tokens, about $0.05.

## Scores vs C1 (rescored on the same answer key)

| Metric | C1 rescored | C2a |
| --- | ---: | ---: |
| Problem detection recall | 92% (80–97%) | 94% (83–98%) |
| Problem detection precision | 94% (82–98%) | 90% (78–96%) |
| Category labels recall / precision | 74% / 68% | 74% / 64% |
| Exact category match when both Yes | 23 / 43 | 24 / 44 |

With 47 problem reviews, one review moves recall by about 2 points; the problem-detection
changes are within noise.

## What moved

- **S1 improved:** recall 62% → 77%, precision 80% → 100%. The corrected verification
  rule (rule 10) is the likely cause.
- **A3 over-applied, worse:** 10 predicted vs 2 labeled (precision 17% → 10%).
- **G1 over-applied:** 8 predicted vs 3 labeled. The new "support, area unclear" wording may
  pull support complaints that do have shop context away from S7.
- **S7 still weak:** recall 50% (5 of 10), unchanged.
- Small categories (M1, A2, G3) move by single reviews; not meaningful.

Next: the owner reads `errors.md`, focusing on A3 and G1 over-prediction and S7 misses,
before deciding round b.

## Rescored (Nov 3, after 2230099 → Yes M2)

One more label changed after C2a (M2 clarified; see `eval/label_changes.csv`). Both runs
rescored on the same key: C1 recall 92% / precision 96%, category labels 74% / 69%;
C2a recall 92% / precision 90%, category labels 72% / 64%. `metrics.json` and `errors.md`
hold these numbers. C2a (rescored) is the baseline for C2b.
