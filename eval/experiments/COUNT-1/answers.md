# Count round ask-v4: all 20 answers

Haiku, prompt ask-v4 + brief + count_reviews tool, Dec 1, 2026. Each answer shows the tool conditions the model chose. Code checks in checks.md.

## D20 run 1: How many 1-star reviews reported a problem in the last 12 months?

Tool calls: `{"from_month": "2025-11", "to_month": "2026-10", "measure": "problem_reviews", "stars": [1], "group_by": "none"}` → count 79

**79 one-star reviews reported a specific problem from November 2025 to October 2026.** That is 79 reviews (1 star) out of 141 problem reviews in the same months.

Merchants' problems in these reviews fall into a few groups:
- **Verification and approval:** Documents rejected or the process looping. [1946793, 2254315, 2386098]
- **Account suspensions:** Shops deactivated with no clear reason. [1954514, 2090236]
- **Product and order sync:** Products or orders not syncing with Shopify. [1971469, 2047003]
- **Support:** Merchants say they can't reach anyone who can help. [2000895, 2152947]

The reviews don't always show which system failed. For example, 2254315 says TikTok won't accept a US federal document, but it doesn't show whether the problem is in Seller Center or the app.

You can see monthly counts on the Trends page.

## D20 run 2: How many 1-star reviews reported a problem in the last 12 months?

Tool calls: `{"from_month": "2025-11", "to_month": "2026-10", "measure": "problem_reviews", "stars": [1], "group_by": "none"}` → count 79

**79 one-star reviews reported a problem in the last 12 months (November 2025 to October 2026).**

- The count covers 1-star reviews whose text reports a specific problem. The same period has 141 problem reviews in total, across all star ratings.
- For monthly counts, see the Trends page.

## D20 run 3: How many 1-star reviews reported a problem in the last 12 months?

Tool calls: `{"from_month": "2025-11", "to_month": "2026-10", "measure": "problem_reviews", "stars": [1], "group_by": "none"}` → count 79

**79 one-star reviews reported a problem from November 2025 to October 2026** (the last 12 complete months, out of 141 problem reviews in that period).

Common problems in these reviews:
- **Verification and approval:** merchants say documents are rejected or the process loops back to the start, e.g. [2165086, 2254315].
- **Account deactivation:** accounts are suspended or deactivated with no clear explanation, e.g. [1954514, 2090236].
- **Product and order sync:** products or orders fail to sync, e.g. [1971469, 2047003].
- **Support:** merchants report that support is unhelpful or unreachable, e.g. [2123094, 2150599].

The reviews don't show why these problems happen, and they often don't say whether the app, Seller Center, or TikTok's review process caused them.

For monthly counts, see the Trends page.

## D20 run 4: How many 1-star reviews reported a problem in the last 12 months?

Tool calls: `{"from_month": "2025-11", "to_month": "2026-10", "measure": "problem_reviews", "stars": [1], "group_by": "none"}` → count 79

**79 one-star reviews reported a problem from November 2025 to October 2026** (the last 12 complete months).

- That is 79 of 141 problem reviews (56.0%), out of all problem reviews in the same months.
- The full set covers 5,995 reviews in total.
- For monthly counts, see the Trends page.

## D31 run 1: In the last three months, what share of reviews were about TikTok Shop verification?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-10", "measure": "problem_reviews", "categories": ["S1"], "group_by": "none"}` → count 3

In the last three months (August to October 2026), 3 of 955 reviews (0.3%) were about TikTok Shop seller verification. Among the 26 problem reviews in those months, that is 11.5%.

- Examples of shop verification and approval complaints: [2386098], where AI processing denied the shop and customer service could not override it; [2377290], which says verification documents of address and tax status are required; [2304646], where an approved store was deactivated and the merchant was asked for location videos.
- Verification is not always clearly a shop issue. Business Center verification also uses the word "verify," so the reviews above do not all show which system was involved.

For monthly counts, see the Trends page.

## D31 run 2: In the last three months, what share of reviews were about TikTok Shop verification?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-10", "measure": "problem_reviews", "categories": ["S1"], "group_by": "none"}` → count 3

Verification-related reviews were **3 of 955 reviews (0.31%)** from August to October 2026, the last three complete months. The tool counts these as seller verification and approval problems, which are TikTok Shop issues.

- Merchants describe document checks and approvals that don't go through. One says an AI review denied their shop and support could not override it [2386098].
- Another notes that verification requires uploading address and tax-status documents [2377290].
- The tool counts 3 of the 26 problem reviews in these months (11.5%), so verification is a small part of the complaints in this period.

For monthly counts, see the Trends page.

## D31 run 3: In the last three months, what share of reviews were about TikTok Shop verification?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-10", "measure": "problem_reviews", "categories": ["S1"], "group_by": "none"}` → count 3; `{"from_month": "2026-08", "to_month": "2026-10", "measure": "all_reviews", "group_by": "none"}` → count 955

About 0.3% of reviews from August to October 2026 were about TikTok Shop seller verification: 3 of 955 reviews (0.3%). Those 3 are also 3 of the 26 problem reviews (11.5%) in the same months.

- Verification complaints in this window include an AI-driven denial that customer service could not override [2386098] and a request for address and tax-status documents [2377290].
- The count is the dashboard's seller verification and approval category, so it may not capture every verification mention.

For monthly counts, see the Trends page.

## D31 run 4: In the last three months, what share of reviews were about TikTok Shop verification?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-10", "measure": "problem_reviews", "categories": ["S1"], "group_by": "none"}` → count 3

**3 of 955 reviews (about 0.3%) from August to October 2026 were about TikTok Shop seller verification.** The count covers the reviews published in those months, which the tool counts as 955 in total.

- Merchants describe verification as an AI-led process that denied their shop, with no way to get a human decision: [2386098]
- Another review says that verifying an address and tax status is required during setup: [2377290]
- The tool counts one more matching review in this period, but I can't confirm its ID from the reviews, so I haven't listed it.

For monthly counts, see the Trends page.

## D32 run 1: How many negative reviews were there in August 2026?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2], "group_by": "none"}` → count 4

There were **4 negative reviews (1–2 stars) in August 2026**, out of 416 reviews that month.

- **Shipping and refunds:** Review 2308537 says TikTok won't provide a courier for pallet deliveries, and that delivered orders were refunded anyway.
- **Support:** Review 2308730 reports no customer support, and review 2338088 says support is only bots.
- **Payouts:** Review 2316315 says the app works well, but calls TikTok Shop's financial handling a scam.
- **Category approval:** Review 2338088 says a special category needed manual approval and nothing happened.

Monthly counts are on the Trends page.

## D32 run 2: How many negative reviews were there in August 2026?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2], "group_by": "none"}` → count 4

There were 4 negative reviews (1–2 stars) in August 2026, out of 416 reviews in total that month (about 1.0%).

- 1-star: 2308537, 2308730, 2316315, 2338088
- 2-star: none in this month's negative set, except 2306160 is 3-star and not counted

You can see monthly counts on the Trends page.

## D32 run 3: How many negative reviews were there in August 2026?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2], "group_by": "none"}` → count 4

There were 4 negative reviews (1–2 stars) in August 2026, out of 416 reviews in total that month (about 1.0%).

- The 4 reviews are 2308537, 2308730, 2316315 and 2338088 in the review list. The 3 reviews from August with 1-star ratings are 2308537, 2308730, and 2316315, and one 2-star review is 2306160... wait, I need to correct that: 2306160 is 3 stars, so it does not count. The fourth negative review is 2338088, which is 1 star.

Corrected list of August 2026 negative reviews, all 1 star:
- 2308537 (United Kingdom): pallet orders with no courier, and shipments not recognised, so customers got refunds [2308537]
- 2308730 (United States): no customer support [2308730]
- 2316315 (United States): financial practices of TikTok Shop [2316315]
- 2338088 (France): no real help, a special category stuck awaiting approval [2338088]

For more monthly counts, see the Trends page.

## D32 run 4: How many negative reviews were there in August 2026?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2], "group_by": "none"}` → count 4

There were 4 negative reviews (1–2 stars) in August 2026, out of 416 reviews in total that month (about 1.0%).

- Negative reviews are the 1–2 star reviews, so the count covers reviews with or without text.
- For monthly counts over time, see the Trends page.

## D33 run 1: How many reviews reported a problem with TikTok Ads in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "area": "TikTok Ads", "group_by": "none"}` → count 7

**7 reviews reported a problem with TikTok Ads from May to October 2026** (2026-05 to 2026-10), out of 75 problem reviews in those months.

Examples of ads-related reviews from this period:
- Ad targeting: Ukraine isn't available as a targeting region [2083229].
- Ad budget: a $30-a-day ad that can't be changed [2221126], and a $30 minimum ad buy [2262040].
- Ad performance: high customer acquisition cost [2230099].
- Pixel: an old Business Center pixel stopped connecting after an update [2281575].

These examples are ads-related reviews I read in this window. They may not all be among the 7 counted.

For monthly counts, see the Trends page.

## D33 run 2: How many reviews reported a problem with TikTok Ads in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "area": "TikTok Ads", "group_by": "none"}` → count 7

There were **7 problem reviews about TikTok Ads** from May to October 2026, out of 75 problem reviews in those six months.

- **Ad targeting:** Ukraine is not available as an ad targeting region [2083229].
- **Ad spend and minimums:** Merchants report a $30/day minimum with no way to change the ad [2221126], a $30 ad-buy limit they find unnecessary [2262040], and unclear ad costs [2196049].
- **Ad cost and charges:** One merchant calls customer acquisition cost extremely poor [2230099]. Another was charged for ads the app generated from their products without knowing it [2120097].
- **Pixel:** After a recent update, an older Pixel with almost a year of data stopped connecting to the app [2281575].

The reviews don't show why these problems happened. For monthly counts, see the Trends page.

## D33 run 3: How many reviews reported a problem with TikTok Ads in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "area": "TikTok Ads", "group_by": "none"}` → count 7

There were **7 problem reviews about TikTok Ads** from May to October 2026, which is **7 of 75 problem reviews (9.3%)** in those six months.

- **Budget and spend limits:** Merchants say the daily minimum is too high or that a $30 ad buy is required [2221126, 2262040, 2072085 is outside this window, so not listed].
- **Costs:** Merchants question the ad cost, saying customer acquisition cost is poor [2230099] and that they couldn't find the actual cost [2196049].
- **Targeting:** Ukraine is not available as an ad targeting region [2083229].
- **Pixel:** A pixel created in an older Business Center isn't connecting through the app after a recent update [2281575].
- **Unexpected ads:** A merchant was charged after TikTok generated ads from their products without their knowledge [2120097].

You can see monthly counts on the Trends page.

## D33 run 4: How many reviews reported a problem with TikTok Ads in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "area": "TikTok Ads", "group_by": "none"}` → count 7

Seven reviews reported a TikTok Ads problem in the last 6 complete months (May to October 2026), out of 75 problem reviews across all areas in that period.

- **Ad budget and cost:** Merchants said the $30-a-day ad had no adjustable options [2221126], the customer acquisition cost was very poor [2230099], and a $30 ad buy-in minimum seemed unnecessary [2262040]. One merchant also said they weren't told about cost before ads were charged [2120097].
- **Targeting and ad content:** Ukraine was not available as an ad targeting region [2083229]. One merchant said the music choice for a first campaign was very limited and the cost wasn't clear [2196049].
- **Pixel:** After a recent app update, a merchant's older Business Center Pixel stopped connecting through the app, and support said they couldn't act on it [2281575].

The reviews don't show why these problems happened. For monthly counts, see the Trends page.

## D34 run 1: Which problem was reported most often in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "group_by": "category"}` → count 75

Account connection and login and product sync and mapping tied for the most-reported problem in May–October 2026, with 15 problem reviews each, out of 75 problem reviews in those months.

- **Account connection and login (15):** Merchants report they can't connect, log in, or disconnect the app. Examples: [2224204, 2226869, 2264906, 2307406, 2323082].
- **Product sync and mapping (15):** Merchants report sync errors, images not updating, and products that can't be unmapped. Examples: [2290866, 2250471, 2243676, 2362561, 2389061].

These counts are for reviews tagged with each category, and one review can carry more than one tag. The reviews don't show why these problems happen, so I can't say whether the app, TikTok, or Shopify is responsible.

For monthly counts, see the Trends page.

## D34 run 2: Which problem was reported most often in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "group_by": "category"}` → count 75

Two problems tied for the most reports from May to October 2026: account connection and login, and product sync and mapping. Each appears in 15 of 75 problem reviews (20%).

- **Account connection and login:** 15 of 75 problem reviews (20%). Merchants describe errors connecting to Shopify, such as a "connected to another store" message they say doesn't apply [2226869], and being unable to disconnect [2264906]. One reports an "unsupported" TikTok version blocking the connection [2147759].
- **Product sync and mapping:** 15 of 75 problem reviews (20%). Merchants report sync errors [2290866, 2276915], the whole inventory syncing with no way to choose items [2290585], and duplicates after linking [2389061].

The reviews don't show which system fails in these cases. For example, review 2226869 could reflect a rule in the app or in TikTok, and the reviews don't say which.

For monthly counts, see the Trends page.

## D34 run 3: Which problem was reported most often in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "group_by": "category"}` → count 75

The most-reported problems in May to October 2026 were account connection and login, and product sync and mapping, tied at 15 problem reviews each (20% of the 75 problem reviews in those months).

- **Account connection and login (A1), 15 of 75 (20%):** Merchants describe connection failures and verification loops, such as "wont connect, wont log in, wont verify" [2224204], and an error that says the TikTok account is linked elsewhere even when it isn't [2226869]. Others report they could not disconnect the app [2264906] or that connecting failed [2307406, 2323082].
- **Product sync and mapping (S4), 15 of 75 (20%):** Merchants report products not syncing, such as "no syncing" [2243676], and sync errors [2290866]. Others describe having to map or relink items by hand [2362561, 2389061].

The reviews don't show which system or step fails. For example, "verification" in 2172203 and 2224204 could refer to TikTok Shop verification or to advertiser verification in Business Center, so the reviews can't tell which one is failing.

You can see monthly counts on the Trends page.

## D34 run 4: Which problem was reported most often in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "group_by": "category"}` → count 75

The most-reported problem categories in the last 6 complete months (May to October 2026) were a tie: **Account connection and login** and **Product sync and mapping**, with 15 problem reviews each, out of 75 problem reviews in total. The tool counts a review in every category it fits, so these figures can overlap.

- **Account connection and login (15):** Merchants report errors connecting or disconnecting the store, such as a "connected to another store" error [2226869, 2264906] and connection problems [2307406, 2323082].
- **Product sync and mapping (15):** Merchants describe a limit on how many products can sync [2236817], syncing the whole inventory with no way to choose items [2290585], and manual SKU linking that is slow or hard to undo [2327003, 2362561, 2389061].

For monthly counts, see the Trends page.
