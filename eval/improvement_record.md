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
