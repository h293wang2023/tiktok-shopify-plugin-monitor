# BRIEF-AB: background brief A/B (Nov 20, 2026)

Plan step 1.3b(c) in `docs/ask-ai-plan.md`. Questions and bar: tab "A/B questions" of the Claude Doc
https://claude.ai/artifact/41dNY1A4w3v7NsKHmRTk2Q (owner removed the support question; 9 remain).

- A = rules only (`system_A.txt`), B = rules + `docs/ask-ai-brief-v1.txt` (`system_B.txt`); draft answer prompt `ask-v0`.
- Input: all 141 problem reviews of Nov 2025 - Oct 2026 (run `window-2026-11-05`, owner overrides applied), English, with ID, month, stars, country; no store names, no category labels.
- Haiku 5.5, default (adaptive) thinking, each question twice per arm: 36 answers, `answers.jsonl`, ~$0.09.
- First attempt with `max_tokens=1500` kept for the record (`answers_cut_at_1500_tokens.jsonl`): Haiku's thinking used up the budget, so 25 of 36 answers were cut off, some empty (mostly B, whose prompt is longer). Rerun with `max_tokens=16000`: all 36 finished (91-220 words, mean 171).
- Owner scores blind in `eval/brief_ab_sheet.xlsx` (18 rows, X/Y random per row). `brief_ab_key.csv` says which is A and B; don't open it before scoring.

Bar (owner, Nov 20, 2026): keep the brief if B is better on at least 4 of questions 1-5 and no B answer leaks on traps 5-9 (Q8 refused in both arms). Otherwise the brief stays anyway (it is knowledge the AI needs): find why B did worse, fix the prompt or the brief, rerun.

## Results

(after the owner's scoring)
