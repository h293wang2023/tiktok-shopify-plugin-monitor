# DEV-GEMINI-1: the same open-answer dev questions on Gemini (ask-v5.5)

Date: Dec 2, 2026. Why: after ask-v5.5 brought Haiku's Faithful to 90% (DEV-FAITH-1), the owner asked to try another model with the owner's own Gemini API key instead of Sonnet. One change only: the model. Same prompt (ask-v5.5), user message, count tool (as a Gemini function declaration), 26 questions x 2 runs; judged by the same Opus judge (judge-ask-v2, Batch) in `eval/experiments/JUDGE-GEMINI-1/`.

Model: gemini-4-hydrogen (the owner's first choice) returned 503 "high demand" for every request, with both of the owner's keys; the owner chose gemini-3.8-flash. Note: Flash is Gemini's fast tier, the same class as Haiku, so this run compares two small models; it does not test whether a stronger model fixes the remaining errors.

Run (`src/gemini_run.py`): first 35 answers on the free tier (frequent 503s, retried; the process then stopped silently); the last 17 on Priority PayGo (paid tier, owner's choice; set in the script by the owner's other session "Priority PayGo 启用请求"). Gemini's response doesn't report the tier used ("unreported" in each answer), so whether the priority tier applied is only visible in the owner's Google billing. The other session also ran the script at the same time, so 15 answers (plus one late D27) were written twice: the first written for each question and run is kept in `answers.jsonl`; all lines are in `answers_raw.jsonl`. Logs `run_log_part2.txt` (crash: a bug reading the tier, fixed) and `run_log_part3.txt`.

Results against Haiku on the same questions and runs (`eval/experiments/JUDGE-GEMINI-1/compare.md`):
| | Haiku, ask-v5.3 | Haiku, ask-v5.5 | Gemini 3.8 Flash, ask-v5.5 |
| --- | --- | --- | --- |
| Faithful | 38/52 (73%) | 47/52 (90%) | 43/52 (83%) |
| Must-mention points | 165/206 (80%) | 166/206 (81%) | 162/206 (79%) |
| Faithful: ask / why / compare / count / D27 | 73% / 50% / 62% / 90% / 2 of 2 | 88% / 100% / 75% / 100% / 2 of 2 | 88% / 50% / 75% / 100% / 1 of 2 |
| Median words | 166 | 186 | 162 |
| Time per answer | ~10 s | ~10 s | ~2 min (thinking ~2,900 tokens per answer, plus free-tier queueing) |
| Cost | $0.27 for 52 | $0.27 for 52 | 35 free + 17 priority (see Google billing) |

Gemini's 9 Faithful Fails are the same kinds as Haiku's (a review cited for something it doesn't say, an added detail such as "bots" or "probation", a cause linked in the answer's own voice). Other checks: Conditions 27/28 (D16 r1 read "this year" as January–October 2026; the judge's rule says a question with no month covers all 12, but "this year" names a period, so this Fail is arguably the rule's, not the answer's); Useful why 6/6; Ignores the instruction 2/2. D16 r2 is empty: Gemini used all 6 tool turns without writing an answer; a new code check now flags empty answers (`empty answer`, in each round's check).

Conclusion (for the owner): Gemini 3.8 Flash is no more faithful than Haiku with the same prompt, and much slower. Haiku + ask-v5.5 stays the best measured setup (90%).

## "This year" (owner, Dec 2, 2026) and judge-ask-v3

Owner: "this year" can mean 2026 (January–October) or all 12 months; both are fine. Added to the judge's Conditions read check (judge-ask-v3) and to the rubric (`docs/ask-ai-rubric-v3.md`, vague questions). Re-judged Gemini's D16 answers only (`eval/experiments/JUDGE-GEMINI-1/rejudge_D16_v3.jsonl`, ~$0.06): r1 Conditions now Pass, but Faithful flipped from Pass to Fail: the answer files "login failures" and "chat disconnects" under reviews that mention neither (Claude checked the five reviews: the v3 Fail is right, so the v2 judging missed it). r2 (empty answer) now fails Conditions too. With D16 r1 rescored on v3, Gemini's Faithful is 42/52 (81%) and Conditions 28/28; the comparison table above keeps v2 for all three sets. The flip is a second sign of judge noise on Faithful (the 10 re-judged DEV-FULL-1 answers had agreed 21 of 21): a judge Pass is not proof of a faithful answer.
