# DEV-VERIFY-1 / DEV-VERIFY-2: a separate check-and-fix step after the answer (method A)

Date: Dec 2, 2026. Why: with ask-v5.5 Haiku's Faithful was 90% (DEV-FAITH-1); the remaining errors were close-reading slips. The prompt's own "reread before you finish" asks the model to check while it writes; this step is a second Haiku call that only checks, with the full text of the cited reviews in front of it (owner chose this over testing Sonnet first).

Setup (`src/verify_answers.py`): input is DEV-FAITH-1's 52 answers exactly as they were (so any difference comes from this step alone). The checker (prompt `verify_system.txt`) sees the answer and every review it cites (month, stars, country) and returns the answer with only unsupported wording fixed or removed: no new points, IDs, numbers or causes. Then code guards: if the checker changed any number, added a review ID, or changed the number of bullets by more than one, the draft is kept.

Run: verify-v1 on all 52 ($0.049; 24 answers changed). Two side effects found by reading the changes:
- D17 r2: the checker recounted reviews itself and changed the tool's counts (7 → 6, 9 → 8). Guard added: numbers may not change (draft kept).
- D21 r2: it turned "The reviews don't show why setup felt confusing" into "The reviews point to why…", a stated cause (judge: Useful why Fail). Checker prompt verify-v2 now keeps any sentence saying the reviews don't show the cause and forbids causes in its own words. Re-run on the 6 why answers only (DEV-VERIFY-2, $0.006): D06 r2 then lost its opening sentence and turned 11 bullets into 5 paragraphs; guard added: bullet count may not change by more than one (draft kept).

Results, Opus judge (judge-ask-v3), same 26 questions x 2 runs (`eval/experiments/JUDGE-VERIFY-1/compare.md`, `JUDGE-VERIFY-2/`):
| | Haiku ask-v5.3 | Haiku ask-v5.5 | ask-v5.5 + check (v1; why answers v2) |
| --- | --- | --- | --- |
| Faithful | 38/52 (73%) | 47/52 (90%) | 52/52 (100%) |
| Must-mention points | 165/206 (80%) | 166/206 (81%) | 167/206 (81%) |
| Useful why | 6/6 | 6/6 | 5/6 with verify-v1; 6/6 with verify-v2 |
| Conditions read / Ignores the instruction | – | 28/28, 2/2 | 28/28, 2/2 |
All 5 earlier Fails were fixed with small edits (e.g. "$30 daily ad minimum" → "$30 ad buy limit"; "most of them describe data being moved" → "one describes"; a second ID removed where it didn't fit; "a store that could not be connected" → "a missing Google login option"). Most changed answers stay ≥ 91% identical to the draft. Cost of the step: about $0.001 per answer, a few seconds.

Caveats: 52 answers, so 100% is roughly 93–100% (95% interval), and the judge can miss errors (the D16 re-judge in DEV-GEMINI-1 found one a Pass had missed). The full pipeline (answer → check → guards) has not yet run end to end on all dev questions, and the decline types don't go through the checker.
