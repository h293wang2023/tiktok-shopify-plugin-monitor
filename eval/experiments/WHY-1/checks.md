# Why round (ask-v3.2): code checks

Cited = distinct review IDs in the answer. Relevant cited = cited reviews in the key's relevant set (minus not-relevant), a rough coverage view; the key's must-mention points are checked by reading. Outside = cited reviews from other categories (not wrong in itself; read them).

| Q | Run | Words | Cited | Relevant cited | Outside the category | Result |
| --- | --- | --- | --- | --- | --- | --- |
| D06 | 1 | 221 | 12 | 11 of 21 | 2090236 | 221 words |
| D06 | 2 | 207 | 10 | 8 of 21 | 2033062, 2090236 | 207 words |
| D06 | 3 | 204 | 11 | 11 of 21 | - | 204 words |
| D06 | 4 | 198 | 10 | 10 of 21 | - | pass |
| D07 | 1 | 189 | 8 | 7 of 23 | 2268092 | pass |
| D07 | 2 | 185 | 11 | 7 of 23 | 2172203, 2254315, 2268092, 2290866 | pass |
| D07 | 3 | 186 | 9 | 6 of 23 | 2165086, 2268092, 2290866 | pass |
| D07 | 4 | 178 | 9 | 7 of 23 | 2268092, 2290866 | pass |
| D21 | 1 | 165 | 10 | 8 of 21 | 2088738, 2327003 | pass |
| D21 | 2 | 193 | 16 | 10 of 21 | 2005178, 2088738, 2165086, 2226869, 2253236, 2327003 | pass |
| D21 | 3 | 221 | 15 | 8 of 21 | 1953083, 2005178, 2088738, 2225320, 2226869, 2253236, 2362561 | 221 words |
| D21 | 4 | 189 | 11 | 7 of 21 | 2088738, 2253236, 2323082, 2327003 | pass |

## Sentences with cause words (read: a merchant's own view is fine, the answer's claim is not)

- D21 r4: - Which steps happen in the app and which in Seller Center, since merchants don't always say
