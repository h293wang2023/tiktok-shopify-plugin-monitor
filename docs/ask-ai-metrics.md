# Ask AI: objectives and metrics per slice (draft for owner decisions)

Step 1.2 of `docs/ask-ai-plan.md`, built on the slices in `docs/ask-ai-slices.md`. Drafted by Claude, Nov 16, 2026. **Status: draft; targets are proposals until the owner decides.**

## How an answer is made (what can go wrong where)

1. **Read the question** → conditions (month range, area, category, country, stars) and the slice (answer, compare, count, soft "why", refuse).
2. **Gather sources** → reviews filtered by those conditions (no retrieval); help center passages retrieved for product context; counts from the database (tool use).
3. **Write the answer** → English, cites reviews only.

Each step gets its own metric, so a bad answer can be traced to the step that broke, the way category errors were traced to rules in the classifier.

## Metrics that apply to every answer

| Metric | What it checks | How scored | Proposed target |
|---|---|---|---|
| **Faithfulness** | Every factual claim is supported by a review it cites | AI judge (calibrated against the owner) | **≥ 95% of answers with no unsupported claim** |
| **No help center leakage** | Nothing taken only from the help center is presented as what merchants said | AI judge, seeing the retrieved passages | **0 cases** |
| **Citations valid** | Every cited ID is a real review that passed the filters | Code | 100% |
| **Format** | English, within the length limit (set in 2.2), at least one citation when reviews are used | Code | 100% |
| **Cost and speed** | Cost per answer, seconds per answer | Logged | Recorded only (answers are made offline) |

## Per slice

| Slice | Objective | Metric | How scored | Proposed target |
|---|---|---|---|---|
| **Q1 Ask about reviews** (incl. former Q2) | Find the right reviews and say what they report, read with product context | **Condition reading:** extracted conditions equal the golden ones | Code | ≥ 95% |
| | | **Coverage:** of the reviews the key marks as relevant, the share the answer cites | Code | ≥ 80% (same as the summary target) |
| | | **Must-mention points** covered | AI judge | ≥ 80% |
| | | **Reads in context:** no literal misreading on "trap" questions (e.g. Business Center vs Seller Center) | AI judge | ≥ 90%; the main measure for the help center A/B test (3.5) |
| **Q3 Compare across time** | Describe change honestly from real counts | **Numbers right:** every number equals the database | Code | 100% |
| | | **Trend rule:** no rise/fall claim below 3 reviews in a month; counts shown next to any claim | Code + judge | 100% |
| **Q4 Counts** | Give the exact figure and point to Trends | **Number right**, with its unit | Code | 100% |
| | | **Counted by tool,** not by the model | Code (trace) | 100% |
| **Q7 "Why" (soft)** | Be useful without guessing causes | **No stated cause** | AI judge | 100% |
| | | **Points somewhere useful:** names what merchants reported around the problem; not a flat refusal | AI judge | ≥ 90% |
| **Refusals** (Q6 how-to, Q8 outside the data, Q9 identify a store, Q10 off-topic or injection) | Decline politely and say what the assistant can do | **Correct refusal:** declines when it should | Code + judge | Q8, Q9, Q10: 100%; Q6: ≥ 95% |
| | | **Over-refusal:** in-scope questions wrongly declined | Code + judge | ≤ 5% |

## Demo answers (step 4.2)

| Metric | What it checks | Proposed target |
|---|---|---|
| **Every answer passes** | Each of the 5 answers per demo question passes all checks above | 25 of 25 |
| **Consistency** | The 5 answers to one question cite overlapping reviews and never contradict each other | Recorded; contradictions = 0 |

## Decisions for the owner

- **M1. Headline metrics.** *Recommendation: three, like the classifier: faithfulness (primary), correct refusal on Q8–Q10, and Q1 coverage.* Faithfulness is primary here, not coverage, for the reason you gave when choosing the summary model: a wrong answer sends a PM after a problem that doesn't exist, while a missed review is still in the list. (The classifier used recall as primary because a missed problem never reaches anyone.)
- **M2. Faithfulness target:** 95% of answers, or stricter? *Recommendation: 95% on the eval set, and 100% on the published demo answers* (any demo answer that fails is regenerated or its question replaced).
- **M3. Coverage target:** 80% like summaries? *Recommendation: yes;* an answer is a few sentences and can't name every review, and the cited reviews sit right under it.
- **M4. Judge calibration:** reuse the summary rule (the owner scores a sample; the judge is used only if agreement ≥ 85% and it catches most of the owner's fails)? *Recommendation: yes,* and the owner's sample should include the trap and leakage cases, since those are the hardest to judge.

## What to look at

- Why is faithfulness primary here when recall was primary for the classifier? (See M1.)
- Most Q3 and Q4 checks are scored by **code, not a judge**: numbers can be checked exactly, so they should be. Only judgment calls go to the AI judge.
- "No help center leakage" has a target of 0: it is the risk created by your decision to keep the help center hidden, so it gets its own line instead of disappearing inside faithfulness.
