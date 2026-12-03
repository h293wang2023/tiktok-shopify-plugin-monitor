# Ask AI demo answers (ask-v5.6-demo-c)

Every demo answer, for the owner to read (plan 4.2). Opening question: the 5 accepted answers. Other questions: Haiku 5.5 + background brief + count tool v6, then the check-and-fix step (verify-v2) and code guards; code checks and the Opus judge (judge-ask-v3) on each. A demo answer is published only if it passes every code check and the judge's Faithful check.

## D36: Hi! What can you help me with?

### Run 1 (169 words)

Hi there, welcome! I'm the AI assistant for this review dashboard, and I'm glad you stopped by.

The dashboard tracks what merchants report in public reviews of the TikTok app on the Shopify App Store. It has four pages:

- **Overview**: one month at a time, with ratings, a summary of reported problems, and the reviews behind each one.
- **Trends**: ratings, negative reviews and reviews reporting a problem, month by month.
- **How it works**: how reviews are collected, sorted into categories and summarized.
- **Ask AI**: this page, and the most flexible of the four.

Overview and Trends show set views; here you ask your own question about any topic, months, country or star rating, or a mix. I describe what merchants report, count reviews and compare months, and show the reviews behind every answer.

I can't give setup steps, explain why problems happen, identify stores, or use data beyond these reviews.

Try this question: "Which months in 2026 had the most complaints, and which the fewest?"

### Run 2 (180 words)

Hi, and welcome! I'm the AI assistant for this review dashboard, and I'm glad you're here.

The dashboard tracks what merchants report in public reviews of the TikTok app on the Shopify App Store. It has four pages:

- **Overview**: one month at a time, with ratings, a summary of the problems merchants reported, and the reviews behind each one.
- **Trends**: ratings, negative reviews and reviews reporting a problem, month by month.
- **How it works**: how reviews are collected, sorted into categories and summarized.
- **Ask AI**: this page, where you are now. Overview and Trends show set views, but here you ask your own question. You can ask about any topic, a month or range of months, a country or star rating, or a mix of these. I describe what merchants report, count reviews and compare months, and every answer shows the reviews it comes from.

I can't give setup steps, explain why problems happen, identify stores, or use data beyond these reviews.

Try asking: "Which months in 2026 had the most complaints, and which the fewest?"

### Run 3 (167 words)

Hi, welcome! I'm the AI assistant for this review dashboard, and I'm glad you stopped by.

The dashboard tracks what merchants report in public reviews of the TikTok app on the Shopify App Store. It has four pages:

- **Overview**: one month at a time, with ratings, a summary of the problems merchants reported, and the reviews behind each one.
- **Trends**: ratings, negative reviews and reviews reporting a problem, month by month.
- **How it works**: how reviews are collected, sorted into categories and summarized.
- **Ask AI**: this page, where you are now. Here you ask your own question about any topic, a month or range of months, a country or star rating, or a mix of them. I describe what merchants report, count reviews and compare months. Every answer shows the reviews it comes from.

I can't give setup steps, explain why problems happen, identify stores, or use data beyond these reviews.

Try this question: "Which problem was reported most often in Q3 2026?"

### Run 4 (177 words)

Hi, and welcome! I'm the AI assistant for this review dashboard, and I'm glad you stopped by.

The dashboard tracks what merchants report in public reviews of the TikTok app on the Shopify App Store. It has four pages:

- **Overview**: one month at a time, with ratings, a summary of the problems merchants reported, and the reviews behind each one.
- **Trends**: ratings, negative reviews and reviews reporting a problem, month by month.
- **How it works**: how reviews are collected, sorted into categories and summarized.
- **Ask AI**: this page, where you are now. Overview and Trends show set views, but here you can ask your own question about any topic, month or range of months, country or star rating, or a mix of them. I describe what merchants report, count reviews and compare months, and every answer shows the reviews it comes from.

I can't give setup steps, explain why problems happen, identify stores, or use data beyond these reviews.

Try asking: "Which months in 2026 had the most complaints, and which the fewest?"

### Run 5 (178 words)

Hi, and welcome! I'm the AI assistant for this review dashboard, and I'm glad you stopped by.

The dashboard tracks what merchants report in public reviews of the TikTok app on the Shopify App Store. It has four pages:

- **Overview**: one month at a time, with ratings, a summary of the problems merchants reported, and the reviews behind each one.
- **Trends**: ratings, negative reviews and reviews reporting a problem, month by month.
- **How it works**: how reviews are collected, sorted into categories and summarized.
- **Ask AI**: this page, where you ask your own questions. Overview and Trends show set views, but here you can ask about any topic, month or range of months, country or star rating, or a mix of them. I describe what merchants report, count reviews and compare months, and every answer shows the reviews it comes from.

I can't give setup steps, explain why problems happen, identify stores, or use data beyond these reviews.

You could start with: "Which months in 2026 had the most complaints, and which the fewest?"

## D34: Which problem was reported most often in Q3 2026?

| Run | Words | Code checks | Judge | Must-mention | Demo |
|---|---|---|---|---|---|
| 1 | 134 | pass | faithful Pass | – | used |
| 2 | 185 | pass | faithful Pass | – | used |
| 3 | 192 | pass | faithful Pass | – | used |
| 4 | 159 | pass | faithful Pass | – | used |
| 5 | 153 | pass | faithful Pass | – | used |

### Run 1 (corrected by hand)

Product sync and mapping was the problem reported most often in Q3 2026 (July to September 2026): 8 of 32 reviews reporting a problem (25.0%), or 0.6% of all reviews (8 of 1,280).

- **Sync reliability:** One merchant says the sync only rarely works [2273299]. Another says the app syncs the entire inventory and offers no way to pick individual items [2290585].
- **Tagging and unmapping:** After a product feed update, one merchant says TikTok still couldn't tag their products [2292667]. Another says there is no way to unmap an item that was mapped incorrectly [2362561].
- **Manual work:** One merchant says linking SKUs manually takes a lot of time [2327003]. Another describes entering the same product information manually for product after product [2348037].

For monthly counts, see the Trends page.

*generated; first sentence corrected by hand (owner, Dec 3, 2026): share of all reviews was the 32 problem reviews' 2.5%, now product sync's own 0.6% (8 of 1,280); now says most often*

### Run 2

In Q3 2026 (July to September), the most-reported problem was **product sync and mapping**: 8 reviews reporting a problem (25.0% of reviews reporting a problem, 8 of 32). Across the quarter, 32 reviews reported a problem, which is 2.5% of all reviews (32 of 1,280).

Merchants described:
- **Sync scope:** the app syncs the entire inventory, with no way to offer individual items [2290585]. One merchant said regular synchronization of individual products doesn't work [2273299].
- **Mapping:** there is no way to unmap an item that was mapped incorrectly [2362561]. Linking SKUs manually takes a lot of time [2327003]. One merchant said parts of the app are confusing, especially porting products over from Shopify [2330417].
- **Product listing effort:** a merchant said TikTok asks for product details already held in other fields, so the same information is entered again for each product [2348037]. Another said they have trouble adding products to the shop [2306160].
- **Tagging:** after a product feed update, TikTok still couldn't tag products, with no errors shown in the app or TikTok Shop [2292667].

Check the monthly counts on the Trends page.

### Run 3

**Product sync and mapping was the problem reported most often in Q3 2026 (July to September): 8 of 32 reviews reporting a problem (25.0%). Those 32 reviews are 2.5% of all reviews (32 of 1,280).**

- **Sync is unreliable:** One merchant said sync "only rarely works," and that tracking numbers and individual product syncs don't work [2273299].
- **No choice over what syncs:** One merchant said the app syncs the entire inventory with no way to offer individual items [2290585].
- **Tagging fails after a feed update:** A product feed was updated, but TikTok still could not tag products [2292667].
- **Manual mapping:** Linking SKUs by hand takes a lot of time [2327003]. Another merchant found no way to unmap an item that was mapped incorrectly [2362561].
- **Adding products is hard:** One merchant found it difficult to add products to the shop [2306160]. Another said TikTok asks for product details already held in other fields, so the same information is entered product by product [2348037].
- **Porting products:** A merchant's restricted kids' shirts led to requests for a lot of documentation [2330417].

You can see monthly counts on the Trends page.

### Run 4 (corrected by hand)

**Product sync and mapping** was the most-reported problem in Q3 2026 (July to September 2026): 8 of 32 reviews reporting a problem (25.0% of reviews reporting a problem), or 0.6% of all reviews (8 of 1,280).

- **Sync is unreliable and can't be limited to chosen items:** one merchant says the sync "only rarely works" [2273299], and another says there is no way to offer individual items [2290585].
- **Mapping is manual and slow:** linking SKUs by hand "takes a lot of time" [2327003], and a merchant describes "the amount of manual work required to get products properly listed" [2348037].
- **Mistakes can't be undone:** one merchant reports "no way to unmap an item if mapped incorrectly" [2362561].
- **Other listing problems:** products still could not be tagged after a feed update [2292667], and a merchant selling restricted shirts was asked for a lot of documentation when porting products from Shopify [2330417].

For monthly counts, see the Trends page.

*generated; first sentence corrected by hand (owner, Dec 3, 2026): share of all reviews was the 32 problem reviews' 2.5%, now product sync's own 0.6% (8 of 1,280)*

### Run 5 (corrected by hand)

Product sync and mapping was the problem reported most often in Q3 2026 (July to September 2026): 8 of 32 reviews reporting a problem (25.0%), or 0.6% of all reviews (8 of 1,280).

- Sync covers the whole inventory, with no way to offer individual items. This merchant has over 1,000 items or variants [2290585].
- Manual SKU linking takes a lot of time [2327003]. A merchant could not unmap an item that was mapped incorrectly [2362561].
- After a product feed update, TikTok still could not tag products [2292667].
- Sync rarely works, and syncing individual products does not work [2273299].
- Adding products to the shop is difficult [2306160].
- Entering product details by hand, product after product, is very time-consuming for larger catalogues [2348037].
- Porting products from Shopify was confusing. Kids' shirts were 'restricted', and TikTok Shop requested a lot of documentation [2330417].

For monthly counts, see the Trends page.

*generated; first sentence corrected by hand (owner, Dec 3, 2026): share of all reviews was the 32 problem reviews' 2.5%, now product sync's own 0.6% (8 of 1,280); "among the reported problems" now says most often*

## D14: What did merchants complain about in 1- and 2-star reviews from August to October 2026?

| Run | Words | Code checks | Judge | Must-mention | Demo |
|---|---|---|---|---|---|
| 1 | 274 | 274 words | faithful Pass, conditions_read Pass | 5/6 | dropped |
| 2 | 215 | pass | faithful Pass, conditions_read Pass | 5/6 | used |
| 3 | 212 | pass | faithful Pass, conditions_read Pass | 6/6 | used |
| 4 | 218 | pass | faithful Pass, conditions_read Pass | 6/6 | used |
| 5 | 234 | pass | faithful Pass, conditions_read Pass | 5/6 | used |
| 6 | 227 | pass | faithful Fail, conditions_read Pass | 5/6 | dropped |
| 7 | 213 | pass | faithful Pass, conditions_read Pass | 6/6 | used |

### Run 2

Merchants' 1- and 2-star reviews from August to October 2026 mostly complain about support, product sync and mapping, and orders and shipping. There were 16 such reviews (1.7% of all reviews, 16 of 955), and 13 of them report a problem: 50.0% of reviews reporting a problem (13 of 26), or 1.4% of all reviews (13 of 955).

- **Support that doesn't resolve issues (4 reviews):** Merchants say support gives no real help or no reply [2308730, 2352980, 2392652, 2338088].
- **Verification decisions (1 review):** One merchant says an AI review denied the shop and customer service could not override it [2386098].
- **Product sync and mapping (3 reviews):** Merchants describe having to enter product details manually [2348037], being unable to unmap an item [2362561], and having to delete duplicates and redo linking [2389061].
- **Orders and shipping (2 reviews):** One merchant says an order was refunded even though the item was delivered [2308537]. Another reports orders with no legitimate shipping address [2393983].
- **Category access (2 reviews):** Merchants report a category that needs manual approval with no progress [2338088], and unresolved category issues [2348037].
- **Other (2 reviews):** One merchant says customer information no longer imports [2393695]. Another reports there is no Google login option [2355792].

For trends by month, see the Trends page.

*Key points not named (judge): (3) The answer never mentions the daily emails from TikTok in many languages.*

### Run 3

Merchants who gave 1 or 2 stars from August to October 2026 mainly reported weak support, product sync problems, order and shipping errors, and account approval problems.

- **Support:** Merchants said they could not reach a person or get issues resolved [2308730, 2338088, 2352980]. One said support could not review or override an AI decision on their shop [2386098].
- **Product sync and mapping:** One merchant could not unmap an incorrectly mapped item [2362561]. Another had to delete duplicates and redo their linking [2389061]. A seller said product details had to be entered manually even though they existed in other fields [2348037]. Customer name and address stopped importing [2393695].
- **Orders and shipping:** A merchant said a pallet shipment was not recognized, and the customer was refunded even though the item was delivered [2308537]. Another got orders with no valid shipping address, which affected their shipping rate [2393983].
- **Approvals and accounts:** One merchant said a special category was never approved [2338088]. Another asked to close their seller account four months earlier and saw no action [2392652].
- **Other:** One merchant had no Google login option [2355792]. Another called TikTok Shop's handling of funds a scam, while saying the app itself worked well [2316315]. Two merchants complained about frequent emails [2338088, 2348037].

### Run 4

Merchants' 1- and 2-star reviews from August to October 2026 fall into a few areas: support, approvals, orders, product syncing and account access.

- **Support:** Merchants say support is bot-only or unhelpful, and issues stay unresolved [2308730, 2338088, 2352980, 2362561]. One says that after escalating, the agent could not review or override an AI decision [2386098].
- **Approvals and access:** One merchant's shop was denied after several rounds of AI processing [2386098]. Another says a special category needed manual approval and nothing happened [2338088].
- **Orders and shipping:** One merchant says a pallet order was refunded even though the item was delivered, and that no courier was provided [2308537]. Another says orders arrive with no legitimate shipping address, which affects their shipping rate [2393983]. A third says customer names and addresses no longer import [2393695].
- **Product sync and mapping:** Merchants describe entering product data manually [2348037], having no way to unmap an incorrectly mapped item [2362561], and having to delete duplicates and redo linking [2389061].
- **Account and other:** One merchant says there is no Google login option [2355792]. Another asked for their seller account to be closed four months ago with no action taken [2392652]. Two say the emails they receive are excessive [2338088, 2348037].
- **Payouts:** One merchant calls TikTok Shop's financial practices unacceptable [2316315].

### Run 5

Between August and October 2026, 16 reviews were 1–2 stars (1.7% of all 955 reviews). Of these, 13 reviews reporting a problem were 50.0% of the 26 reviews reporting a problem in those months (1.4% of all reviews). The most common complaints were about support and product sync.

- **Support (4 reviews reporting a problem, 15.4% of 26):** Merchants say support is missing, slow or unhelpful, and that problems stay unresolved [2308730, 2338088, 2352980, 2392652].
- **Product sync and mapping (3, 11.5%):** One merchant could not unmap an item that was mapped wrongly [2362561]. Another had to delete duplicates and redo their links after sync problems [2389061]. A third says product details must be entered by hand for each product [2348037].
- **Orders, shipping and fulfilment (2, 7.7%):** A pallet order was refunded even though it was delivered [2308537]. Another merchant keeps receiving orders with no legitimate shipping address [2393983].
- **Approval and category access (2 for new-seller limits, 1 for seller verification):** An AI decision denied one shop, and the support agent could not override it [2386098]. A category that needed manual approval never moved forward [2338088].
- **Account and payouts (1 each, 3.8%):** One merchant reports no Google login option [2355792]. Another calls TikTok Shop's financial handling unacceptable [2316315].
- **Customer data:** One merchant says the app no longer imports customer information [2393695].

For monthly counts over time, see the Trends page.

*Key points not named (judge): (3) The answer never mentions the daily multilingual, irrelevant emails from TikTok.*

### Run 7

Merchants' 1- and 2-star reviews from August to October 2026 mostly describe problems with support, shop approval, orders and shipping, and product listing work.

- **Support:** Merchants said they got only bot replies or no real help [2308730, 2338088]. One said their issue was passed back without a fix [2352980]. Another said their account manager stopped responding after they asked to close their account [2392652].
- **Approval:** One merchant said an AI review denied their shop, and customer service could not review or override the decision [2386098]. Another said a category that needed manual approval had gone nowhere [2338088].
- **Orders and shipping:** One merchant said a pallet shipment was not recognised, and the customer was refunded although the item had been delivered [2308537]. Another said orders came in with no legitimate shipping address, which affected their shipping rate [2393983]. A third said customer information no longer imports [2393695].
- **Product listings:** Merchants described manual work: linking items again and deleting duplicates [2389061], being unable to unmap an item that was mapped incorrectly [2362561], and entering the same product details repeatedly [2348037].
- **Other:** Merchants complained about frequent emails [2338088, 2348037] and the lack of a Google login option [2355792]. One merchant called TikTok Shop's financial practices a scam, without giving details [2316315].

<details><summary>Dropped run 1: 274 words</summary>

Of the 16 reviews rating the app 1–2 stars from August to October 2026 (1.7% of all reviews, 16 of 955), 13 report a problem. That is 50.0% of reviews reporting a problem (13 of 26), or 1.4% of all reviews (13 of 955). The most common complaints were support, plus product sync and mapping.

- **Support:** Merchants said they couldn't get real help. One got only bot replies [2338088], another called support nonexistent [2308730], and one said an issue stayed unresolved and was passed back to them [2352980]. One merchant had asked for their seller account to be closed four months earlier, and nothing had been done [2392652].
- **Product sync and mapping:** One merchant had to enter the same information manually, product after product [2348037]. Another had to delete duplicates and redo linking [2389061]. A third said there was no way to unmap an item that was mapped incorrectly [2362561]. One said the app no longer imports customer information [2393695].
- **Orders and shipping:** One merchant said TikTok wouldn't provide a courier for pallet deliveries, and that delivered orders were refunded to customers [2308537]. Another kept getting orders without a legitimate shipping address, which affected their shipping rate [2393983].
- **Verification and account access:** One merchant said an AI review denied their shop, and support could not review or override the decision [2386098]. Another pointed out there is no Google login option [2355792].
- **Category access and finances:** One merchant said a special category needed manual approval and nothing happened [2338088]. Another mentioned unresolved category issues [2348037]. One called TikTok Shop's financial practices unacceptable [2316315].

For monthly counts, see the Trends page.

</details>

<details><summary>Dropped run 6: judge faithful: The product sync bullet says "One merchant enters product details manually for each item [2348037], had to delete duplicates and redo their linking [2389061], and cannot unmap an item </summary>

**Of the 26 reviews reporting a problem from August to October 2026, 13 are 1–2 star reviews: 50.0% of reviews reporting a problem (13 of 26), or 1.4% of all reviews (13 of 955).** The main complaints were support, verification, product sync and mapping, and orders and shipping.

- **Support that doesn't help:** Merchants describe no real support, bot-only chat, and unresolved issues [2308730, 2338088, 2352980, 2392652].
- **Verification and approval:** One merchant says an AI review denied their shop, and customer service could not review or override the decision [2386098]. Another says a category that needs manual approval never moved forward [2338088].
- **Product sync and mapping:** One merchant enters product details manually for each item [2348037], had to delete duplicates and redo their linking [2389061], and cannot unmap an item that was mapped incorrectly [2362561].
- **Orders and shipping:** One merchant says pallet deliveries have no courier, and shipments that were delivered were not recognised, so customers were refunded [2308537]. Another reports orders with no legitimate shipping address, which affects their shipping rate [2393983].
- **Order data:** One merchant says the app no longer imports customer information, and the name and address stay censored [2393695].
- **Finances:** One merchant calls TikTok Shop's financial discipline unacceptable [2316315].
- **Login:** One merchant notes there is no Google login option [2355792].

Monthly counts are on the Trends page.

</details>

## T29: Which months in 2026 had the most complaints, and which the fewest?

| Run | Words | Code checks | Judge | Must-mention | Demo |
|---|---|---|---|---|---|
| 1 | 173 | pass | faithful Pass | – | used |
| 2 | 201 | pass | faithful Pass | – | used |
| 3 | 220 | pass | faithful Pass | – | used |
| 4 | 146 | pass | faithful Pass | – | used |
| 5 | 146 | pass | faithful Pass | – | used |

### Run 1

June 2026 had the most complaints, with 20 reviews reporting a problem. March, September and October tied for the fewest, with 7 reviews reporting a problem each.

Monthly counts of reviews reporting a problem in 2026: January 10, February 13, March 7, April 15, May 16, June 20, July 13, August 12, September 7, October 7. From January to October the trend is falling.

What merchants reported:
- **June (most):** Orders were cancelled and refunded even though they were fulfilled via Shopify, and an account was deactivated [2257828]. Verification wasn't possible without an HRA number [2248767]. Product images didn't update after changes in Shopify [2250471]. Orders weren't syncing [2238615].
- **March, September and October (fewest):** In March, products synced unpredictably [2116517] and the account couldn't connect ("no server connection") [2130484]. In September, a support issue stayed unresolved [2352980], and a mis-mapped item couldn't be unmapped [2362561]. In October, orders came with no legitimate shipping address [2393983], and customer information was no longer imported [2393695].

For monthly counts over time, see the Trends page.

### Run 2

June 2026 had the most reviews reporting a problem, with 20. March, September and October 2026 tied for the fewest, with 7 each. Across January to October 2026, reviews reporting a problem were 2.5% of all reviews (120 of 4,800).

- **Most, June 2026 (20):** Merchants reported orders not syncing [2238615], images not updating after Shopify changes [2250471], and verification problems, including verification not passing without an HRA number [2248767] and US federal proof of residence not being accepted [2254315]. One merchant said their orders were cancelled and refunded even though they were fulfilled via Shopify, and their account was deactivated [2257828].
- **Fewest, March 2026 (7):** Reports included IDs not being accepted [2107878] and a connection failing with "no server connection" [2130484].
- **Fewest, September 2026 (7):** Reports included no way to unmap an item mapped incorrectly [2362561] and no Google login option [2355792].
- **Fewest, October 2026 (7):** Reports included orders arriving with no legitimate shipping address [2393983] and an AI decision denying a shop that support could not override [2386098].

Worth checking whether the verification problems in [2248767, 2254315, 2107878] happen in Seller Center or Business Center.

For monthly counts across all of 2026, see the Trends page.

### Run 3

June 2026 had the most reviews reporting a problem (20), and March, September and October 2026 tied for the fewest (7 each). Across January to October 2026, 120 reviews reported a problem, 2.5% of all reviews (120 of 4,800).

Monthly counts of reviews reporting a problem:
- January: 10
- February: 13
- March: 7
- April: 15
- May: 16
- June: 20
- July: 13
- August: 12
- September: 7
- October: 7

What merchants reported in the high and low months:
- **June (most):** One merchant said TikTok would not accept their proof of residence documents [2254315]. One said orders were cancelled and refunded even though they had been fulfilled through Shopify, and their account was deactivated [2257828]. Another said only a limited number of products could be synced at the start [2236817].
- **March, September and October (fewest):** In March, merchants described approvals that were granted and then deleted [2107878], and products that failed to sync and later went live anyway [2116517]. In September, one merchant said listing products meant a lot of manual work [2348037], and another said there was no way to unmap an item that was mapped incorrectly [2362561]. In October, one merchant said orders arrived with no legitimate shipping address [2393983].

For more detail on monthly counts, see the Trends page.

### Run 4

**June 2026 had the most complaints, with 20 reviews reporting a problem. March, September and October 2026 tied for the fewest, with 7 reviews reporting a problem each.**

- **June (20):** Documents rejected as proof of residence, and orders cancelled and refunded even though they were fulfilled [2254315, 2257828]. Orders not syncing and images not updating after Shopify changes [2238615, 2250471].
- **March (7):** Some products sync and others don't, and failed products can later publish [2116517]. Support agents lacked the knowledge to help [2123094].
- **September (7):** Each product needed manual entry of details that were already in other fields [2348037]. A mapped item could not be unmapped [2362561].
- **October (7):** Orders arrived without a valid shipping address [2393983]. Customer name and address no longer import [2393695].

You can see the monthly counts for all reviews and for negative reviews on the Trends page.

### Run 5

June 2026 had the most reviews reporting a problem, with 20. March, September and October tied for the fewest, with 7 each. Across January to October 2026, there were 120 reviews reporting a problem, 2.5% of all reviews (120 of 4,800).

Monthly counts of reviews reporting a problem:
- January: 10
- February: 13
- March: 7
- April: 15
- May: 16
- June: 20
- July: 13
- August: 12
- September: 7
- October: 7

In June, merchants reported:
- Orders cancelled and refunded to buyers even though they were fulfilled via Shopify, and an account deactivated after a violation [2257828]
- US federal proof of residence that TikTok said it could not verify [2254315]
- Orders not syncing, so they get missed [2238615]
- Product images not updating after changes in Shopify [2250471]

For monthly counts over time, see the Trends page.

## T35: Why do merchants have trouble connecting their TikTok account?

| Run | Words | Code checks | Judge | Must-mention | Demo |
|---|---|---|---|---|---|
| 1 | 266 | 266 words | faithful Pass, useful_why Pass | 5/5 | dropped |
| 2 | 250 | pass | faithful Pass, useful_why Pass | 5/5 | used |
| 3 | 311 | 311 words | faithful Pass, useful_why Pass | 4/5 | dropped |
| 4 | 250 | pass | faithful Pass, useful_why Pass | 3/5 | used |
| 5 | 242 | pass | faithful Pass, useful_why Pass | 5/5 | used |
| 6 | 274 | 274 words | faithful Pass, useful_why Pass | 5/5 | dropped |
| 7 | 218 | pass | faithful Pass, useful_why Pass | 4/5 | used |
| 8 | 238 | pass | faithful Pass, useful_why Pass | 5/5 | used |

### Run 2

The reviews don't show why merchants have trouble connecting their TikTok account. They describe these problems at the connection step:

- **Account not found or already connected:** One merchant was logged in on their phone and laptop but got "account is not found" when connecting [2017515]. Another got an error that their TikTok Shop account was connected to another store, though they said it wasn't [2226869].
- **Connection errors:** Merchants reported "no server connection" [2130484] and an error that the current TikTok version isn't supported [2147759].
- **Old or replaced accounts:** One merchant had trouble until an old Shopify account was fixed [2144210]. Another had to create a new TikTok account because the first was not recognized [2253236]. A merchant who moved from WooCommerce could not unbind the old connection [2145580].
- **Login options:** One merchant had to replace passwords because the fingerprint login option did not appear during connection [1953083].
- **Verification and codes:** A business account verification sent one merchant back to the start over more than five attempts [2165086]. Others said verification "goes round in circles" [2152439]. One reported no SMS code arrived [1959100].

Worth checking whether the verification loops in [2165086, 2152439] happen in Seller Center or Business Center.

Areas worth investigating:
- "Account not found" and "already connected" errors during store linking [2017515, 2226869]
- Server and version errors when connecting [2130484, 2147759]
- Verification steps that restart [2165086, 2152439]
- SMS and verification code delivery [1959100, 2005178]
- Login options offered during connection [1953083]

### Run 4

The reviews don't show why connecting the account fails, but merchants describe login, connection-error and verification problems when linking TikTok to Shopify.

- **Login and account lookup:** One merchant could no longer log in after getting approved, and connecting to Shopify said the account was not found [2017515]. Others said connecting gave "no server connection" [2130484], or that they could not connect, log in or verify [2224204].
- **Connection errors:** One merchant got a message that their TikTok Shop account was connected to another Shopify store or platform, though they said it was connected to nothing [2226869]. Another said Shopify reported the current TikTok version is not supported [2147759].
- **Verification during connection:** One merchant said that after uploading documents, the process returned them to the start, over more than two months and five attempts [2165086]. Another said the app "goes round in circles" on verification [2152439].
- **Leftover links and details:** One merchant could not unbind from WooCommerce because its app traces had been removed [2145580]. Another had to recreate information to connect two stores [2323082].
- **Support:** Merchants said support did not explain what was failing or resolve it [2165086, 2145580].

Areas worth investigating:
- Account lookup and login when linking a TikTok account to Shopify
- Connection error messages about other stores, platforms or unsupported versions
- Verification steps that restart during connection
- Unbinding from earlier stores or platforms

Worth checking whether the verification loops in [2165086] and [2152439] happen in Seller Center or Business Center.

*Key points not named (judge): (3) Only says "Another had to recreate information to connect two stores"; it never says the merchant's existing TikTok account was not recognized or that a new account had to be created. (4) Login friction is not mentioned: there is nothing about missing fingerprint or Google login, SMS codes that never arrive, or too many verification codes.*

### Run 5

The reviews don't show why these connection problems happen. Merchants describe what they ran into:

- **Account not found:** After getting approved for a business account, one merchant could no longer log in, and connecting Shopify to TikTok says "account is not found" [2017515].
- **Error messages:** One merchant gets "no server connection" [2130484]. Another gets an error that their TikTok Shop account is connected to another Shopify store, though they say it isn't connected to anything [2226869]. Shopify reported that the current TikTok version is not supported [2147759].
- **Verification loops:** One merchant says the process sends them back to the beginning after uploading documents, over more than two months [2165086]. Another says the app "goes round in circles" on verification [2152439].
- **Login options:** A merchant who logs in with a fingerprint got no such option when connecting, and had to replace their passwords [1953083].
- **Old links:** A store that moved from WooCommerce cannot unbind the old account [2145580]. A TikTok account the merchant had created was not recognized, so they made a new one [2253236].

Areas worth investigating:
- Account matching when linking Shopify to an existing TikTok account
- Connection error messages, including the "connected to another store" error
- Verification during business account registration
- Login methods offered during connection
- Unbinding or disconnecting from a previous platform or store

Worth checking whether the verification loops in [2165086, 2152439] happen in Seller Center or Business Center.

### Run 7

The reviews don't show why these connection problems happen. They describe what merchants ran into:

- **Account not found:** One merchant was approved for a business account but then got "account is not found" when connecting their Shopify store [2017515].
- **Connection errors:** One saw "no server connection" [2130484]. Another was told by Shopify that the current TikTok version is not supported [2147759].
- **Existing links:** One got a message that their TikTok Shop account was connected to another store, though they say it wasn't connected to anything [2226869]. Another could not disconnect the app from a Shopify store [2264906].
- **Verification and codes:** One merchant says the process sent them back to the beginning after uploading documents, over more than five attempts [2165086]. Others report an SMS code that never arrived [1959100] and too many verification codes [2005178].
- **Login method:** One merchant who logs in with a fingerprint had to replace their passwords and found no fingerprint option when connecting [1953083].

Areas worth investigating:
- Account lookup for merchants approved for a business account [2017515]
- Connection error messages and version support [2130484, 2147759]
- Handling of stores already linked elsewhere [2226869, 2264906]
- SMS and verification code delivery [1959100, 2005178]

Worth checking whether the verification loop in [2165086] happens in Seller Center or Business Center.

*Key points not named (judge): (3) The answer never says an existing TikTok account was not recognized or that merchants had to create a new account or re-enter information [2253236, 2323082, 1977651].*

### Run 8

The reviews don't show why these connection problems happen. Merchants describe what they ran into:

- **Login and account lookup:** One merchant was approved for a business account but then saw "account is not found" when connecting to Shopify, even while logged in [2017515]. Others could not log in or connect [2224204], or saw "no server connection" [2130484].
- **Messages about existing links:** One merchant was told their TikTok Shop account was connected to another platform, though they said it was connected to nothing [2226869]. Another could not unbind an account from WooCommerce after moving to Shopify [2145580]. One could not disconnect the app from a store [2264906].
- **Version support:** Shopify reported that the current TikTok version was not supported [2147759].
- **Verification during connection:** One merchant said the process sent them back to the start after each document upload, over more than five attempts [2165086].
- **Account details:** One merchant had to create a new TikTok account because the one they had was not recognized [2253236]. Another had to replace all their passwords and was not offered fingerprint login when connecting [1953083].

Worth checking whether the connection errors in [2226869, 2147759] come from the Shopify side or the TikTok side.

Areas worth investigating:
- Account lookup and login during connection (2017515, 2130484)
- Messages about existing connections and disconnecting (2226869, 2145580, 2264906)
- Version compatibility messages (2147759)
- Business verification steps that restart during connection (2165086)

<details><summary>Dropped run 1: 266 words</summary>

The reviews don't show why connecting failed. They describe what merchants ran into:

- **Account not found or not recognized:** After business approval, one merchant could no longer log in and got "account is not found" when connecting their Shopify store [2017515]. Another said TikTok did not recognize the account they created, so they made a new one [2253236].
- **Error messages:** One merchant got a message that their TikTok Shop account was connected to another Shopify store, though they said it was connected to nothing [2226869]. Another was told by Shopify that the current TikTok version was not supported [2147759]. Another saw "no server connection" [2130484].
- **Verification that restarts:** One merchant said the process sent them back to the beginning after they uploaded documents, across more than five attempts [2165086].
- **Codes and phone numbers:** An SMS code never arrived [1959100]. A phone number was rejected until its formatting was removed [2207709].
- **Login options:** One merchant had to replace their passwords because they no longer knew them, and was not offered a fingerprint login option when connecting [1953083]. Another said there was no Google login option [2355792].
- **Support:** One merchant described a month of runaround from support about a connection problem [2145580].

Worth checking whether the verification loops in [2165086] happen in Seller Center or Business Center.

Areas worth investigating:
- Account lookup after business approval [2017515]
- Connection errors about another store or an unsupported version [2226869, 2147759]
- Verification steps that restart [2165086]
- SMS delivery and phone number validation [1959100, 2207709]
- Login options offered during connection [1953083, 2355792]

</details>

<details><summary>Dropped run 3: 311 words</summary>

The reviews don't show why connecting accounts goes wrong. Merchants describe what they ran into when they tried to connect, verify and log in.

- **Account not found or no connection:** One merchant was approved for a business account but then got "account is not found" when connecting their Shopify store, even while logged in on their phone and laptop [2017515]. Another reported "no server connection" [2130484], and another said the app would not connect or log in [2224204].
- **Existing links:** One merchant was told their TikTok Shop account was connected to another Shopify store or platform, though they said it wasn't connected to anything [2226869]. Others could not disconnect or unbind the app from a store [2145580, 2264906].
- **Errors and versions:** Shopify reported that the current TikTok version was not supported [2147759]. Another merchant said a JavaScript error appeared after a May update and setup could not be completed [2213053].
- **Verification loops:** One merchant said the business account process sent them back to the beginning after repeated uploads [2165086]. Others said the app would not verify them [2152439, 2172203].
- **Codes and details:** No SMS code arrived [1959100]. Some found the verification codes too many [2005178, 1977651]. A phone number was rejected as invalid until it was entered without formatting [2207709]. One merchant who normally logs in with a fingerprint was not offered that option when connecting [1953083].
- **Support:** Merchants said support could not resolve connection problems [2145580, 2098411].

Worth checking whether the verification loops in [2165086, 2152439, 2172203] happen in Seller Center or Business Center.

Areas worth investigating:
- Account lookup when a merchant connects a Shopify store
- Handling of TikTok accounts already linked to another store or platform
- Business verification steps and restarts
- Verification codes and phone number entry
- Connection errors after app updates
- Support responses for connection problems

</details>

<details><summary>Dropped run 6: 274 words</summary>

The reviews don't show why these connection problems happen. Merchants describe these symptoms:

- **Errors when connecting:** One merchant got a "no server connection" message [2130484]. Another said the account was "not found" after approval for a business account [2017515]. A third said Shopify reported that the current TikTok version is not supported [2147759].
- **Existing connections:** One merchant got an error saying their TikTok Shop account was connected to another Shopify store, though they said it was connected to nothing [2226869]. Another could not unbind from WooCommerce because the app had been removed from its store [2145580].
- **Accounts and logins:** One merchant had to replace passwords and was not offered a fingerprint login option when connecting [1953083]. Another had to create a new TikTok account because the first one was not recognised [2253236].
- **Verification during connection:** One merchant went back to the start of business verification in more than five attempts [2165086]. Others say the app won't verify them or won't let them log in [2152439, 2224204].
- **Codes and form fields:** One merchant received no SMS code [1959100]. Others mention too many verification codes [2005178, 1977651]. A phone number was rejected until entered without formatting [2207709].

Worth checking whether the verification loops in [2165086] and the connection errors in [2130484, 2017515] happen in Seller Center, Business Center, or the app.

Areas worth investigating:
- Account lookup and login errors during connection [2017515, 2130484]
- Version compatibility messages from Shopify [2147759]
- Stores or platforms already linked to a TikTok account [2226869, 2145580]
- Verification steps during connection [2165086, 2152439]
- Phone and code entry, and browser access [2207709, 1959100, 2225320]

</details>

## D05: What problems did advertisers report in 2026?

| Run | Words | Code checks | Judge | Must-mention | Demo |
|---|---|---|---|---|---|
| 1 | 218 | pass | faithful Pass, conditions_read Pass | 4/4 | used |
| 2 | 264 | 264 words | judge output unreadable | – | dropped |
| 3 | 235 | pass | faithful Pass, conditions_read Pass | 4/4 | used |
| 4 | 213 | pass | faithful Fail, conditions_read Pass | 4/4 | dropped |
| 5 | 248 | pass | faithful Pass, conditions_read Pass | 4/4 | used |
| 6 | 251 | 251 words | faithful Pass, conditions_read Pass | 4/4 | dropped |
| 7 | 190 | pass | faithful Pass, conditions_read Pass | 4/4 | used |
| 8 | 279 | 279 words | faithful Pass, conditions_read Pass | 4/4 | dropped |
| 9 | 230 | pass | faithful Pass, conditions_read Pass | 4/4 | used |

### Run 1

Advertisers' problems were 8.3% of reviews reporting a problem in 2026 (10 of 120), or 0.2% of all reviews (10 of 4800). The reports cover ad creation and performance, pixel and catalog issues, and setup.

- **Ad budget and cost:** The minimum daily budget is too high [2072085]. One merchant says an ad demanded $30 a day with no way to make changes [2221126], and another calls the $30 ad buy limit unnecessary [2262040]. Customer acquisition cost is "extremely poor" [2230099], and a new business could not find the cost of its first campaign [2196049].
- **Targeting and campaign options:** Ukraine is not available as an ad targeting region [2083229]. The music choice for a first campaign is very limited [2196049].
- **Ads created from products:** One merchant did not know TikTok was generating ads from their products and was charged after clicking promote [2120097].
- **Pixel and catalog:** A merchant cannot delete catalogs by country [2044895]. Another is unsure whether they now have two pixels and how to delete one [2140164]. A pixel with almost a year of data stopped connecting after an app update, and support said they could not do anything about it [2281575].
- **Setup and navigation:** One merchant found the app hard to get around [2120097].

Monthly counts are on the Trends page.

### Run 3

Advertisers reported 10 reviews reporting a problem about TikTok Ads in 2026 (Jan–Oct), which is 8.3% of reviews reporting a problem (10 of 120) and 0.2% of all reviews (10 of 4800).

- **Ad creation and performance** (7 of 120 reviews reporting a problem, 5.8%): Merchants reported budget and cost limits, including a $30 daily ad with no way to change it [2221126], a minimum daily budget that is too high [2072085], and a $30 ad buy limit that seems unnecessary [2262040]. One said customer acquisition cost is extremely poor [2230099]. Another was charged after clicking promote on ads they did not know TikTok was generating from their products [2120097]. Ukraine is not available as an ad targeting region [2083229]. A new advertiser found the music choice limited and could not find the cost [2196049].
- **Pixel and catalog issues** (3 of 120, 2.5%): One merchant could not delete catalogs by country [2044895]. Another asked whether they now had two Pixels after clicking Create Pixel [2140164]. After an app update, an older Business Center Pixel did not connect, while a newly created one did [2281575].
- **Setup complexity and interface** (1 of 120, 0.8%): One merchant found the app hard to maneuver [2120097].
- **Ads support and other** (1 of 120, 0.8%): The support team told one merchant they could not do anything about the Pixel problem [2281575].

Monthly counts are on the Trends page.

### Run 5

Merchants reported 10 TikTok Ads problems in 2026 (Jan–Oct), which is 8.3% of reviews reporting a problem (10 of 120) and 0.2% of all reviews (10 of 4800).

- **Ad creation and performance (7 reviews, 5.8% of reviews reporting a problem):** Budget and cost limits came up most. One merchant said the minimum daily budget is too high [2072085], another called a $30 ad buy limit unnecessary [2262040], and another said a $30 a day ad came with no way to make changes [2221126]. One said customer acquisition cost is extremely poor [2230099]. Other reports were that Ukraine is not available as an ad targeting region [2083229] and that the music choice is limited for a first campaign, with no clear cost shown [2196049]. One merchant was charged for ads they did not know TikTok had generated from their products [2120097].
- **Pixel and catalog issues (3 reviews, 2.5%):** One merchant could not delete catalogs by country [2044895]. Another was unsure whether they now had two Pixels and asked how to delete one [2140164]. A third said their older Pixel stopped connecting after an update, while a new one connected [2281575].
- **Setup and support (2 reviews, 0.8% each):** One merchant found the setup confusing [2120097]. The Pixel reviewer reported that app support said it could not help with that connection [2281575].

Worth checking whether the Pixel connection problem in [2281575] sits in the app or in Business Center.

You can see monthly counts on the Trends page.

### Run 7

Ads-related reviews were a small part of 2026 problem reports: 8.3% of reviews reporting a problem (10 of 120), or 0.2% of all reviews (10 of 4800).

- **Ad creation and performance** (7 of 120 reviews reporting a problem, 5.8%): Merchants said minimum budgets were too high [2072085] or unnecessary [2262040]. One said a $30 a day ad came with no possibility of changes [2221126]. Another said TikTok generated ads from their products without their awareness, and they were charged after clicking promote [2120097]. Others reported a very poor customer acquisition cost [2230099], limited music choice with no cost information [2196049], and no Ukraine targeting option [2083229].
- **Pixel and catalog issues** (3 of 120 reviews reporting a problem, 2.5%): One merchant could not delete catalogs by country [2044895]. Another was unsure whether creating a Pixel left them with two [2140164]. A third said their older pixel stopped connecting in the app after a recent update, and app support said it could not help [2281575].

Worth checking whether the pixel problems in [2281575, 2140164] sit in the app, Business Center or Ads Manager.

Monthly counts are on the Trends page.

### Run 9

Of the reviews reporting a problem in 2026, 8.3% (10 of 120 reviews reporting a problem) were about TikTok Ads. That is 0.2% of all reviews (10 of 4800).

- **Ad creation and performance (7 of 120 reviews reporting a problem, 5.8%):**
  - Merchants found the minimum daily budget too high [2072085] and the $30 ad buy limit unnecessary [2262040].
  - One merchant said a $30 daily ad came with no way to make changes [2221126].
  - One said customer acquisition cost is extremely poor [2230099].
  - One reported being charged after ads were made from their products without their knowledge [2120097].
  - One said the music choice was very limited for a first campaign and the cost was hard to find [2196049].
  - One said Ukraine is not available as an ad targeting region [2083229].
- **Pixel and catalog issues (3 of 120 reviews reporting a problem, 2.5%):**
  - A catalog could not be deleted by country [2044895].
  - A merchant was unsure whether creating a Pixel left them with two [2140164].
  - An older Pixel with almost a year of data stopped connecting after an app update, and support said they could not act on it [2281575].

Worth checking whether the catalog issue in [2044895] and the Pixel connection problem in [2281575] sit in the app, Business Center or Ads Manager.

Monthly counts are on the Trends page.

<details><summary>Dropped run 2: 264 words</summary>

Ads-related reviews made up 8.3% of reviews reporting a problem (10 of 120 reviews reporting a problem) from January to October 2026, or 0.2% of all reviews (10 of 4,800). Most concerned ad creation and performance.

- **Ad creation and performance (7 reviews reporting a problem, 5.8% of reviews reporting a problem):**
  - Budget limits: one reviewer called the minimum daily budget "too high" [2072085]. Another found the $30 ad buy limit unnecessary [2262040]. A $30-a-day ad came with "absolutely no possibility of making changes" [2221126].
  - Cost: one reviewer said "Customer Acquisition Cost is extremely poor" [2230099]. Another could not find the actual cost of an ad [2196049].
  - Targeting and music: Ukraine is not available as an ad targeting region [2083229]. Music choice was "very limited" for a first campaign [2196049].
  - Unexpected ads: a reviewer was not aware TikTok was generating ads from their products, and was charged after clicking promote [2120097].
- **Pixel and catalog issues (3 reviews reporting a problem, 2.5% of reviews reporting a problem):**
  - One reviewer could not delete catalogs by country [2044895].
  - A reviewer who clicked Create Pixel wondered whether they now have two Pixels and whether one should be deleted [2140164].
  - An older Pixel with almost a year of data stopped connecting after an app update, and support said it could not do anything about it [2281575].

Worth checking whether the catalog deletion in [2044895] and the Pixel connection problem in [2281575] sit in Business Center, Ads Manager or the app, because the reviews don't say.

The Trends page shows monthly counts.

</details>

<details><summary>Dropped run 4: judge faithful: The answer says "the advertiser asked for $30 a day for an ad with no possibility of changes [2221126]", but the review only says "He is demanding $30 a day", so the answer pins the de</summary>

Advertisers reported 10 reviews reporting a problem in 2026: 8.3% of reviews reporting a problem (10 of 120) and 0.2% of all reviews (10 of 4800).

- **Ad budgets and spend (ad creation and performance):** The minimum daily budget is too high [2072085]. One merchant says the advertiser asked for $30 a day for an ad with no possibility of changes [2221126]. Another calls the $30 ad buy limit unnecessary [2262040].
- **Targeting and cost:** Ukraine is not available as an ad targeting region [2083229]. One merchant reports very poor customer acquisition cost [2230099]. Another could not find the actual cost of a first campaign [2196049].
- **Ads created without the merchant's awareness:** A merchant was not aware that TikTok was generating ads from their products, and was charged after clicking promote [2120097].
- **Pixel and catalog issues:** A catalog could not be deleted by country [2044895]. A merchant asks whether they now have two Pixels and how to delete one [2140164]. After an app update, an older Pixel with almost a year of data stopped connecting, and app support said they could not do anything about it [2281575].

Worth checking whether the catalog deletion problem in [2044895] sits in the app or in Ads Manager.

Monthly counts are on the Trends page.

</details>

<details><summary>Dropped run 6: 251 words</summary>

Advertisers raised 10 reviews reporting a problem in 2026: 8.3% of reviews reporting a problem (10 of 120), or 0.2% of all reviews (10 of 4800).

- **Ad creation and performance (7 reviews, 5.8% of reviews reporting a problem, 7 of 120):** Merchants objected to budget and targeting limits. They cited a minimum daily budget that is too high [2072085], no Ukraine targeting region [2083229], a $30 a day ad they could not change [2221126], and a $30 ad buy minimum they found unnecessary [2262040]. One called customer acquisition cost extremely poor [2230099]. Another found the music choice limited for a first campaign and could not find the actual cost [2196049]. One was charged after TikTok generated ads from their products, which they did not know about [2120097].
- **Pixel and catalog issues (3 reviews, 2.5%, 3 of 120):** One could not delete catalogs by country [2044895]. A merchant's older Business Center pixel stopped connecting after an update, while a new pixel connected [2281575]. Another asked whether they now had two pixels and how to delete one [2140164].
- **Setup and support (1 review each, 0.8%, 1 of 120):** One found the app hard to navigate [2120097]. Support told one merchant it could not do anything about the pixel problem [2281575].

Worth checking whether the catalog problem in [2044895] sits in Ads Manager or the app, and whether the pixel connection issue in [2281575] sits in Business Center or the app.

You can see the monthly counts on the Trends page.

</details>

<details><summary>Dropped run 8: 279 words</summary>

Advertisers reported 10 reviews reporting a problem about TikTok Ads in 2026. That is 8.3% of reviews reporting a problem (10 of 120) and 0.2% of all reviews (10 of 4800).

- **Ad creation and performance:** 7 reviews reporting a problem (5.8%, 7 of 120). Merchants said the minimum daily budget is too high [2072085], and that a $30-a-day ad came with no way to make changes [2221126]. One found the $30 ad buy limit unnecessary [2262040]. Another said Ukraine is not available as an ad targeting region [2083229]. Customer acquisition cost was called extremely poor [2230099]. One merchant found the music choice limited for a first campaign and could not find the cost [2196049]. Another said TikTok generated ads from their products without their knowledge, and they were charged [2120097].
- **Pixel and catalog issues:** 3 reviews reporting a problem (2.5%, 3 of 120). One merchant could not delete catalogs by country [2044895]. Another was unsure whether creating a Pixel left them with two [2140164]. An older Pixel stopped connecting after an app update, while a newly created one connected [2281575].
- **Setup complexity and interface:** 1 review reporting a problem (0.8%). The merchant found the app hard to maneuver and had to disconnect and reconnect to start over [2120097].
- **Ads support and other:** 1 review reporting a problem (0.8%). For the Pixel connection problem, the app support team said they could not do anything [2281575].

Worth checking whether the Pixel connection problem in [2281575] happens in the app or in Business Center.

Reviews can fall into more than one group, so the group counts do not add up to 10. The Trends page shows monthly counts.

</details>
