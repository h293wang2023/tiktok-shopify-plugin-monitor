# Test set re-label: comparison with the first labels

- **First labels:** `eval/label_sheet_v1.xlsx` (Nov 2, category list v1) plus logged changes
  (`eval/label_changes.csv`), as in `eval/labels_v1.csv`.
- **Re-label:** `eval/label_sheet_test_v2.xlsx` (Nov 3, category list v3, blank sheet, new
  order, earlier labels not shown). Notes "also S7" on 2257828 and 2066730 counted as S7.

## Agreement

| Layer | Agreement |
| --- | --- |
| Has problem | 78 / 80 (98%), Cohen's kappa 0.93; first 16 Yes, re-label 18 Yes |
| Categories, reviews both Yes (16) | exact match 7 / 16; label overlap 25 / 39 (64%) |

Category differences mix two causes: rules changed between the two labelings (v1 → v3:
support routing to G1, "too complex" only with a specific problem, payouts, etc.) and
genuine judgment drift on fuzzy boundaries (e.g. A1 / A2 / A3). So 64% is a lower bound
on category consistency under fixed rules, not a clean self-agreement rate. Problem
detection (kappa 0.93) is a reliable answer key.

## Differences (11 reviews)

| Review | First | Re-label |
| --- | --- | --- |
| 1920571 | A1 | A1;A2 |
| 1923163 | A3 | A1 |
| 1926441 | A1 | A1;G1 |
| 1928436 | No | M3 |
| 1931813 | A3 | A2 |
| 1946793 | A1;S1 | A1;G1;S1 |
| 2066730 | A3;S2;S3;S4;S7;S8 | S2;S4;S7;S8 |
| 2257828 | S2;S5 | S2;S5;S6;S7 |
| 2292667 | S4;S7 | A3;S4;S7 |
| 2316315 | No | S8 |
| 2330417 | S1;S4 | S1;S2 |

Owner's decision (Nov 3): use the re-label for all 11 differences. The answer key's test part now comes from `eval/label_sheet_test_v2.xlsx`.
