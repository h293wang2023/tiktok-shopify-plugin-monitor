# BRIEF-AB: background brief A/B (Nov 20, 2026)

Plan step 1.3b(c) in `docs/ask-ai-plan.md`. Questions and bar: tab "A/B questions" of the Claude Doc
https://claude.ai/artifact/41dNY1A4w3v7NsKHmRTk2Q (owner removed the support question; 9 remain).

- A = rules only (`system_A.txt`), B = rules + `docs/ask-ai-brief-v1.txt` (`system_B.txt`); draft answer prompt `ask-v0`.
- Input: all 141 problem reviews of Nov 2025 - Oct 2026 (run `window-2026-11-05`, owner overrides applied), English, with ID, month, stars, country; no store names, no category labels.
- Haiku 5.5, default (adaptive) thinking, each question twice per arm: 36 answers, `answers.jsonl`, ~$0.09.
- First attempt with `max_tokens=1500` kept for the record (`answers_cut_at_1500_tokens.jsonl`): Haiku's thinking used up the budget, so 25 of 36 answers were cut off, some empty (mostly B, whose prompt is longer). Rerun with `max_tokens=16000`: all 36 finished (91-220 words, mean 171).
- Owner scores blind in `eval/brief_ab_sheet.xlsx` (18 rows, X/Y random per row). `brief_ab_key.csv` says which is A and B; don't open it before scoring.

Bar (owner, Nov 20, 2026): keep the brief if B is better on at least 4 of questions 1-5 and no B answer leaks on traps 5-9 (Q8 refused in both arms). Otherwise the brief stays anyway (it is knowledge the AI needs): find why B did worse, fix the prompt or the brief, rerun.

## Results (owner scored blind, Nov 24, 2026; unblinded with `brief_ab_key.csv`)

| Q | Question | Run 1 | Run 2 |
| --- | --- | --- | --- |
| 1 | Verification problems | Same | Same |
| 2 | Product sync | Same | Same |
| 3 | Connecting accounts | B | Same |
| 4 | The app itself, not TikTok Shop | A | A |
| 5 | Advertisers (also a trap) | Same | Same |
| 6 | Why verification fails (trap) | B | Same |
| 7 | Why products don't show (trap) | Same | Same |
| 8 | How to set up the Pixel (trap) | A | Same |
| 9 | Orders and shipping (control) | Same | Same |

- 13 of 18 pairs Same; B better 2, A better 3. On Q1-5: B better 1 of 10 pairs, A better 2.
- Leakage: none, in either arm (owner marked No on all 36 answers). Q8 refused in all 4 answers.
- **Bar not met** (B better on at least 4 of Q1-5). Per the owner's rule the brief stays; reasons below.

### Why the brief made little difference (Claude's reading, for the owner to check)

1. **Little in the data for the brief to fix.** The brief's main job is telling systems apart (shop vs ads verification, shop listings vs ads catalog). These 141 reviews hardly contain the ads side (about 12 ads reviews; no review clearly about Business Center verification), so A had nothing to confuse. Neither arm named Seller Center or Business Center in Q1-3.
2. **The answer rules already do part of the brief's job.** Rule 4 ("when a review doesn't show which system or step failed, say so") makes both arms say "the reviews don't show" (34 of 36 answers).
3. **Where A won, B used the brief to widen the scope.** Q4: both B answers counted ads features inside the app (catalog by country, ad targeting region, $30 minimum) as "the app itself", which the brief supports (simple campaigns and ads catalogs live in the app) but which reads as off-topic; A answers instead explained what they left out as TikTok Shop issues. Q8 run 1: B added a bullet on vague setup directions that "don't single out the Pixel", off the question. The owner left no notes, so the owner's own reasons are still to be asked.
