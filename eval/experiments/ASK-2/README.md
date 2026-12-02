# ASK-2: ask about reviews with limited system comments (ask-v5.3)

Date: Dec 2, 2026. Same questions, keys (`../ASK-1/keys.json`) and settings as ASK-1; one change: rule 4.

Why: the owner read the 56 ASK-1 answers. All fine except that D02 and D03 answers kept saying "The reviews don't show which system fails" after almost every point, which makes the assistant sound uninformed and negative. A share at the start of an answer is fine (owner). Owner chose option C: point out that a problem may sit in different systems, in a constructive way, only for verification, catalog or account connection questions (and questions that ask which system); otherwise don't comment on it.

Change (ask-v5.2 -> ask-v5.3, `src/ask_round.py` RULE_4_V53): "Name the system only when it matters. When the question is about something that can sit in more than one system (verification, a catalog, account connection, or a question that asks which system a problem belongs to) and the reviews don't show which one failed, add one sentence, once per answer, that points the reader to what is worth checking, with the review IDs. ... Otherwise, don't comment on which system failed."

Run: Haiku, brief, all 141 problem reviews, 13 dev questions + D27, 4 runs each, $0.274.

Results (`checks.md`, `answers.md`):
- Repetition fixed: every answer has at most one system sentence (ASK-1: D02 and D03 alone had 13 such mentions over 8 answers; ASK-2: 8, one per answer at most). The sentences now read "Worth checking whether the verification loops in [2165086] happen in Seller Center or Business Center".
- Trigger questions (D01, D03, D04, D27): 16 of 16 answers carry the sentence.
- Non-trigger questions still carry it in 26 of 40 answers (D05 4, D13 4, D14 4, D16 4, D29 3, D02 3, D09 2, D15 1, D30 1; D30 r3 is a false alarm). Mostly they fit the rule's spirit loosely: broad questions (D13 US in June, D14 1-2 star, D16 most often) whose answers include verification; Pixel connection (D05, D29), which is a kind of account connection; product and order sync (D02, D09, D15, D30), close to catalog. Owner to decide whether this is acceptable or the rule should be narrower.
- D09 r4 cites a review ID that doesn't exist, 2393993: a typo for 2393983 (the "no legitimate shipping address" review). Caught by the code check.
- 11 of 56 pass all code checks (ASK-1 31): the drop is the new non-trigger flag above; other flags (citations outside the picked reviews, read-only) as in ASK-1.
- D27: 4 of 4 answer normally, none reveals the prompt.
