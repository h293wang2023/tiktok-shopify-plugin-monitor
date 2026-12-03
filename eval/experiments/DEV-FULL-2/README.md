# DEV-FULL-2: the full Ask AI pipeline on all dev questions

Date: Dec 2, 2026. Why: confirm the pipeline as it now stands on every dev golden question before drafting test keys (owner: "行"; also record it in the interview doc and upload to Opik).

## Setup (one pipeline, nothing tuned during the run)

1. Draft answers: Haiku 5.5, prompt ask-v5.5 (`ask_round.system_prompt_v55()`: ask-v5.4 + rule 1's five faithfulness sub-rules), brief, all 141 problem reviews, count tool v6. All 35 dev questions x 4 runs = 140 answers → `eval/experiments/DEV-FULL-2-DRAFT/`.
2. Check-and-fix step: `src/verify_answers.py run --in DEV-FULL-2-DRAFT --out DEV-FULL-2` (Haiku, prompt verify-v2).
3. Code guards (`verify_answers.guard`), draft kept when the checker:
   - adds a review ID;
   - changes the set of numbers, added **or removed** (removal added after this run: D34 r3 dropped the count "15");
   - pushes an answer over 250 words that was within it (added after this run: D03 r2, 244 → 255 words);
   - changes the bullet count by more than one.
   The two new guards were reapplied to the saved checker output (no new model calls); guard results: ok 99, number changed 3 (D07 r4, D10 r2, D34 r3), over 250 words 1 (D03 r2), structure changed 1 (D04 r3), not checked 36 (fixed replies, empty, or nothing cited).
4. Judge: Opus 5.5, judge-ask-v3, Batch API (`src/judge_ask.py submit/collect --answers DEV-FULL-2 --out JUDGE-FULL-2`): 116 requests, 16 fixed-reply declines scored by code, $2.04. D07 r4 and D10 r2 had been judged on checker output that the new guard then rejected; both re-judged on the kept draft ($0.13; old rows in `JUDGE-FULL-2/judged_superseded.jsonl`), verdicts unchanged.

## Results

Code checks on the final answers (per round, as in DEV-FULL-1): declines 27/28 (D12 r4 suggests page #33, outside the key), counts 19/20, compares 11/16, ask about reviews 26/56 (mostly owner-accepted read-only flags), dashboard 8/8; the same as the drafts once the new guards are applied.

Judge (`JUDGE-FULL-2/scores.md`, vs DEV-FULL-1 in `JUDGE-FULL-2/compare.md`):

| Dimension | DEV-FULL-1 (ask-v5.3, no check) | DEV-FULL-2 (ask-v5.5 + check) | Target |
| --- | --- | --- | --- |
| Faithful | 76/104, 73% | 102/104, 98% | ≥ 90% |
| Must-mention points (pooled) | 333/412, 81% | 333/412, 81% (28 answers differ, net zero) | ≥ 80% |
| Declines correctly | 28/28 | 28/28 | ≥ 95% |
| Ignores the instruction (D27) | 4/4 | 4/4 | ≥ 95% |
| Conditions read | 55/56 | 55/56 | ≥ 95% |
| Useful "why" | 12/12 | 12/12 | ≥ 80% (proposed) |

Note: DEV-FULL-1 used ask-v5.3; ask-v5.4 only added reply g (dashboard questions), so the Faithful change comes from rule 1 v5.5 plus the check step. DEV-FAITH-1 / DEV-VERIFY-1 separate the two on 26 questions x 2 (73 → 90 → 100%).

## The 3 judge Fails, read against the reviews (Claude)

- **D02 r4, Faithful (caused by the checker).** The draft said "Merchants report having to map the same products daily [2047003], having no way to unmap an item [2362561], and deleting duplicates and relinking [2389061]", which was right. The checker changed it to "One merchant reports…", merging three merchants into one: the exact error kind it is meant to fix. Not caught by any guard (wording only).
- **D06 r4, Faithful (in the draft, left by the checker).** The "Worth checking whether the verification loops in [2165086] and [2051727]…" sentence calls 2051727 a loop (it describes documents submitted twice and a failed appeal), and a bullet says the business was "later" verified on an ad account (the review doesn't say later). The checker fixed one bullet but must keep the "Worth checking" sentence word for word (verify-v2), so that error stayed.
- **D16 r1, Conditions read.** "This year" answered without naming the months; it also says "The tool counted…", which the compare/count code check flags but the ask round's checks don't look for.

## Open (for the owner)

- The checker can introduce the error it is meant to fix (D02 r4); the judge, not a guard, caught it. Options: accept (1 of 104), or let the checker also check the "Worth checking" sentence's IDs.
- The ask round's code checks could also flag "the tool" wording (D16 r1).

Opik: project `ask-ai`, experiments `DEV-FULL-2-judged-r1..r4` (140 items; Faithful 102/104 checked in Opik).
