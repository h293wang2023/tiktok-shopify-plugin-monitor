# Summary experiment record (Layer 3)

Monthly User Feedback Summary: one point per category, grouped by area (PRD §5.6). Dev months
2025-11, 2026-01, 2026-03, 2026-06, 2026-08, 2026-09 (68 problem reviews, 60 points per run);
test months run once at the end (`eval/summary_months.csv`). Details of each run in
`eval/experiments/<name>/`.

## Prompt iteration (Sonnet, dev months, owner review after each)

| Version | Change | Owner's verdict |
| --- | --- | --- |
| v1 (`S1-try`) | First prompt | Retold the reviews; too long |
| v2 | One sentence, ≤ 15 words | Kept only one problem per category |
| v3 | Name the overall issue and its kinds; unrelated complaints listed without implied causal links | Better |
| v4 | Single-review categories summarized, not retold | Base for later versions |
| v5 | Start with the problem, active voice, keep regions, plain words | Worse: active voice chopped points into fragments, worries written as facts |
| **v6** | v4 base plus the v5 fixes that worked; one sentence; countries only when the problem depends on the region; worries stay worries; cause–effect kept whole | **Accepted, frozen** (`summarize-v6`, Nov 5, 2026) |

## Model comparison: S1 Sonnet vs S2 Haiku (`summarize-v6`)

**Code checks** (`src/score_summary.py` → `eval/summary_code_checks.md`)

| Run | Model | One point per category | ≤ 20 words | Mean words |
| --- | --- | --- | --- | ---: |
| S1 | Sonnet 5.5 | 100% | 92% (55 / 60) | 16.0 |
| S1-r2 | Sonnet 5.5, same prompt again | 100% | 92% (55 / 60) | 15.4 |
| S2 | Haiku 5.5 | 100% | **100% (60 / 60)** | 14.4 |

Run-to-run (S1 vs S1-r2): 4 of 60 points identical (7%), mean length difference 2.1 words,
no emphasis switched on or off. Wording changes every run; the judgments don't.

**Hand checks, scored by an LLM judge** (`src/judge_summary.py`, run `J1`, Opus 5.5, prompt
`judge-v1`, one point per call, blind to the model and to the other version; $2.06)

Why a judge: 120 points (2 models × 60) were too many for the owner to score by hand (owner,
Nov 5, 2026).

Calibration (`src/compare_judge.py` → `eval/experiments/J1/calibration.md`): the owner scored
20 points (10 blocks, drawn by size) blind to the judge. Agreement 84% (67 / 80 checks); the
judge caught 1 of the owner's 6 Fails and failed 8 points the owner passed. It was stricter on
Accurate and Coverage (finds smaller omissions and meaning shifts), more lenient on Readable
(0 of the owner's 3 Fails), and treats a plural "Merchants" for a single review as false
emphasis. **Below the bar** (≥ 85% per check and most owner Fails caught). Owner decision:
use the judge's standard and scores anyway.

Results (`src/score_judge.py` → `eval/summary_hand_checks_dev.md`; target ≥ 90% each):

| Run | Model | Accurate | Coverage | Readable | Emphasis | All four |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S1 | Sonnet 5.5 | 93% (56) | 83% (50) ✗ | 97% (58) | 95% (57) | 70% (42) |
| S2 | Haiku 5.5 | **98% (59)** | 78% (47) ✗ | 97% (58) | 88% (53) ✗ | 70% (42) |

9 of the 10 Emphasis Fails are a plural "Merchants" for a single review (Sonnet 3, Haiku 6);
one is a real false claim (Haiku, 2026-06 A1).

**Rescored after the owner's Nov 6 decisions** (made after seeing these results; both versions
kept): only an explicit claim ("several merchants report") counts as emphasis, a plural subject
alone does not; Coverage target lowered from 90% to 80%.

| Run | Model | Accurate | Coverage (target 80%) | Readable | Emphasis | All four |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S1 | Sonnet 5.5 | 93% (56) | 83% (50) | 97% (58) | 100% (60) | 75% (45) |
| S2 | Haiku 5.5 | 98% (59) | 78% (47) ✗ | 97% (58) | 98% (59) | 77% (46) |

**Owner preference** (`eval/summary_score_sheet_calib.xlsx`, column Prefer; blind, unblinded
afterwards): Haiku 6, Sonnet 4 of the 10 calibration blocks. Haiku won where its sentence was
shorter and more direct; Sonnet won where Haiku's point was unclear or inappropriate
("call support very bad", "slow or repeated reviews" of what). In one block the owner
preferred Haiku although they had failed its Coverage: readability sometimes outweighed a
missing detail.

**Cost per monthly summary** (measured, 6 dev months): Sonnet ~4,300 tokens in / 1,400 out ≈
$0.023; Haiku ~4,300 in / 3,100 out (includes thinking) ≈ $0.002. About $0.27 vs $0.02 a year.

## Decision: Haiku writes the summaries (owner, Nov 5, 2026)

Reasons:
1. **Quality tied.** Both pass all four checks on 70% of points; differences are 3–4 points of
   60 per check, within what a re-run can move.
2. **Fewer errors that mislead.** Haiku stated something wrong once, Sonnet four times. For a
   PM a wrong point is worse than a missing one: a missing problem still shows in the review
   list right under the point.
3. **Length.** Haiku kept every point within 20 words; Sonnet 92%.
4. **The owner's own preference** leaned the same way (6 to 4, blind).
5. **Cost** is negligible either way, so it did not decide; Haiku is ~10× cheaper per summary.

Caveats: the judge did not pass calibration; samples are small (60 points per model, 10 blocks
for preference); Opus may favor Sonnet's style (same family), which would make the tie, if
anything, flatter Sonnet. The choice is cheap to reverse: re-running a year of summaries costs
under $0.30.

## Decisions after the model choice (owner, Nov 6, 2026)

1. **No prompt change; `summarize-v6` stays frozen.** The plural "Merchants report" stays: a
   rule to write "A merchant" for single reviews would make most points start the same way.
   Scoring follows: only an explicit claim ("several merchants") counts as emphasis.
2. **Coverage target 80%, not 90%** (option C of three; the others were allowing ~30 words
   when a category has several kinds of problems, or requiring every kind within 20 words).
   Reasons: the owner values readability over completeness (seen in the blind preferences),
   and every point has its reviews listed right under it. Haiku's dev score (78%) is 1 point
   of 60 below the new target; 75% was rejected as fitted to the result.

## Test months: final result (Nov 6, 2026, run once)

Haiku, `summarize-v6`, on the 6 test months (2025-12, 2026-02, 2026-04, 2026-05, 2026-07,
2026-10; 74 problem reviews, 59 points). Run `S2-test` ($0.014), judged by `J1-test` (Opus,
`judge-v1`, $1.10). Not used to change anything.

| Check | Result | Target |
| --- | ---: | ---: |
| One point per category (code) | 100% (59 / 59) | 100% |
| ≤ 20 words (code) | 100% (59 / 59); mean 15.0 words | 100% |
| Accurate | 97% (57) | ≥ 90% |
| Coverage | **78% (46) ✗** | ≥ 80% |
| Readable | 100% (59) | ≥ 90% |
| Emphasis (Nov 6 rule; judge's original 85%) | 93% (55) | ≥ 90% |
| All four hand checks | 73% (43) | — |

Every target is met except Coverage, 2 points of 59 short, the same as on the dev months (78%).
Coverage misses are mostly a second kind of problem in a busy category or a long review
(e.g. verification failures inside account-connection points). The 4 Emphasis Fails are 3
claims that several merchants report something fewer than 3 reviews describe, and 1 missed
emphasis (2025-12 A1, three reviews about verification documents not accepted).
Details: `eval/summary_code_checks_test.md`, `eval/summary_hand_checks_test.md`,
`eval/experiments/S2-test/summaries.md`.
