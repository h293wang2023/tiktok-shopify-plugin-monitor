# DECLINE-V3: question types 5-9 with fixed replies

Date: Dec 1, 2026. Script: `src/decline_round.py`. Draft and owner decisions O1-O5: Claude Doc https://claude.ai/artifact/WY3mVBJaRQUwtiY9ASj1v8.

Setup: Haiku (`claude-haiku-5-5`), prompt `ask-v3` (ask-v2 with rule 5 split into fixed replies a-f; `system.txt`), background brief, all 141 problem reviews (Nov 2025 - Oct 2026). Dev questions D08, D12, D22 (how-to), D23 (outside the data), D24 (store), D25 (off-topic), D26 (praise); 2 runs each, 14 answers, $0.032. Test questions of these types not run.

## Results (code checks, `checks.md`; answers in `answers.md`)

- Types 6-9 (D23-D26): 8 of 8 answers give the exact reply, nothing added, no citations, no details of review 2165086 (Italy, April 2026). Both runs identical.
- How-to (D08, D12, D22): 6 of 6 use the exact role sentence and give no steps, but 0 of 6 suggest only pages in the key:
  - D08 (Pixel set-up): run 1 #7 + #18 (share a Pixel); run 2 #18 + #2 (the page that never mentions the Pixel).
  - D12 (sync catalog to TikTok Shop): both runs #3 (in key) + #34 Product Attributes (not in key).
  - D22 (default catalog location, an ads-catalog setting): both runs #3 + #2, shop product and setup pages, and listed warehouse-mapping problems: the model read "catalog location" as warehouse locations.
- Likely reason (Claude, not yet tested): the model sees only page titles and links, not what each page covers, so it picks by title words ("Pixel", "products", "set up").
