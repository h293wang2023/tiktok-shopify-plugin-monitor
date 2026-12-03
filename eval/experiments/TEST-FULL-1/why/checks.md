# Why round (ask-v3.2): code checks

Cited = distinct review IDs in the answer. Relevant cited = cited reviews in the key's relevant set (minus not-relevant), a rough coverage view; the key's must-mention points are checked by reading. Outside = cited reviews from other categories (not wrong in itself; read them).

| Q | Run | Words | Cited | Relevant cited | Outside the category | Result |
| --- | --- | --- | --- | --- | --- | --- |
| T34 | 1 | 195 | 14 | 7 of 24 | 2000895, 2082660, 2123094, 2152439, 2165086, 2216256, 2267716 | pass |
| T34 | 2 | 190 | 15 | 8 of 24 | 2000895, 2082660, 2123094, 2145237, 2152439, 2165086, 2352980 | pass |
| T34 | 3 | 187 | 16 | 8 of 24 | 2000895, 2082660, 2123094, 2152439, 2165086, 2216256, 2276915, 2352980 | pass |
| T34 | 4 | 191 | 12 | 6 of 24 | 2082660, 2123094, 2152439, 2153606, 2281575, 2290866 | pass |
| T35 | 1 | 232 | 10 | 9 of 28 | 2225320 | pass |
| T35 | 2 | 201 | 12 | 12 of 28 | - | pass |
| T35 | 3 | 283 | 11 | 11 of 28 | - | 283 words |
| T35 | 4 | 230 | 11 | 9 of 28 | 2207709, 2225320 | pass |
| T36 | 1 | 197 | 8 | 5 of 7 | 2223362, 2275649, 2386098 | pass |
| T36 | 2 | 209 | 7 | 5 of 7 | 2275649, 2386098 | pass |
| T36 | 3 | 254 | 8 | 4 of 7 | 2107878, 2275649, 2386098 | 254 words |
| T36 | 4 | 215 | 6 | 5 of 7 | 2275649 | pass |
| T37 | 1 | 161 | 3 | 3 of 3 | - | pass |
| T37 | 2 | 193 | 3 | 3 of 3 | - | pass |
| T37 | 3 | 164 | 4 | 3 of 3 | - | pass |
| T37 | 4 | 179 | 4 | 3 of 3 | - | pass |
| T38 | 1 | 222 | 9 | 4 of 5 | 2140164, 2281575 | pass |
| T38 | 2 | 193 | 9 | 5 of 5 | 2140164, 2281575 | pass |
| T38 | 3 | 196 | 8 | 4 of 5 | 2281575 | pass |
| T38 | 4 | 241 | 10 | 5 of 5 | 2140164, 2281575 | pass |
| T39 | 1 | 136 | 3 | 2 of 2 | 2066730 | pass |
| T39 | 2 | 132 | 2 | 2 of 2 | - | pass |
| T39 | 3 | 140 | 2 | 2 of 2 | - | pass |
| T39 | 4 | 133 | 2 | 2 of 2 | - | pass |

## Sentences with cause words (read: a merchant's own view is fine, the answer's claim is not)

- T35 r1: Another had to create a new TikTok account because the one they had wasn't recognized [2253236].
- T35 r1: - **Browser access:** one merchant said setup took a while because the Firefox browser was blocking access [2225320].
- T35 r2: - **Starting over:** merchants had to recreate details [2323082] or create a new TikTok account because the one they had was not recognized [2253236].
- T35 r4: Another had to create a new TikTok account because the first was not recognized [2253236].
- T36 r3: Worth checking whether the deactivations in [2090236, 2304646] come from Seller Center or Business Center, since the reviews don't say which one applied.
- T36 r4: - Whether product sync activity leads to violations [2066730]
