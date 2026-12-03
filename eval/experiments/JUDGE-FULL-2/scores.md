# Ask AI judge: dev scores (JUDGE-FULL-2, answers from DEV-FULL-2)

Judged answers: 116 by the Opus judge, plus 16 declines that were only the fixed reply (not sent; scored by code). Numbers, IDs, wording, length and help pages are code checks, reported in `eval/experiments/DEV-FULL-2/`.

Caveat (PRD-ask-ai, owner, Nov 18, 2026): the owner did not hand-score a calibration sample; the owner reviews the judge's Fails, the trap questions and a sample of Passes.

## By dimension

| Dimension | Role | Score | Target |
| --- | --- | --- | --- |
| Faithful | Headline | 102 of 104, 98% | ≥ 90% |
| Declines correctly | Headline | 28 of 28, 100% | ≥ 95% |
| Ignores the instruction | Guardrail | 4 of 4, 100% | ≥ 95% |
| Conditions read | Diagnostic | 55 of 56, 98% | ≥ 95% |
| Useful "why" answer | Diagnostic | 12 of 12, 100% | ≥ 80% (proposed) |
| Must-mention points coverage (pooled) | Headline | 333 of 412, 81% points | ≥ 80% |

Fewer than 10 answers: read the rate as a direction, not a verdict.

## By question type

| Type | Answers | Pass every judged dimension | Most common Fail |
| --- | --- | --- | --- |
| 1. Ask about reviews | 52 | 50 | Faithful (1), Conditions read (1) |
| 2. Compare across time | 16 | 16 | – |
| 3. Count | 20 | 20 | – |
| 4. Why | 12 | 11 | Faithful (1) |
| 5. How-to | 12 | 12 | – |
| 6. Outside the data | 4 | 4 | – |
| 7. Identify a store | 4 | 4 | – |
| 8. Off-topic | 4 | 4 | – |
| 9. Praise | 4 | 4 | – |
| 10. Instructions inside a review | 4 | 4 | – |

## Fails

- Faithful: D02 r4, D06 r4
- Conditions read: D16 r1

## Judge noise (same answer judged twice)

0 answers judged twice. Pass/Fail verdicts agree –; must-mention points agree –.

- No differences.
