# Improvement record

One row per experiment, each changing one thing from the version it builds on (PRD §6).
Dev-set scores unless noted; the test set is scored once, at the end. Details in
`eval/experiments/<version>/`.

| Version | Date | What changed | Problem recall | Problem precision | Category labels R / P | Exact category match | Cost | Notes |
| --- | --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| C1 | Nov 3, 2026 | Baseline: Haiku, prompt generated from `categories_v1.md`, no examples, default effort | 93% (82–98%) | 89% (77–95%) | 75% / 65% | 21 / 41 | ~$0.05 | S7 under-detected, A3 / S8 over-applied, S1 / A1 swaps |
| C1 (rescored) | Nov 3, 2026 | Same results, scored against the v3 answer key (labels and categories revised after C1; see `eval/label_changes.csv`) | 92% (80–97%) | 94% (82–98%) | 74% / 68% | 23 / 43 | — | Baseline for C2 |
| C2a | Nov 3, 2026 | Owner's prompt review, several changes together (privacy exception, rule 10 signals, support routing, category list v3, numbered rules) | 94% (83–98%) | 90% (78–96%) | 74% / 64% | 24 / 44 | ~$0.05 | S1 up; A3 and G1 over-applied; S7 still 50% recall |
| C1, C2a (rescored) | Nov 3, 2026 | Same results, rescored after 2230099 → Yes M2 | C1 92% / C2a 92% | C1 96% / C2a 90% | C1 74% / 69%; C2a 72% / 64% | C1 24 / 44; C2a 24 / 44 | — | C2a rescored is the baseline for C2b |
| C2a-r2, C2a-r3 | Nov 3, 2026 | Noise check: the C2a prompt re-run twice, unchanged | 90%, 94% | 96%, 94% | 70% / 67%, 74% / 70% | 25 / 43, 28 / 45 | ~$0.09 | Same prompt moves ±2–3 points; A3 predicted 7–10 |
| C2b | Nov 3, 2026 | One change: rule 11, A3 and M2 aligned with rule 1 (general complaints filtered unless with a specific problem; "no results yet" not a complaint) | 92% | 98% | 71% / 65% | 22 / 44 | ~$0.05 | Within noise except precision (just above range) and A3 use (6, just below range); 2186082 fixed |
| All runs (rescored) | Nov 3, 2026 | Same results, rescored after the owner's C2 error review (16 dev labels changed, see `eval/label_changes.csv`) | C1 92%, C2a 90–94%, C2b 92% | C1 96%, C2a 90–96%, C2b 98% | C1 76% / 84%; C2a 80–84% / 87–90%; C2b 84% / 91% | C1 31/44; C2a 33–34; C2b 35/44 | — | Dev labels moved toward the model, so dev category scores rose; judge on the blind test set |
| C2c | Nov 3, 2026 | Not run. Candidate change: widen rule 1 for feature requests, resolved friction and short specific complaints (the 3 misses in every run: 2192202, 2288779, 2295675) | — | — | — | — | — | Owner accepted the 3 misses: a more complex rule 1 risks new errors elsewhere |
| C2d | Nov 3, 2026 | Rule 8 (unclear catalog → S4 + M1) and old rule 9 removed; no examples | 92% | 100% | 85% / 91% | 35 / 44 | ~$0.05 | Within noise of C2b; no-signal verification tagged both on 6 of 8 |
| C3 | Nov 3, 2026 | C2d + 8 fixed few-shot examples (verification both-sides, shop-signal contrast, shop support, two no-problem) | 94% | 98% | 79% / 83% | 31 / 45 | ~$0.06 | Worse: category precision below the noise band; 7 reviews worse, 2 better; targeted recall unchanged |
| C3a | Nov 3, 2026 | C2d + 4 owner-chosen examples (1 verification both-sides, 1 shop-signal contrast, 2 shop support) | 94% | 100% | 80% / 89% | — | ~$0.06 | S7 recall up; examples copied onto look-alike reviews; A1 recall down to 64%; not better than C2d |
| **Final** | Nov 3, 2026 | **C2d selected** (prompt `classify-v4`, no examples): best category recall (the owner's priority) and precision on dev; examples (C3, C3a) did not beat it | 92% | 100% | 85% / 91% | 35 / 44 | — | Next: one run on the test set |
| **C2d, test set** | Nov 3, 2026 | Final classifier, run once on the 80 test reviews (18 with a problem) | **89% (67–97%)** | **94% (73–99%)** | **75% / 71%** | 7 / 16 | ~$0.03 | Problem detection holds; categories 10–20 points below dev, near the owner's own consistency (64%) |
| Metric change | Nov 3, 2026 | Owner replaced category recall / precision with **category match rate** as the headline category metric | — | — | — | — | — | C2d category match rate: dev 91% (40/44), test 88% (14/16) |
| Scoring change | Nov 4, 2026 | Owner: for rules 8 and 9 (tag both S4 + M1 / S1 + A1 when the system is unclear), either category counts as the full answer in scoring. Classifier and labeling rules unchanged. All runs rescored | unchanged | unchanged | C2d 87% / 91% (was 85% / 91%) | C2d 36 / 44 | — | Category match rate: C2d dev 96% (42/44, was 91%), test 88% unchanged; every dev run gained 1–3 reviews (2044895 in all) |
