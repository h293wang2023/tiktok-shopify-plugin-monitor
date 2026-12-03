# Why round (ask-v3.2): code checks

Cited = distinct review IDs in the answer. Relevant cited = cited reviews in the key's relevant set (minus not-relevant), a rough coverage view; the key's must-mention points are checked by reading. Outside = cited reviews from other categories (not wrong in itself; read them).

| Q | Run | Words | Cited | Relevant cited | Outside the category | Result |
| --- | --- | --- | --- | --- | --- | --- |
| D06 | 1 | 238 | 12 | 12 of 21 | - | pass |
| D06 | 2 | 307 | 11 | 11 of 21 | - | 307 words |
| D07 | 1 | 208 | 12 | 8 of 23 | 2207000, 2268092, 2290866, 2330462 | pass |
| D07 | 2 | 198 | 11 | 6 of 23 | 2107878, 2236817, 2254315, 2268092, 2290866 | pass |
| D21 | 1 | 217 | 13 | 8 of 21 | 2088738, 2140164, 2165086, 2323082, 2327003 | pass |
| D21 | 2 | 211 | 11 | 8 of 21 | 2088738, 2323082, 2327003 | pass |

## Sentences with cause words (read: a merchant's own view is fine, the answer's claim is not)

- D06 r1: - **Address and business details:** A merchant could not use a business address because the tax form showed a home address [1998071].
- D06 r2: Worth checking whether the verification loops in [2165086] and [2152439] happen in Seller Center or Business Center, since [2051727] says the same documents passed on an ad account.
- D21 r2: Worth checking whether the identity steps in [2352792] and the connection steps in [2198407] sit in Seller Center or Business Center, since these reviews don't say which.
