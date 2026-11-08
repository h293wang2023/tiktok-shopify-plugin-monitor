# Copy and tooltips: App frame v3

Date: Nov 7, 2026. Companion to `docs/design-review-2026-11-07.md` (finding numbers in the Reason column refer to it).

Conventions used below: `{month}` = full month and year ("October 2026"); `{n}` = a computed number. Real figures (15,962 reviews, 1,798 reviews with text, 82 of 88, etc.) are from the PRD and CLAUDE.md; replace them with live values in the build.

**One shared definition** (used in rows marked "definition"):

> A review counts as a problem review when its text names a specific product, feature or step and what went wrong. Praise, vague complaints ("bad app") and reviews without text don't count. Two exceptions always count: complaints about support, and worries about data or privacy.

## Frame (every page)

| Location | Current text | Suggested text | Type | Reason |
| --- | --- | --- | --- | --- |
| Sidebar, under product name | "TikTok plugin · Shopify App Store" | "TikTok app · Shopify App Store" | rewrite | Every other place says "app" (3.2). |
| Sidebar, under the subline (new) | none | "Data to Oct 31, 2026 · updated Nov 5, 2026" | inline explanation | PM can't tell if the latest month is complete. |
| Sidebar button | "View app listing" | "Shopify listing ↗" (opens in new tab) | rewrite | Says where it goes and that it leaves the page (2.6). |
| Menu, Ask AI tag | "Planned" | "Planned" | — | Keep. |

## Overview

| Location | Current text | Suggested text | Type | Reason |
| --- | --- | --- | --- | --- |
| Page title | "TikTok app on Shopify · monthly report" | "Overview" | rewrite | Match the menu item, like other pages (3.1). |
| Page description | "Shopify App Store reviews of the TikTok app, sorted by issue and summarized every month." | "What merchants reported about the TikTok app on the Shopify App Store, one month at a time." | rewrite | Current line repeats the title's words (5.6). |
| Header row, left of the stepper (only if C1 is accepted) | none | "{n} problem reviews in {month}" | inline explanation | The month's headline number (Challenge C1). |
| Month stepper, label | "October 2026" (looks like a button, does nothing) | "October 2026 ▾" opening a month list | rewrite | Looks clickable (1.2). |
| Month stepper, disabled next arrow | none | tooltip: "No later month yet" | tooltip | Explains the disabled state. |
| Section title | "App Health Overview" | "App health" | rewrite | Sentence case; "Overview" repeats the page name (3.3). |
| Page check, label tooltip | "We check the TikTok app's page on the Shopify App Store every month: does the page open, and do the Install links work? We don't actually install the app." | "Shows the latest check of the app's Shopify page: does it open, and do the Install links work? Checked after each month ends, without installing the app. It doesn't change with the month you pick." | tooltip | Says it's the latest check, not the selected month's (2.2). |
| Page check, subline | "Page opens · Install links work" | "Page opens · Install links work · checked Nov 1, 2026" | rewrite | When it was checked (2.2). |
| Page check, failed state (new) | none | "Not working" + "Install link returns an error · checked Nov 1, 2026" | inline explanation | Edge state to draw. |
| Overall rating, subline | "from all reviews" | "All time · 15,962 reviews" | rewrite | Marks it as not month-specific (2.2). |
| Overall rating, tooltip (new) | none | "The rating shown on the Shopify App Store: the average of every review ever left. It barely moves from month to month; see the next card for this month." | tooltip | Why there are two ratings. |
| Monthly rating, label | "Rating, October" | "October 2026 rating" | rewrite | Reads naturally; year included (3.5). |
| Monthly rating, subline | "from 224 reviews" | "Average of {n} reviews posted or edited in {month}" | rewrite | Explains the edit-date rule. |
| Negative reviews, label | "Negative reviews (1–2★)" | "Negative reviews (1–2★)" | — | Keep. |
| Negative reviews, subline | "2.2% of all reviews in October" | "2.2% of {month}'s {n} reviews" | rewrite | Names the denominator; ties to the rating card. |
| Summary section title | "User Feedback Summary" | "Summary of problems" | rewrite | Sentence case; says what's in it (3.3). |
| Summary description | "Specific problems merchants raised this month, picked out by AI as worth the product team's attention. A review is included when it points to a clear, actionable issue, not just general complaints or praise." | "Specific problems merchants reported this month, picked out and summarized by AI. ⓘ" | rewrite | Shorter; full rule moves to the tooltip (5.15). |
| Summary description ⓘ (new) | none | The shared definition (top of this file). | tooltip | One definition everywhere (5.3). |
| Summary area band count | "6 reviews" | "6 problem reviews" | rewrite | Distinguish from all reviews (5.1). |
| Summary area band ⓘ (new, next to the count) | none | "Reviews that report a problem in this area. One review can describe several problems, so it can count in more than one area and under more than one point. That's why the points add up to more than this number, and the areas to more than the month's total." | tooltip | Counts don't add up (5.2). |
| Summary point link | "3 reviews →" | "3 reviews →" | — | Keep; clear and short. |
| Summary point, single review | "1 review →" | "1 review →" | — | Keep. |
| Summary empty area | "No reports this month." | "No problems reported this month." | rewrite | "Report" collides with "monthly report" (5.4). |
| Show more | "Show 1 more" / "Show less" | "Show 1 more" / "Show fewer" | rewrite | "Show less" reads as a quantity of text; minor. |
| Summary failure state (new) | none | "The summary for {month} couldn't be written. The problem reviews are listed below by category." | inline explanation | Edge state to draw. |
| Month with no problems (new) | none | "No problem reviews in {month}. {n} merchants left a review; none described a specific problem. See {latest month with problems} →" | inline explanation | Edge state to draw. |
| Issue section title | "User Reviews by Issue Category" | "Reviews by issue category" | rewrite | Sentence case (3.3). |
| Issue list area band count | "6 reviews" | "6 problem reviews" | rewrite | Same as summary (5.1). |
| Issue list, area with no reports | "No reports this month" + "Categories: Pixel and catalog issues, …" | "No problems reported this month" + "Categories: Pixel and catalog issues, …" | rewrite | One phrase everywhere (3.7). |
| Issue list, folded empty categories | "No reports this month: Policy enforcement and suspensions, …" | "No problems reported: Policy enforcement and suspensions, …" | rewrite | Same phrase; "this month" already implied (3.7). |
| Category name (display) | "Marketing support and other" | "Ads support and other" | rewrite | "Marketing" is the internal area name (5.5). |
| Category name (display) | "Support, area unclear" | "Support, unclear if Shop or Ads" | rewrite | "Area" isn't defined on the page (5.5). |
| Category name ⓘ (new, each category in the list) | none | One-line definition from `docs/categories_v3.md`, e.g. for "Support, unclear if Shop or Ads": "Complaints about TikTok support where the review doesn't say whether it was about the shop or ads." | tooltip | No page defines the categories (section 4). |
| Review panel, count line | "3 reviews in October" | "3 problem reviews in October 2026" | rewrite | Term and date format (5.1, 3.5). |
| "From the summary" box label | "From the summary · TikTok Shop" | "Summary point" | rewrite | The area is already shown two lines above. |
| "From the summary" box, back link (new) | none | "↑ Back to summary" | inline explanation | No way back after the jump (2.10). |
| Review, date tag | "Oct 23" | "Oct 23, 2026" / "Edited Oct 23, 2026" | rewrite | Year; edit date explains which month it counts in (3.5). |
| Review, translation note | "Translated from Italian · " | "Translated from Italian · Show original" | rewrite | PRD: link to the original (2.8). |
| Review, translation failed (new) | none | "Shown in the original Italian; translation unavailable." | inline explanation | Edge state in PRD §5.8. |
| Review, Shopify link | "View on Shopify" | "View on Shopify ↗" (exact review) or "Find on Shopify ↗" (list page) | rewrite | Label must match where it goes (2.7). |
| Review, Shopify link tooltip (only for the list-page fallback) | none | "Opens the reviews on Shopify, newest first. Search for the store name to find this review." | tooltip | Sets the expectation. |
| Review, masked store tooltip (new) | none | "Store names are partly hidden on this site." | tooltip | Explains the asterisks once. |
| Review, read more | "Read more" / "Show less" | "Read more" / "Show less" | — | Keep. |

## Trends

| Location | Current text | Suggested text | Type | Reason |
| --- | --- | --- | --- | --- |
| Page description | "How ratings, review volume, negative reviews and reported problems change month to month." | "How ratings, review volume and reported problems change from month to month." | rewrite | Slightly shorter; fine as is if preferred. |
| Range text | "Nov 2025 – Oct 2026 · each bar or dot is a month" | "Nov 2025 – Oct 2026 · one bar or dot per month" | rewrite | Minor. |
| Range selector, Custom tooltip | "Not in this mockup" | "Coming soon" (or hide the option) | rewrite | "Mockup" is internal (5.7). |
| Chart title | "Average rating, every month" | "Average rating" | rewrite | ", every month" is said by the range line; applies to all titles below. |
| Rating caption | "The 4.8 overall rating on the Shopify App Store averages every review ever left, so it barely moves. This line averages only the reviews posted (or edited) in each month, so a change in how merchants feel shows up here first." | "The 4.8 rating on Shopify averages every review ever left, so it barely moves. This line averages only each month's reviews (by posting or edit date), so changes show up here first." | rewrite | Tighter; "4.8" should come from data. |
| Rating chart axis | ticks "4.70", "4.80" | ticks "4.60", "4.70", "4.80", "4.90" | rewrite | Show that the axis doesn't start at 0 (2.11). |
| Chart title | "All reviews, every month" | "All reviews" | rewrite | As above. |
| All reviews caption | "Every review merchants left that month, with or without written text. About 3 in 10 include text; only those can describe a problem." | Keep | — | Clear. |
| Chart title | "Negative reviews (1–2★), every month" | "Negative reviews (1–2★)" | rewrite | As above. |
| Chart title | "Share of negative reviews (1–2★)" | "Negative reviews, share of all reviews" | rewrite | Pairs with the count chart beside it. |
| Chart title | "Reviews reporting a problem, every month" | "Problem reviews" | rewrite | Same term as Overview (5.1). |
| Problem reviews caption | "Reviews whose text points to a specific, actionable problem, picked out by AI. General praise, vague complaints and reviews without text are not counted." | "Reviews whose text names a specific problem, picked out by AI. ⓘ" | rewrite | Shared definition in the tooltip (5.3). |
| Problem reviews ⓘ (new) | none | The shared definition (top of this file). | tooltip | Same as Overview (5.3). |
| Chart title | "Share of reviews reporting a problem" | "Problem reviews, share of all reviews" | rewrite | Same term (5.1). |
| Share caption ⓘ (new) | none | "Divided by all reviews that month, including the 7 in 10 without text, so the share is small by design. A drop in reviews with text lowers it too." | tooltip | Prevents misreading the small % (2.11 area). |
| Chart title | "Reviews reporting a problem, by area" | "Problem reviews by area" | rewrite | Same term. |
| By-area caption | "The same problem reviews, split by where the problem is: TikTok Shop (selling), TikTok Ads (advertising), or General App Issue (the app itself and account linking). One review can count in more than one area." | "The same problem reviews, split by where the problem is: TikTok Shop (selling), TikTok Ads (advertising), or General App Issue (the app itself, account linking, and problems that could be either). One review can count in more than one area." | rewrite | General also holds unclear support and no-context problems. |
| By-area ⓘ | "One review can mention problems in more than one area, so the areas can add up to more than the total." | delete | delete | Repeats the caption (5.8). |
| Bar chart x-axis | "Nov Dec Jan …" | "Nov 2025 Dec Jan 2026 …" | rewrite | Year at first month and January, as on the other two charts (3.5). |

## Ask AI

| Location | Current text | Suggested text | Type | Reason |
| --- | --- | --- | --- | --- |
| Page description (new) | none | "Ask about merchant reviews on this site. Answers cite the reviews they come from." | rewrite | Every page has a description (3.4). |
| Status line | "Planned · Not part of this version" | "Planned · Not available yet" | rewrite | "Version" is internal framing. |
| Card title | "Ask questions about merchant reviews in plain language" | "Ask about merchant reviews in plain language" | rewrite | Shorter. |
| Card body | "Answers will come only from the reviews on this site, with links to the reviews behind each answer. Questions it could answer:" | "Answers will use only the reviews on this site and link to each review they rely on. For example:" | rewrite | Shorter. |
| Scope note (new) | none | "Covers the 1,798 reviews with text from Nov 2025 to Oct 2026. Doesn't know about support tickets, Seller Center data or anything outside these reviews." | inline explanation | Sets limits before people ask (section 4). |
| Example question 3 | "What do merchants say about TikTok Ads setup?" | "Which problems came up in more than one month?" | rewrite | Shows something the monthly summary can't. |
| Input placeholder (new) | none | "Ask about reviews, e.g. 'What payout problems came up this year?'" | inline explanation | Frame for the input. |
| Answer footer (new) | none | "Written by AI from {n} reviews. Check the reviews before acting on it." | inline explanation | Trust and limits. |
| Overview entry link (new) | none | "Ask about this →" | inline explanation | Connects Overview to Ask AI. |

## How it works

| Location | Current text | Suggested text | Type | Reason |
| --- | --- | --- | --- | --- |
| Page description | "How reviews become the summary on the Overview page, and how well each step was measured." | "How reviews become the monthly summary, and how well each step did when tested." | rewrite | It shows results, not measurement quality (5.9). |
| New box at top | none | "What counts as a problem" + the shared definition. | inline explanation | First question PMs ask (section 4). |
| Step 1 body | "Public reviews of the TikTok app on the Shopify App Store are fetched every month. About 30% of reviews have written text; only those can report a problem." | "After each month ends, we collect that month's public reviews of the TikTok app from the Shopify App Store. About 3 in 10 have written text; only those can describe a problem. Edited reviews count in the month of the edit." | rewrite | Same fact format as Trends (5.12); edit rule. |
| Step 2 title | "Build the issue categories from the data" | "Build the issue categories" | rewrite | Shorter. |
| Step 2 body | "526 reviews were split into 200 short problem snippets, grouped by meaning, named with Claude, then reviewed by hand. The result: 16 categories in three areas, TikTok Shop, TikTok Ads and General App Issue." | "From 526 past reviews, AI pulled out 200 separate problem descriptions and grouped similar ones. Claude suggested names, and the project owner merged, split and renamed the groups by hand. The result: 16 categories in three areas (list below)." | rewrite | "Snippets" is internal; who decided (5.11). |
| Step 2, category list (new) | none | Three columns (TikTok Shop, TikTok Ads, General App Issue), each category name + one-line definition. | inline explanation | Categories are never defined (section 4). |
| Step 3 body | "Claude Haiku reads each review's text, without its star rating, and decides whether it reports a clear problem and which categories it belongs to. Tested on 201 reviews never used to build the categories or tune the prompt:" | "Claude Haiku reads each review's text (not its star rating, store or country) and decides whether it reports a problem and which categories it belongs to. Tested on 201 reviews never used to build the categories or write the instructions, against answers drafted by Claude Opus and checked by the project owner:" | rewrite | "Prompt" is internal; say who made the answer key (section 4). |
| Step 3 metric 1 | "93% · of real problems found (82 of 88) · Target 90% or more" | "93% · of problem reviews found · 82 of 88 · Target 90%+ · Meets target" | rewrite | Same structure on every card (5.10). |
| Step 3 metric 2 | "99% · of flagged reviews are real problems · Target 80% or more" | "99% · of picked-out reviews really report a problem · 82 of 83 · Target 80%+ · Meets target" | rewrite | Counts; "flagged" is a new term (5.10). |
| Step 3 metric 3 | "91% · put in the right areas · Target 85% or more" | "91% · reached every area they belong in · 74 of 81 · Target 85%+ · Meets target" | rewrite | Accurate to the metric (5.10). |
| Step 3 limits (new) | none | "Most test reviews are older than 12 months, so recent review styles are under-represented." | inline explanation | PRD §4 limit. |
| Step 4 body | "Claude Haiku writes one short point per category, merging similar reports and citing the reviews behind it. Checked by Claude Opus on 59 points from 6 months never used to write the prompt:" | "Claude Haiku writes one short point per category, merging similar reports; the site lists the reviews behind each point. Checked by Claude Opus on 59 points from 6 months never used while writing the instructions:" | rewrite | "Prompt" is internal; code, not AI, attaches the reviews. |
| Step 4 metric 1 | "97% · say only what the reviews say · Target 90% or more" | "97% · say only what the reviews say · Target 90%+ · Meets target" | rewrite | Status word. |
| Step 4 metric 2 | "78% · name every kind of problem · Target 80% or more" | "78% · name every kind of problem in the category · Target 80%+ · Below target" (status in `primary-text`) | rewrite | Must be visibly below target (section 4). |
| Step 4 metric 2 tooltip (new) | none | "A one-sentence point can't always list every problem in a busy category. Every point links to its reviews, so nothing is hidden." | tooltip | Explains why below target is accepted (PRD §4). |
| Step 4 metric 3 | "100% · clear without reading the reviews · Target 90% or more" | "100% · make sense without reading the reviews · Target 90%+ · Meets target" | rewrite | Status word. |
| Step 4 metric 4 | "93% · flag a shared problem only when it is · Target 90% or more" | "93% · say 'several merchants' only when 3+ reviews share the problem · Target 90%+ · Meets target" | rewrite | Current label is unclear (5.10). |
| Step 4 limits (new) | none | "Scored by Claude Opus, not by people. On a 20-point sample, its scores agreed with the project owner's 84% of the time." | inline explanation | PRD §6 disclosure. |
| Translation and privacy note (new) | none | "Non-English reviews are translated into English by Claude Sonnet. Store names are partly hidden." | inline explanation | Not explained anywhere (section 4). |
| Footer (new) | none | "Last updated Nov 7, 2026" | inline explanation | Freshness. |
