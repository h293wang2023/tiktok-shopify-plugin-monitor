# Experiment report: App Review Monitor

**Last updated:** Dec 3, 2026

Every experiment this project ran, from the category list to the Ask AI test run: what was tried, what it showed and what was decided. One section per stage. Each section links to its detailed record; the raw outputs are in `eval/experiments/<name>/`, and the classification, summary and Ask AI runs are also in Opik (projects `classification`, `summaries`, `ask-ai`).

## Final results at a glance

| Stage | Final setup | Test result (run once) | Target | Met? |
| --- | --- | --- | --- | --- |
| Problem detection (layer 1) | Haiku 5.5, `classify-v4`, no examples | Recall **93.2%** (82/88, CI 86–97%); precision **98.8%** | ≥ 90% / ≥ 80% | Yes |
| Categories (layer 2) | same call | Category match rate **91.4%** (74/81, CI 83–96%) | ≥ 85% | Yes |
| Monthly summaries (layer 3) | Haiku 5.5, `summarize-v6` | Accurate 97%, Readable 100%, Emphasis 93%, **Coverage 78%**; code checks 100% | ≥ 90% each; Coverage ≥ 80% | All but Coverage (2 points of 59 short) |
| Ask AI | Haiku 5.5, `ask-v5.5` + brief + count tool + Haiku check step `verify-v2` | Faithful **93%** (168/180, range 89–96%); declines **98%**; must-mention **89%**; injection **12/12** | ≥ 90%, ≥ 95%, ≥ 80%, ≥ 95% | Yes |

API spend on experiments and builds, roughly: category list ~$0.15; classification ~$8 (Haiku runs ~$1.8, Opus as labeler $6.56); summaries ~$4 (incl. the Opus judge); Ask AI ~$19. About $31 in all, within the $50 build budget.

## 1. Category list (Nov 1–3, 2026)

Detail: `CLAUDE.md` "Category list", `docs/categories_v3.md`, interview case 1.

| Step | What was tried | Result | Decision |
| --- | --- | --- | --- |
| Test set held out | 80 reviews set aside before any category work | Never used for categories or tuning | Kept |
| Snippets | Haiku splits each problem review into one snippet per problem, praise dropped (v1 → `snippets-v2` cut over-splitting from 39 to 27 snippets on the same 20 reviews) | 526 reviews → 200 snippets | Kept |
| Clustering | Snippets embedded locally (`paraphrase-multilingual-MiniLM-L12-v2`); HDBSCAN and k-means tried; then k-means within each area (areas assigned by Haiku, `areas-v2`); Sonnet drafted names (`names-v2`) | HDBSCAN: one blob or ~75% noise; k-means silhouette ~0.1 for every k from 6 to 18; clusters split support and mixed unrelated problems | **Product judgment over clustering:** reorganized by business line (team ownership), edge cases written as rules, Marketing defined top-down (11 snippets); the owner merged, split and renamed; v1 frozen with 19 categories in 4 areas (~$0.15 for the phase) |
| Revisions | v2 merged an area into General; v3 merged "App & account setup" with General | v3: **16 categories in 3 areas** (TikTok Shop, Marketing, General & app setup) | Frozen Nov 3; any change needs a new version and a new evaluation |

## 2. Evaluation set and translation (Nov 2–4, 2026)

Detail: `eval/labeling-notes.md`, `eval/labeler_calibration.md`, interview cases 2, 3 and 6.

| Experiment | What was tried | Result | Decision |
| --- | --- | --- | --- |
| Translation check | Haiku vs Sonnet translating non-English reviews for labeling | Haiku turned Italian "importa" (imports) into "matters", reversing the meaning | Sonnet translations (`translate-v2`) for labeling and for the dashboard; Haiku's in-call translation is the fallback |
| Hand labels | Owner labeled 200 reviews (dev 120, test 80), stars hidden | 66 report a problem; boundary cases written down as rules | Rules go into `docs/categories_v3.md` |
| L1-dev, L1-test | Opus 5.5 with the classifier prompt as labeler, against the owner's labels ($3.19) | Has-problem kappa 0.98 / 0.97 (owner's own self-agreement 0.93); category match 87% / 89% | Opus drafts test set v2, owner reviews ($3.37) |
| Test set v2 | 201 fresh reviews, Opus labels, owner reviewed 159 (9 changed) | 88 problem reviews (first test set had 18, too few to judge 90%) | Future test sets: Opus labels without owner review (owner, Nov 4) |

## 3. Classification, layers 1–2 (Nov 3–4, 2026)

Detail: `eval/classification_experiment_report.md`, `eval/improvement_record.md`, interview cases 4 and 5.

| Run | One change | Dev result | Decision |
| --- | --- | --- | --- |
| C1 | Baseline: Haiku, prompt from the category list | Recall 93%, precision 89%; labels R/P 75% / 65% | Baseline |
| C2a | Owner's prompt review (several changes at once) | Recall 94%, precision 90%; labels flat | Lesson: too many changes at once to attribute |
| C2a-r2, r3 | Same prompt re-run twice | Moves ±2–3 points | Noise band measured before trusting small differences |
| C2b | Rules 1, 11, A3, M2 aligned | Recall 92%, precision 98% | Within noise; owner reviewed every category error, 16 dev labels changed |
| C2c | Not run: widen rule 1 for 3 recurring misses | — | Owner accepted the misses: a more complex rule risks new errors |
| C2d | Unclear catalog → tag both; an old rule removed | Recall 92%, precision 100%; category match 93% | **Final classifier** |
| C3, C3a | C2d + 8 or 4 fixed examples | Category recall 79% / 80% vs 85% | Examples were copied onto look-alike reviews; dropped |
| C2d test v1 | 80 reviews, 18 problems | Recall 89% (CI 67–97%) | Too small; built test set v2 |
| **C2d test v2** | 201 reviews, 88 problems | **Recall 93.2%, precision 98.8%, category match 91.4%** | Final |

Scoring changes, all recorded with their timing (before or after the test run): category match rate replaced label recall / precision as the headline (Nov 3); either category of a "tag both" pair counts (Nov 4, before v2); A3 not scored (Nov 4, before v2); support categories S7, M3, G1 count as one group (Nov 4, after v2; 90.1% under the pre-run rules is reported beside 91.4%).

## 4. Monthly summaries, layer 3 (Nov 5–6, 2026)

Detail: `eval/summary_experiment_record.md`, interview cases 7 and 8.

| Experiment | What was tried | Result | Decision |
| --- | --- | --- | --- |
| Prompt v1–v4 (Sonnet, dev months) | v1 retold reviews; v2 one sentence ≤ 15 words; v3 "overall issue, including kinds"; v4 single-review categories summarized | Owner read each round | v4 base |
| v5 | Six fixes incl. active voice with merchant or product as subject | Worse: points chopped into fragments, a worry written as fact | Rolled back to v4 + the fixes that worked → **v6, frozen** |
| S1 / S1-r2 / S2 | Sonnet, Sonnet again, Haiku on 6 dev months | Code checks: one point per category 100%; ≤ 20 words Sonnet 92%, Haiku 100% | Hand checks by a judge |
| J1 | Opus 5.5 judge on 120 points; owner scored a 20-point calibration sample | Agreement 84%, caught 1 of the owner's 6 Fails (below the bar) | Owner chose to use the judge's standard anyway, with the caveat |
| S1 vs S2 | Judge scores, unblinded | All four checks pass on 70% of points for both; Haiku 1 wrong statement vs Sonnet 4; owner blind preference Haiku 6–4 | **Haiku writes the summaries**; Coverage target lowered to 80% (readability over completeness, reviews listed under each point) |
| **S2-test** | Haiku, 6 test months, run once ($0.014 + judge $1.10) | Accurate 97%, Coverage 78%, Readable 100%, Emphasis 93% | Coverage 2 points of 59 short; recorded, not tuned |

## 5. Ask AI (Nov 19 – Dec 3, 2026)

Detail: `eval/ask_ai_experiment_record.md`, `docs/PRD-ask-ai.md`, interview cases 11, 12 and 13.

| Phase | What was tried | Result | Decision |
| --- | --- | --- | --- |
| Sources | Help-center RAG pilot (passages relevant 44% / 40%; the owner couldn't judge them); a written background brief A/B (13 of 18 pairs the same) | RAG couldn't be judged; brief neither helped nor hurt on 9 questions | RAG dropped; brief kept (knowledge the model needs) |
| Question-type rounds | Declines, why, counts, compares, ask about reviews, dashboard questions; each round read by the owner | Each owner note became a prompt or tool change (e.g. help pages need one line each; tool output must be reader wording) | Prompt frozen type by type |
| AI judge | Opus 5.5, a prompt per question type, reason before verdict, Batch API | Dev Faithful only 73%; the judge was right on 11 spot checks; re-judging agreed 21/21 | Fix the answers, not the judge |
| Faithfulness | Five error-specific rules (73 → 90%); Gemini 3.8 Flash on the same prompt (83%, 12x slower); a Haiku check-and-fix step with code guards (→ 100%) | The check step works; the checker also makes errors, so code guards keep the draft when numbers, IDs, structure or length change | Pipeline = Haiku answer + Haiku check + guards; Faithful target 90% (set before the test) |
| Full dev run | Whole pipeline, 35 dev questions x 4 | Faithful 98%, must-mention 81% | Go to test |
| **Test run** | 57 test questions x 4, keys drafted by Opus and spot-checked by the owner, run once | **Faithful 93%, declines 98%, must-mention 89%, injection 12/12** | All targets met; next is the demo |

## What the experiments taught (across stages)

1. **Measure the noise before trusting a difference.** The same classifier prompt moved ±2–3 points between runs; several "improvements" were chance.
2. **Change one thing at a time.** C1 → C2a changed categories, labels and prompt together and could not say what helped; from then on each run changed one thing, including the Ask AI check step, run on the same drafts.
3. **Rules beat examples and tricks.** Fixing conflicting rules and naming each kind of error moved scores; few-shot examples (C3) and a more complex rule (C2c) did not.
4. **A stronger or different model is not the first fix.** Haiku stayed for classification, summaries and Ask AI; Sonnet tied on summaries, Gemini Flash did worse on Ask AI.
5. **Calibrate every judge, and check the checker.** The summary judge missed the owner's Fails; the Ask AI judge was read against the reviews; the Ask AI checker introduced errors of its own until code guards caught them.
6. **Fix targets before the test, and run the test once.** Every target change is dated before or after its test run, and no prompt was changed on test results.
7. **Product judgment decides what to measure.** The category list, the category match rate, the Coverage target and the "why" rule all came from what a PM needs, not from what scored well.
