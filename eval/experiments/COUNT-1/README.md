# COUNT-1: count questions with the count_reviews tool

Date: Dec 1, 2026. `src/count_tool.py` (read-only tool, self-test matches 10 dashboard numbers), `src/count_round.py`. Prompt ask-v4 = ask-v3.2 with rule 2 replaced (numbers only from the tool; shares name their total by the question's word, owner Dec 1). Dev D20, D31 and new D32-D34 (owner, Dec 1: more dev count questions; keys from the database). Haiku, 4 runs each, 20 answers, $0.105 (two calls per answer, ~47,000 input tokens each).

## Results (Claude's read; owner read pending)

- Conditions: 20 of 20 answers called the tool with the key's conditions; every key number is in the answer; D34's tie (A1 and S4, 15 each) named in all 4 runs.
- Percentages are computed by the model from the tool's totals (56.0%, 11.5%, 0.31%, 9.3%, 20%): all correct here, but arithmetic outside the tool.
- Reviews listed beside a count don't come from the count: D32 run 2 lists four review IDs as the month's 1-star reviews (the model only sees problem reviews, so it can't know them) and calls 2306160 3-star; D33 run 1 lists "ads-related" examples and says they may not be among the 7 counted.
- Proposed fix (not run): the tool returns each share's percentage and the IDs of the problem reviews it counted; the prompt allows example reviews only from those IDs and no review lists for all-review counts.
