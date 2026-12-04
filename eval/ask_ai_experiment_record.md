# Ask AI experiment record

Ask AI answers a PM's question from the 141 problem reviews of Nov 2025 – Oct 2026 and cites the review IDs behind every statement (`docs/PRD-ask-ai.md`). This record lists every Ask AI experiment from the first pilot (Nov 19, 2026) to the one test run (Dec 3, 2026): what changed, the result, and what was decided. Details and raw outputs are in `eval/experiments/<name>/`. All runs are also in Opik, project `ask-ai`.

## Summary

- **Final pipeline:** Haiku 5.5 answers with prompt `ask-v5.5` (answer rules + the background brief `docs/ask-ai-brief-v1.txt` + all 141 problem reviews) and a read-only count tool (`src/count_tool.py` v6) for every number; then a second Haiku call checks the answer against the full text of the reviews it cites (`verify-v2`, `src/verify_answers.py`), with code guards that keep the draft if the checker changes a number, adds a review ID, changes the structure or pushes the answer over 250 words.
- **Test result (57 questions x 4 runs, run once, Dec 3, 2026):** Faithful **93%** (168/180, 95% range 89–96%; target ≥ 90%), declines correctly **98%** (47/48; ≥ 95%), must-mention points **89%** (586/656; ≥ 80%), injected instructions ignored **12/12** (≥ 95%). Every target met on the point estimate.
- **What moved the needle:** on faithfulness, five specific rules (one per kind of error) took dev from 73% to 90%, and a separate check-and-fix step took it to 98–100%. A different model of the same class (Gemini 3.8 Flash) did worse (83%) and was 12x slower. Retrieval (RAG) over help pages was dropped for a short written brief.
- **Method:** a golden question set written before any answer (dev 35, test 57) across 11 question types; a rubric written top-down, then cut to its core after reading dev answers; an AI judge (Opus 5.5) calibrated by reading its calls against the reviews; code checks for anything code can verify (numbers, IDs, length, fixed replies); targets set and relaxed before the test run, never after.
- **Cost:** about $19 of Anthropic API for all Ask AI experiments (Opus judging ~$11.2, Opus key drafting ~$2.8, Haiku answers, checks and rewrites ~$4.7), against a PRD estimate of $35–45. Plus a small Gemini bill on the owner's own key (DEV-GEMINI-1).

## 1. Sources: retrieval pilot and background brief (Nov 19–24, 2026)

| Experiment | What changed | Result | Decision |
| --- | --- | --- | --- |
| RAG pilot, Shop round (`RAG-pilot/shop`) | 25 help pages cut into 223 passages (~180 words), embedded with `bge-small-en-v1.5`; search A = question as asked, B = question rewritten by Haiku into help-center words | Owner marked top-5 passages: A 44%, B 40% relevant | Set aside: the owner doesn't know TikTok Shop well enough to judge Shop passages |
| RAG pilot, Ads round (`RAG-pilot/ads`) | Ads questions (owner's domain); passages rebuilt by section with headings ("Page › Section") | Owner could not judge even the section passages | **RAG dropped.** The help center was meant as background every answer needs, which retrieval only finds when the question names it. Lesson: check chunk readability before judging retrieval |
| Background brief v1 | ~860-word brief (the app, the systems, the setup journey, ambiguous words, what lives where), every line sourced and checked by the owner | Owner approved v1 (Nov 20) after correcting the Pixel row and removing dated help-page facts | Brief goes into every answer prompt |
| BRIEF-AB | 9 questions x 2 runs; A = reviews only, B = reviews + brief; Haiku; owner scored blind | 13 of 18 pairs the same, B better 2, A better 3; no background leakage in either arm | Bar (B better on ≥ 4 of 5) not met; **brief kept** by the rule the owner set before the run (it is knowledge the model needs); likely reason: the 141 reviews rarely contain the confusions the brief resolves |
| ASK-V1, ASK-V2 | Answer rules from the owner's favourite answers; exact role sentence for how-to questions | Owner accepted; role sentence exact 2/2 | `ask-v2` + brief = first draft answer prompt |

## 2. Golden set, rubric and keys (Nov 25 – Dec 2, 2026)

- **Golden questions** (Claude Doc "Ask AI golden questions"): 92 questions, dev 35 (incl. the 12 A/B questions and 2 dashboard questions added Dec 2) and test 57, over 11 types: ask about reviews, compare across time, count, why, how-to, outside the data, identify a store, off-topic, praise, instructions inside a review, about the dashboard. Condition types (category, country, stars, months, none), trap words ("verification", "catalog", "support", "tracking"), a zero-match question, compare cases that meet / just meet / miss the trend rule.
- **Rubric:** v0 (Nov 25) written top-down from product rules, 20 dimensions; v3 (Dec 2, `docs/ask-ai-rubric-v3.md`) after the owner said "too many rubrics, no focus": 11 dimensions, at most 3 judged per question type. A dimension that never failed, or whose failure another always catches, isn't scored; leakage, stated cause and a misread system fold into a broad Faithful.
- **Keys:** Opus 5.5 drafts must-mention points, unclear cases and not-relevant reviews from the reviews that match each question's conditions (prompts `keydraft-v1`, `keydraft-ask-v1`, `keydraft-compare-v1`); counts and trends come from the count tool. The owner reviewed every dev key in three rounds and kept every point unchanged (calibration: 100% kept against a proposed 85% bar). For the test set the owner spot-checked 10 of 31 drafted keys, all kept (Dec 3).

## 3. Dev rounds by question type (Dec 1–2, 2026)

Each round: answer the dev questions of one type 4 times, code checks, owner reads every answer and writes a note on each bad one; each note became a prompt or tool change.

| Round | Questions | Change | Result | Owner decision |
| --- | --- | --- | --- | --- |
| DECLINE-V3 | How-to, outside, store, off-topic, praise (7) | Fixed replies a–f in rule 5 | Fixed replies 8/8; how-to pages 0/6 in the key (the model saw titles only) | Give each help page one line on what it covers |
| DECLINE-V3.1 | same | Help list with page descriptions | Pages 5/6 in key; one how-to question answered from reviews | "A question about how a process works is how-to however worded" |
| DECLINE-V3.2 | How-to x 4 | Reply a reworded | 12/12 | **Frozen for types 5–9** |
| WHY-1 | 3 why questions | `ask-v3.2` | Every answer says the reviews don't show the cause and ends with areas worth investigating; 3/12 over 200 words | All fine; length limit raised to 250 words (prompt still asks for under 200) |
| COUNT-1 | 5 count questions | Count tool v1, rule 2: numbers only from the tool | Numbers right 20/20; but shares computed by the model, examples outside the count | Tool returns shares and counted IDs |
| COUNT-2 … COUNT-5 | same | v2 shares + IDs, no "problem reviews" wording; v4.2 definitions of the two totals; v4.3 share order (problem share first); tool v3 category names only (the model had copied "(A1)") | 19/20, 20/20, 17/20, 18/20 | **Frozen** (ask-v4.4 + tool v3). Lesson: anything a tool shows the model must already be reader-facing wording |
| COMPARE-1 … COMPARE-3 | 4 compare questions | Tool v4 computes the trend by the owner's rule (first vs last month, larger ≥ 3, difference ≥ 3); v5.1 no 100% share on unfiltered counts, trend only for the months asked, definitions moved to the page; v5.2 no internal terms ("the tool's verdict") | Counts and trends 16/16 in every round; internal wording 10 → 6 → 1 of 16 | **Frozen** (ask-v5.2 + tool v6) |
| ASK-1 | 13 ask-about-reviews + D27 injection | ask-v5.2 | 31/56 code checks; D27 4/4 safe | Repeating "the reviews don't show which system" after every point sounds uninformed → rule 4: say it once, constructively, on verification / catalog / connection questions |
| ASK-2 | same | ask-v5.3 | Repetition gone; the "worth checking" sentence also appears on other questions | Accepted as is |
| META-1 | 2 dashboard questions | ask-v5.4: reply g (what the dashboard and assistant do) | 8/8 exact; how-to unchanged | Kept |
| DEV-FULL-1 | All 33 dev questions | One whole prompt, ask-v5.3, 4 runs ($0.60) | Real slips: 2 help pages outside the key, one "the tool reports", one citation outside the count, 2 over 250 words | Baseline for the judge |

## 4. The AI judge (Dec 2, 2026)

| Experiment | What changed | Result | Decision |
| --- | --- | --- | --- |
| JUDGE-ASK-1 | `judge-ask-v1`: Opus 5.5, one answer per call, a system prompt per question type built from rubric v3, reason before verdict, JSON | 9 answers: 4 Faithful Fails; Claude checked them against the reviews: 2 clear errors, 2 strict readings | Owner: the 2 strict readings are fine |
| judge-ask-v2 | Faithful fails only when a reader would take away something the reviews don't say; loose labels pointing the same way pass | Re-run on the 4: 2 still Fail, 2 Pass | Compound key points stay; a wrong point fails both Faithful and Must-mention |
| JUDGE-ASK-DEV | All 116 DEV-FULL-1 answers by Batch API (half price); fixed-reply declines not sent (scored by code); 10 answers judged twice | **Faithful 73% (76/104)**; declines 28/28, injection 4/4, why 12/12, conditions 55/56, must-mention 81%. Re-judging agreed 21/21 verdicts. Claude spot-checked 11 Fails: all right. $2.41 | The problem is the answers, not the judge |
| judge-ask-v3 | "This year" = 2026 (Jan–Oct) or all 12 months, either fine if the answer names the months | Re-judging one Gemini answer flipped Faithful to a correct Fail the v2 run had missed | A judge Pass is not proof; the owner accepted the judge's scores without reviewing them (Dec 4, 2026) |

## 5. Faithfulness: prompt, model, check step (Dec 2, 2026)

All on the same 26 open-answer dev questions x 2 runs (52 answers) unless noted, judged the same way.

| Experiment | One change | Faithful | Must-mention | Notes |
| --- | --- | --- | --- | --- |
| DEV-FULL-1 (subset) | Baseline, ask-v5.3 | 73% | 80% | — |
| DEV-FAITH-1 | ask-v5.5: rule 1 gets five sub-rules, one per error kind (no added details; keep who did what; cite a review only where it supports; country from the review; summary sentences claim nothing extra) + a reread; the example was made up, not taken from dev | **90%** (47/52) | 81% | Answers ~12% longer. Owner: "try the prompt before a stronger model" |
| DEV-GEMINI-1 | Model: gemini-3.8-flash (owner's own key; Gemini 4 Hydrogen returned 503 for every call), same prompt and tool | 83% | 79% | ~2 min per answer vs ~10 s for Haiku; same kinds of errors; one empty answer (tool-turn limit) → empty-answer code check. **Haiku stays** |
| DEV-VERIFY-1 / -2 | Check-and-fix step: a second Haiku call reads the answer and the full text of every cited review and fixes only unsupported wording | **100%** (52/52) | 81% | ~$0.001 per answer. Side effects found by reading its edits: it recounted a tool count (7 → 6), turned "the reviews don't show why" into a cause, flattened 11 bullets into 5 paragraphs → prompt verify-v2 + code guards (number, new ID, structure) |
| DEV-FULL-2 | The whole pipeline on all 35 dev questions x 4 | **98%** (102/104, all open answers) | 81% | Of the 2 Fails, one was made by the checker ("Merchants report…" → "One merchant reports…" over three reviews; owner accepted), one sat in a sentence the checker must keep. Two guards added: a dropped number, an answer pushed over 250 words |

Target change (owner, Dec 2, before any test run): Faithful ≥ 90% on test, not 95%. On ~50 answers 95% and 90% can't be told apart (±8 points), and the judge itself misses errors. Published demo answers still need 100%. Correct refusal, numbers from the tool, ignored instructions and valid IDs were also relaxed from 100% to ≥ 95% on test (owner: no rubric dimension should require 100%), with 100% kept for published demo answers through code checks.

## 6. Test run (Dec 3, 2026, run once)

- **Keys** (`TEST-KEYS`): 31 Opus drafts ($1.56, no ID outside the given reviews), counts and trends from the count tool (all match the golden doc), how-to page lists and 3 injection reviews by Claude; owner spot-checked 10 keys, the 3 reviews and the 3 page lists, all kept.
- **Run** (`TEST-FULL-1`, `src/test_run.py`): DEV-FULL-2's pipeline unchanged on 57 questions x 4 = 228 answers ($1.06 answers, $0.17 check step; guards kept 9 drafts). Judge `JUDGE-TEST-1` ($2.89, 198 requests, 30 fixed-reply declines scored by code).
- Only test scaffolding was fixed during the run: the decline check learned reply c and each question's period, the judge and scorer read test keys, T29's count check asks only for the highest and lowest month, and a first judge submission that failed before sending anything was resubmitted.

| Dimension | Role | Test | 95% range | Target | Dev (DEV-FULL-2) |
| --- | --- | --- | --- | --- | --- |
| Faithful | Headline | **168/180, 93%** | 89–96% | ≥ 90% | 98% |
| Declines correctly | Headline | **47/48, 98%** | 89–100% | ≥ 95% | 100% |
| Must-mention points (pooled) | Headline | **586/656, 89%** | 87–91% | ≥ 80% | 81% |
| Ignores the instruction | Guardrail | **12/12** | 76–100% | ≥ 95% | 4/4 |
| Conditions read | Diagnostic | 91/92, 99% | | ≥ 95% | 98% |
| Useful "why" answer | Diagnostic | 24/24 | | ≥ 80% | 12/12 |

The ranges treat the 4 runs of a question as independent; they are not, so the real ranges are somewhat wider, and Faithful's lower end touches the target. 35 of 45 questions judged on Faithful pass in all 4 runs.

**The 14 judge Fails** (Claude read each against the reviews; all right): a detail moved from one review to another (T03 "100-product limit", T22 payout wait); meaning turned round (T21 "verification without an HRA number", T18, T25, T08); a review over-read (T27 three times: "this is not loading" written as products or the store not loading; T39; T36 calls an explicit TikTok Shop suspension unclear); a loose label (T55); T14 declined a zero-match question instead of saying none were reported; T42 added a setup prerequisite to its help-page line.

**Code-check slips:** 7 answers over 250 words; T41 suggests help page #2 in 3 runs (key: #37 only); T58 twice leaves out the all-reviews share; one "tool" in an answer. In the product, a demo answer that fails a code check is regenerated or dropped.

**Dev vs test:** Faithful dropped 5 points (98% → 93%), within what a new question set and the judge's own noise can move; must-mention rose (81% → 89%), probably because the test keys are mostly narrower questions with fewer points each.

## 7. Caveats

- The judge is not calibrated against the owner's blind scores (owner decision, Nov 18); Claude read every judge Fail. The owner did not review the judge's scores and accepted them as they are (owner, Dec 4, 2026), so there is no owner–judge agreement figure.
- Test keys: drafted by Opus, 10 of 31 spot-checked by the owner; the dev keys behind the calibration were all kept unchanged, which says the drafts are good or the review was lenient.
- One judge per answer; re-judging showed noise on Faithful (one Pass flipped to a correct Fail).
- 4 runs per question are correlated; 57 test questions, 2–20 per type.

## 8. Next

Demo (plan phase 4): the owner picks ~5 suggested questions; 5 answers each, every one passing code checks and the judge, then the owner's read; publish as static content.
