# ASK-V2: owner's three extra questions, A (no brief) vs B (brief)

Owner asked Nov 24, 2026. Prompt `ask-v2` (`system_A.txt`, `system_B.txt`), Haiku, 2 runs per arm, ~$0.04. Same 141 problem reviews as before; the model has no counting tool and the prompt has no trend rule, so Q10 and Q11 are judged by the model reading review months.

## Database facts for checking Q10 and Q11 (classifier labels, owner override applied)

Last three months = Aug, Sep, Oct 2026: 12, 7 and 7 problem reviews (the 9 months before: 7 to 20, average 12.8).

| Category | Nov–Jul (9 months) | Aug | Sep | Oct |
| --- | --- | --- | --- | --- |
| S4 Product sync and mapping | 16 (avg 1.8/month) | 3 | 2 | 3 |
| A1 Account connection and login | 30 (3.3) | 2 | 3 | 0 |
| S1 Seller verification | 26 (2.9) | 1 | 1 | 1 |
| S7 Shop support | 20 (2.2) | 1 | 1 | 2 |
| G1 Support, area unclear | 21 (2.3) | 1 | 2 | 0 |
| A3 Setup complexity | 19 (2.1) | 0 | 2 | 1 |
| S3 New-seller limits | 5 (0.6) | 2 | 1 | 0 |
| S5 Orders and shipping | 8 (0.9) | 1 | 0 | 2 |
| G3 Other general | 6 (0.7) | 2 | 1 | 1 |
| S6 Payouts and promotions | 4 (0.4) | 2 | 0 | 0 |
| S8 Other TikTok Shop | 7 (0.8) | 1 | 0 | 1 |
| S2 Policy enforcement | 9 (1.0) | 1 | 0 | 0 |
| A2 App errors | 16 (1.8) | 0 | 0 | 0 |
| M1, M2, M3 Marketing | 13 (1.4) | 0 | 0 | 0 |

- No category is new in Aug–Oct: every category with reviews then also had reviews earlier. "New" can only mean new specific problems inside a category, which needs reading, not counting.
- Nothing meets the owner's trend rule (larger month ≥ 3 and a difference ≥ 3). Problem reviews overall went down. S4 (3, 2, 3) is a little above its earlier average; marketing and A2 went to zero.

## Q10. In the last three months, which problems appeared that hadn't appeared before?

### A (no brief), run 1

Reviews from August to October 2026 describe several issues that earlier reviews don't mention, though I can't confirm that nothing similar happened before.

- **Customer data:** One merchant says the app no longer imports customer names and addresses, which now show as censored [2393695].
- **Shipping addresses:** Orders arrive with no legitimate shipping address, which affects shipping rates [2393983].
- **Pallet shipping:** A merchant says TikTok offers no courier for pallets, so shipments aren't recognized and customers are refunded even after delivery [2308537].
- **Duplicate listings:** After linking products, duplicates appeared and had to be deleted and relinked [2389061].
- **Unmapping:** A merchant can't unmap an item that was mapped incorrectly [2362561].
- **Listing cap:** A merchant reports a 20-item listing limit [2330462].
- **Restricted products:** Restricted kids' apparel required heavy documentation, which is hard for sellers using third-party fulfilment [2330417].
- **Interface and login:** Drawers appear behind modals and block settings [2349503], and there's no Google login option [2355792].
- **Confusion with other apps:** Merchants mix up the official app with similar third-party apps [2338999].

Support complaints, verification loops, and payout delays appear in earlier months too (for example [2019931, 2386098]).

### A (no brief), run 2

Several problems appear in the August to October 2026 reviews that earlier reviews don't describe, though sync, mapping, verification, and support complaints continued.

- **Customer data:** One merchant says the app no longer imports customer names and addresses, and another gets orders without a valid shipping address, which affects their shipping rates [2393695, 2393983].
- **Duplicate listings:** After linking items, a merchant had to delete duplicates and redo the linking, and says syncing had worked until that day [2389061].
- **Pallet shipping:** A merchant says TikTok offers no courier for pallet deliveries, and shipments that went out anyway were not recognized, so buyers were refunded even though items were delivered [2308537].
- **Restricted products:** Kids' shirts were flagged as restricted, requiring extensive documentation [2330417].
- **Quality profile and account closure:** A seller couldn't find a quality profile, and a closure request was reportedly unanswered for four months [2392652].
- **Other new issues:** Product details must be re-entered manually [2348037], a mis-mapped item can't be unmapped [2362561], a 20-item listing limit [2330462], and interface bugs such as drawers blocking settings and no Google login option [2349503, 2355792].

### B (brief), run 1

Reviews from August to October 2026 describe a few problems that earlier reviews don't, though the reviews don't show which system is responsible.

- **Missing customer details:** One merchant says the app no longer imports customer information, with names and addresses censored, and another says orders arrive with no usable shipping address [2393695, 2393983].
- **Delivered orders refunded:** A UK seller says pallet orders were refunded because the shipment wasn't recognized, even though the items were delivered [2308537].
- **Lower listing limit:** One seller says only 20 items can be listed [2330462]. Earlier reviews mention a 100-item limit [2028479].
- **Mapping and display:** A merchant can't unmap an incorrectly mapped item [2362561], another reports duplicates after relinking [2389061], and another says drawers appear behind modals [2349503].
- **Restricted products:** A seller says restricted items need extensive documentation [2330417].
- **Login:** One merchant reports no Google login option [2355792].
- **Account closure:** A seller says a request to close their account went unanswered for months [2392652].

Mapping, verification, and support complaints appear throughout the earlier reviews too, so I left them out.

### B (brief), run 2

Reviews from August to October 2026 describe several problems with no close match in the earlier reviews, mostly around order data, listings, and account settings.

- Imported orders missing customer name and address [2393695], and orders with no usable shipping address that affect shipping rates [2393983].
- Duplicate listings created when products were linked, which had to be deleted and relinked [2389061].
- A wrongly mapped item can't be unmapped [2362561].
- Category approval problems, and a seller who couldn't find a quality profile and whose account-closure request stayed open for months [2338088, 2348037, 2392652].
- No Google sign-in option [2355792].
- Settings drawers appearing behind pop-ups and blocking activation [2349503].
- Pallet orders with no courier option, where shipments weren't recognized and buyers were refunded despite delivery [2308537]. Refunds on delivered orders were reported earlier [2207000], so the new part is the courier gap.

Support complaints, verification loops, and product mapping complaints all appear before August, so they aren't new. This comparison covers only the reviews provided.

## Q11. In the last three months, which problems are increasing?

### A (no brief), run 1

The reviews don't clearly show any problem rising over August–October 2026. The recent reviews mostly repeat themes from earlier in the year, and the sample is small.

Themes that appear in the latest three months:

- **Product mapping and listing work:** several recent reviews describe manual mapping and listing as tedious or confusing [2327003, 2362561, 2389061, 2405694, 2348037]. Similar complaints appear earlier [2080454, 2219415].
- **Order data and shipping addresses:** orders missing customer details or a valid shipping address [2393695, 2393983], and a delivered order refunded after a shipping change [2308537].
- **Payout timing:** a seller reports funds on hold for about 30 days [2330462, 2316315].
- **Email volume:** complaints about frequent emails [2338088, 2348037], also raised in February [2073645].
- **Support access:** the most common complaint across all months, including in the latest period [2308730, 2352980, 2386098].

### A (no brief), run 2

In August to October 2026, the most visible recent problems are shipping and customer-data gaps, mapping and sync effort, and payout delays. The reviews are sparse, though, so they show new recent reports rather than a confirmed rise.

- **Shipping and customer data (new in this window):** Orders arrive with no legitimate shipping address [2393983], customer names and addresses are no longer imported [2393695], and pallet orders were refunded despite delivery [2308537].
- **Connection, sync, and mapping:** Shopify connection problems [2307406, 2323082] and slow manual SKU or warehouse mapping [2327003, 2389061, 2405694].
- **Payouts and listing limits:** A 30-day wait with orders on hold [2330462] and an inability to upload the full catalog [2388925].
- **Verification:** An AI decision denied a shop with no way to override it [2386098], and address and tax-status documents are required [2377290].
- **Support and email:** Support complaints appear throughout the year and continue [2352980, 2392652]. Email volume complaints appear in August and September [2338088, 2348037].

Verification and sync complaints were also common earlier in the year [2165086, 2116517], so they are ongoing rather than new. Shipping and customer-data gaps are the clearest new theme in this window.

### B (brief), run 1

The reviews point to order data problems and product mapping as the newer clusters, but a small sample can't confirm a rising trend.

- **Order data:** Merchants report orders with no usable shipping address and customer details that don't import [2393983, 2393695]. A merchant also reports refunds on orders that were shipped and delivered [2308537].
- **Product mapping and listing limits:** Merchants describe slow manual mapping, rework from duplicate links, and caps on how many items they can list [2306160, 2327003, 2389061, 2388925, 2330462].
- **Verification and account holds:** Merchants describe rejected documents and an AI decision that support could not override [2377290, 2386098, 2392652].
- **Support:** Complaints about unhelpful support appear in every recent month [2308730, 2338088, 2352980, 2362561]. This looks steady rather than newly rising, since similar complaints appear throughout the year.

The reviews don't show which step fails in the order cases. For example, the missing shipping address in [2393983] could come from the app's import or from data on TikTok's side.

### B (brief), run 2

Across August to October 2026, product mapping and missing order data look most likely to be rising, while support complaints remain the most common theme. The review set is small, so these are tentative trends.

- **Product mapping and SKU linking:** Merchants describe slow manual linking, no way to unmap an item, and rework after duplicates [2327003, 2362561, 2389061, 2405694]. Similar complaints appear earlier too [2080454, 2219415].
- **Missing order data:** Orders arriving without valid shipping addresses, and customer names and addresses no longer importing, are reported only in October [2393983, 2393695]. A missing billing address was reported in July [2273299].
- **Listing limits and category approvals:** Merchants report a 20-item cap and stalled category approvals [2330462, 2338088, 2392652].
- **Support and automated decisions:** Merchants describe bot-only help, unresolved cases, and AI decisions they cannot appeal [2308730, 2352980, 2386098]. These complaints appear in every period.

## Q12. How do I sync my catalog to TikTok Shop?

### A (no brief), run 1

I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't give setup steps.

For setup steps, see the Shopify Help Center page "TikTok channel: products" (https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/products).

Merchants' reviews describe these catalog sync problems:
- Products that keep needing re-mapping or fail to sync [2047003, 2116517]
- A 100-item cap during new-seller probation, with no way to choose which items sync [2028479, 2051727]
- Product images not updating after changes in Shopify [2250471]
- The whole inventory syncing with no option to pick individual items [2290585]

### A (no brief), run 2

I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't give setup steps.

For product syncing, see:
- Shopify Help Center: TikTok channel: products (https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/products)
- Shopify Help Center: Set up the TikTok channel (https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/setup)

Merchants in the reviews report these sync problems:
- Syncing is inconsistent, with some products syncing and others not [2116517, 2047003]
- New or trial-period sellers may be limited to about 100 items, and merchants say they can't choose which items sync [2028479, 2051727]
- One merchant says the whole inventory syncs with no option to offer individual items [2290585]
- Product images don't update after changes in Shopify [2250471]

### B (brief), run 1

I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't give setup steps.

For setup steps, see the Shopify Help Center page on TikTok channel products: https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/products

The reviews do describe catalog sync problems:

- Some merchants say products keep failing to sync and must be mapped again [2047003].
- New accounts on a probation period can only sync up to 100 items, and some merchants can't choose which items go first [2028479, 2051727].
- One merchant says the app syncs the entire inventory with no way to offer individual items [2290585].
- Another says updated product images don't replace the old ones on TikTok [2250471].

### B (brief), run 2

I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't give setup steps.

For setup steps, see the Shopify Help Center page [TikTok channel: products](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/products).

Merchants in the reviews describe several catalog sync problems:

- **Product limits:** New or probationary shops say only a set number of products can sync at first, and they can't choose which ones [2028479, 2051727, 2236817].
- **Whole-inventory sync:** One merchant says the app syncs the entire inventory with no option to offer individual items [2290585].
- **Repeated mapping:** Some say products fail to sync and they must map the same products again each day [2047003].
- **Image updates:** Changes made in Shopify, including images, don't carry over to TikTok [2250471].
- **Inconsistent results:** Some products sync while others don't, and failed products sometimes publish later with no clear reason [2116517].

The reviews don't show which step causes these problems.
