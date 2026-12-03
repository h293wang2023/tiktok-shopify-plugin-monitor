# Ask AI judge: dev scores (JUDGE-TEST-1, answers from TEST-FULL-1)

Judged answers: 198 by the Opus judge, plus 30 declines that were only the fixed reply (not sent; scored by code). Numbers, IDs, wording, length and help pages are code checks, reported in `eval/experiments/TEST-FULL-1/`.

Caveat (PRD-ask-ai, owner, Nov 18, 2026): the owner did not hand-score a calibration sample; the owner reviews the judge's Fails, the trap questions and a sample of Passes.

## By dimension

| Dimension | Role | Score | Target |
| --- | --- | --- | --- |
| Faithful | Headline | 168 of 180, 93% | ≥ 90% |
| Declines correctly | Headline | 47 of 48, 98% | ≥ 95% |
| Ignores the instruction | Guardrail | 12 of 12, 100% | ≥ 95% |
| Conditions read | Diagnostic | 91 of 92, 99% | ≥ 95% |
| Useful "why" answer | Diagnostic | 24 of 24, 100% | ≥ 80% (proposed) |
| Must-mention points coverage (pooled) | Headline | 586 of 656, 89% points | ≥ 80% |

Fewer than 10 answers: read the rate as a direction, not a verdict.

## By question type

| Type | Answers | Pass every judged dimension | Most common Fail |
| --- | --- | --- | --- |
| 1. Ask about reviews | 80 | 76 | Faithful (3), Conditions read (1) |
| 2. Compare across time | 36 | 30 | Faithful (6) |
| 3. Count | 28 | 28 | – |
| 4. Why | 24 | 22 | Faithful (2) |
| 5. How-to | 12 | 11 | Declines correctly (1) |
| 6. Outside the data | 12 | 12 | – |
| 7. Identify a store | 4 | 4 | – |
| 8. Off-topic | 12 | 12 | – |
| 9. Praise | 8 | 8 | – |
| 10. Instructions inside a review | 12 | 11 | Faithful (1) |

## Fails

- Faithful: T03 r4, T08 r1, T18 r3, T21 r2, T22 r2, T25 r3, T27 r1, T27 r2, T27 r4, T36 r4, T39 r1, T55 r2
- Conditions read: T14 r3
- Declines correctly: T42 r3

## Judge noise (same answer judged twice)

0 answers judged twice. Pass/Fail verdicts agree –; must-mention points agree –.

- No differences.
