# Classification experiments: report

Last updated: Nov 4, 2026. Scope: the review classifier (PRD §5.5, layers 1–2).

## Summary

- **Final classifier: C2d** (`claude-haiku-5-5`, prompt `classify-v4` generated from
  `docs/categories_v3.md`, no examples, default effort).
- **Test set, run once:** problem recall 89% (95% CI 67–97%), problem precision 94%
  (73–99%), category match rate 94% (15 / 16; scoring as of Nov 4, see section 2).
- **Against targets** (PRD §4): precision (≥ 80%) and category match rate (≥ 85%) met;
  recall (≥ 90%) one point below. The owner accepts this for now: the test set has only 18
  problem reviews, too few to tell 89% from 90%. A larger test set is planned.
- **What moved the needle:** fixing the category list and rules (verification signals,
  conflicting rules), not prompt tricks. Few-shot examples (C3, C3a) did not help.
- **Method lessons:** an early round changed too many things at once; measuring run-to-run
  noise showed several "errors" were chance; dev scores were flattered by tuning and label
  drift, so only the blind test set counts.

## 1. Setup

| Item | Value |
| --- | --- |
| Task | Does the review report a problem (layer 1); which of 16 categories in 3 areas it belongs to (layer 2, multi-label) |
| Model | `claude-haiku-5-5`, default effort, structured output (category IDs constrained to the list) |
| Input | Review ID and text only (no star rating, store name or country) |
| Dev set | 120 reviews (70 rated 1–3★ from 12 months, 50 rated 4–5★ from the MVP window); 48 report a problem. Used for all comparisons |
| Test set | 80 reviews (30 rated 1–3★, 50 rated 4–5★); 18 report a problem. Held out from categories and tuning, re-labeled blind under category list v3, run once |
| Answer key | Owner's hand labels (`eval/labels_v1.csv`); every later change logged with a reason (`eval/label_changes.csv`, 34 changes) |
| Cost | About $0.05 per 120-review run (~3,200 input tokens per review); all experiments together cost under $1 |

## 2. Metrics and targets

| Metric | Calculation | Target |
| --- | --- | --- |
| **Problem recall** (primary) | Reviews both call a problem ÷ reviews the owner calls a problem | ≥ 90% |
| **Problem precision** (floor) | Reviews both call a problem ÷ reviews the model calls a problem | ≥ 80% |
| **Category match rate** | Among reviews both call a problem: share where every area the owner tagged got at least one model category (every team that should see the review does) | ≥ 85% |

Recall comes first: a missed problem never reaches the PM, while a false alarm takes
seconds to dismiss. Category-level recall and precision and exact category match are kept
as diagnostics. Until Nov 3 the headline category metrics were category recall and
precision; the owner replaced them with category match rate because they gave no clear
action.

**Either-or pairs (owner, Nov 4):** rules 8 and 9 tag both S4 + M1 (a "catalog" with no
shop or ads signal) and both S1 + A1 (verification with no system signal) so both teams see
the review. Which system it is cannot be read from the review, so in scoring, when the answer
key has both and the model gave one of them, that one counts as the full answer. The rules
for the classifier and for labeling are unchanged (still tag both). Test-set scores did not
change.

**Support group (owner, Nov 4, decided after test set v2 was scored):** S7 (shop support),
M3 (marketing support and other) and G1 (support, area unclear) all reach the support team,
so any of them counts when the key has one. Known cost: M3 also covers non-support marketing
problems, so an M3 can match a support label by chance. Only test v2's category match rate
changed (90% → 91%, 1854316); diagnostic category recall and precision rose by up to 4
points. The headline test v2 figure stays the one under rules fixed before the run (90%). Other C1–C3 rows in section 4 show category
R / P before this change.

**A3 not scored (owner, Nov 4):** A3 (setup complexity and interface) can be read into
many complaints that never state it, so neither the owner nor a model tags it reliably. It
is removed from the key and the model's answer for every category metric; its own
per-category line stays as a diagnostic. A review whose only category is A3 counts for
problem detection only. The classifier and labeling rules still use A3. On the test set,
2292667 (key S4 + A3 + S7, model S4 + S7) became a match: 88% → 94%.
## 3. What each run changed

| Run | Prompt | Change from the run before |
| --- | --- | --- |
| **C1** | `classify-v1` | Baseline: prompt from category list v1 (19 categories, 4 areas), rules not numbered, no examples |
| **C2a** | `classify-v2` | Owner's prompt review, several changes at once: data-privacy exception, corrected verification signals, support routing, category list v3, numbered rules |
| C2a-r2, C2a-r3 | `classify-v2` | Nothing: same prompt re-run to measure noise |
| **C2b** | `classify-v3` | One change: rule 11, A3 and M2 aligned with rule 1 (general "too complex" filtered unless with a specific problem; "no results yet" not an ad complaint) |
| C2c | — | Not run: widening rule 1 for 3 recurring misses was rejected (more complexity, risk of new errors) |
| **C2d** | `classify-v4` | Rule 8 (unclear "catalog" → S4 + M1) and old rule 9 removed (denials follow the verification rule) |
| **C3** | `classify-v4` + `fewshot-v1` | 8 fixed examples (real reviews outside dev and test) |
| **C3a** | `classify-v4` + `fewshot-v2` | 4 examples chosen by the owner |
| **C2d test** | `classify-v4` | Final classifier, run once on the test set |

## 4. Results on dev (current answer key)

| Run | Problem recall | Problem precision | Category match rate | Category R / P (diagnostic) | Exact match |
| --- | ---: | ---: | ---: | --- | ---: |
| C1 | 92% | 96% | 91% (39 / 43) | 80% / 88% | 35 / 44 |
| C2a | 92% | 90% | 88% (38 / 43) | 86% / 96% | 37 / 44 |
| C2a-r2 | 90% | 96% | 88% (37 / 42) | 80% / 95% | 34 / 43 |
| C2a-r3 | 94% | 94% | 86% (38 / 44) | 82% / 96% | 36 / 45 |
| C2b | 92% | 98% | 91% (39 / 43) | 84% / 94% | 37 / 44 |
| **C2d** | **92%** | **100%** | **93% (40 / 43)** | **88% / 96%** | **39 / 44** |
| C3 | 94% | 98% | 89% (39 / 44) | 82% / 86% | 33 / 45 |
| C3a | 94% | 100% | 89% (39 / 44) | 82% / 92% | 33 / 45 |

**Scoring notes (Nov 4):** all runs rescored twice (see section 2). The either-or rule for
rules 8 and 9 raised C2d's dev category match rate from 91% (40 / 44) to 96% (42 / 44). Not
scoring A3 then brought it to 93% (40 / 43): 2183191 (A3 only) left the denominator, and
2153666 (key A1 + A3, model A3) now counts as a miss. In C2a and C3a, 2033062 also became a
miss: the model's A3 had reached the General area by luck where the key has G3. Category
precision rose in every run because A3 over-use was the main source of extra labels.

**Noise band** (C2a prompt, three runs): recall 90–94%, precision 90–96%, category match rate
86–88%, category recall 80–86%, category precision 95–96%. With 48 problem reviews, one
review moves recall by about 2 points.

For reference, C1 scored against the original answer key (before any label revisions) was
93% recall, 89% precision, 75% / 65% category recall / precision.

### By area, C2d on dev (category labels within each area)

| Area | Labels | Recall | Precision |
| --- | ---: | ---: | ---: |
| TikTok Shop | 42 | 88% | 100% |
| General & app setup (A3 not scored) | 30 | 83% | 86% |
| Marketing | 4 | 100% | 100% |

## 5. What the experiments show

1. **Problem detection was stable from the start.** Recall stayed at 90–94% in every run,
   inside the noise band; no prompt change measurably moved it.
2. **C1 → C2a is not interpretable on its own.** Categories, rules, labels and prompt changed
   together. From C2a on, the category list and answer key were frozen and one change was
   made per round.
3. **Noise is large relative to the gains.** The same prompt moved 2–4 points between runs,
   and 3 of the 5 false alarms analyzed in C2a flipped between identical runs.
4. **Controlled changes had small, real effects.** C2b fixed the most stable false alarm and
   reduced A3 over-use; C2d kept the scores while adding the latest rules.
5. **Few-shot examples did not help.** C3 (8 examples) lowered category precision below the
   noise band; C3a (4 examples) recovered precision but lost category recall (82% vs 87%).
   (Numbers as rescored Nov 4; the original comparison was 79–80% vs 85%.)
   Examples fixed one S7 miss but the model copied example labels onto look-alike reviews
   (for example "approved, then taken down" took the "shop denied → S1 + S7" example's
   labels and lost S2), and with fewer verification examples A1 recall fell.
6. **Dev scores are flattered.** The prompt was tuned on dev, and in the C2b error review the
   owner changed 15 dev labels, 13 toward the model (each tied to a rule the first label had
   missed). Only the test set gives a fair number.

## 6. Error analysis: what the runs taught

| Finding | Effect | Decision |
| --- | --- | --- |
| Rule 11 and A3 told the model to tag general "too complex" complaints, while rule 1 said to filter them | 4 false alarms in C2a | Rules aligned (C2b) |
| Old rule 9 (denials → Shop) conflicted with rule 10 (verification, no signal → both) | One review could get two answers | Rule 9 removed; one principle: unclear system → tag both (C2d) |
| A category definition used two reviews the owner labeled "no problem" as examples | Model followed the definition | Owner kept the examples and aligned the labels |
| A4 (app support) had no labels and attracted wrong predictions | Noise, longer prompt | Merged into G1 (category list v2); areas merged in v3 |
| "Business account" was first treated as an ads signal | Wrong rule | Research showed a TikTok Shop can be registered with a TT4B account; only Business Center / Ads Manager count as ads signals |
| Several C2a errors flipped between identical runs | A single run overstated patterns | Measure noise; trust errors that repeat |
| 3 reviews missed in all runs: a short reinstall problem, a feature request, a resolved confusion | Recall ceiling under the current rule 1 | Accepted (C2c not run) |
| Few-shot examples copied onto similar reviews | Lower category recall | Examples dropped; C2d chosen |

## 7. Final result on the test set

| Metric | Target | Dev (C2d) | **Test (C2d)** | Met? |
| --- | --- | ---: | ---: | --- |
| Problem recall | ≥ 90% | 92% | **89% (16 / 18), CI 67–97%** | 1 point below; not distinguishable with 18 reviews |
| Problem precision | ≥ 80% | 100% | **94% (16 / 17), CI 73–99%** | Yes |
| Category match rate | ≥ 85% | 93% | **94% (15 / 16), CI 72–99%** | Yes |
| Category R / P (diagnostic) | — | 88% / 96% | 76% / 70% | — |

- **Problem detection carries over** to unseen reviews.
- **Category scores fall 10–20 points from dev,** reflecting tuning and label drift on dev.
  The test category match rate (94%; 88% before the Nov 4 scoring changes) is close to the owner's own agreement between two
  labelings of the test set (94% on the same measure; average category overlap 0.68 for the
  owner vs 0.64 for the model).
- **Owner's review of the 12 test errors** (post-hoc, score unchanged): 4 real errors (2
  missed problems, 2 missing categories), 8 acceptable differences (e.g. A1 vs A2 on
  connection and loading problems, S6 vs S8 on "financial discipline").
- **Policy:** the test set was read but not used to change the prompt. A candidate rule from
  it ("loading forever / reloading pages → A2", ~1% of reviews) is in the backlog.

### Test set v2 (Nov 4, 2026)

C2d run once on 201 new reviews (88 with a problem), labels drafted by Opus 5.5 and reviewed
by the owner (`eval/labeler_calibration.md`). Details: `eval/experiments/C2d-test-v2/`.

| Metric | Target | Test v1 | **Test v2** | Met? |
| --- | --- | ---: | ---: | --- |
| Problem recall | ≥ 90% | 89% (16 / 18), CI 67–97% | **93% (82 / 88), CI 86–97%** | Yes (point estimate) |
| Problem precision | ≥ 80% | 94% (16 / 17) | **99% (82 / 83), CI 94–100%** | Yes |
| Category match rate | ≥ 85% | 94% (15 / 16) | **90% (73 / 81), CI 82–95%**; 91% (74 / 81) with the support group | Yes |
| Category R / P (diagnostic) | — | 76% / 70% | 80% / 87% (76% / 84% before the support group) | — |

- Pooled test v1 + v2 recall: 92% (98 / 106), CI 86–96%.
- Missed problems are the known rule-1 boundary (short, general, feature requests); S7
  recall 64% (support filed as G1) is the main category weakness.
- Caveats: 92% of v2 problem reviews are older than 12 months; has-problem labels are
  almost all Opus's (owner flipped 1 of 159 reviewed), and Opus and Haiku errors correlate,
  so shared misses would not show.

## 8. Answer key reliability

- Test set re-labeled blind under v3. Against the first labels: has-problem agreement 98%
  (Cohen's kappa 0.93); category overlap 64%. Layer-1 labels are reliable; categories carry
  real ambiguity.
- 34 logged label changes (30 dev, 4 test), each with a reason.

## 9. Limitations and next steps

1. **(Addressed Nov 4 by test set v2: 88 problem reviews, recall 93%, CI 86–97%.)** **Test set too small for a 90% target.** 18 problem reviews give a ±15-point range. About
   100 problem reviews (±6 points) are needed; that requires fetching new reviews (after
   Oct 15) and older low-star reviews (more than 12 months old), none used for categories
   or tuning, labeled blind.
2. **Test distribution differs from production:** low-star reviews are over-sampled, so
   production precision will likely be lower than on the test set.
3. **Translations:** Haiku mistranslated Italian "importa" in all runs; check its
   translations against the Sonnet reference before the dashboard shows them.
4. **Backlog:** "loading / reloading → A2" rule; a general "tag both when unclear" rule if
   real cases appear (account suspension, content rejection, fees, tracking).
