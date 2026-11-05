# Labeling notes (label sheet v1)

Difficulties the owner ran into while hand-labeling `eval/label_sheet_v1.xlsx` (started
Nov 2, 2026). The owner had anticipated these boundaries when designing the categories, but
they only became concrete with real reviews: merchants describe their experience as one
journey and rarely say which TikTok system a problem happened in.

Per PRD §6 (error analysis): if it is often unclear during labeling which of two categories
a review belongs to, the categories are merged or redefined before blaming the model. Each
difficulty below must end in a written rule that both the labels and the classifier prompt
follow.

## Recurring ambiguities

| # | Ambiguity | Why it is hard | Current rule or decision | Status |
| --- | --- | --- | --- | --- |
| 1 | **Verification: TikTok Shop Seller Center or Business Center (BC)?** | Both ask merchants to upload business documents and both can reject or loop. Merchants say "business account" for either. | No mention of a shop, seller or selling → BC verification → **A1 Account connection and login** (it blocks linking accounts from Shopify). Shop signals → **S1**. Owner's experience: BC verification is complex and blocks many merchants. | Decided and written into `docs/categories_v3.md` (Nov 2) |
| 2 | **Catalog sync: TikTok Shop catalog or ads catalog?** | The plugin syncs products to both: listings for TikTok Shop and a marketing catalog for ads. Merchants just say "catalog" or "products don't sync". | No sign of ads vs shop → **TikTok Shop** (S4); clear ads context (catalog ads, shopping ads) → **M1**. Already in `docs/categories_v3.md`. | Revised Nov 3: "catalog" with no signal → both S4 and M1; product sync without "catalog" → S4 (see row 14) |
| 3 | **UI complaints: plugin interface or Seller Center interface?** | "Too busy", "confusing", "flashy banners" can describe either. | Owner's product knowledge: the plugin is a low-frequency sync tool with little promotional content; promotions, banners, creator collaborations and payouts live in Seller Center. Banner / promotion complaints → **TikTok Shop**. Plain interface complaints with no other signal: **no rule yet**. | Decided and written into `docs/categories_v3.md` (Nov 2): Seller Center banner / ad / deal-prompt clutter → S8; all other UI and "too complex" complaints → A3, whichever system; cannot connect an account → A1 |

| 4 | **Is a mild or generic complaint a problem?** | Many reviews add one vague line ("too complex", "no results so far", "good, but no sale recorded"). Haiku's snippet step flagged 14 dev reviews the owner labeled No, mostly these. | **Actionability rule** (owner, Nov 2): a problem must be specific enough to give a PM a to-do (feature or product line + what went wrong). Generic complaints are filtered out. A specific problem that mentions the UI in passing can also get A3. "No sales / no results" without ads context is too general for M2. | Decided and written into `docs/categories_v3.md`. Re-check of short Yes labels (Nov 2): 2162953 and 2186082 changed to No; 1931813 kept (repeated reloads may be a technical issue, seen in several reviews), 1999701 kept (names the identification process). Support complaints always count, even one-liners: they route to the support team. |

| 5 | **Vague data-privacy concerns** | "You hand over customer data to who knows who" names no feature, so the actionability rule would filter it out. | **Privacy exception** (owner, Nov 3): every data-privacy concern counts, even vague, because the privacy and legal teams need to know. Clearly about TikTok Shop → S8; no area context → G3. Labels changed: 2235882 → Yes G3; 2066730 + S8. | Decided and written into `docs/categories_v3.md` |

| 6 | **Category examples vs labels** | S8's definition used "checkout confusion" and "store reviews not shown on TikTok" as examples, taken from two dev reviews the owner had labeled No. C1 flagged both as S8, following the definition. | Owner kept the examples and aligned the labels (Nov 3): 2302808 and 2329944 → Yes S8. Lesson: examples in a definition teach the model; they must match the labels. | Done |

| 7 | **Principles vs rules** (prompt review, Nov 3) | "Classify by the merchant's goal, not by which system failed" gave the model nothing to act on. | Owner removed it from the placement rules. It stays as the design rationale for the areas: merchants experience the plugin and Seller Center as one journey, which is why Seller Center features go to TikTok Shop. No labels changed. | Done |
| 8 | **Ads-system signals for verification** (prompt review, Nov 3) | Only "business account" and "connecting from Shopify" counted as Business Center signals. | Owner widened the signals: "business account", Business Center, TikTok For Business (TT4B), TikTok Ads Manager (TTAM), Ads Manager → A1. In the eval set only 2165086 has such a signal and it is already A1, so no labels changed. | Done |

| 9 | **Ads signals corrected** (Nov 3) | Research (Shopify's setup guide) and a setup video showed merchants can register a TikTok Shop with a TikTok For Business (TT4B) account, and the app connects Shopify to TikTok for both ads and shop. | Owner revised rule 10: only Business Center, TTAM and Ads Manager are ads signals; "business account", TT4B and "connecting from Shopify" signal neither system. Supersedes the "business account" refinement under #1 and row 8. 2165086 relabeled A1;M3;A3 → A1;S1;A3. | Done |

| 10 | **Support categories** (Nov 3) | A4 "App and setup support" had no labels left once 2288779 (a language request) moved to A5, and C1's two A4 predictions were both wrong. | Owner merged A4 into G1 → category list **v2** (18 categories). G1 is now "support, area unclear": support about TikTok Shop → S7, about ads → M3, otherwise G1, without asking whether it is a plugin problem. No labels changed. | Done |

| 11 | **Areas merged** (Nov 3) | A separate App & account setup area never showed how many plugin problems there are, because plugin problems already go to TikTok Shop or Marketing by the merchant's goal. A5, G2 and G3 held 1 label each. | Owner merged App & account setup and General into **General & app setup**, and A5 / G2 / G3 into G3 "Other general issue" → category list **v3** (3 areas, 16 categories). Labels changed: 2288779 A5 → G3; 2073645 G2 → G3. | Done |

| 12 | **Rule conflict found in C2a errors** (Nov 3) | Rule 11 and A3 still said general "too complex" complaints go to A3, while rule 1 (written later the same day) said to filter them out; the labels followed rule 1, the prompt kept both. M2 counted "no results" as a complaint. C2a tagged 4 general complaints A3 and 1 "no results yet" M2. | Owner restated: a review that is general throughout is filtered; "too complex / too many steps" gets A3 only next to a specific problem with its own category. M2 counts only explicit poor ad performance (e.g. low performance, high acquisition cost); "no results yet" is not a complaint. Rule 1, rule 11, A3 and M2 rewritten. Lesson: when adding a rule, re-check older rules for conflicts. | Done; tested in C2b |

| 13 | **Accepted ambiguity: 2373926** (Nov 3) | "Horrible, confusing, makes you do a bunch of tedious stuff that's already on my website." The owner labeled No (general complaint); the model reads it as duplicate data entry, which S4 includes ("extra product data to re-enter"). | Owner kept the label No and accepts the disagreement as reasonable: both readings are defensible. Outcome type "accept" (PRD §6 error analysis); no rule or label change. | Accepted |

| 14 | **Catalog: shop or ads, revisited** (Nov 3) | The model tagged 2044895 ("Can't delete catalogs by country") as M1 in all 4 runs; the owner had S4 by the Shop default. The plugin creates a per-market marketing catalog for ads, so "catalog" may point to ads. | Owner revised rule 8: a "catalog" with no sign of shop or ads → both S4 and M1; product or listing sync without "catalog" wording and no ads sign → S4. Only 2044895 in the eval set mentions a catalog; relabeled S4 → S4;M1. | Done |

| 15 | **C2 category error review** (Nov 3) | The owner went through all 22 C2b "different categories" errors. | 15 dev labels changed (13 toward the model, 2 by the owner's own reading: 1999701 → S1 + A1 + G1, 2153666 → A1 + A3); each maps to a written rule or definition the original label missed (logged in `eval/label_changes.csv`). Kept the owner's label on 1977651 (seller storefront → S1), 2051727, 2130484, 2154909, 2362561; accepted 2352792 as a reasonable difference. New reading recorded: support about a verification with no system signal → G1. Because labels moved toward the model, dev category scores rose; the fair measure is the test set, which the owner will re-label blind. | Done |

| 16 | **Rule 9 vs rule 10 conflict** (Nov 3) | Old rule 9 sent denials with no ads sign to TikTok Shop; rule 10 sent verification with no signal to both S1 and A1. A denial is a verification outcome, so one review could get two answers. | Owner removed old rule 9; denials follow the verification rule (now rule 9): shop signal → S1, ads signal → A1, none → both. Principle: unclear system → tag both, as with catalogs. No eval labels affected (the only denial without a shop signal, 2090236, is a post-approval penalty plus frozen funds). | Done |

| 17 | **Other shop-or-ads ambiguities** (Nov 3) | Besides verification and catalogs, other topics could belong to either side: account suspended after approval (S2 vs M3), content rejected or taken down (S2 vs M2/M3), fees or charges (S6 vs M2), "tracking" (S5 shipment vs M1 pixel). In the eval set, every such review had a clear signal. | Owner decided not to add a general "tag both" rule now; add one when real data shows a case. Support (G1 when unclear) and privacy (G3 when unclear) keep their own "unclear" categories. | Decided; revisit when cases appear |

| 18 | **Accepted misses: rule 1 not widened** (Nov 3) | 2192202 (short: reinstall problem), 2288779 (feature request: Japanese), 2295675 (resolved confusion about linked accounts) are labeled Yes but missed in all 4 runs. | Owner decided not to widen rule 1 (C2c not run): a longer, more complex rule risks new errors elsewhere. These are known, accepted misses; report them with recall. | Accepted |

| 19 | **Test-set error review** (Nov 3, after the final run) | Owner read the 12 test errors: 4 real errors, 8 acceptable differences (details in `eval/experiments/C2d-test/README.md`). | Candidate rule for a later version: loading forever / needing to reload pages → A2 (~1% of reviews). Not applied to C2d; a new version must be validated on a fresh test set. | Backlog |

## Examples

- **#1:** "Trying to connect my TikTok Business account from Shopify… I upload [documents]
  correctly… the system sends me back to the beginning" (review likely 2165086). No shop
  signal → BC → A1.
- **#1, no system signal at all:** "I don't get verification without an HRA number. In
  Germany, though, that is not a MUST! Then there are other error messages as well." (review
  likely 2248767). HRA is a German commercial register number many small businesses legally
  don't have; both BC and Seller Center can ask for company registration data. Unlike the
  example above, it does not even say "from Shopify". Owner could not tell the system.
- **#1 refinement (owner, Nov 2):** the wording "business account" is itself a signal for
  BC / TikTok For Business: Seller Center merchants tend to say seller account, shop or store.
  So the A1 default needs a signal (e.g. "business account", connecting from Shopify).
  Verification with **no system signal at all** (like the HRA review) is a separate case,
  rule still open: ignore (has problem, no category), mark Unsure, or a fixed default
  (S1 or A1). Count these after labeling before deciding.
- **#1 decided (owner, Nov 2):** verification with no system signal gets **both S1 and A1**,
  so both the Shop and the plugin owners see it (recall first: a missed issue is worse than
  one extra review in each list). Label both, note "no system signal" so these can be
  counted; no Unsure needed since the rule is explicit. Differs on purpose from support with
  no context (→ General only): a verification failure is a concrete problem someone has to
  fix. Counts already overlap because a review can have up to 3 categories (owner's point);
  this only extends the overlap across areas. Dashboard totals count unique reviews either
  way. Open:
  whether "both when unclear" also replaces the catalog default (Shop) and covers plain UI
  complaints.
- **#3:** "Awful app, too busy and confusing, bombarded with ads… always asking you to give
  product away free to influencers… flashy banners… deals deals deals" (review 2073645).
  Banners, creator samples and deals point to Seller Center.

## To do after labeling

- Count how many labels used each default and how many were marked Unsure, to see whether
  any boundary needs a category change rather than a rule.
- Done Nov 2: decided rules written into `docs/categories_v3.md` as a dated clarification.
  They go into the classifier prompt when it is built (C1). `src/assign_areas.py` (areas-v2)
  still says verification → TikTok Shop; it was only used to build the categories and is
  superseded by `docs/categories_v3.md`.
- Decided Nov 2: catalog sync with no ads-or-shop signal keeps the TikTok Shop default (S4); "both when unclear" applies only to verification.
- Post-labeling UI review (Nov 2): the owner re-checked 11 reviews mentioning interface or
  complexity; A3 added to 2066730 and 2165086, others kept. All label changes are logged in
  `eval/label_changes.csv` and applied by `src/export_labels.py`.
- Decided Nov 4 (scoring, not labeling): when the system is unclear, keep tagging both
  (S1 + A1 under rule 9, S4 + M1 under rule 8) so both teams see the review. In scoring,
  the model gets full credit for either one of the pair (`src/score.py`, `EITHER_OR_PAIRS`).
  Owner's reason: the review text can't tell which system it is, so requiring both
  measures a routing convention, not the model's reading.
- Decided Nov 4 (scoring, not labeling): A3 is not scored. It can be read into many
  complaints the merchant never states directly, so it is not reliably taggable. Keep
  tagging A3 where it fits (the dashboard still uses it); `src/score.py` ignores it
  (`NOT_SCORED`) except for its own per-category diagnostic line.
- Decided Nov 4 (scoring, not labeling): support counts once. S7 and G1 are one group in
  `src/score.py` (`SUPPORT_GROUP`): if the key has one and the model gives either, it counts.
  Keep labeling support by area (rule 6). M3 added to the group the same day (owner), so
  S7, M3 and G1 all count as one.
