# Compare round ask-v5: code checks

7 of 16 answers pass every code check. Content points are read by hand.

| Q | Run | Tool calls | Words | Result |
| --- | --- | --- | --- | --- |
| D17 | 1 | 1 | 167 | pass |
| D17 | 2 | 2 | 183 | pass |
| D17 | 3 | 2 | 186 | pass |
| D17 | 4 | 1 | 179 | conditions differ: {"from_month": "2026-09", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "area_by_month", "area": "General App Issue"} |
| D18 | 1 | 1 | 204 | pass |
| D18 | 2 | 1 | 242 | pass |
| D18 | 3 | 1 | 207 | pass |
| D18 | 4 | 1 | 182 | pass |
| D11 | 1 | 2 | 160 | mentions rising/increasing (read: allowed only as 'none is rising') |
| D11 | 2 | 1 | 210 | mentions rising/increasing (read: allowed only as 'none is rising'); cause word (read) |
| D11 | 3 | 1 | 177 | mentions rising/increasing (read: allowed only as 'none is rising') |
| D11 | 4 | 1 | 208 | mentions rising/increasing (read: allowed only as 'none is rising') |
| D10 | 1 | 1 | 191 | conditions differ: {"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category_by_month"} |
| D10 | 2 | 1 | 156 | conditions differ: {"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category_by_month"} |
| D10 | 3 | 1 | 200 | conditions differ: {"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category_by_month"}; cause word (read) |
| D10 | 4 | 1 | 154 | conditions differ: {"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category_by_month"} |
