# ASK-V1: answer rules after the brief A/B (Nov 24, 2026)

Change from `ask-v0` (owner, Nov 24, 2026, after liking rows 8 X and 11 Y of `eval/brief_ab_sheet.xlsx`, one from each arm):
- role line at the top ("the AI assistant built into the App Review Monitor dashboard");
- rule 3: "why" answers end with a short list of areas worth investigating;
- rule 4: when the system or step is unclear, name one concrete case from the reviews, with IDs (the prompt gives one example: a limit that could be the app's rule or TikTok's);
- rule 5: for how-to or other questions the reviews can't answer, first say the assistant only answers from merchant reviews, then suggest 1-2 pages from the owner-approved help page list (28 pages from `help_pages`, redirects left out; owner chose this over live web search, Nov 24), never a link off the list.

Run: brief arm only (B), Haiku, 9 questions x 2 runs = 18 answers, ~$0.05 (`src/brief_ab.py run --version ask-v1 --arms B`). Prompt in `system_B.txt`.

## Code checks (Claude, not yet read by the owner)

- All 18 finished; 154-225 words (6 over the 200-word rule: Q1 x2, Q2, Q5 x2, Q9 r1).
- Rule 3: all 4 "why" answers (Q6, Q7) end with areas worth investigating; also once where not asked (Q9 r1, an orders question).
- Rule 4: answers name a concrete unclear case with IDs (e.g. Q1 r1: 2165086 "business account" verification, shop or ads side unknown; Q9 r1: 2207000, 1957738). The probation sync limit (2028479, 2051727) is the case in Q4 and Q7; it is a real case in the data, and the prompt's example points at it.
- Rule 5 (Q8): both refuse and suggest 2 pages, all links on the list. Run 2 picked the Shopify Set-Up Guide; run 1 picked "share a Pixel" and "transfer a Pixel", which fit the question less. The role statement came out as "I only answer from merchant reviews", without saying it is the dashboard's assistant.
