# Why round (ask-v3.2): code checks

Cited = distinct review IDs in the answer. Relevant cited = cited reviews in the key's relevant set (minus not-relevant), a rough coverage view; the key's must-mention points are checked by reading. Outside = cited reviews from other categories (not wrong in itself; read them).

| Q | Run | Words | Cited | Relevant cited | Outside the category | Result |
| --- | --- | --- | --- | --- | --- | --- |
| D06 | 1 | 216 | 12 | 12 of 21 | - | pass |
| D06 | 2 | 238 | 13 | 13 of 21 | - | pass |
| D06 | 3 | 247 | 11 | 11 of 21 | - | pass |
| D06 | 4 | 228 | 13 | 13 of 21 | - | pass |
| D07 | 1 | 198 | 8 | 6 of 23 | 2268092, 2290866 | pass |
| D07 | 2 | 194 | 12 | 10 of 23 | 2268092, 2330462 | pass |
| D07 | 3 | 225 | 12 | 10 of 23 | 2236817, 2330462 | pass |
| D07 | 4 | 191 | 11 | 9 of 23 | 2268092, 2330462 | pass |
| D21 | 1 | 188 | 9 | 7 of 21 | 2088738, 2327003 | pass |
| D21 | 2 | 187 | 11 | 7 of 21 | 2088738, 2140164, 2165086, 2323082 | pass |
| D21 | 3 | 223 | 12 | 8 of 21 | 2088738, 2140164, 2165086, 2327003 | pass |
| D21 | 4 | 208 | 11 | 7 of 21 | 2088738, 2140164, 2323082, 2389061 | pass |

## Sentences with cause words (read: a merchant's own view is fine, the answer's claim is not)

- D06 r2: Worth checking whether the verification loops in [2165086, 2152439] happen in Seller Center or Business Center, since the reviews don't say which one.
- D07 r3: Worth checking whether the products missing in [2292667] are in the Shopify sync, Seller Center or the ads catalog, since the reviews don't say which one failed.
- D07 r4: Worth checking whether the sync failures in [2047003, 2273299] sit in the app, Seller Center or the ads catalog, since the reviews don't say which.
