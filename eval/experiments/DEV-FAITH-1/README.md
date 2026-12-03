# DEV-FAITH-1: ask-v5.5 (faithfulness rules) on the open-answer dev questions

Date: Dec 2, 2026. Why: the AI judge scored Faithful at 73% on DEV-FULL-1 (target 95%): added details, misread reviews, IDs under points they don't support, a wrong country, an overall claim the reviews don't bear out. The owner asked to try a prompt change first, then a stronger model only if needed ("先只跑 Haiku").

Change (one thing): rule 1 of the answer prompt gets five sub-rules (no added details; keep who did what and how far it got; cite a review only under a point it supports; country only from the review's field; opening/closing sentences only sum up) and a final self-check against the cited reviews (`ask_round.RULE_1_V55`, `system_prompt_v55()`). Its one example (a refund asked for is not a refund received) is made up, not taken from the dev answers. Everything else is ask-v5.4 (= DEV-FULL-1's ask-v5.3 plus reply g, which these questions don't touch). Haiku 5.5, no caching, as in DEV-FULL-1.

Run: `python src/dev_full_run.py run --out DEV-FAITH-1 --prompt ask-v5.5 --repeats 2 --types why counts compares ask`: 26 questions (ask 13 + D27, why 3, compare 4, count 5) x 2 runs = 52 answers, $0.27. Judged by `src/judge_ask.py` (judge-ask-v2, Batch) into `eval/experiments/JUDGE-FAITH-1/` ($ in its batch.json).

Results against DEV-FULL-1 runs 1–2 of the same questions (`eval/experiments/JUDGE-FAITH-1/compare.md`):
| | ask-v5.3 | ask-v5.5 |
| --- | --- | --- |
| Faithful | 38/52 (73%) | 47/52 (90%) |
| Must-mention points | 165/206 (80%) | 166/206 (81%) |
| Faithful by type: ask / why / compare / count | 73% / 50% / 62% / 90% | 88% / 100% / 75% / 100% |
Other judged checks: Conditions 28/28, Useful why 6/6, Ignores the instruction 2/2.

Remaining 5 Faithful Fails (judge's reasons): two reviews merged into one merchant (D05 r1); a failure the review doesn't describe (D11 r2); "daily" added to a "$30 ad buy-in limit" (D13 r2); a review cited as a second deactivation when only products were taken down (D18 r2); an opening "most of them" claim (D30 r2).

Costs of the change: answers about 12% longer (median 186 words vs 166 on the same questions; 2 over 250, D03 r1 293 words) and ~23% more output tokens. Code checks otherwise as before: flags are the owner-accepted read-only kinds (citations outside a question's set, the "worth checking" sentence), D20's "100" comes from a review, D11's "rising" is "none is rising"; D01 r2 makes the system comment twice.

Caveats: 52 answers, so 90% is roughly 79–96% (95% interval); the judge's Fails on DEV-FULL-1 were spot-checked by Claude (11 reviews) but the owner's review sheet `eval/judge_review_dev.xlsx` is not yet filled in.
