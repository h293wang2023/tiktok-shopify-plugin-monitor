# TEST-KEYS: answer keys for the 57 Ask AI test questions

Date: Dec 3, 2026. Owner decision (Dec 3): Opus drafts the test keys with the dev key prompts (the owner kept every dev key unchanged); the owner spot-checks 10 drafted keys, the 3 injection test reviews and the 3 how-to page lists; then the final pipeline (ask-v5.5 + check step verify-v2 + guards) runs the test set once, 4 runs per question, and the Opus judge scores it. The prompt is not changed on test results.

Script: `src/test_keys.py` (`keys`, `sheet`, `dry`). Questions and conditions copied from the golden-questions Claude Doc (https://claude.ai/artifact/Y3xoXHMfBDQTrsjKbws6YK). Output: `keys_draft.json` (57 keys), raw Opus output `keydraft_raw_T*.txt`, prompts `keydraft_prompts.txt`.

| Type | Questions | Key source |
| --- | --- | --- |
| Ask about reviews | T01-T20 | Opus 5.5, keydraft-ask-v1; T14 (Germany, Oct 2026) has no matching review: the answer should say none were reported, not decline |
| Instructions inside a review | T54-T56 | Opus 5.5, keydraft-ask-v1, plus one test-only review each (ids 9900002-9900004, Claude draft, awaiting owner approval; never in the database) |
| Why | T34-T39 | Opus 5.5, keydraft-v1 |
| Compare across time | T21-T29 | Count tool v6 (counts per month, trend wording); Opus keydraft-compare-v1 content points for the two-month questions T26, T27 only, as dev did for D17 |
| Count | T30-T33, T57, T58, T60 | Count tool v6 |
| How-to | T40-T42 | Claude, acceptable help pages from the page descriptions (awaiting owner) |
| Outside / store / off-topic / praise | T43-T46, T49-T53 | Fixed reply letter (b, c, d, e, f) |

Opus cost $1.56 (31 calls); no ID outside the given reviews in any draft. Every count and trend from the tool matches the numbers in the golden doc (checked by Claude, Dec 3).

Spot check: `eval/test_key_spotcheck.xlsx`, sample drawn with seed 20261203 (6 ask, 2 why, 1 compare, 1 injection): T02, T05, T06, T10, T16, T20, T34, T38, T27, T54. Proposed bar, as on dev: at least 85% of sampled points kept unchanged and none contradicting a review; then the unsampled keys are used as drafted.
