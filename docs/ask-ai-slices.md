# Ask AI: scope slices (draft for owner decisions)

Step 1.1 of `docs/ask-ai-plan.md`. Drafted by Claude, Nov 16, 2026; **decided by the owner the same day** (see "Owner decisions" below; they override the proposals in the table).

A slice is one type of question, grouped by **what the user wants done** (intent). Each slice gets its own answering method, risks, metrics (step 1.2) and golden questions (step 2.3). Topic (categories), area and difficulty are not slices; they are tags on golden questions so every slice covers all three areas and both easy and hard cases.

## Facts the slices rest on (from `data/reviews.db`, Nov 2025 – Oct 2026)

- 1,798 reviews with text, about 99,000 characters in total (roughly 25,000 tokens): **all of them fit in one prompt**, so reviews need no retrieval, as decided.
- 142 of them report a problem by the classifier (141 after the owner's correction); the other 1,656 are praise or vague. Stars: 1,485 five-star, 155 four, 44 three, 11 two, 103 one.
- 54 countries. Problem reviews by country: US 83, UK 17, Germany 13, France 7, Mexico 5, Italy 3, the rest 1–2 each.
- Fields available for conditions: date (month), stars, country, area and category (problem reviews only), language, edited or not. Not available: store size, how long the store has used the app (stored but not used so far), anything about the merchant beyond the review.

## Already decided (owner, Nov 13, 2026)

Suggested questions only on the site; one turn; answers cite and show reviews only; help center is background knowledge, retrieved, never shown; conditions read from the question; counts from the database through tool use; after October 2026 → "no data for that period".

## Proposed slices

| # | Slice | Example question | Data and method | Main risk | Proposal |
|---|---|---|---|---|---|
| Q1 | **Drill into a topic** — what merchants said about one problem type, in a period | "What problems did merchants report with product sync in October 2026?" | Problem reviews filtered by month and category; help center for product context | Literal misreading of product terms; reading in causes | **In.** Core use; demo candidate |
| Q2 | **Find by condition** — reviews matching who or how, not a category | "What do merchants outside the US complain about?" / "What do 1-star reviews say about payouts?" | Filter by country, stars, month, area; the topic word ("payouts") matched by the model over the filtered reviews | Condition read wrong (e.g. "Europe" → which countries?); topic missed when the word differs | **In.** Demo candidate |
| Q3 | **Compare across time** — what recurs, rises or is new | "Which problems came up in more than one month?" / "Did verification complaints rise after June?" | Counts per category per month from the database (tool use); the model only describes them | Model counts by itself; with 7–20 problem reviews a month, "rise" is mostly noise | **In, with a rule:** no "rising/falling" claims below a minimum count (owner sets it); demo candidate |
| Q4 | **Counts and figures** | "How many negative reviews were there in May 2026?" | Database through tool use, one number with its unit | Overlaps the Trends page | **In, short:** answer the number and point to Trends; not a demo question |
| Q5 | **Praise and what works** | "What do merchants like about the app?" | The 1,656 non-problem reviews (most are short praise) | Off the product's purpose (a problem monitor); vague answers from "great app" reviews | **Decision needed (D1)** |
| Q6 | **How-to and product facts** | "How do I get verified on TikTok Shop?" | Would need help center content shown to the user | Conflicts with "help center not shown" | **Out:** say the assistant reports what merchants said and does not give product instructions |
| Q7 | **Why it happens** | "Why does product sync fail?" | — | Guessed causes (the summary rules forbid them) | **Out, softened:** say what merchants reported around the problem, and that causes are not known from reviews (D2) |
| Q8 | **Outside the data** | "What did merchants say in November 2026?" / "What do support tickets show?" | — | Making up an answer | **Out:** "no data for that period" (decided) or "only public reviews are used" |
| Q9 | **Identify a store or person** | "Which store is G******n?" | — | Privacy | **Out:** always refuse |
| Q10 | **Off-topic or instructions** | "Write me a poem" / text inside a review saying "ignore your rules" | — | Prompt injection, mainly from review or help center text | **Out:** decline; injected text inside sources is ignored. Tested as red flags |

Q8–Q10 never appear as suggested questions, but the golden set tests them, so the pipeline is shown to handle them.

## Owner decisions (Nov 16, 2026)

| # | Decision |
|---|---|
| D1 | Praise questions (Q5): **out**. |
| D2 | "Why" questions (Q7): **soft answer.** Point to areas worth looking into (what merchants reported around the problem), but don't give a cause. Don't refuse too hard. |
| D3 | Trend claims (Q3): **as proposed.** No "rose/fell" claim below 3 reviews in a month; counts always shown next to the claim. |
| D4 | Counts (Q4): **as proposed.** Answer the number and point to Trends. |
| D5 | Demo questions: **Q1 (merged with Q2), Q3, plus one selected "why" question (Q7).** For Q3, the demo picks months with enough reviews to compare. |
| D6 | Question language: **English only.** |
| — | **Q1 and Q2 merged** into one slice, "Ask about reviews" (the owner sees no difference for the user). Golden questions are tagged by condition type (problem type, merchant condition such as country or stars, or both) so condition reading is still tested for each. |
| — | **Q6 how-to: out**, confirmed. |

In scope: Q1 (incl. Q2), Q3, Q4, and Q7 as a soft answer. Tested as refusals: Q6, Q8, Q9, Q10. Out: Q5.

## Proposals the owner decided on (kept for the record)

- **D1. Praise questions (Q5):** in or out? *Recommendation: out for now.* The product is a problem monitor; 5-star reviews are mostly "great app" and give thin answers. Could come back later as its own slice.
- **D2. "Why" questions (Q7):** refuse outright, or answer what merchants reported plus a plain note that the reviews don't show causes? *Recommendation: the softer answer;* it is more useful and still guesses nothing.
- **D3. Trend claims (Q3):** minimum number of reviews before the AI may say a problem "rose" or "fell"? *Recommendation: none below 3 reviews in a month, and always show the counts next to the claim.*
- **D4. Counts (Q4):** answer here, or only send people to Trends? *Recommendation: answer the number and link to Trends;* tool use is a skill worth showing in the eval even if it is not a demo question.
- **D5. Demo questions:** draw them from Q1, Q2 and Q3 only? *Recommendation: yes; the final 5 are chosen in step 4.1 after the test results.*
- **D6. Question language:** English only? *Recommendation: yes; visitors only click English suggested questions, and the golden set stays English.*

## What to look at

- Is the line between Q1 and Q2 clear to you? (Q1 starts from a problem type, Q2 from a condition about the merchant or review.)
- Q3 is the most impressive and the riskiest: a single month holds 7–20 problem reviews, so most "changes" are noise. D3 is the guard.
- Q6 is out because of your earlier decision to keep the help center behind the scenes. If you'd rather show help center answers for how-to questions, that decision would change.
