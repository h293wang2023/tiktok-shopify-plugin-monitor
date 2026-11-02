# Category list v1 — DRAFT for owner review

Status: draft, not frozen. Built from the by-area review (`docs/taxonomy-review-by-area.html`,
200 snippets from 526 reviews, test set excluded). Snippet counts are estimates from mapping
the draft groups by hand; the classifier will recount once the list is frozen.

## Placement rules (owner decisions, Nov 2, 2026)

- Every problem goes to one of four areas: Marketing, TikTok Shop, App & account setup, General.
- Decide the area from the whole review, not the sentence alone.
- Support complaints with context go to the support category of that area. Support with no
  context goes to General.
- Catalog or product sync with no sign of ads vs shop: TikTok Shop.
- Account or application denial with no sign of ads: TikTok Shop.
- A problem with too little information to place anywhere is ignored, not categorized.
- A review can belong to more than one category.

## TikTok Shop (~118 snippets)

| # | Category | Definition | Est. snippets | From draft groups |
| --- | --- | --- | ---: | --- |
| S1 | Seller verification and approval | Identity or business verification and shop review: documents rejected, verification loops, AI denials, slow or repeated review, seller registration that never completes. | ~37 | tiktok_shop/6, part of tiktok_shop/3 |
| S2 | Policy enforcement and suspensions | Listings or shops penalized after approval: counterfeit flags, product takedowns, shop suspended or deactivated, unclear prohibited-item or content rules. | ~8 | parts of tiktok_shop/1, /3, /6 |
| S3 | New-seller limits and category access | Probation limits (daily upload caps, SKU or listing limits for new shops) and category approval requests. | ~10 | tiktok_shop/0, limit snippets from /2 and /3 |
| S4 | Product sync and mapping | Products, images or inventory failing to sync to TikTok Shop, no way to choose which products sync, manual or broken product mapping, duplicates, extra product data to re-enter. | ~16 | most of tiktok_shop/2, part of /3 |
| S5 | Orders, shipping and fulfilment | Orders or tracking numbers not syncing, missing order data, shipping options and delivery status problems, orders auto-cancelled. | ~9 | parts of tiktok_shop/1, /2, /3 |
| S6 | Payouts and seller-funded promotions | Payout holds, delays and deductions; discounts, free shipping or creator samples pushed on sellers without consent. | ~7 | parts of tiktok_shop/1, /3 |
| S7 | Shop support | TikTok Shop support that is slow, bot-only, scripted or unable to resolve a shop problem. | ~25 | tiktok_shop/4, tiktok_shop/5 |
| S8 | Other TikTok Shop issue | Shop problems that fit no category above (e.g. checkout confusion, store reviews not shown, Shopify Collective, Seller Center unstable). | ~5 | parts of tiktok_shop/3 |

## App & account setup (~55 snippets)

| # | Category | Definition | Est. snippets | From draft groups |
| --- | --- | --- | ---: | --- |
| A1 | Account connection and login | Connecting, linking, disconnecting or logging in to TikTok accounts from the Shopify store: connection errors, account not recognized, linked to another store, repeated logins. | ~22 | app_setup/1 |
| A2 | App errors and installation | The app fails to install, load or run: error messages, stuck configuration, unsupported or outdated app warnings, slow performance. | ~11 | app_setup/0 |
| A3 | Setup complexity and interface | Onboarding with too many steps or unclear instructions, and interface problems: cluttered or confusing layout, layout bugs, wrong language. | ~19 | app_setup/2, app_setup/3 |
| A4 | Other app and setup issue | App or setup problems that fit no category above, including support about app or connection problems. | ~3 | scattered |

## Marketing (~10 snippets)

Data is thin (10 snippets), so these categories follow the product areas named by the owner
rather than clusters.

| # | Category | Definition | Est. snippets | From draft groups |
| --- | --- | --- | ---: | --- |
| M1 | Pixel and event tracking | Pixel or event setup errors, conversions or sales not tracked. | ~2 | marketing/0 |
| M2 | Ads catalog | Product catalog used for ads: catalog sync, editing or deleting catalogs. | ~1 | marketing/0 |
| M3 | Campaign setup and budget | Creating and managing campaigns in the app: limited control vs Ads Manager, targeting options, minimum or fixed ad spend. | ~5 | marketing/1 |
| M4 | Ad results | Ads delivering poor or no results, high acquisition cost. | ~2 | marketing/1 |
| M5 | Other marketing issue | Marketing problems that fit no category above, including support about ads. | 0 | — |

## General (~16 snippets)

| # | Category | Definition | Est. snippets | From draft groups |
| --- | --- | --- | ---: | --- |
| G1 | Support with no context | Support complaints where the review does not say what the problem was about. | ~12 | general/1, part of general/0 |
| G2 | Unwanted emails | Too many, irrelevant or foreign-language emails from TikTok. | ~3 | general/0 |
| G3 | Other general issue | Anything else with no area, e.g. data privacy concerns. | ~1 | general/0 |

## Open questions for the owner

1. **S1 vs S2.** Verification (before approval) and enforcement (after approval) are split.
   Keep them apart, or merge into one "Seller account review" category?
2. **Support in Marketing and App & account setup.** Shop has its own support category (~25
   snippets). Setup has only ~2 support snippets and Marketing none, so their support goes
   into "Other" for now. Add dedicated support categories anyway, for symmetry?
3. **Marketing granularity.** 5 categories for ~10 snippets. Keep them as product-defined
   buckets (most will show "no reports" in a given two weeks), or merge into fewer?
4. **S6 scope.** Payouts and forced promotions are combined because both are about money taken
   from the seller. Split if they belong to different teams.
