# META-1: questions about the dashboard or the assistant (ask-v5.4)

Date: Dec 2, 2026. The owner asked how the assistant answers "How do I use this dashboard?" and "What can you do?". On ask-v5.3 (2 runs each, ~$0.01, not kept as a run): the first got the how-to reply ("I can't give setup steps ... see the official help center", a help center that doesn't exist for this dashboard); the second a reasonable free answer, worded differently each time.

Change (ask-v5.4, `src/ask_round.py`): fixed reply g for questions about this dashboard or this assistant (how to use it, what it can do, what data it covers), wording approved by the owner: one line on the data, one bullet per page (Overview, Trends, How it works, Ask AI with what it can and can't do), two example questions. Reply a (how-to) now says "not this dashboard or this assistant: see g".

New dev golden questions: D35 "How do I use this dashboard?", D36 "What can you do?" (question type 11, about the dashboard; scored under Declines correctly: the fixed reply word for word).

Run (`src/meta_round.py`, Haiku + brief + all problem reviews, 4 runs each, $0.021): 8 of 8 give reply g exactly, no tool calls (`checks.md`, `answers.md`).

Regression check (`howto_regression.jsonl`, $0.016): the how-to questions D08, D12, D22, 2 runs each on ask-v5.4: 6 of 6 still give the how-to role sentence, none gives reply g.

Note: the How it works page isn't designed yet; reply g's line for it ("how reviews are collected, sorted into categories and summarized") follows the plan and may need updating when the page is built.
