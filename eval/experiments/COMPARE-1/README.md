# COMPARE-1: change over time (ask-v5, count tool v4)

Date: Dec 1, 2026. Dev D17, D18, D11, D10; 4 runs each, $0.105. Content keys for D17 and D10 drafted by Opus 5.5 ($0.19), accepted by the owner as drafted (`keys.json`).

Claude's read (owner read pending):
- Counts and verdicts: right in all 16. D17 and D18 state the fall with every month's count; D11 says no category meets the rule in all 4 runs.
- Code-check fails are mostly the check being too strict: D17 run 4 used area_by_month (same numbers); D10 queried all 12 months by category (a sensible way to compare recent with earlier); D11's "increasing" is in "no problem is clearly increasing".
- Real issues: (1) D18 and D11 (8 of 8) state "100.0% of reviews reporting a problem (75 of 75)": the share of a count with no filter is meaningless; (2) D10 runs 2-4 add "product sync is rising" from the 12-month query (0 in November 2025 to 3 in October 2026), which answers a different question than the last three months.
- Proposed fixes (not run): the tool omits the share of reviews reporting a problem when nothing is filtered; the prompt quotes a trend verdict only for the months the question asks about.
