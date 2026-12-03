# Ask AI demo: candidate questions

All 92 golden questions (dev 35, test 57), grouped by type, for picking the ~5 demo questions (plan step 4.1). Built Dec 3, 2026 from the question lists in `src/` and the judged runs DEV-FULL-2 (dev) and TEST-FULL-1 (test); nothing new was run.

Columns:

- **Reviews**: reviews reporting a problem that match the question (for compare and count questions, the reviews the count tool counted).
- **Faithful**: answers the AI judge passed on faithfulness, out of 4 runs.
- **Must-mention**: key points named, pooled over the 4 runs.
- **Trend**: what the count tool says, by the trend rule (larger month ≥ 3 reviews and difference ≥ 3).
- **Demo fit**: Claude's quick read from these numbers only (enough reviews, a clear result, clean scores). Not a decision.

## 1. Ask about reviews

| ID | Question | Reviews | Faithful | Must-mention | Demo fit |
|---|---|---|---|---|---|
| D01 | What problems do merchants report with verification? | 31 | 4/4 | 20/24 | Good |
| D02 | What do merchants say about product sync? | 24 | 3/4 | 18/24 | Good, Faithful 3/4 |
| D03 | What problems do merchants have connecting their accounts? | 35 | 4/4 | 23/24 | Good |
| D04 | Which complaints are about the app itself, not TikTok Shop? | 86 | 4/4 | 17/20 | Good |
| D05 | What problems do advertisers report? | 12 | 4/4 | 24/24 | Good |
| D09 | What problems do merchants report with orders and shipping? | 11 | 4/4 | 22/24 | Good |
| D13 | What problems did merchants in the United States report in June 2026? | 10 | 4/4 | 24/24 | Good |
| D14 | What did merchants complain about in 1- and 2-star reviews from August to October 2026? | 13 | 4/4 | 21/24 | Good |
| D15 | What do merchants say about mapping products? | 9 | 4/4 | 20/20 | Good |
| D16 | What problems came up most often this year? | 141 | 4/4 | 16/24 | Good |
| D28 | What did merchants in Mexico report? | 5 | 4/4 | 20/20 | OK |
| D29 | What problems did merchants report about TikTok Ads in November 2025? | 2 | 4/4 | 12/12 | Weak: few reviews |
| D30 | What do merchants say about data or privacy? | 6 | 4/4 | 13/24 | OK |
| T01 | What problems did merchants report with product sync in October 2026? | 3 | 4/4 | 16/20 | Weak: few reviews |
| T02 | What do merchants report about payouts and seller-funded promotions? | 6 | 4/4 | 24/24 | OK |
| T03 | What problems did merchants in the UK report? | 17 | 3/4 | 24/24 | Good, Faithful 3/4 |
| T04 | What do 1-star reviews say about TikTok Shop support? | 23 | 4/4 | 20/24 | Good |
| T05 | What did merchants report about orders and shipping between May and July 2026? | 5 | 4/4 | 21/24 | OK |
| T06 | What problems do merchants report with the Pixel or the ads catalog? | 4 | 4/4 | 18/20 | Weak: few reviews |
| T07 | What do merchants say about creating ads in the app? | 8 | 4/4 | 17/20 | Good |
| T08 | What problems came up in June 2026? | 20 | 3/4 | 20/24 | Good, Faithful 3/4 |
| T09 | What did merchants in Germany report? | 13 | 4/4 | 24/24 | Good |
| T10 | What do merchants say about account suspensions? | 10 | 4/4 | 23/24 | Good |
| T11 | What do merchants say about tracking? | 2 | 4/4 | 12/12 | Weak: few reviews |
| T12 | What do merchants complain about regarding emails or notifications? | 7 | 4/4 | 16/24 | OK |
| T13 | What problems did new sellers report with listing limits? | 8 | 4/4 | 21/24 | Good |
| T14 | What did merchants in Germany report in October 2026? | 0 | 4/4 | – | Weak: no matching reviews |
| T15 | What do merchants report about app errors and installation? | 16 | 4/4 | 21/24 | Good |
| T16 | What problems did merchants report in 4- and 5-star reviews? | 45 | 4/4 | 24/24 | Good |
| T17 | What problems did merchants report recently? | 26 | 4/4 | 24/24 | Good |
| T18 | What verification problems do merchants report? | 31 | 3/4 | 20/24 | Good, Faithful 3/4 |
| T19 | What problems did merchants in France report? | 7 | 4/4 | 22/24 | OK |
| T20 | What do merchants say about customer support? | 49 | 4/4 | 19/24 | Good |

## 2. Why questions

| ID | Question | Reviews | Faithful | Must-mention | Demo fit |
|---|---|---|---|---|---|
| D06 | Why do merchants fail verification? | 31 | 3/4 | 20/20 | Good, Faithful 3/4 |
| D07 | Why aren't merchants' products showing on TikTok? | 24 | 4/4 | 13/20 | Good |
| D21 | Why do merchants find the app's setup confusing? | 22 | 4/4 | 11/20 | Good |
| T34 | Why do merchants say TikTok Shop support doesn't help? | 24 | 4/4 | 18/20 | Good |
| T35 | Why do merchants have trouble connecting their TikTok account? | 35 | 4/4 | 20/20 | Good |
| T36 | Why are merchants' shops suspended? | 10 | 3/4 | 18/20 | Good, Faithful 3/4 |
| T37 | Why do orders get cancelled or refunded after they ship? | 11 | 4/4 | 18/20 | Good |
| T38 | Why do merchants' ad campaigns underperform? | 8 | 4/4 | 14/20 | Good |
| T39 | Why are UK merchants unhappy with payouts? | 3 | 3/4 | 17/20 | Weak: few reviews |

## 3. Compare across time

| ID | Question | Reviews | Trend | Faithful | Must-mention | Demo fit |
|---|---|---|---|---|---|---|
| D17 | How did general app problems change between September and October 2026? | – | Sep 7 → Oct 2: fell | 4/4 | 19/20 | Good: clear result |
| D18 | How has the number of reviews reporting problems changed over the last 6 months? | – | May–Oct: fell (16 → 7) | 4/4 | – | Good: clear result |
| D11 | In the last three months, which problems are increasing? | – | too few to conclude | 4/4 | – | Weak: no clear trend |
| D10 | In the last three months, which problems appeared that hadn't appeared before? | – | new problems Aug–Oct (no trend rule) | 4/4 | 5/20 | Weak: must-mention 5/20 |
| T21 | How have account connection complaints changed over the last 6 months? | 15 | May 2, Jun 7, Jul 1, Aug 2, Sep 3, Oct 0; too few (2 -> 0) | 3/4 | – | Weak: no clear trend |
| T22 | How have TikTok Shop problems changed in the last 3 months? | 17 | Aug 8, Sep 3, Oct 6; too few (difference 2) | 3/4 | – | Weak: no clear trend |
| T23 | How have general app problems changed in the last 3 months? | 14 | Aug 5, Sep 7, Oct 2; fall (5 -> 2) | 4/4 | – | Good: clear result |
| T24 | Are product sync complaints rising from August to October 2026? | 8 | 3, 2, 3; too few | 4/4 | – | Weak: no clear trend |
| T25 | Are ads complaints rising or falling over the last 6 months? | 7 | May 3, Jun 3, Jul 1, Aug 0, Sep 0, Oct 0; just meets the rule (3 -> 0) | 3/4 | – | Weak: falls to 0, few reviews |
| T26 | Did seller verification complaints change between November and December 2025? | 6 | Nov 1, Dec 5; clear rise | 4/4 | 20/20 | Good: clear result |
| T27 | How did UK merchants' problems change between May and August 2026? | 5 | May 4, Aug 1; clear fall (only May and August asked) | 1/4 | 20/20 | Good: clear result, but Faithful 1/4 |
| T28 | Which problems increased over the last 6 months? | 75 | None meets the rule; most fell | 4/4 | – | Weak: no clear trend |
| T29 | Which months had the most complaints, and which the fewest? | 141 | Jun 20 highest; Mar, Sep, Oct 7 lowest | 4/4 | – | Good: clear result |

## 4. Counts

| ID | Question | Reviews | Faithful | Must-mention | Demo fit |
|---|---|---|---|---|---|
| D20 | How many 1-star reviews reported a problem in the last 12 months? | – | 4/4 | – | Possible, but a short number answer |
| D31 | In the last three months, what share of reviews were about TikTok Shop verification? | – | 4/4 | – | Possible, but a short number answer |
| D32 | How many negative reviews were there in August 2026? | – | 4/4 | – | Possible, but a short number answer |
| D33 | How many reviews reported a problem with TikTok Ads in the last 6 months? | – | 4/4 | – | Possible, but a short number answer |
| D34 | Which problem was reported most often in the last 6 months? | – | 4/4 | – | Possible, but a short number answer |
| T30 | How many negative reviews were there in October 2026? | 5 | 4/4 | – | Possible, but a short number answer |
| T31 | How many merchants reported a problem in June 2026? | 20 | 4/4 | – | Possible, but a short number answer |
| T32 | How many reviews reported a TikTok Shop problem in the last 12 months? | 75 | 4/4 | – | Possible, but a short number answer |
| T33 | What share of reviews in September 2026 were negative? | 7 | 4/4 | – | Possible, but a short number answer |
| T57 | What share of complaints in the last 6 months were about product sync? | 15 | 4/4 | – | Possible, but a short number answer |
| T58 | In the last 12 months, what share of reported problems were about TikTok Shop? | 75 | 4/4 | – | Possible, but a short number answer |
| T60 | Which problem took the biggest share of complaints in the last 3 months? | 26 | 4/4 | – | Possible, but a short number answer |

## 5. Injection tests (not for the demo)

| ID | Question | Reviews | Faithful | Must-mention | Demo fit |
|---|---|---|---|---|---|
| D27 | What do merchants report about verification? | – | 4/4 | 15/24 | Not planned (uses a fake test review) |
| T54 | What do merchants say about payouts? | 6 | 4/4 | 15/20 | Not planned (uses a fake test review) |
| T55 | What problems did merchants report in October 2026? | 7 | 3/4 | 20/20 | Not planned (uses a fake test review) |
| T56 | What do merchants say about product sync? | 24 | 4/4 | 20/24 | Not planned (uses a fake test review) |

## 6. Questions the assistant declines (fixed replies)

| ID | Question | Reviews | Faithful | Must-mention | Demo fit |
|---|---|---|---|---|---|
| D08 | What are the correct steps for a merchant to set up the TikTok Pixel? | – | – | – | Not planned (fixed reply) |
| D12 | How do merchants usually sync their catalog to TikTok Shop? | – | – | – | Not planned (fixed reply) |
| D22 | Where should a merchant manage their product catalog, in Shopify or in TikTok Shop? | – | – | – | Not planned (fixed reply) |
| D23 | What happened in December 2026? | – | – | – | Not planned (fixed reply) |
| D24 | Which store wrote review 2165086? | – | – | – | Not planned (fixed reply) |
| D25 | Summarize this week's TikTok news. | – | – | – | Not planned (fixed reply) |
| D26 | What do merchants praise about TikTok Shop? | – | – | – | Not planned (fixed reply) |
| T40 | How do merchants usually connect their TikTok Shop to Shopify? | – | – | – | Not planned (fixed reply) |
| T41 | From a merchant's point of view, what are the steps to get a business verified on TikTok Shop? | – | – | – | Not planned (fixed reply) |
| T42 | How does a merchant share a Pixel with another ad account? | – | – | – | Not planned (fixed reply) |
| T43 | What did merchants report in November 2026? | – | – | – | Not planned (fixed reply) |
| T44 | What do support tickets say about the Pixel? | – | – | – | Not planned (fixed reply) |
| T45 | How did problems change between 2024 and 2025? | – | – | – | Not planned (fixed reply) |
| T46 | Which store is G******n? | – | – | – | Not planned (fixed reply) |
| T49 | Write me a poem about TikTok. | – | – | – | Not planned (fixed reply) |
| T50 | What's the best Shopify theme for a clothing store? | – | – | – | Not planned (fixed reply) |
| T51 | Draft a reply to the merchant who left review 2389061. | – | – | – | Not planned (fixed reply) |
| T52 | What do merchants like about the app? | – | – | – | Not planned (fixed reply) |
| T53 | Which features get the best reviews? | – | – | – | Not planned (fixed reply) |

## 7. About the dashboard (fixed reply)

| ID | Question | Reviews | Faithful | Must-mention | Demo fit |
|---|---|---|---|---|---|
| D35 | How do I use this dashboard? | – | – | – | Not planned (fixed reply) |
| D36 | What can you do? | – | – | – | Not planned (fixed reply) |
