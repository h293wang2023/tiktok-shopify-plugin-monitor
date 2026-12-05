# Design and copy standards

The owner's standards for UX design, page copy and design critique, drawn from the Overview and Trends rounds (Nov 7–10, 2026). Read this before any UX design, copy writing or design critique in this project. Each rule names the case it came from, so a new case can be judged by the same reasoning.

Not covered yet: Ask AI and How it works pages.

## 1. How we work on design and copy

1. **Copy is approved before it goes on the page.** Write the new copy first, as a table (current → proposed) with one line of reasoning per change, and apply it only after the owner approves. Example: the Trends chart descriptions were drafted, approved ("照草稿改"), then applied.
2. **Ask before product judgments.** Placement, what a number means, what is shown or hidden: offer 2–3 options with a recommendation and wait. Don't decide silently.
3. **A canvas comment with only text is the replacement text.** Apply it literally (e.g. comment "Summary point" on the "From the summary" label → the label becomes "Summary point"). If the target is unclear, apply the literal reading and say so.
4. **Change only what was asked.** If a related change looks right (e.g. a redundant tooltip, Title Case on another heading), ask, don't do it.
5. **Verify every change in the browser and say what was not verified** (e.g. "wide screens beyond 1570px not checked", "phone width not checked").
6. **Record each decision** in CLAUDE.md (Dashboard section) with the date and "owner" as the source.

## 2. Copy

### Voice
- **Professional and plain.** Say what a thing is or measures, in neutral words a PM understands at once. No casual phrasing ("picked out" → "identified"), no blame, no "the author".
- **No internal language.** No pipeline or project terms (period, layer, recall, plugin, snippet). The product is "the TikTok app", never "plugin". Exception: the How it works page says "the TikTok plugin" in its own copy, so readers don't take "TikTok app" for the consumer TikTok app; every other page keeps "app" (owner, Dec 4, 2026).
- **No internal facts or reasoning on the page.** Don't explain how we process data or why a chart exists. Cut: "About 3 in 10 include text; only those can describe a problem", "so busy and quiet months can be compared".
- **One sentence, complete.** Not a run of questions ("does the page open, and do the Install links work?" → "Every month we check that … opens and its Install links work.").

### Titles and labels
- **Titles name the thing, nothing else.** No commas, no "every month", no method ("Average rating, every month" → "Average rating"; "Reviews reporting a problem, by area" → "Reviews reporting a problem by area").
- **Section titles say what the section holds, from the reader's side**: "Summary of problems", "Merchant reviews by issue category" (not "User Feedback Summary", "User Reviews by …"). Sentence case.
- **Page title = menu item** ("Overview", not "TikTok app on Shopify · monthly report").
- **Put the scope in the label**, not under the value: "Rating, October 2026", "Negative reviews (1–2★), October 2026".
- **The line under a number says what it covers**, with the denominator: "Average of 224 reviews posted or edited in October 2026", "2.2% of all 224 reviews", "All time · 15,962 reviews".
- **Plain display names over internal ones**: M3 shows as "Ads support and other".

### Descriptions of charts and metrics
- **Say what the chart measures, in one sentence, in a shared pattern** so sibling charts read alike:
  - count: "Number of 1- and 2-star reviews posted or edited each month."
  - share: "1- and 2-star reviews as a percentage of all reviews each month."
  - average: "Average star rating of reviews posted or edited each month."
- **Keep only notes the reader needs to read the chart correctly** (e.g. "A review describing problems in more than one area is counted in each", so bars that add up to more than the total don't look like an error).
- **Credit AI where AI made the call**, with the same verb everywhere: "as identified by AI" (Trends), "identified and summarized by AI" (Overview summary; owner, Nov 11, 2026).

### Definitions and tooltips
- **Definitions live in an ⓘ, not on the page**, and use the same words everywhere they appear (the problem-review definition is identical on Overview, Trends and How it works).
- **Don't repeat in a tooltip what the visible text already says.** The by-area chart lost its ⓘ once its description covered the same point.
- **Disabled controls explain themselves**: the grayed › shows "No later month yet".

### States and wording of absence
- **Empty means "nothing happened", never "nothing loaded"**: "No problems reported this month." ("No data" reads as a missing report.)
- **An empty month says so and offers a way on**: "No problems reported in October 2026." plus a button naming the target ("See September 2026, the latest month with problems"); sections with nothing to show are hidden.
- **A failed step says what is missing and what still works**, in neutral words, not red: "The summary for October 2026 isn't available right now. All 7 problem reviews are listed below by category."
- **Counts name their unit**: "6 problem reviews", not "6".

### Dates
- Headings and controls: full month and year ("October 2026").
- Chart axes: short month, with the year on a second line under the first month and under January.
- Review rows: date with year ("Oct 23, 2026"), "Edited Oct 23, 2026" when edited.

### Trust, privacy and disclaimers
- **Portfolio disclaimer on every page** (sidebar bottom, small muted text): "Independent portfolio project, not affiliated with TikTok. Uses only **public reviews** from the Shopify App Store, no TikTok internal data." Avoid words like "confidential" that hint at access to private data.
- **Mask store names**: first and last letter, at most 6 stars between ("G******n"), so length doesn't leak.
- **Don't offer a link or claim we can't make accurate.** The per-review "Find on Shopify" link was removed because it landed on the wrong page.

## 3. Visual design

### System
- **Design system tokens only** (Creator Commerce). A color or component outside the system is listed for the owner, who decides whether it goes back into the system.
- **Compact sizes for a data tool**: body 14px; every in-page control a 36px rectangle with 8px corners; pills only in the sidebar.
- **One red button** (the main action, "View on Shopify"). Red means "act" or "attention", nothing else.
- External links open in a new tab and show ↗.

### Color
- **One color, one meaning.** Don't reuse a hue for a different concept: KPI cards don't use the TikTok Shop / TikTok Ads tints; the rating line is amber, not the green of the "All reviews" bars.
- Data colors are mid tones with ≥ 3:1 contrast on white; tints are for backgrounds only.
- **Don't borrow a tint that means something on another page.** How it works first marked the monthly report, Ask AI and testing with the Overview KPI tints (mint, lilac, pale amber); the owner chose plain gray panels instead, with black tags naming the parts (owner, Dec 4, 2026).

### Layout
- **Notes about the mockup stay off the mockup.** Draft status, "placeholder" and similar notes go on the canvas as a sticky next to the board, not inside the page (owner canvas comment on the Ask AI draft, Nov 13, 2026).
- **Stack sections top to bottom**; don't put unrelated sections side by side.
- **Controls sit on their own row, right-aligned**, under the title and description.
- **Keep paired charts together**: count and share of the same thing share a row; at most two charts per row at any width; overview charts span the full width.
- **Keep the main action reachable**: the sidebar is fixed so "View on Shopify" and the disclaimer stay on screen.

### Charts
- A zero value draws no bar, only its "0" label.
- Label both ends of a narrow axis (rating 4.60–4.90).
- Grouped bars, not stacked, when one item can belong to several groups.

### Disclosure and density
- **Show everything when it fits; fold only when it doesn't.** "Read more" appears only when the panel overflows, and then only for reviews longer than 6 lines (folded to 4).
- **Top items first, "Show N more" for the rest**; support and "Other" always last, so they fold first.
- **Narrow screens get a different control, not a squeezed one**: the category list becomes a dropdown when two panels don't fit (measured width, not a fixed breakpoint).

### Tooltips (mechanics)
- The ⓘ sits inline with the text it explains, the same size as that text, not dropped below it.
- No question-mark cursor on hover.
- The tooltip opens toward the free side so a card edge never cuts it off.
- Use the custom tooltip, not the browser's native `title` (unstyled and slow).

## 4. Design critique

When reviewing a design (own work or a review agent's), check it against this file, then:
- Order findings by severity, each with where it is, what's wrong, which rule it breaks, and a concrete fix.
- Keep challenges to already-decided items separate from findings, and say what new evidence justifies reopening them.
- Mark what was looked at but not clicked or not checked at other widths.
- Give the owner the findings to choose from; apply nothing until the owner picks.
