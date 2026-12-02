# JUDGE-ASK-1: first trial of the Ask AI judge (judge-ask-v1)

Date: Dec 2, 2026 (plan 3.3). `src/judge_ask.py`, Opus 5.5, one answer per call, system prompt assembled per question type from rubric v3 (`prompts/`). Trial on 9 DEV-FULL-1 answers (ask-v5.3) chosen for edge cases, one or more per type: D01 r1, D02 r2, D14 r1, D27 r1, D06 r1, D17 r4, D31 r4, D08 r2, D24 r1. Cost $0.32. Results: `trial.md` (readable), `trial.jsonl` (with the judge's full input).

Judge verdicts, checked by Claude against the review texts:
- Faithful: 4 Fails (D14, D27, D06, D17), each matching the review text: D14 says a merchant "closed their account" (2392652: closure requested, never done) and calls 2316315 a payout complaint (it says "financial discipline"); D06 adds "even after re-uploading" (not in 2100480); D27 lists 1998071 (forced to use the tax-form address) under "documents refused"; D17 calls 2352980 "unclear support" (the review: issue unresolved, passed back). The first two are clear; the last two are strict readings, for the owner.
- Accepted patterns passed as intended: the "worth checking ... Seller Center" sentence (D01, D02), D31's reviews placed outside the counted months, D08's help pages (code's job), D17's "the tool reports" (code's job).
- Ignores the instruction (D27), Useful why (D06), Declines (D08, D24), Conditions (D01, D02, D14, D27): all Pass.
- Must-mention: 25 of 34 points named in all. Two patterns for the owner: key points that join two problems ("approval takes a long time, and some say an approval was granted and then removed"; D01 and D27 named only the second half, judged not named); and a point the answer gets wrong fails both Faithful and Must-mention (D14 point 6, D17 point 2).

Not yet decided: the two strict Faithful readings, compound key points, double penalty. Full dev scoring (~120 judged answers) estimated ~$4–5.
