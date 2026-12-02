# COUNT-5: category names only (tool v3, ask-v4.4)

Date: Dec 1, 2026. Owner found "(A1)" and "(S4)" in COUNT-4 D34 run 1: the tool's group names and description carried internal category IDs and the model copied them. Tool v3 takes and returns category names only (IDs mapped inside `src/count_tool.py`; the tool definition now contains no ID). Prompt text unchanged; new code check for any category ID in an answer.

Same 5 dev questions, 4 runs, $0.111. No category ID in any answer. 18 of 20 pass (the "100" flag in D20 run 4 is "100 items" from a review); D31 run 3 and D33 run 4 use "reviews reporting a problem" without its definition.

Lesson: the model copies labels from tool output and tool descriptions into answers ("problem reviews", "A1"); whatever a tool shows the model must already be reader-facing wording.
