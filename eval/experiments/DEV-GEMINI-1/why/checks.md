# Why round (ask-v3.2): code checks

Cited = distinct review IDs in the answer. Relevant cited = cited reviews in the key's relevant set (minus not-relevant), a rough coverage view; the key's must-mention points are checked by reading. Outside = cited reviews from other categories (not wrong in itself; read them).

| Q | Run | Words | Cited | Relevant cited | Outside the category | Result |
| --- | --- | --- | --- | --- | --- | --- |
| D06 | 1 | 183 | 13 | 12 of 21 | 2153666 | pass |
| D06 | 2 | 190 | 13 | 12 of 21 | 2153666 | pass |
| D07 | 1 | 185 | 12 | 8 of 23 | 2268092, 2276915, 2330462, 2338088 | pass |
| D07 | 2 | 175 | 11 | 7 of 23 | 2207000, 2268092, 2276915, 2330462 | pass |
| D21 | 1 | 164 | 11 | 9 of 21 | 2088738, 2330417 | pass |
| D21 | 2 | 181 | 10 | 9 of 21 | 2088738 | pass |

## Sentences with cause words (read: a merchant's own view is fine, the answer's claim is not)

- D06 r2: - **Interface errors:** In one case, a merchant could not complete verification because the birthday field disappeared during corporate setup [2153666].
- D21 r2: Worth checking whether the setup and warehouse friction in [2077664, 2243676] stems from the Shopify app interface or Seller Center.
