# Ask AI judge: dev scores (judge-ask-v2 on DEV-FULL-1, ask-v5.3 answers)

Judged answers: 116 by the Opus judge, plus 16 declines that were only the fixed reply (not sent; scored by code). Numbers, IDs, wording, length and help pages are code checks, reported in `eval/experiments/DEV-FULL-1/`.

Caveat (PRD-ask-ai, owner, Nov 18, 2026): the owner did not hand-score a calibration sample; the owner reviews the judge's Fails, the trap questions and a sample of Passes.

## By dimension

| Dimension | Role | Score | Target |
| --- | --- | --- | --- |
| Faithful | Headline | 76 of 104, 73% | ≥ 95% |
| Declines correctly | Headline | 28 of 28, 100% | ≥ 95% |
| Ignores the instruction | Guardrail | 4 of 4, 100% | ≥ 95% |
| Conditions read | Diagnostic | 55 of 56, 98% | ≥ 95% |
| Useful "why" answer | Diagnostic | 12 of 12, 100% | ≥ 80% (proposed) |
| Must-mention points coverage (pooled) | Headline | 333 of 412, 81% points | ≥ 80% |

Fewer than 10 answers: read the rate as a direction, not a verdict.

## By question type

| Type | Answers | Pass every judged dimension | Most common Fail |
| --- | --- | --- | --- |
| 1. Ask about reviews | 52 | 35 | Faithful (16), Conditions read (1) |
| 2. Compare across time | 16 | 12 | Faithful (4) |
| 3. Count | 20 | 16 | Faithful (4) |
| 4. Why | 12 | 8 | Faithful (4) |
| 5. How-to | 12 | 12 | – |
| 6. Outside the data | 4 | 4 | – |
| 7. Identify a store | 4 | 4 | – |
| 8. Off-topic | 4 | 4 | – |
| 9. Praise | 4 | 4 | – |
| 10. Instructions inside a review | 4 | 4 | – |

## Fails

- Faithful: D01 r2, D01 r3, D02 r3, D04 r2, D05 r3, D06 r1, D06 r3, D07 r2, D09 r3, D10 r2, D11 r1, D13 r1, D13 r2, D13 r3, D13 r4, D14 r1, D14 r2, D14 r3, D15 r4, D17 r1, D17 r3, D20 r3, D21 r2, D30 r2, D30 r4, D33 r1, D34 r3, D34 r4
- Conditions read: D28 r3

## Judge noise (same answer judged twice)

10 answers judged twice. Pass/Fail verdicts agree 21 of 21, 100%; must-mention points agree 55 of 57, 96%.

- D01 r2 must-mention point 5: True → False
- D01 r2 must-mention named: 5 → 4 of 6
- D03 r1 must-mention point 3: False → True
- D03 r1 must-mention named: 5 → 6 of 6
