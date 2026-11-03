# Category list v3

Status: **v3, frozen** Nov 3, 2026. Any change creates a new version and requires
re-running the classification evaluation (PRD §5.4, §6).

Changes from v2: the App & account setup and General areas merged into one area, General &
app setup, because plugin problems already go to TikTok Shop or Marketing by the merchant's
goal, so a separate plugin area never showed how many plugin problems there are. A5 (other
app issue), G2 (unwanted emails) and G3 merged into G3 "Other general issue". 3 areas,
16 categories. Remaining IDs unchanged.

Clarified Nov 3, 2026 (after C2a, before C2b; no category or label changed): rule 1, rule 11 (now rule 10),
A3 and M2 aligned. Before, rule 11 and A3 told the model to tag general "too complex"
complaints as A3 while rule 1 said to filter them out, and M2 counted "no results" as a
complaint. Now general complexity complaints are filtered unless they come with a specific
problem, and only explicit poor ad performance counts for M2.

Clarified Nov 3, 2026: the old rule 9 ("account or application denial with no sign of ads:
TikTok Shop") was removed because it conflicted with the verification rule. Denials now
follow rule 9 (verification and review): shop signals → S1, ads signals → A1, no signal →
both. Rules after it moved up by one.

Changes from v1 (frozen Nov 2): A4 "App and setup support" merged into G1, which now holds
support complaints that don't show whether they are about TikTok Shop or ads. A4 had no
labels in the evaluation set, and C1's two A4 predictions were both wrong. Other IDs are
unchanged (A5 keeps its ID), so no labels had to be renumbered. 18 categories.

Clarified Nov 2, 2026, after hand-labeling and before any classifier run: placement rules
(including what counts as a problem, with support and data-privacy exceptions) and the
S1 / A1 / A3 / S8 / M2 / G3 definitions were made
explicit for boundaries found while labeling. No
category was added, removed or renamed. Example reviews that the owner later labeled as no
problem (2268185, 2230099, 2235882) were removed from the example columns. Details: `eval/labeling-notes.md`.

Built from 200 problem snippets (526 reviews, test set excluded): snippets were assigned to
product areas, clustered within each area, named with Sonnet, then merged, split and renamed
by the owner. Source pages: `docs/taxonomy-review-by-area.html` (by area) and
`docs/taxonomy-review-kmeans-k12.html` (first pass). Snippet counts are estimates from that
run; the classifier recounts.

## Placement rules

1. A review counts as reporting a problem only if it is specific enough to give a PM a to-do:
   it names a feature, flow or product line and what went wrong. Generic complaints with no
   detail ("too complex", "should be simpler", "no results", "no sales yet", "setup is a
   nightmare") count as no problem and are filtered out, because
   they do not say which product or what to fix. A review whose only complaint is general
   ("too complex", "too many steps", "can't work it out") is filtered out. A review that
   reports a specific problem and also says it was too complex or had too many steps gets
   A3 as well (rule 10). (Owner, Nov 2, 2026; the dashboard
   is for PMs.)
2. Exception: every support complaint counts as a problem, even a one-liner like "no customer
   support". It always has an owner to act on it, the support team, even when there is no
   PM to-do.
3. Exception: every data-privacy concern counts as a problem, even a vague one like "you hand
   over customer data to who knows who". The privacy and legal teams need to know about it,
   even when there is no PM to-do. Clearly about TikTok Shop (e.g. shop data taken or
   misused): S8. No area context: G3.
4. Every problem goes to one of three areas: **TikTok Shop**, **Marketing**,
   **General & app setup**. Each area has its own categories.
5. Decide the area from the whole review, not one sentence alone.
6. Support complaints: about TikTok Shop → S7; about ads → M3; the review doesn't show
   which → G1.
7. The plugin is a low-frequency data-sync tool. High-frequency operational features live in
   TikTok Shop Seller Center: promotions and deals, promotional banners, creator or affiliate
   collaborations, payouts. Complaints about these go to TikTok Shop, even when the merchant
   says "this app".
8. Catalog and product sync:
   - Mentions a "catalog" with no sign of whether it is the shop's or the ads catalog: both
     S4 and M1, so both owners see it. (The plugin creates a marketing catalog for ads per
     market; merchants selling on TikTok Shop more often say products, listings or sync.)
   - Product or listing sync with no "catalog" wording and no sign of ads: TikTok Shop (S4).
9. Business verification and account or application review, including denials:
   - With TikTok Shop signals (shop, seller, selling, Seller Center): S1.
   - Mentions of the ads system (Business Center, TikTok Ads Manager (TTAM), Ads Manager),
     with no shop signal: TikTok Business Center (advertiser) verification, A1.
   - Not signals for either system: "TikTok For Business (TT4B)" or "business account"
     (merchants can register a TikTok Shop with a TT4B account too), and connecting from
     Shopify (the app connects Shopify to TikTok for both ads and shop).
   - No signal at all for which system: both S1 and A1, so both owners see it.
10. Interface and ease-of-use complaints:
   - Clearly about Seller Center's own interface (too many banners, ads, prompts pushing
     discounts or deals): S8. Discounts or free shipping actually applied without consent
     are S6, not an interface complaint.
   - Specific interface problems, whichever system (a layout bug, a screen element that is
     too small, wrong language shown, a named step that is confusing): A3.
   - "Too complex" or "too many steps": A3 only when the same review also reports a specific
     problem that has its own category. On their own they are filtered out (rule 1). The
     install flow links many accounts (BC, TikTok account, TTAM, TikTok For Business), so
     complexity alongside a real problem is a UI / UX signal.
   - A merchant who says they cannot connect an account: A1, not A3.
11. A problem with too little information to place anywhere is ignored, not categorized.
12. A review can belong to more than one category, in one or more areas.
13. A category name the classifier invents is retried once, then filed under the "Other"
   category of the closest area and logged.

## TikTok Shop

| ID | Category | Definition | Example reviews | Est. snippets |
| --- | --- | --- | --- | ---: |
| S1 | Seller verification and approval | TikTok Shop (Seller Center) identity or business verification and shop review before approval: documents rejected, verification loops, AI denials, slow or repeated review, seller registration that never completes. Business Center verification is A1. | 1922323, 2051727, 2002837 | ~37 |
| S2 | Policy enforcement and suspensions | Listings or shops penalized after approval: counterfeit flags, product takedowns, shop suspended or deactivated, unclear prohibited-item or content rules. | 2207000, 1954514, 2268092 | ~8 |
| S3 | New-seller limits and category access | Probation limits (daily upload caps, SKU or listing limits for new shops) and category approval requests. | 2028479, 2172203, 2338088 | ~10 |
| S4 | Product sync and mapping | Products, images or inventory failing to sync to TikTok Shop, no way to choose which products sync, manual or broken product mapping, duplicates, extra product data to re-enter. | 2116517, 2290585, 2327003 | ~16 |
| S5 | Orders, shipping and fulfilment | Orders or tracking numbers not syncing, missing order data, shipping options and delivery status problems, orders auto-cancelled. | 1971469, 2273299, 2308537 | ~9 |
| S6 | Payouts and seller-funded promotions | Payout holds, delays and deductions; discounts, free shipping or creator samples pushed on sellers without consent. | 1957738, 2330462, 2019931 | ~7 |
| S7 | Shop support | TikTok Shop support that is slow, bot-only, scripted or unable to resolve a shop problem. | 2152947, 2219697, 2276915 | ~25 |
| S8 | Other TikTok Shop issue | Shop problems that fit no category above, e.g. checkout confusion, store reviews not shown on TikTok, no Shopify Collective support, Seller Center unstable, Seller Center cluttered with banners, ads or deal prompts, data-privacy concerns about TikTok Shop. | 2302808, 2329944, 2048994 | ~5 |


## Marketing

TikTok ads run through the app. Few reviews so far (~10 snippets), so the categories follow
product areas rather than clusters.

| ID | Category | Definition | Example reviews | Est. snippets |
| --- | --- | --- | --- | ---: |
| M1 | Pixel and catalog issues | Pixel or event setup errors, conversions or sales not tracked, and problems with the product catalog used for ads (syncing, editing or deleting catalogs). | 1948915, 2044895 | ~3 |
| M2 | Ad creation and performance | Creating and managing campaigns in the app (limited control vs Ads Manager, targeting options, minimum or fixed ad spend) and ad performance complaints only when the merchant explicitly says ads perform poorly (e.g. low performance, high acquisition cost). "No results yet" or "no sales yet" is not a complaint: the merchant may have just started. | 2262040, 2356238, 2221126 | ~7 |
| M3 | Marketing support and other | Support about ads, and marketing problems that fit no category above. | — | 0 |

## General & app setup

Problems with the app itself and with linking Shopify to TikTok accounts (TikTok Business
Center (BC), TikTok Ads Manager (TTAM), TikTok accounts), which can affect ads, shop or both,
and problems whose review doesn't show whether they are about TikTok Shop or ads.

| ID | Category | Definition | Example reviews | Est. snippets |
| --- | --- | --- | --- | ---: |
| A1 | Account connection and login | Connecting, linking, disconnecting or logging in to TikTok accounts from the Shopify store: connection errors, account not recognized, account linked to another store, repeated logins, and TikTok Business Center (advertiser) business verification that blocks linking. | 2130484, 2226869, 2264906 | ~22 |
| A2 | App errors and installation | The app fails to install, load or run: error messages, stuck configuration, unsupported or outdated app warnings, slow performance. | 2213053, 2041833, 2230688 | ~11 |
| A3 | Setup complexity and interface | Specific onboarding or interface problems: unclear instructions for a named step, cluttered or confusing layout, layout bugs, wrong language shown. "Too complex" or "too many steps" counts only alongside a specific problem with its own category (rule 10); Seller Center banner or deal-prompt clutter is S8. | 2271284, 2349503, 2165086 | ~19 |
| G1 | Support, area unclear | Support complaints where the review doesn't show whether the problem is about TikTok Shop or ads. Brief or general ones count too ("no customer support"): they route to the support team. | 1927514, 2000895, 1920864 | ~12 |
| G3 | Other general issue | Anything in this area that fits no category above: other app or setup problems, unwanted or foreign-language emails from TikTok, data-privacy concerns with no area context (even vague ones). | 2288779 | ~5 |
