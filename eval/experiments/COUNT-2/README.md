# COUNT-2: tool v2 and ask-v4.1

Date: Dec 1, 2026. Changes from COUNT-1 (owner, Dec 1, after Claude found that the model computed shares itself, listed example reviews the tool hadn't counted, and wrote "problem reviews"):
- Tool v2 (`src/count_tool.py`): returns each share already computed ("0.3% (3 of 955)"), the IDs of the counted reviews reporting a problem (per group too), and plain field names; measure renamed `reviews_reporting_a_problem`.
- Prompt ask-v4.1: quote the tool's shares; example reviews only from the counted IDs, none for counts of all reviews; never say "problem reviews".

Same 5 dev questions, 4 runs, $0.105.

## Results (code checks, `checks.md`)

- 19 of 20 pass after reading the number flags ("100" in D20 runs 1-2 is the review's "100 items", not a count). Tool conditions and key numbers right in 20 of 20.
- No answer says "problem reviews"; every share is quoted from the tool; D32 (negative reviews, all reviews) lists no review IDs in any run (COUNT-1 run 2 had invented four).
- D33 run 1 still adds one review outside the count (2072085, February 2026, marked "not in this period" by the model).
- D33 run 2 says "the other 2 counted reviews" and lists one: a miscount in its own wording (read).
