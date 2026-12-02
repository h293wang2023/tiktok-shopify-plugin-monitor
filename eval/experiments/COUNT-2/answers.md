# Count round ask-v4.1 (tool v2): all 20 answers

Haiku, prompt ask-v4.1 + brief + count_reviews tool v2, Dec 1, 2026. Each answer shows the tool conditions the model chose. Code checks in checks.md.

## D20 run 1: How many 1-star reviews reported a problem in the last 12 months?

Tool calls: `{"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "stars": [1], "group_by": "none"}` → count 79

**79 one-star reviews reported a problem from November 2025 to October 2026 (the last 12 complete months).**

- That is 56.0% (79 of 141) of reviews reporting a problem, and 1.3% (79 of 5,995) of all reviews.
- Examples from the counted set:
  - Account deactivation and frozen funds, with no human support: [2090236]
  - Product sync limited to 100 items during a probation period: [2028479]
  - Reviews of support that never resolved the issue: [2152947, 2219697]

For monthly counts, see the Trends page.

## D20 run 2: How many 1-star reviews reported a problem in the last 12 months?

Tool calls: `{"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "stars": [1], "group_by": "none"}` → count 79

**79 one-star reviews (1 star) reported a problem from November 2025 to October 2026.** That is 56.0% of the 141 reviews reporting a problem in those months, and 1.3% of all 5,995 reviews in the period.

Merchants described problems such as:
- **Verification and documents:** one said the upload would not accept their IRS EIN file in any format [1946793].
- **Product sync limits:** a new store was limited to 100 synced items during probation [2028479].
- **Account deactivation:** a UK merchant said an account was deactivated with no explanation, and the appeal was rejected with a blank reason [2090236].

The reviews don't show whether these problems come from the app, Seller Center, or TikTok's own rules.

For monthly counts, see the Trends page.

## D20 run 3: How many 1-star reviews reported a problem in the last 12 months?

Tool calls: `{"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "stars": [1], "group_by": "none"}` → count 79

**79 one-star reviews reported a problem in the last 12 months (November 2025 to October 2026)**, which is 56.0% of the 141 reviews reporting a problem (79 of 141). They are also 1.3% of all reviews (79 of 5,995).

Examples from these reviews:
- **Product sync:** Product sync failures recur, such as one merchant who says the app "consistently does not sync with Shopify" [2047003].
- **Identity and business verification:** Merchants describe repeated verification loops, such as one who says the process "sends me back to the beginning" [2165086].
- **Support:** Merchants report slow or unhelpful support, such as one who says the agent "copied and pasted a response from ChatGPT" [2123094].

These reviews show what merchants experienced. They don't show which system or step failed.

You can see monthly counts on the Trends page.

## D20 run 4: How many 1-star reviews reported a problem in the last 12 months?

Tool calls: `{"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "stars": [1], "group_by": "none"}` → count 79

**79 one-star reviews (1 star) reported a problem from November 2025 to October 2026.** That is 56.0% of the 141 reviews reporting a problem in those months.

- Example, a review about account verification: 2165086 [Italy, 1 star]
- Example, a review about product sync: 2116517 [United States, 1 star]
- Example, a review about support: 2123094 [United States, 1 star]
- Across all 5,995 reviews in the period, these 79 are 1.3%.

For monthly counts, see the Trends page.

## D31 run 1: In the last three months, what share of reviews were about TikTok Shop verification?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "categories": ["S1"], "group_by": "none"}` → count 3; `{"from_month": "2026-08", "to_month": "2026-10", "measure": "all_reviews", "group_by": "none"}` → count 955

**3 of 955 reviews (0.3%) in August to October 2026 were about TikTok Shop verification.** That share is of all reviews in those three months. Among the 26 reviews reporting a problem, the same 3 are 11.5%.

- Merchants describe documentation requests and an AI-driven decision that denied a shop [2386098]. Another says verification documents of address and tax status must be uploaded [2377290].
- A review about restricted products says TikTok Shop is requesting a lot of documentation [2330417].

For monthly counts, see the Trends page.

## D31 run 2: In the last three months, what share of reviews were about TikTok Shop verification?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "categories": ["S1"], "group_by": "none"}` → count 3; `{"from_month": "2026-08", "to_month": "2026-10", "measure": "all_reviews", "group_by": "none"}` → count 955

Over the last three months (August to October 2026), 3 of 955 reviews (0.3%) were about TikTok Shop seller verification or approval.

- Those 3 reviews are 2330417, 2377290 and 2386098. Merchants describe documentation requests for restricted products [2330417], verification documents for address and tax status [2377290], and an AI-processed application that was denied with no way to override it [2386098].
- As a share of the 26 reviews reporting a problem in the same months, these 3 are 11.5%.
- The reviews don't show whether the denial came from TikTok's rules or from how the documents were processed.

For monthly counts, see the Trends page.

## D31 run 3: In the last three months, what share of reviews were about TikTok Shop verification?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-10", "measure": "all_reviews", "group_by": "none"}` → count 955; `{"from_month": "2026-08", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "categories": ["S1"], "group_by": "none"}` → count 3

Between August and October 2026, 3 of 955 reviews (0.3%) were about TikTok Shop verification.

- Those 3 reviews are the only ones the dashboard counted under seller verification and approval. Of the 26 reviews reporting a problem in these months, that is 11.5% (3 of 26).
- Merchants describe a shop-side approval that required documents, such as a store that was denied after AI review of its documents [2386098], a seller asked to upload address and tax-status documents [2377290], and a restricted product category that required a lot of documentation [2330417].
- The reviews don't show whether these cases were handled by TikTok Shop verification or by another check, so this count reflects only what merchants wrote.

For monthly counts, see the Trends page.

## D31 run 4: In the last three months, what share of reviews were about TikTok Shop verification?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-10", "measure": "all_reviews", "group_by": "none"}` → count 955; `{"from_month": "2026-08", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "categories": ["S1"], "group_by": "none"}` → count 3

Reviews about TikTok Shop seller verification were 3 of 955 reviews (0.3%) from August to October 2026.

- The tool's counted reviews are 2330417, 2377290 and 2386098. Two describe verification documents or an AI-driven denial of a shop setup ([2377290], [2386098]). The third, [2330417], is mainly about documentation requests for restricted products.
- Within the 26 reviews reporting a problem in those months, the same 3 reviews are 11.5%.
- For monthly counts, see the Trends page.

## D32 run 1: How many negative reviews were there in August 2026?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2], "group_by": "none"}` → count 4

There were 4 negative reviews (1–2 stars) in August 2026, which is 1.0% of all reviews that month (4 of 416).

- Negative reviews include all reviews rated 1 or 2 stars, whether or not they have text.
- For the month-by-month view, see the Trends page.

## D32 run 2: How many negative reviews were there in August 2026?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2], "group_by": "none"}` → count 4

There were 4 negative reviews (1–2 stars) in August 2026, which is 1.0% of all reviews that month (4 of 416).

For monthly counts over time, see the Trends page.

## D32 run 3: How many negative reviews were there in August 2026?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2], "group_by": "none"}` → count 4

There were 4 negative reviews (1–2 stars) in August 2026, which is 1.0% of all reviews that month (4 of 416).

- The Trends page shows monthly counts if you want to compare August with other months.

## D32 run 4: How many negative reviews were there in August 2026?

Tool calls: `{"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2], "group_by": "none"}` → count 4

There were 4 negative reviews (1–2 stars) in August 2026, which is 1.0% of all reviews that month (4 of 416 reviews).

For monthly counts over time, see the Trends page.

## D33 run 1: How many reviews reported a problem with TikTok Ads in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "area": "TikTok Ads", "group_by": "none"}` → count 7

**7 reviews reporting a problem with TikTok Ads** came in May to October 2026 (the last 6 complete months). That is 0.3% of all reviews in those months (7 of 2624) and 9.3% of reviews reporting a problem (7 of 75).

The counted reviews describe:
- **Targeting:** Ukraine is not an available ad targeting region [2083229].
- **Budget and cost:** a $30 a day ad minimum with no way to change it [2221126]; a $30 ad buy limit [2262040]; a minimum daily budget that is too high [2072085, not in this period]; poor customer acquisition cost [2230099]; and no visible ad cost for a new small business [2196049].
- **Unexpected charges:** ads generated from products without the merchant knowing, followed by a charge [2120097].
- **Pixel:** after an update, an older Business Center Pixel stopped connecting through the app [2281575].

You can see monthly counts on the Trends page.

## D33 run 2: How many reviews reported a problem with TikTok Ads in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "area": "TikTok Ads", "group_by": "none"}` → count 7

**7 reviews reporting a problem were about TikTok Ads from May to October 2026 (2026-05 to 2026-10).** That is 9.3% (7 of 75) of reviews reporting a problem in those months.

- **Targeting:** A merchant says Ukraine is not available as an ad targeting region [2083229].
- **Ad cost:** Merchants describe a $30-a-day ad requirement with no way to change it [2221126], and poor customer acquisition cost [2230099].
- **Pixel:** A merchant says an older Pixel no longer connects through the app after a recent update [2281575].
- **Ad creation:** Merchants mention being charged for a promotion they didn't realise they had started [2120097], and a small-budget ad limit [2262040].

The other 2 counted reviews are [2196049], about limited music choice and unclear costs for a first campaign. The reviews don't show whether these issues come from the app, TikTok Ads Manager, or Business Center.

For monthly counts, see the Trends page.

## D33 run 3: How many reviews reported a problem with TikTok Ads in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "area": "TikTok Ads", "group_by": "none"}` → count 7

**7 reviews reporting a problem with TikTok Ads were posted from May to October 2026**, which is 9.3% (7 of 75) of reviews reporting a problem in that period.

- Ad targeting: a merchant reports Ukraine is not available as an ad targeting region [2083229].
- Pixel: a merchant says their older Business Center pixel does not connect after an app update [2281575].
- Ad spend: a merchant says a $30-a-day ad has no option to change it [2221126], and another calls customer acquisition cost "extremely poor" [2230099].
- Other counted reviews: [2120097, 2196049, 2262040].

For monthly counts, see the Trends page.

## D33 run 4: How many reviews reported a problem with TikTok Ads in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "area": "TikTok Ads", "group_by": "none"}` → count 7

There were **7 reviews reporting a problem with TikTok Ads** from May to October 2026, which is **9.3% (7 of 75)** of reviews reporting a problem in those months.

- **Ad budget and minimums:** A merchant says the $30-a-day ad price has no option to change it [2221126], and another says the $30 ad buy-in limit is unnecessary [2262040].
- **Targeting:** Ukraine is not available as an ad targeting region [2083229].
- **Ad performance and cost:** One merchant says customer acquisition cost is extremely poor [2230099]. Another says sales were not sustained after a campaign started [2120097].
- **Pixel:** After an update, a merchant's older Business Center Pixel stopped connecting through the app, while a new Pixel did connect [2281575].
- **Cost visibility:** A new merchant could not find the actual cost of creating an ad [2196049].

For monthly counts, see the Trends page.

## D34 run 1: Which problem was reported most often in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category"}` → count 75

Account connection and login, and product sync and mapping, tied for the most reported problems from May to October 2026, with 15 reviews reporting a problem each (20.0% of the 75 reviews reporting a problem).

- **Account connection and login:** 15 of 75 reviews reporting a problem (20.0%). Merchants describe being unable to disconnect the app from a store [2264906] and getting a "connected to another Shopify store" error even when they say their account isn't linked to anything [2226869].
- **Product sync and mapping:** 15 of 75 reviews reporting a problem (20.0%). Merchants describe the app syncing their whole inventory with no way to choose items [2290585], and having no way to unmap an item that was mapped incorrectly [2362561].

The reviews don't show which system fails in these cases. In 2226869, the error could come from the app, Shopify or TikTok.

For monthly counts, see the Trends page.

## D34 run 2: Which problem was reported most often in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category"}` → count 75

The most-reported problem categories in May–October 2026 were a tie: **Account connection and login** and **Product sync and mapping**, each with 15 of 75 reviews reporting a problem (20.0%).

- **Account connection and login (15 of 75 reviews reporting a problem, 20.0%):** Merchants describe being unable to get verified, connect, or disconnect. Examples: [2216256, 2224204, 2264906].
- **Product sync and mapping (15 of 75 reviews reporting a problem, 20.0%):** Merchants describe sync failures and manual mapping. Examples: [2243676, 2273299, 2290585].

Reviews can fall into more than one category, so these counts overlap. The reviews don't show which system or step is behind these reports.

For monthly counts, see the Trends page.

## D34 run 3: Which problem was reported most often in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category"}` → count 75

Account connection and login, and product sync and mapping, tied for the most reported problem from May to October 2026, with 15 of 75 reviews reporting a problem each (20.0%).

- **Account connection and login:** Merchants describe being unable to connect, verify or disconnect. One got a "connected to another store" error although nothing was connected [2226869], and another could not disconnect the app [2264906].
- **Product sync and mapping:** Merchants report orders or products not syncing [2243676], images that stay outdated [2250471], and no way to unmap a mis-linked item [2362561].
- **Unclear source:** The reviews don't show which system failed. The "connected to another store" error [2226869] could involve the app, TikTok Shop or Shopify.

Monthly counts are on the Trends page.

## D34 run 4: Which problem was reported most often in the last 6 months?

Tool calls: `{"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category"}` → count 75

Two problems tied for the most reports from May to October 2026: account connection and login, and product sync and mapping. Each appears in 15 of the 75 reviews reporting a problem (20.0%). Those 75 are 2.9% of all 2,624 reviews in those months.

- **Account connection and login (15 reviews reporting a problem, 20.0%):** Merchants report connection errors and trouble disconnecting. One says the account is "connected to another Shopify store" though it isn't [2226869]; another can't disconnect the app [2264906]. The reviews don't show whether the failure is in the app, Shopify or TikTok.
- **Product sync and mapping (15 reviews reporting a problem, 20.0%):** Merchants report sync that only sometimes works [2273299] and heavy manual listing work [2348037]. One can't choose which items sync, so the whole inventory goes over [2290585].

For monthly counts, see the Trends page.
