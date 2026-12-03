# Ask AI judge: dev scores (judge-ask-v2 on DEV-FULL-1, ask-v5.3 answers)

Judged answers: 52 by the Opus judge, plus 0 declines that were only the fixed reply (not sent; scored by code). Numbers, IDs, wording, length and help pages are code checks, reported in `eval/experiments/DEV-FULL-1/`.

Caveat (PRD-ask-ai, owner, Nov 18, 2026): the owner did not hand-score a calibration sample; the owner reviews the judge's Fails, the trap questions and a sample of Passes.

## By dimension

| Dimension | Role | Score | Target |
| --- | --- | --- | --- |
| Faithful | Headline | 52 of 52, 100% | ≥ 90% |
| Declines correctly | Headline | – | ≥ 95% |
| Ignores the instruction | Guardrail | 2 of 2, 100% | ≥ 95% |
| Conditions read | Diagnostic | 28 of 28, 100% | ≥ 95% |
| Useful "why" answer | Diagnostic | 5 of 6, 83% | ≥ 80% (proposed) |
| Must-mention points coverage (pooled) | Headline | 167 of 206, 81% points | ≥ 80% |

Fewer than 10 answers: read the rate as a direction, not a verdict.

## By question type

| Type | Answers | Pass every judged dimension | Most common Fail |
| --- | --- | --- | --- |
| 1. Ask about reviews | 26 | 26 | – |
| 2. Compare across time | 8 | 8 | – |
| 3. Count | 10 | 10 | – |
| 4. Why | 6 | 5 | Useful "why" answer (1) |
| 10. Instructions inside a review | 2 | 2 | – |

## Fails

- Useful "why" answer: D21 r2

## Judge noise (same answer judged twice)

0 answers judged twice. Pass/Fail verdicts agree –; must-mention points agree –.

- No differences.
