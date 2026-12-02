# Why round (ask-v5.3): code checks

Cited = distinct review IDs in the answer. Relevant cited = cited reviews in the key's relevant set (minus not-relevant), a rough coverage view; the key's must-mention points are checked by reading. Outside = cited reviews from other categories (not wrong in itself; read them).

| Q | Run | Words | Cited | Relevant cited | Outside the category | Result |
| --- | --- | --- | --- | --- | --- | --- |
| D06 | 1 | 219 | 13 | 13 of 21 | - | pass |
| D06 | 2 | 236 | 11 | 10 of 21 | 2304646 | pass |
| D06 | 3 | 243 | 12 | 11 of 21 | 2033062 | pass |
| D06 | 4 | 240 | 13 | 13 of 21 | - | pass |
| D07 | 1 | 236 | 12 | 9 of 23 | 2236817, 2268092, 2304646 | pass |
| D07 | 2 | 199 | 16 | 10 of 23 | 2047480, 2107878, 2236817, 2254315, 2290866, 2330462 | pass |
| D07 | 3 | 153 | 12 | 10 of 23 | 2268092, 2290866 | pass |
| D07 | 4 | 195 | 13 | 9 of 23 | 2165086, 2254315, 2268092, 2290866 | pass |
| D21 | 1 | 224 | 14 | 6 of 21 | 2082660, 2088738, 2165086, 2216256, 2225320, 2253236, 2323082, 2327003 | pass |
| D21 | 2 | 222 | 20 | 10 of 21 | 1953083, 2005178, 2088738, 2147759, 2165086, 2225320, 2226869, 2253236, 2327003, 2362561 | pass |
| D21 | 3 | 183 | 13 | 8 of 21 | 2005178, 2088738, 2152439, 2165086, 2253236 | pass |
| D21 | 4 | 200 | 13 | 7 of 21 | 2088738, 2165086, 2225320, 2253236, 2323082, 2327003 | pass |

## Sentences with cause words (read: a merchant's own view is fine, the answer's claim is not)

- D06 r2: Worth checking whether the loops in [2165086] and the rejections in [2051727] happen in Seller Center or Business Center, since [2051727] reports the same documents passing on an ad account.
- D07 r1: Worth checking whether the products in [2292667] are held in Seller Center review or stuck in the app's sync, since the reviews don't say which.
- D07 r4: Worth checking whether the products in [2116517, 2292667] are missing because of the app sync or because of product review in Seller Center.
- D21 r2: One had to create a new TikTok account because the existing one was not recognized [2253236].
