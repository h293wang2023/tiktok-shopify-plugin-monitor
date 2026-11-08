# Brief for the design and content review (sub-agent prompt)

You are a senior product designer and content designer. Review the current design of a dashboard prototype and write two documents. You give opinions only: do not change any file except the two you write, and do not publish, edit or comment on any artifact.

## The product

**App Review Monitor** is a monthly report on what merchants say about the TikTok app in its Shopify App Store reviews (about 16,000 public reviews, 4.8★, several new ones a day).

- **Users:** TikTok product managers who own the app or work with it, plus partnership BD. They are busy, data-literate and know TikTok's products, but they did not build this tool and don't know its methods. They open it about once a month, scan for what went wrong, and drill into reviews to check.
- **What it shows:** AI picks out reviews that point to a specific, actionable problem, files them under 16 issue categories in three areas (TikTok Shop, TikTok Ads, General App Issue), and writes one short summary point per category per month. Pages: Overview (one month), Trends (12 months), Ask AI (planned, not built), How it works (method and measured test results).
- **Owner's stance on design:** it doesn't need to be fancy. It must be clear, consistent and correct. It is styled with the owner's design system, Creator Commerce, adapted to a data-dense internal tool.

## Materials

Read all of these before writing anything.

0. **The live prototype, if you have browser tools (Claude in Chrome).** Open https://claude.ai/artifact/LG3vZJhGHEZcRh6WSU8y9L (the owner is signed in). It's a design canvas with many boards: use only the board titled "App frame v3 — Overview, Trends, Ask AI, How it works…". Click the play button above that board and choose "Play full screen", then click through it to check the interactions described below. The back arrow at the top left returns to the canvas.
   - Look and click only: do not comment, edit, draw, move boards, share, duplicate or publish anything.
   - Open your own tab and close it when you're done.
   - If the browser isn't available or the page won't load, skip this and work from the materials below. Say in your report which way you reviewed.

1. **The prototype source:** `/private/tmp/claude-501/-Users-hejinwang-Claude-Projects-tiktok-shopify-plugin-monitor/419b043d-a75b-4bae-a025-6093321b7ee3/scratchpad/live/project/App-v3.dc.html`. It's an HTML page with template bindings (`{{…}}`, `sc-for`, `sc-if`) and a script at the bottom holding the real data for three months (February, June, October 2026) and 12 months of trends. Read the markup for structure and copy, and the script for every computed text (labels, counts, chart descriptions).
2. **Screenshots** of the live prototype in a 1280px browser window (the sidebar takes 240px), in `docs/images/`. Open them to see the actual rendering:
   - `overview.jpg`: Overview, top of the page.
   - `summary.jpg`: the summary section. At this window width it shows two columns, with General App Issue under the shorter one; on a wider window the three areas sit side by side.
   - `reviews.jpg`: the issue section, after clicking a summary link.
   - `trends-top.jpg` and `trends.jpg`: Trends, top and lower charts.
   - `ask-ai.jpg`: the Ask AI placeholder.
   - `how-it-works.jpg`: How it works, lower part.

   No phone-width screenshot could be taken. Judge the phone layout from the source: the `@media (max-width:760px)` rule and the flex-wrap layouts.
3. **The decided design**, in the project folder `/Users/hejinwang/Claude/Projects/tiktok-shopify-plugin-monitor/`:
   - `CLAUDE.md`, section **Dashboard**: every design decision so far, with dates and reasons.
   - `docs/PRD.md`, §5.8 (dashboard requirements), §3 (users), §4 (success metrics), and the Nice to have, Backlog and Roadmap lists in §5.
4. **The design system:** the Creator Commerce README and tokens. If you have an Artifact tool, read `project/README.md` and `project/tokens.json` from https://claude.ai/artifact/3J8XjcWyeZKFVi75MKopro. If not, use the token values already copied into the `:root` block at the top of the prototype source.

## How the prototype works

The screenshots are still images, so here is what's on each page from top to bottom, what each control does, and which states the prototype data can show. Check the source to confirm details.

### Frame (every page)

A black sidebar on the left: logo, "App Review Monitor", "TikTok plugin · Shopify App Store"; menu: Overview, Trends, Ask AI (with a "Planned" tag), How it works; the red "View app listing" button right under the menu (opens the Shopify listing). The sidebar stays fixed while the page scrolls. The active menu item is highlighted. Below 760px the sidebar moves above the content and scrolls with it.

### Overview page (`overview.jpg` → `summary.jpg` → `reviews.jpg`, top to bottom)

1. **Header:** title "TikTok app on Shopify · monthly report", a one-line description, then the month stepper (‹ October 2026 ›) on its own row, right-aligned. The stepper changes every section on this page.
2. **App Health Overview:** four tinted cards. App Store page check has an ⓘ tooltip.
3. **User Feedback Summary:** area columns, each headed by a tint band with the area name and its number of problem reviews; under it, summary points ("**Category name** · point text", then a "N reviews →" link).
4. **User Reviews by Issue Category:** left, a category list grouped by area; right, the selected category's reviews. Both panels have a fixed height (640px) and scroll on their own.

### Interactions

| Control | What it does |
| --- | --- |
| Month stepper ‹ › | Moves between the months loaded in the prototype: February, June and October 2026 (the real product steps through every month). All Overview sections update; summary expansions reset. Disabled at the first and last month. |
| "Show N more" / "Show less" | Expands or collapses one area's summary points. Areas expand independently. |
| "N reviews →" on a summary point | Scrolls the page down to User Reviews by Issue Category, selects that category in the left list (the list scrolls to it if needed), highlights the point in the summary, and shows the point's text in a "From the summary · <area>" box above the reviews. On first load, the top point is pre-selected this way. |
| A category in the left list | Shows its reviews on the right, without the summary box. |
| "Read more" / "Show less" on a review | Expands a review longer than about 170 characters, otherwise clamped to two lines. |
| Review paging | Previous and next buttons appear when a category has more than 10 reviews. No category in the prototype data has that many. |
| "View on Shopify" | Links to the review list on Shopify. |
| ⓘ icons | Show a tooltip on hover or focus (App Store page check; the by-area chart). |
| Trends: Last 6 months / Last 12 months | Switches the range of every chart. "Custom" is disabled in the prototype. |
| Narrow window | The summary drops from three columns to two, with General App Issue under the shorter column (measured, so it follows Show more and Show less); one column on a phone. At the 1280px window of the screenshots, it already shows two columns. |

### Trends page (`trends-top.jpg` → `trends.jpg`)

Header as on Overview: title, description, then the date range on the left and the range selector on the right of one row. Charts from top to bottom, each a card with a one-line explanation: average rating (line, full width); all reviews (full width); negative reviews and their share (side by side); problem reviews and their share (side by side); problem reviews by area (grouped bars, full width).

### Ask AI page (`ask-ai.jpg`)

A placeholder only: title, one card with a "Planned" tag, a sentence on what it will do, and three example questions. Nothing is interactive.

### How it works page (`how-it-works.jpg` shows the lower part)

Four numbered cards from top to bottom: collect reviews; build the issue categories; find problems in each review (with three measured results); summarize each month (with four measured results). Read the source for the full text.

### States the prototype data can show

| Month | Problem reviews | What you can see |
| --- | ---: | --- |
| October 2026 (default) | 7 | TikTok Ads empty ("No reports this month"); TikTok Shop with 5 points, so "Show 1 more"; translated reviews (Spanish, Italian); long reviews with "Read more" |
| February 2026 | 13 | TikTok Ads with a single point; TikTok Shop with 8 points ("Show 4 more"); General App Issue with 5 points, including a support point that sorts last |
| June 2026 | 20 (busiest month of the year) | Every area has reviews; a category with 7 reviews; 6 translated reviews |

**Not in the prototype yet** (to be drawn after this review, so don't report them as missing): a month with no problem reviews at all, a failed summary, a category with more than 10 reviews, very long category names, and a phone-width board. You may suggest how they should look.

## Decisions already made

The owner made these decisions after several rounds of review. Don't argue for reversing them in the main findings. If you strongly believe one is wrong, put it in the separate section "Challenges to decided items", with your reason and the cost of keeping it.

- The summary sits above the issue section on the Overview page, never side by side.
- Area display names: TikTok Shop, TikTok Ads, General App Issue. Area colors: pale tint bands; bars in the same hues, desaturated.
- Each area shows its top 4 summary points; support and "Other" points always go last, so they are hidden first.
- A summary point links to its reviews with "N reviews →". The link selects the category in the issue section and shows the point above its reviews.
- No month-over-month change on the monthly rating card.
- The only red element is the "View app listing" button, which stays visible in the sidebar.
- Chart captions explain the concept for a PM new to the data; they don't read out the numbers.
- No "needs attention" or spike labels for now (backlog).

## What to review

### 1. Positioning and style

Do the overall look and tone fit this product: an internal monthly report for PMs, not a marketing site and not a consumer app? Does anything look like the wrong kind of product, or pull attention away from the data?

### 2. Design basics

Point out anything that clearly breaks common design practice. Check:
- Visual hierarchy: what the eye lands on first, and whether that's the most important thing.
- Alignment and spacing.
- Type sizes and weights; contrast and accessibility (text at least 4.5:1, graphics at least 3:1); color meaning.
- Click targets; scrolling inside scrolling panels.
- Empty and long content.
- Phone width.
- Chart basics: axes, labels, scales, legends, and comparisons that mislead.

Not about taste: only things a design lead would ask to fix.

### 3. Consistency across pages

Compare Overview, Trends, Ask AI and How it works:
- Page headers and section titles.
- Card styles and spacing.
- Controls: the month stepper vs the range selector, button styles.
- Number formats, date formats, capitalization and terminology (for example "reviews" vs "problem reviews", "area" names, "month" wording).

List every inconsistency with its location.

### 4. Room for Ask AI and How it works

Both pages exist only as frames. Check:
- Does the navigation and page structure leave a sensible place for them to grow?
- **Ask AI** will answer questions only from the reviews on this site, with links to the reviews behind each answer. What should the frame already show or reserve: input, example questions, answer area with citations, scope note? How should it connect to Overview, for example asking about a category or a month?
- **How it works** should stay understandable to a PM while showing real measured results: is the current structure right?

Propose a frame, not a full design.

### 5. Copy

Check every visible string, including computed ones in the script:
- Is it clear to the user described above?
- Does it earn its place?
- Is anything repeated, said twice in different words, or contradicted elsewhere? Examples to look for: a count described differently in two places; a section description that repeats its title; a claim on How it works that doesn't match the numbers or the rest of the page.
- Are there internal terms a PM wouldn't know?

### 6. Tooltips, explanations and copy suggestions

Find where a user would need a tooltip or a short explanation: terms, metrics, how a number is counted, what "a problem" means, why counts can differ between sections. For each one, write the exact suggested text in English. Also rewrite any copy you flagged in item 5. This goes into its own document (see Output).

### 7. Nice-to-have features

Suggest features that would make the product more useful to its PMs. For each, give the user problem, the value, rough effort (small, medium, large) and any risk (cost, accuracy, privacy). Read the PRD's Nice to have, Backlog and Roadmap lists first. Don't repeat them; you may say which of them you would do first and why.

## Output

Write two Markdown files, in English, in `/Users/hejinwang/Claude/Projects/tiktok-shopify-plugin-monitor/docs/`.

**1. `design-review-2026-11-07.md`**
- A summary at the top: overall verdict in 3–5 sentences, and the top 5 changes you would make.
- Findings for items 1–5, grouped by item. Each finding has:
  - Severity: **Must fix**, **Should fix** or **Consider**.
  - Location: page, section and element; quote the copy if it's about text.
  - What's wrong, and why it matters to this user.
  - A concrete suggestion.
- The proposed frames for Ask AI and How it works (item 4).
- Nice-to-have features (item 7), as a table.
- Separate section: "Challenges to decided items" (may be empty).

**2. `copy-and-tooltips-2026-11-07.md`**
A table with one row per item: location, current text (or "none"), suggested text, type (tooltip / inline explanation / rewrite / delete), and reason. Group the rows by page.

## Rules

- Base every finding on what you actually read or saw. Quote copy exactly. Don't invent data, user research or metrics. If something can't be judged from the materials (for example how a click feels), say so instead of guessing.
- Be specific and brief. No generic advice such as "improve visual hierarchy" without saying where and how.
- Prefer the simplest fix that works, and suggest only changes that fit the existing design system.
- Remember the user is a PM who opens this once a month, not a data scientist and not a merchant.
- When you finish, reply with only the paths of the two files and your top 5 changes.
