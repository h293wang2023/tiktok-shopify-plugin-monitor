# COUNT-6: count questions on the current prompt (ask-v5.2, count tool v6)

Date: Dec 1, 2026. Dev D20, D31-D34; 4 runs each, $0.107. Same questions and keys as COUNT-5 (ask-v4.4, frozen for count questions); the prompt has since dropped the written definitions (the page shows them) and gained rule 7 (trends, no internal wording); the tool gives no share when nothing is filtered.

Code checks: "missing definition" replaced by "definition written in the text"; new check for internal wording.

Claude's read (owner read pending):
- 18 of 20 pass, same as COUNT-5. Numbers, share order and ties right in 20 of 20; no definitions, internal wording or category codes.
- The 2 fails are the known slip: D33 cites a review outside the six months (run 2 labels it "from November 2025, outside this window"; run 4 cites 2072085, as in COUNT-2 and COUNT-4).
- New: D33 run 4 writes its own second thoughts into the answer ("Hmm, that review is from February, so it is outside this window and I've left it out."). Not caught by any code check yet.
- Without definitions the shares still name their totals ("9.3% of reviews reporting a problem (7 of 75)"); the page's hover gives the meaning.
