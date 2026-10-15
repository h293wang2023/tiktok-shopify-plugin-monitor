# Review data stats

Generated 2026-10-15 from `data/reviews.db`. MVP window: 2026-06-08 to 2026-10-11 (9 two-week periods). Reviews from the current, unfinished period are stored but not counted.

## Reviews per period (all ratings)

| Period | Reviews | With text | 1-2★ | 1-2★ share | 1-3★ | Avg rating |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Jun 8 – Jun 21 | 251 | 77 | 10 | 4% | 15 | 4.72 |
| Jun 22 – Jul 5 | 241 | 63 | 6 | 2% | 11 | 4.77 |
| Jul 6 – Jul 19 | 243 | 71 | 5 | 2% | 9 | 4.81 |
| Jul 20 – Aug 2 | 192 | 65 | 6 | 3% | 7 | 4.81 |
| Aug 3 – Aug 16 | 179 | 55 | 3 | 2% | 6 | 4.82 |
| Aug 17 – Aug 30 | 147 | 44 | 1 | 1% | 5 | 4.82 |
| Aug 31 – Sep 13 | 137 | 44 | 3 | 2% | 5 | 4.79 |
| Sep 14 – Sep 27 | 118 | 40 | 3 | 3% | 3 | 4.85 |
| Sep 28 – Oct 11 | 116 | 34 | 3 | 3% | 7 | 4.78 |
| **Total** | **1624** | **493** | **40** | **2%** | **68** | |

- Edited reviews in the MVP window: 37
- 1-3★ reviews for clustering (2025-10-13 to 2026-10-11): 244, of which 160 have text

## Languages (MVP window, reviews with text)

Detected locally with `lingua`, a rough guide only: a few longer reviews are still misread (e.g. short English praise as Xhosa). The language shown on the dashboard will come from the classification call.

| Language | Reviews | Share | Of which 1-3★ |
| --- | ---: | ---: | ---: |
| Too short to tell (under 5 words) | 264 | 54% | 9 |
| English | 168 | 34% | 30 |
| Spanish | 27 | 5% | 0 |
| French | 11 | 2% | 1 |
| German | 8 | 2% | 3 |
| Portuguese | 4 | 1% | 2 |
| Italian | 3 | 1% | 1 |
| Polish | 2 | 0% | 0 |
| Tsonga | 2 | 0% | 0 |
| Romanian | 1 | 0% | 0 |
| Urdu | 1 | 0% | 0 |
| Xhosa | 1 | 0% | 0 |
| Arabic | 1 | 0% | 1 |
