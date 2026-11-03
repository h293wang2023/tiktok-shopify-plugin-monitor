# C1: Haiku baseline classifier

- **Date:** Nov 3, 2026
- **What changed:** baseline. Prompt `classify-v1` is generated from `docs/categories_v1.md` (now v2)
  (placement rules + category definitions, no examples); model `claude-haiku-5-5`, default
  effort; output schema constrains category IDs. See `config.txt` and `prompt.txt`.
- **Set:** dev, 120 reviews (44 with a problem per the owner's labels). Test set not used.
- **Cost:** 380,314 input / 17,346 output tokens, about $0.05 (≈3,200 input tokens per
  review, nearly double the PRD's 1,700 assumption, because the rules are long).

## Scores (`metrics.json`)

| Metric | Score | 95% CI |
| --- | ---: | --- |
| Problem detection recall | 93% (41 of 44) | 82–98% |
| Problem detection precision | 89% (41 of 46) | 77–95% |
| All category labels: recall / precision | 75% / 65% | |
| Exact category match when both say Yes | 21 of 41 | |

Per area (recall / precision, owner count): TikTok Shop 85% / 85% (26), App & account setup
75% / 60% (16), Marketing 67% / 50% (3), General 100% / 67% (4). Per-category scores are in
`metrics.json`; most categories have 1–4 dev reviews, so treat them as indicative.

## Rescored against the current answer key (Nov 3, category list v3)

The answer key changed after C1 ran: data-privacy exception, S8 examples aligned, rule 10
corrected, A4 → G1 (v2), A5 / G2 → G3 (v3); see `eval/label_changes.csv`. C1's results are
unchanged; old A4 / A5 / G2 predictions are mapped to their new categories by `src/score.py`.
`metrics.json` and `errors.md` now hold the rescored numbers, which are the baseline C2 is
compared against.

| Metric | Original (v1 labels) | Rescored (v3 labels) |
| --- | ---: | ---: |
| Problem detection recall | 93% (41 / 44) | 92% (43 / 47) |
| Problem detection precision | 89% (41 / 46) | 94% (43 / 46) |
| Category labels recall / precision | 75% / 65% | 74% / 68% |
| Exact category match when both Yes | 21 / 41 | 23 / 43 |

## First look at the errors (original run) (`errors.md`, 28 reviews)

- 3 missed problems, 5 extra problems, 20 reviews with different categories.
- Patterns to check with the owner, not yet decided:
  - **Shop support under-detected:** S7 recall 50% (5 of 10). The model often drops S7 when
    a review also has a main shop problem, or files the support complaint under G1 / A4.
  - **A3 over-applied:** 6 predicted vs 2 labeled. The model adds A3 for passing remarks about
    steps or complexity inside specific reviews.
  - **S8 over-applied:** 4 predicted vs 1 labeled, including reviews the owner labeled as no
    problem (checkout confusion, store reviews not shown).
  - **Verification boundary:** S1 vs A1 swaps in both directions.
- Translation: Haiku again rendered Italian "Non importa più…" as "no longer matters"
  instead of "no longer imports" (`translations.md`), confirming the open item to check
  Haiku's translations before the dashboard uses them.

Next: go through `errors.md` with the owner; each error ends as a prompt change (C2), a rule
change, or a logged label change.
