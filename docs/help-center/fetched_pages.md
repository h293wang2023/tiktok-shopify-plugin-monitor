# Help center pages fetched for Ask AI

Step 1.3 of `docs/ask-ai-plan.md`. The owner marked 27 of 51 candidates "Yes" in `help_center_candidates.xlsx` (Nov 19, 2026). `src/fetch_help_pages.py` opened each in a headless browser (Playwright + Chromium) on Nov 19, 2026 and stored the article text in the `help_pages` table of `data/reviews.db` (not in git: copies of third-party pages, for our own processing only).

**Result: 25 distinct pages, 274,653 characters (about 68,663 tokens).** Two sheet rows redirect to another chosen page and are stored as duplicates without text.

## Notes

- **Browser, not plain download.** A plain download missed text the pages build with JavaScript: the ads setup guide (#7) lost its "Path 1 / Path 2" steps (1,416 vs 7,921 characters) and the Seller University FAQ (#28) its answers (9,954 vs 23,305).
- **Duplicates:** #8 "TikTok App on Shopify FAQs" now redirects to #6 "About TikTok on Shopify" (the FAQ page no longer exists); #22 redirects to #7.
- **Seller University pages start with an "AI Summary"** written by TikTok's own AI, then the article. Kept as is; worth knowing when a passage is cited in internal logs.
- **Page furniture still in the text:** breadcrumbs, "Updated at", "Previous / Next" links. Removed when the pages are cut into passages (step 3.1).
- **Sizes vary a lot:** the two longest Seller University pages (#27 onboarding guide, #33 Shop Management tab) are about 45,000 characters each; #11 is 625. Passages will be cut by heading, so long pages give more passages rather than longer ones.

## Pages

| # | Source | Page title | Related categories | Characters | Note |
|---|---|---|---|---|---|
| 1 | Shopify Help Center | [TikTok Shop](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok) | A1 Account connection and login; A3 Setup complexity and interface | 911 |  |
| 2 | Shopify Help Center | [Setting up TikTok Shop](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/setup) | A1 Account connection and login; S1 Seller verification and approval | 4,173 |  |
| 3 | Shopify Help Center | [Manage product availability](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/products) | S4 Product sync and mapping | 1,767 |  |
| 4 | Shopify Help Center | [Managing TikTok Shop orders](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/orders) | S5 Orders, shipping and fulfilment | 2,250 |  |
| 5 | Shopify Help Center | [Getting paid for TikTok Shop orders](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/tiktok/payments) | S6 Payouts and seller-funded promotions | 2,392 |  |
| 6 | TikTok Ads Help Center | [About TikTok on Shopify](https://ads.tiktok.com/resources/help/article/tiktok-app-shopify?lang=en) | A1 Account connection and login; M1 Pixel and catalog issues | 1,340 |  |
| 7 | TikTok Ads Help Center | [How to set up TikTok Ads for your Shopify store](https://ads.tiktok.com/resources/help/article/how-to-set-up-tiktok-ads-for-your-shopify-store?lang=en&redirected=2) | A1 Account connection and login; M1 Pixel and catalog issues; M2 Ad creation and performance | 7,921 |  |
| 8 | TikTok Ads Help Center | [About TikTok on Shopify](https://ads.tiktok.com/resources/help/article/tiktok-app-shopify?redirected=2) | A1 Account connection and login | 0 | same page as #6 |
| 9 | TikTok Ads Help Center | [About Data Sharing on TikTok App on Shopify](https://ads.tiktok.com/resources/help/article/data-sharing-tiktok-app-shopify) | M1 Pixel and catalog issues; G3 Other general issue | 3,281 |  |
| 11 | TikTok Ads Help Center | [How To Disconnect Your Storefront](https://ads.tiktok.com/resources/help/article/how-to-disconnect-your-storefront?lang=en) | A1 Account connection and login | 625 |  |
| 21 | TikTok Ads Help Center | [How to troubleshoot login issues for TikTok for Business](https://ads.tiktok.com/resources/help/article/how-to-troubleshoot-login-issues-for-tiktok-for-business) | A1 Account connection and login | 3,606 |  |
| 22 | TikTok Ads Help Center | [How to set up TikTok Ads for your Shopify store](https://ads.tiktok.com/resources/help/article/how-to-set-up-tiktok-ads-for-your-shopify-store?lang=en&redirected=2) | M2 Ad creation and performance | 0 | same page as #7 |
| 24 | TikTok for Business guide | [How to set up your Shopify store on TikTok Shop](https://ads.tiktok.com/business/en/guides/tiktok-shop-shopify-setup-guide) | A1 Account connection and login; S1 Seller verification and approval | 20,290 |  |
| 25 | TikTok for Business guide | [Advertising your Shopify store on TikTok](https://ads.tiktok.com/business/en/guides/advertising-shopify-store-on-tiktok) | M1 Pixel and catalog issues; M2 Ad creation and performance | 26,600 |  |
| 27 | TikTok Shop Seller University | [TikTok for Shopify - Onboarding guide](https://seller-us.tiktok.com/university/essay?knowledge_id=6184952698373890&lang=en) | A1 Account connection and login; S1 Seller verification and approval | 44,707 |  |
| 28 | TikTok Shop Seller University | [TikTok for Shopify: Frequently Asked Questions (FAQs)](https://seller-us.tiktok.com/university/essay?knowledge_id=1411491407365934&lang=en) | A1 Account connection and login; S4 Product sync and mapping | 23,305 |  |
| 33 | TikTok Shop Seller University | [TikTok for Shopify: Shop Management Tab](https://seller-us.tiktok.com/university/essay?knowledge_id=3945538525972266&default_language=en) | S4 Product sync and mapping | 45,906 |  |
| 34 | TikTok Shop Seller University | [TikTok for Shopify: Product Attributes](https://seller-us.tiktok.com/university/essay?knowledge_id=6342841325733675&lang=en) | S4 Product sync and mapping | 3,550 |  |
| 35 | TikTok Shop Seller University | [TikTok for Shopify: Enhanced Sync for Product Detail Pages](https://seller-us.tiktok.com/university/essay?knowledge_id=4744470223963950) | S4 Product sync and mapping | 3,645 |  |
| 37 | TikTok Shop Seller University | [How to set up your TikTok Shop](https://seller-us.tiktok.com/university/essay?knowledge_id=5159959451715374) | S1 Seller verification and approval | 6,204 |  |
| 38 | TikTok Shop Seller University | [Your Guide to Category Qualification](https://seller-us.tiktok.com/university/essay?knowledge_id=1707918207813422&lang=en) | S3 New-seller limits and category access | 6,523 |  |
| 39 | TikTok Shop Seller University | [Product Listing: What You Need to Know](https://seller-us.tiktok.com/university/essay?knowledge_id=7073362639816491) | S2 Policy enforcement and suspensions | 21,206 |  |
| 40 | TikTok Shop Seller University | [Your Guide to Prohibited Products](https://seller-us.tiktok.com/university/essay?knowledge_id=3719218886117175&lang=en) | S2 Policy enforcement and suspensions | 7,017 |  |
| 41 | TikTok Shop Seller University | [Seller Enforcement Policy](https://seller-us.tiktok.com/university/essay?knowledge_id=2380042836166443) | S2 Policy enforcement and suspensions | 11,658 |  |
| 43 | TikTok Shop Seller University | [How to Update My Bank Account Information for Payouts](https://seller-us.tiktok.com/university/essay?knowledge_id=6837891779217153&default_language=en) | S6 Payouts and seller-funded promotions | 3,423 |  |
| 44 | TikTok Shop Seller University | [What is TikTok Shipping?](https://seller-us.tiktok.com/university/essay?knowledge_id=1830506744514347) | S5 Orders, shipping and fulfilment | 18,423 |  |
| 45 | TikTok Shop Seller University | [Seller Support Navigation](https://seller-us.tiktok.com/university/course?learning_id=7433881557567287&content_id=1113059151578894) | S7 Shop support | 3,930 |  |
