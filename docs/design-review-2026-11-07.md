# Design and content review: App frame v3

Date: Nov 7, 2026
Reviewer role: senior product designer and content designer (opinions only, no files changed besides this one and `copy-and-tooltips-2026-11-07.md`)
How reviewed: live prototype (board "App frame v3 — Overview, Trends, Ask AI, How it works (v2 website style, real data, clickable)", played full screen in a ~1560px browser: stepped October → June → February, clicked "1 review →", opened the App Store page check tooltip), plus the prototype source `App-v3.dc.html`, the seven screenshots in `docs/images/`, CLAUDE.md (Dashboard), PRD §3, §4, §5, and the Creator Commerce README and tokens. Phone width was judged from the source only (no phone rendering was taken); I did not resize the window.

## Summary

**Verdict.** The prototype is the right kind of product: a calm, white, card-based internal report with one accent color, real data, and a clear top-to-bottom story (health → summary → evidence). The summary-to-reviews link works well and is the strongest part of the design. The main weaknesses are not visual taste but **counting and wording**: the Overview never says "problem" next to its counts, so "6 reviews" beside an area can be read as all reviews; counts add up differently in three places with no explanation; and the same idea ("a problem") is described in three different ways across pages. There are also a few real bugs to fix before development: text clamped with no "Read more" on narrow panels, zero values drawn as bars, an external link that leaves the page, and a sidebar that fills the whole screen between 761 and 800px.

**Top 5 changes**

1. **Say "problem reviews" wherever a count means problem reviews** (Overview area bands, issue-list bands, the selected category's count line), and add one ⓘ tooltip that explains why area and category counts add up to more than the month's total. (Findings 5.1, 5.2)
2. **Use one definition of "a problem", in one wording, everywhere** (summary description, Trends caption, How it works), and include the two exceptions the classifier actually applies: every support complaint and every data-privacy worry counts. (Finding 5.3)
3. **Fix four behaviour bugs before building:** the sidebar becomes a full-viewport block between 761 and 800px; 0 is drawn as a 2px bar; "View app listing" and "View on Shopify" leave the dashboard in the same tab, and "View on Shopify" lands on page 1 of 16,000 reviews; "Read more" depends on character count, not on whether text is actually clamped. (Findings 2.9, 2.5, 2.6, 2.7, 2.4)
4. **Make the issue section work on a phone and after a jump:** no fixed 640px panels on a phone (use the page scroll), land on the reviews panel rather than the list, and order categories the same way in the summary and in the list. (Findings 2.9, 2.10, 3.6)
5. **Make How it works match its own numbers and the rest of the site:** fix the subtitle ("how well each step was measured"), give every metric its "x of y", mark the one result below target (78% vs 80%), say who made the answer key, and add the category list with one-line definitions, which no page currently shows. (Section 4 and findings 5.9–5.12)

---

## 1. Positioning and style

**1.1 Overall fit: good.** *No change.*
White page, black sidebar, one red button, cards with hairlines and no shadows match Creator Commerce and read as an internal tool rather than a marketing site. Type sizes (32px page title, 20px section titles, 14px body) are right for a dense report.

**1.2 Should fix. In-page controls mix two button shapes.**
Location: Overview, month stepper (`lt-btn`, 40px pills) vs "Show 1 more" and review paging (`btn`, 32px, 8px corners) vs Trends range selector (segmented control, 28px).
Creator Commerce has two shape languages: pills for marketing CTAs and navigation, small rectangles for seller-center style actions. CLAUDE.md also records "buttons 36px high, radius 4–8px" for this tool. The month stepper is a 40px marketing pill and the month label inside it looks like a button but does nothing (a `span` styled as `lt-btn`, `cursor: default`). A PM will click "October 2026" expecting a month menu.
Suggestion: use the rectangular 36px style for every in-page control (stepper arrows, Show more, paging). Make the month label a real dropdown listing all 12 months (stepping from October 2026 to November 2025 takes 11 clicks otherwise), or style it as plain bold text between the arrows. Keep pills only for the sidebar button.

**1.3 Consider. The tinted How it works metric tiles use the TikTok Shop band color.**
Location: How it works, steps 3 and 4, `.metric` tiles on `--tint-teal` (#d1f3f2), the same value as `--band-shop`.
On a site where pale teal means "TikTok Shop", seven teal tiles on How it works carry an accidental meaning. Use `surface-subtle` (#f5f5f5) for the metric tiles. (The four Overview KPI cards have the same issue; that layout is recorded as decided, so see "Challenges to decided items".)

**1.4 Consider. The segmented control uses a shadow.**
Location: Trends, `.seg button[aria-pressed="true"]` has `box-shadow: 0 1px 2px …`. Creator Commerce allows a shadow only on dropdown menus. Use a 1px `line-strong` border for the selected segment instead.

## 2. Design basics

**2.1 Should fix. The first screen leads with health cards, not with what went wrong.**
Location: Overview, first screen at 1280×~800 (`overview.jpg`).
The fold falls just under the User Feedback Summary title; no summary point is visible on the first screen. The PM's monthly task is "scan for what went wrong", and the four health cards are mostly stable (overall 4.8★ never changes; page check is almost always "Working"). The page title block plus the stepper on its own row use ~150px.
Suggestion (no re-ordering, which is decided): put the month stepper on the title row, right-aligned (saves ~60px), and reduce the KPI card padding from 20/24px to 16/20px (the `.kpi` default). That brings the area bands and the first point of each area above the fold at 800px height.

**2.2 Should fix. Two month-independent values sit in a month-scoped section without saying so.**
Location: App Health Overview, "Overall rating 4.8★ from all reviews" and "App Store page check · Working".
Stepping to February 2026 changes two cards and leaves these two unchanged. Nothing says the rating is all-time or when the page was checked, so a PM reading February will assume the page check is February's.
Suggestion: overall rating subline "All time · 15,962 reviews" (real count from the fetch). Page check subline "Checked Nov 1, 2026" (date of the last check), and in the tooltip say it shows the latest check, not the selected month.

**2.3 Should fix. Link text fails contrast on the selected and hovered summary point.**
Location: User Feedback Summary, "N reviews →" (12px, `--link` #1f6fe5) on the pressed/hover background `--surface-muted` (#f2f2f3).
About 4.2:1, below 4.5:1 for small text. The pre-selected point is in this state on every page load. Suggestion: on the selected point use a 3px left border in the area color and keep the white background (the issue list already uses this pattern), or darken the link on that state to `--ink`.

**2.4 Should fix. "Read more" is decided by character count, not by what is actually hidden.**
Location: User Reviews by Issue Category, review text. `long = r.text.length > 170` decides both whether the text is clamped to two lines and whether "Read more" appears.
Nothing is ever hidden without a "Read more", but the two don't line up with the layout: on the wide panel a 171–190 character review can fit in two lines and still show a "Read more" that expands nothing; on a phone (~310px wide) a 160-character review runs to four lines unclamped while a 175-character one is clamped to two, so the list looks uneven. Suggestion: always clamp to two lines and show "Read more" only when the rendered text overflows (compare `scrollHeight` with `clientHeight`).

**2.5 Should fix. Zero is drawn as a bar.**
Location: Trends, every bar chart; `bar()` uses `Math.max(2, …)` so 0 gets a 2px bar. Visible in `trends.jpg` (TikTok Ads, Dec, Apr, Aug, Sep, Oct).
A PM reads a sliver as "a little". Suggestion: draw nothing for 0 and keep the "0" label on the baseline.

**2.6 Should fix. External links leave the dashboard in the same tab and don't say they go to Shopify.**
Location: sidebar "View app listing"; every review's "View on Shopify".
Both are plain `<a href>` with no `target`. A PM checking five reviews loses their place (month, selected category, expanded points) five times. Suggestion: open in a new tab and add a small external-link icon (↗) after the label.

**2.7 Should fix. "View on Shopify" goes to the first page of 16,000 reviews, not to the review.**
Location: every review card; `href="https://apps.shopify.com/tiktok/reviews"`.
PRD §5.8 says "Each links to the original on Shopify." Landing on the newest-first list, a PM cannot find an October review among ~7 new reviews a day. I can't tell from the materials whether Shopify offers a per-review anchor. Suggestion: link to the exact review if Shopify supports it; otherwise link to the page the fetcher found it on (with `sort_by=newest&page=N`, accepting drift) and change the label to "Find on Shopify" so the promise matches.

**2.8 Should fix. Translated reviews have no way to show the original text.**
Location: review card, "Translated from Italian · View on Shopify".
PRD and CLAUDE.md say "link to the original". The only link is the Shopify list (see 2.7), which won't show the review. For the reviews whose translations have been wrong before (Italian "importa"), the PM needs the original one click away. Suggestion: "Translated from Italian · Show original" toggling the original text in place.

**2.9 Must fix. Layout breaks between 761 and 800px, and the phone layout traps scrolling.**
Location: frame and issue section; `@media (max-width:760px)` vs flex basis 240px + 560px.
- Between ~761 and 800px the main column wraps under the sidebar while the sidebar is still `position: sticky; height: 100vh`, so the sidebar fills the first full screen. Fix: set the breakpoint to 800px, or give main `flex-basis: 0` so it never wraps above the breakpoint.
- On a phone, the category list and the review panel stack, each with `max-height: 640px` and its own scroll, inside a scrolling page: two scroll traps, each taller than most phone screens. Fix: below 760px remove `max-height` and `overflow-y` from both panels and replace the category list with a select (`catGroups` and `pickCat` already exist in the script, unused).
- Main padding is 24/32px on every width; Creator Commerce sets the phone gutter at 20px (`space-5`), the artifact rules at 16px. Fix: 16px side padding below 760px.
- The by-area chart needs 12 × (3 × 16px + gaps) ≈ 620px; at phone width the bars overflow their columns and "Nov 2025" labels overlap. Fix: below 760px default to Last 6 months, or let the chart scroll horizontally inside its card.

**2.10 Should fix. After "N reviews →", there is no way back, and on short categories the jump lands awkwardly.**
Location: "N reviews →" handler (`scrollToSel`).
In the live prototype, clicking "1 review →" on "Other general issue" scrolled to the bottom of the page; the section title was not at the top because the page can't scroll further, and the PM loses the summary they were reading. Suggestion: add "↑ Back to summary" in the "From the summary" box that scrolls back to the clicked point. On a phone, scroll to the review panel, not to the section title (see 2.9).

**2.11 Should fix. The rating chart's axis hides its range.**
Location: Trends, "Average rating, every month"; y range 4.60–4.90, ticks only at 4.70 and 4.80.
A drop from 4.83 to 4.69 fills half the chart height, which is fine for spotting change, but nothing tells the reader the axis doesn't start at 0 or even at 4.0. Suggestion: label the baseline "4.60" and the top "4.90". Also use a different hue from the "All reviews" bars (both are `--data-volume` green) so the two measures aren't read as one series.

**2.12 Consider. Hard-coded chart maxima.**
Location: Trends script; max 5% for both share charts, 15 for by-area, 25 for problem count.
April already reaches 4.4% negative share. A month above the max draws a bar taller than the plot. For development: compute the max from the data and round up to a tick.

**2.13 Should fix. ARIA tabs without tab behaviour.**
Location: issue list, `role="tablist"` per area and `role="tab"` per category.
Screen readers announce tabs and expect arrow-key movement, which isn't there, and the three tablists share one `tabpanel`. Suggestion: plain buttons with `aria-pressed` (or `aria-current="true"`) and keep the panel as a region labelled by the category name.

**2.14 Consider. The pre-selected summary point looks like a highlight.**
Location: Overview on load and after every month change; the top point is shown in the pressed state.
A PM opening the page sees one point in a gray box and may read it as "most important". Suggestion: pre-select the category in the issue list (so the right panel isn't empty) but don't mark the summary point until the user clicks one.

**2.15 Consider. Very long masked store names.**
Location: review cards, e.g. "G***********************************************n" (49 characters) in October.
The mask leaks the name length and takes a line on its own on narrow panels. Suggestion: cap the stars at 6 ("G******n"). The first and last letter still help find it on Shopify.

## 3. Consistency across pages

**3.1 Should fix. Page title doesn't match the menu item.**
Location: menu "Overview" → page title "TikTok app on Shopify · monthly report". Other pages use the menu name as title ("Trends", "Ask AI", "How it works").
Suggestion: title "Overview" with the month in the description, or keep the long title and rename the menu. I'd use "Overview" and put "Monthly report on Shopify App Store reviews of the TikTok app" in the description.

**3.2 Should fix. "Plugin" vs "app".**
Location: sidebar subline "TikTok plugin · Shopify App Store"; everywhere else "TikTok app" ("TikTok app on Shopify", "the TikTok app's page", "View app listing").
Suggestion: "TikTok app · Shopify App Store".

**3.3 Should fix. Title Case on Overview, sentence case elsewhere.**
Location: Overview section titles "App Health Overview", "User Feedback Summary", "User Reviews by Issue Category"; area name "General App Issue". Trends chart titles, How it works step titles and Ask AI card title are sentence case. Creator Commerce specifies sentence case.
Suggestion: "App health", "Summary of problems", "Reviews by issue category". (Area name "General App Issue" is decided; if it stays, it reads as a proper name, which is acceptable.)

**3.4 Should fix. Page header pattern differs on every page.**
- Overview: title, description, stepper on its own row, right-aligned.
- Trends: title, description, then date text left and range selector right.
- Ask AI: title only, no description.
- How it works: title and description with 2px gap (`span`, not `p`), max width 880px; other pages 4px gap, full width.
Suggestion: every page = title + one-line description + optional control row (context text left, control right). On Overview the left side can say "7 problem reviews in October 2026" (see Challenges) or stay empty. Give Ask AI a description.

**3.5 Should fix. Date formats.**
- Month stepper "October 2026"; KPI "Rating, October"; selected category "3 reviews in October"; Trends range "Nov 2025 – Oct 2026".
- Trends x-axis: rating and by-area charts show "Nov 2025 … Jan 2026 …"; the five other bar charts show "Nov Dec Jan …" with no year at the year boundary (`single()` uses `MON[]` only). CLAUDE.md says month names only on bar charts, but the by-area chart is a bar chart and does show years.
- Review date tag "Oct 23" with no year.
Suggestion: one rule: full month and year in headings and controls ("October 2026"), short month on axes with the year at the first month and at January, on every chart. Review dates "Oct 23, 2026", and "Edited Oct 23, 2026" when edited (counts follow the edit date, so the PM should see it).

**3.6 Should fix. Categories are ordered differently in the summary and in the list.**
Location: February 2026, TikTok Shop. Summary: S1, S6, S2, S3, S4, S5, then Shop support, then Other TikTok Shop issue (support and Other last). Issue list: S1, S6, S2, Shop support, Other TikTok Shop issue, S3, S4, S5 (count only).
The two sections sit one above the other and describe the same categories. Suggestion: use the summary's order in the list too (support and Other last).

**3.7 Should fix. "No reports this month" in three versions.**
- Summary empty area: "No reports this month." (with period)
- Issue list empty area: "No reports this month" (bold, no period), then "Categories: Pixel and catalog issues, …"
- Issue list partly empty area: "No reports this month: Policy enforcement and suspensions, …"
Suggestion: one phrase, see 5.4, used in all three.

**3.8 Should fix. Number formats.**
Overall rating "4.8★" (1 decimal) next to "4.78★" (2 decimals); How it works "93%" next to PRD's 93.2%; shares "2.2%" one decimal. Suggestion: ratings always 2 decimals (4.80★ would look odd, so keep the all-time card at 1 and label it as all-time, see 2.2; or show both at 2 decimals). Percentages: whole numbers on How it works, one decimal on shares. Note the choice once in the build notes.

**3.9 Consider. Card widths.**
Overview and Trends cards fill the width; Ask AI card max 640px; How it works max 880px. Fine for reading pages, but the jump is visible when switching menus. Suggestion: one reading width (880px) for both Ask AI and How it works.

## 4. Room for Ask AI and How it works

**Navigation.** Four items in a sidebar leave plenty of room. Keep "Ask AI" in the menu with the "Planned" tag; the tag also appears on the page, which is enough. Don't add more top-level items for future features; put them inside pages.

### Proposed frame: Ask AI

Draw these now, disabled, so the space and the promise are visible:

1. **Header** (same pattern as other pages): "Ask AI" + "Ask about merchant reviews on this site. Answers cite the reviews they come from."
2. **Scope line** under the input, always visible: "Searches the 1,798 reviews with text from Nov 2025 to Oct 2026 (real figure from the database). Does not know about support tickets, Seller Center data or anything outside these reviews."
3. **Input** with a send button (disabled, "Planned" tag). Two optional filters as chips: month range and area. Default = all months, all areas.
4. **Example questions** as clickable chips (disabled now), not a bullet list. Keep the current three; replace "What do merchants say about TikTok Ads setup?" with one that shows a comparison the summary can't give, e.g. "Which problems came up in more than one month?"
5. **Answer area**: answer text with numbered citations [1] [2]; under it, the cited reviews rendered with the same review card as the Overview (stars, date, masked store, text, "Read more"), so one component serves both. Footer line: "Answer written by AI from N reviews. Check the reviews before acting on it."
6. **Empty and failure states**: "No reviews mention this" (with a suggestion to widen the range), "Couldn't answer right now".
7. **Entry points from Overview**: a small "Ask about this →" text link in the "From the summary" box and next to each category title in the review panel, opening Ask AI with the month and category pre-filled ("What else do merchants say about Product sync and mapping in October 2026?"). This is how most PMs will arrive.

### Proposed frame: How it works

The four numbered steps are the right backbone and readable for a PM. Changes:

1. **Fix the subtitle** (see 5.9).
2. **Add a short "What counts as a problem" box** at the top, the same definition as on Overview and Trends, with the two exceptions (support complaints, privacy worries). This is the question PMs ask first.
3. **Step 2: add the category list.** A compact three-column table (one per area) with each category's name and one-line definition. Today no page defines "Setup complexity and interface" or "Support, area unclear". Link category names in the issue list to this table (or show the definition in a tooltip there).
4. **Steps 3 and 4: make every metric card read the same way:** big number, plain meaning, "x of y", target, and a status word ("Meets target" / "Below target"). Coverage (78%, target 80%) must be visibly below target; today it looks the same as the others.
5. **Add one "Limits" line per step**, using numbers already in the PRD: step 3, "Most test reviews were older than 12 months; answer key drafted by Claude Opus and checked by the project owner." Step 4, "Checked by Claude Opus, not by people; its scores agreed with the owner's on 84% of a 20-point sample."
6. **Add a short step between 3 and 4, or a note in 3: translation and privacy.** "Non-English reviews are translated by Claude Sonnet. Store names are partly hidden."
7. **Footer:** "Last updated" date and a link to the PRD or repository for people who want more.

## 5. Copy

**5.1 Must fix. Counts on Overview never say "problem".**
Location: summary area bands "6 reviews", "0 reviews"; issue list bands "6 reviews"; category header "3 reviews in October".
On the same screen the KPI says "from 224 reviews". "TikTok Shop · 6 reviews" reads as "TikTok Shop got 6 reviews". Trends uses "Reviews reporting a problem". Suggestion: "6 problem reviews" in bands; "3 problem reviews in October 2026" in the category header. Use the same term on Trends titles (see copy doc).

**5.2 Must fix. Counts add up differently with no explanation.**
Location: October 2026. Area bands: TikTok Shop 6 + General App Issue 2 = 8; Trends says 7 problem reviews in October. TikTok Shop's points: 3 + 2 + 2 + 1 + 1 = 9 reviews, band says 6. Trends by-area has a tooltip for this; Overview has none.
A PM checking the numbers will think the tool is wrong. Suggestion: one ⓘ next to the band count in the summary: text in the copy doc. Remove the duplicate tooltip on the Trends by-area chart (its caption already says it).

**5.3 Must fix. "A problem" is defined three different ways, and none states the real rule.**
- Overview: "points to a clear, actionable issue, not just general complaints or praise."
- Trends: "points to a specific, actionable problem … General praise, vague complaints and reviews without text are not counted."
- How it works: "decides whether it reports a clear problem".
The classifier also counts every support complaint and every data-privacy worry, even vague ones (PRD §5.5). The prototype shows exactly such points ("Merchants worry TikTok Shop wants their money and data"), which contradict "not just general complaints". Suggestion: one definition, reused verbatim, in the copy doc.

**5.4 Should fix. "No reports this month" collides with "monthly report".**
The product calls each month a "report". "No reports this month" can be read as "this month's report wasn't generated". Suggestion: "No problems reported this month."

**5.5 Should fix. Internal area name leaks into a category name.**
Location: issue list, TikTok Ads empty line: "Marketing support and other". "Marketing" is the internal area name; the page says "TikTok Ads". Suggestion: "Ads support and other". Similarly "Support, area unclear" uses "area", which the page never defines; suggest "Support, unclear if Shop or Ads". (Display names only; IDs unchanged.)

**5.6 Should fix. Header description repeats the title.**
"TikTok app on Shopify · monthly report" / "Shopify App Store reviews of the TikTok app, sorted by issue and summarized every month." Both lines say TikTok app, Shopify, monthly. See copy doc.

**5.7 Should fix. Internal copy on a control.**
Location: Trends, "Custom" segment, `title="Not in this mockup"`. "Mockup" is an internal term. If Custom ships later, the tooltip should say "Coming soon"; if not in the MVP, hide it.

**5.8 Should fix. Said twice on the by-area chart.**
Caption ends "One review can count in more than one area." and the ⓘ says "One review can mention problems in more than one area, so the areas can add up to more than the total." Keep the caption; delete the tooltip, or the other way around.

**5.9 Must fix. How it works subtitle is wrong.**
"How reviews become the summary on the Overview page, and how well each step was measured." The page shows how well each step *performed* when tested, not how well it was measured.

**5.10 Should fix. Metric labels on How it works.**
- "of real problems found (82 of 88)" is the only card with counts. Add "82 of 83" and "74 of 81" to the others (PRD §4).
- "flagged reviews" introduces a new verb; the rest of the site says "picked out".
- "put in the right areas" overstates the metric: it checks that every area the reviewer tagged got at least one category; extra areas don't count against it. Suggest "reached every area they belong in".
- "flag a shared problem only when it is" is unclear. Suggest "say 'several merchants' only when 3 or more reviews share the problem".
- "Checked by Claude Opus on 59 points from 6 months never used to write the prompt" uses "prompt", an internal term. Suggest "never used while writing the instructions".

**5.11 Should fix. Step 2 uses "snippets".**
"526 reviews were split into 200 short problem snippets, grouped by meaning, named with Claude, then reviewed by hand." "Snippets" is an internal term, and the ratio (526 → 200) reads oddly without saying most reviews had no problem. See copy doc.

**5.12 Should fix. The same fact in two forms.**
How it works: "About 30% of reviews have written text"; Trends: "About 3 in 10 include text". Pick one ("About 3 in 10").

**5.13 Consider. Review ID is the most prominent item in a review header.**
Location: review card, "#2405694" in 500 weight. It means nothing to a PM. Keep it (decided) but in muted small text after the store name.

**5.14 Consider (content, not design). A single-review point reads like several.**
Location: October 2026, Seller verification and approval, 1 review: "Merchants report documents rejected, verification loops, AI denials and slow or repeated shop reviews before approval." The one review describes multiple AI review rounds and a denial; "documents rejected" and "slow" are not in it. The owner accepted plural "Merchants" (Nov 6), so the wording is decided; but this point also adds details. Worth checking on the real build; the "1 review →" link right under it is the safeguard, so keep it close to the text.

**5.15 Consider. The summary description is long for its job.**
"Specific problems merchants raised this month, picked out by AI as worth the product team's attention. A review is included when it points to a clear, actionable issue, not just general complaints or praise." Two sentences at 12px. The content is decided; a tighter version is in the copy doc, with the full definition in an ⓘ.

## 6. Tooltips and copy

See `docs/copy-and-tooltips-2026-11-07.md` (one row per string, grouped by page).

## 7. Nice-to-have features

PRD lists I would do first: **Email digests (Roadmap 3)**, because the user opens the site once a month and needs a reason to; it's cheap with a static site (one email with the summary points and a link per area). Then **"Needs attention" (Backlog 1)**, since "is this new?" is the first question a PM asks after reading a point.

| Feature | User problem | Value | Effort | Risks |
| --- | --- | --- | --- | --- |
| Category definitions in place (ⓘ on each category name, linked from How it works) | PM sees "Setup complexity and interface" and doesn't know what goes there or why a review landed there | Trust in the grouping; fewer "this is miscategorized" questions | Small (definitions exist in `docs/categories_v3.md`) | None |
| "Copy point with links" on each summary point | PM wants to paste a finding into Slack, a doc or a ticket | Moves findings into the team's workflow without the write-back feature | Small | Pasted text loses the masking context; include masked names only |
| Month-to-month sparkline per category in the issue list (last 6 months, tiny bars) | "Is this category growing?" requires leaving for Trends, which has no per-category view | Answers the spike question visually without the backlog's labelling logic or evaluation | Medium | Small counts (1–3) make lines noisy; show counts, not lines |
| Per-category trend on the Trends page (select a category) | Trends only splits by area | Lets a PM owning one area track their categories | Medium | Same small-number noise |
| Filter reviews by star rating or country in the review panel | BD preparing a partner or regional conversation wants UK or 1★ only | Faster drill-down | Small | Country filter + masked names could narrow to identifiable stores in small markets; keep masking |
| "Report a wrong category" link on each review (stored to a file the owner reviews) | PM spots a misfiled review and has nowhere to say so | Free labels for the next test set; trust | Medium (needs somewhere to write, the site is static) | Labels from untrained users must not enter the answer key without owner review (CLAUDE.md labeling rules) |
| Permalinks: URL includes month and selected category (`#2026-10/S4`) | PM wants to share "look at this" with a colleague | Shareable evidence; works with email digests | Small | None |
| Data freshness line in the sidebar ("Data to Oct 31, 2026 · updated Nov 5") | PM can't tell whether the latest month is complete | Prevents wrong conclusions from a partial month | Small | None |

## Challenges to decided items

**C1. No overall problem total on Overview.** (CLAUDE.md: "no overall total".)
Reason: the month's single most useful number for a PM ("7 problem reviews in October 2026, down from 7 in September") appears only on Trends. Without it, the area bands invite adding them up (6 + 0 + 2 = 8 ≠ 7), which is the confusion in 5.2. Cost of keeping: a PM's first number has to be computed or looked up on another page, and the sum will be wrong. Low-cost alternative: show it as plain text in the header row left of the stepper ("7 problem reviews this month"), not as a fifth card.

**C2. Four differently tinted KPI cards (mint, teal, peach, lilac).** (CLAUDE.md, "Look".)
Reason: teal and peach are also the TikTok Shop and TikTok Ads band colors, two rows below. "Overall rating" in teal and "Rating, October" in peach suggest Shop and Ads. Cost of keeping: a color code that means area in one section and nothing in the next. Alternative: all four cards on `surface-subtle`, or all on mint (the "health" color), keeping the tinted-panel look from the design system.

**C3. Top 4 points, then "Show N more", also when N is 1.**
Reason: in October, TikTok Shop shows "Show 1 more"; the button takes almost the space of the hidden point. Cost of keeping: an extra click for one line, every month an area has 5 points. Alternative: show all points when only one would be hidden (threshold "top 4 unless 5").

**C4. The red "View app listing" as the sidebar's one prominent button.**
Reason: the brightest element on every page is an exit link to a page PMs rarely need; it draws the eye before the data. Cost of keeping: attention pulled to the sidebar on every visit. I understand it's decided as the only red element; an alternative that keeps it visible is the outline style (`dk-btn`, already in the source) with the red reserved for a future real action (for example "Ask AI" once built).
