# ASK-V2: exact role sentence (Nov 24, 2026)

Change from `ask-v1` (owner, Nov 24, 2026, after reading `eval/experiments/ASK-V1/answers.md`; rest of v1 accepted as is):
rule 5 now makes the model start how-to answers with exactly "I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't give setup steps." For other questions the reviews can't answer, the sentence ends "so I can't answer that" (Claude's addition, for the owner to confirm).

Check: Q8 only (the how-to question), brief arm, 2 runs, ~$0.005. Both answers open with the exact sentence and suggest 2 listed pages (Shopify "Set up the TikTok channel" and "How to share a Pixel with an ad account"). Prompt in `system_B.txt`.

Status: `ask-v2` + brief is the draft answer prompt carried into Ask AI phase 3.
