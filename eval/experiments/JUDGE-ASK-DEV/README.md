# JUDGE-ASK-DEV: the AI judge scores all dev answers (judge-ask-v2)

Date: Dec 2, 2026 (plan 3.6). Judge `src/judge_ask.py` (judge-ask-v2, Opus 5.5, prompts per question type from rubric v3) on the 132 DEV-FULL-1 answers (ask-v5.3; the owner chose not to re-run on ask-v5.4 first; the only difference is reply g for D35/D36, which DEV-FULL-1 doesn't contain). Sent through the Batch API at half price (owner chose Opus + Batch over a free Gemini key, Dec 2, 2026). 16 declines that were only the fixed reply were not sent (code checks them; nothing for the judge). 10 ask/why answers judged twice to measure the judge's noise. 126 requests, 0 errors, $2.41.

Files: `requests.jsonl` (judge inputs), `judged.jsonl` (results), `skipped.json`, `batch.json`, `scores.md` (`src/score_judge_ask.py`). Owner review sheet `eval/judge_review_dev.xlsx` (`src/build_judge_review_sheet.py`).

Results (before owner review; see `scores.md`):
- Faithful 76 of 104 (73%), target 95%: the main finding. Claude checked 11 of the cited reviews behind the Fails; the judge's account of each was right. Rough grouping by Claude: about half add a detail no review gives (e.g. "even after re-uploading", "weeks" for "several days", "bot-only chat"); about a third misread a review (wrong actor: TikTok "promoted ads" when the merchant clicked promote; the opposite: "syncing only some items" for a review saying it syncs everything; a closure that never happened); the rest attach a review to a point it doesn't support, a wrong country (Germany written as UK), or an overall claim the cited reviews don't bear out. All are answer-prompt problems, not judge strictness, pending the owner's review.
- Declines correctly 28/28, Ignores the instruction 4/4, Useful why 12/12, Conditions read 55/56 (D28 r3 presents a US review as Mexican).
- Must-mention points coverage 333 of 412 points (81%), target 80%.
- By type: Faithful is the most common Fail in every open-answer type (ask 16 of 52, compare 4/16, count 4/20, why 4/12).
- Judge noise: 10 answers judged twice; Pass/Fail verdicts agree 21/21; must-mention points 55/57 (two borderline points flipped, one each way).

Next: owner reviews the judge (sheet 1 all 29 Fails, sheet 2 eight random Faithful passes, sheet 3 traps). If the owner agrees, Faithful is the next answer-prompt change.
