# COMPARE-2: change over time (ask-v5.1, count tool v5)

Date: Dec 1, 2026. Dev D17, D18, D11, D10; 4 runs each, $0.100. Keys as in COMPARE-1.

Changes from COMPARE-1 (owner, Dec 1, 2026):
- Count tool v5: no share of reviews reporting a problem when nothing is filtered (it was always "100.0% (75 of 75)").
- ask-v5.1 rule 7: a trend only for the months the question asks about; other months only to check whether a problem appeared before.
- No definitions in the answer text; the page shows them on hover (owner chose option A for the display).
- Code checks: D17 accepts area_by_month; D10 accepts any query ending October 2026; new flags for 100.0%, written definitions, and trend words in D10.

Claude's read (owner read pending):
- Both COMPARE-1 issues gone: no 100.0% share in 16 answers; no D10 answer reports a 12-month rise.
- Counts and verdicts right in 16 of 16. Answers shorter (127-194 words, COMPARE-1 154-242) without the definitions.
- 11 of 16 pass the code checks; the 5 flags are read-only: D11's "increasing" is "no problem is clearly increasing" (4), D10 run 4's "fall" is "reviews fall in each category" (wording, not a trend).
- D10 runs 1-3 name the key's specific new problems (customer details not imported, orders without a usable address, no way to unmap); run 4 stays at category level and misses them.
- Small extras: D17 run 1 adds a by-category trend inside the asked months (account connection 3 to 0, a fall by the rule) and a share of the area that the question didn't ask for.
