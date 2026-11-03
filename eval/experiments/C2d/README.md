# C2d: current rules, no examples (baseline for C3)

- **Date:** Nov 3, 2026
- **What changed from C2b:** rule 8 (an unclear "catalog" → S4 + M1) and the old rule 9
  removed (denials follow the verification rule, now rule 9). Prompt `classify-v4`.
- **Result (dev):** problem recall 92%, precision 100%; category labels 85% / 91%; exact
  match 35 / 44. Within the noise band of C2b on every metric.
- **Verification with no system signal (8 dev reviews labeled S1 + A1):** 6 tagged both
  (same as C2b). Misses: 2154909 (no category at all) and 2352792 (A1 without S1).
