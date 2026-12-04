# Ask AI design and content review (Dec 3, 2026)

Reviewer brief: `docs/ask-ai-design-review-brief.md`. Opinions only; nothing was changed on the canvas or in any other file. Copy rewrites are collected in `docs/ask-ai-copy-2026-12-03.md`.

Sources: the live canvas https://claude.ai/artifact/Br2tWAVBnSZgjReuMd41w2 (played "Try · first screen with a question box" and "Clickable · questions stack like a chat (Q3b, chosen)" full screen in Chrome at 1500 × 812, i.e. about 685px of page height under the canvas toolbar), the board sources in the scratchpad (`AskAI-L1-landing`, `AskAI-Q3b-stack`, `AskAI-S2-loading`, `AskAI-S3-error`, `AskAI-S5-answer`), `eval/experiments/DEMO-1/demo_answers.json`, `docs/design-standards.md`, `CLAUDE.md` (Dashboard and the Ask AI status bullets) and `docs/PRD-ask-ai.md`.

## Summary

The page already does the hard part well: the answer format (numbered citations with a preview, review rows with stars, date, masked store and country, a "Written by AI" line) is trustworthy and readable, and the first-screen board makes the demo's purpose clear in a few seconds. The problems are mostly consistency and edge-of-layout issues that a hiring manager clicking around would notice: the five questions appear in two different wordings and orders, the two disabled question boxes look and read differently, the approved demo note was replaced on the new board by a version that drops "checked", two published answers point the reader to the wrong page or an unstated period, and the one-panel layout has no plan for phones. None of these needs a redesign; each is a small, local fix.

**Top 5 changes**

1. **One wording and one order for the five questions everywhere.** The conversation-view cards on the Try board paraphrase the questions ("Why can't merchants connect TikTok?", "Top problem reported in Q3 2026?") and change their order, while the bubble shows the full question. The visitor clicks one sentence and "asks" another.
2. **Fix two published answers before they go live.** D34 ends "For monthly counts, see the Trends page.", but Trends has no counts by category; D05 answers 1, 4 and 5 say "in 2026" while the data now runs to November 2026 and the counts stop at October.
3. **One disabled question box, one note.** Use a single component and placeholder on the first screen and in the conversation, give the placeholder readable contrast, and restore the approved demo note ("…checked before publishing"), which the Try board replaced.
4. **Plan the narrow-screen layout of the one-panel design.** Below 700px the five cards stack, and with the question box and note they fill most of the panel, inside a page that also scrolls. Use the page scroll and a compact question picker on narrow screens.
5. **Make long answers lighter.** Fold reviews longer than 6 lines to 4 with "Read more" (the Overview rule), drop the repeated count from the "Written by AI from 6 reviews" line, and show a visible "Ask AI" title in the conversation header.

---

## 1. Positioning and first impression

### Must fix

**1.1 The Try board changed the approved demo note and lost "checked".**
- Where: Try board, first screen and conversation view, small muted line under the box: "This demo shows answers the AI wrote ahead of time from real merchant reviews."
- What's wrong: the owner-approved note (Nov 13, kept on the Q3b and C boards) is "Each answer was generated in advance by the same AI pipeline and checked before publishing." The new line drops "checked", which the PRD requires ("a note that the demo is limited for security and budget and that every answer was generated in advance and checked", `docs/PRD-ask-ai.md`, Must have: the public demo). "Checked" is the trust signal a hiring manager is looking for. No CLAUDE.md bullet records the change.
- Rule: Copy is approved before it goes on the page (standards §1.1); change only what was asked (§1.4).
- Fix: use one note on every board. If the owner wants to lose "pipeline" (an internal word, §2 Voice), suggested: "Each answer was generated in advance from the reviews on this site and checked before publishing." Otherwise restore the approved line as is.

### Should fix

**1.2 The first screen doesn't say what the page is called or which reviews it covers.**
- Where: Try board, first screen. The heading is "What would you like to know about merchant reviews?"; the "Ask AI" title and description are hidden; in the conversation view "Ask AI" is a screen-reader-only heading and the header holds only "New chat".
- What's wrong: in 10 seconds a PM sees "merchant reviews" with no product named. The sidebar disclaimer helps, but the page itself never says "Ask AI" or "TikTok app". CLAUDE.md (Dec 3) says the conversation header shows a 44px bot avatar; the live board and the source show no avatar, so the conversation view has no heading or identity at all.
- Rule: Page title = menu item (§2 Titles and labels).
- Fix: keep the centered first screen, but name the product in the heading ("What would you like to know about merchant reviews of the TikTok app?") and put a small visible "Ask AI" label with the avatar in the conversation header (left or centered, 16px display font). That satisfies the page-title rule without bringing back the big title row.

**1.3 "Reading the reviews…" contradicts the note that answers were written ahead of time.**
- Where: loading state, all boards: "Reading the reviews…" for 2.5 s; note below the box says the answers were written in advance.
- What's wrong: a hiring manager who reads both lines sees a staged delay described as live work. The 2.5 s duration is decided; the wording is draft.
- Fix: "Loading the answer…" (honest in the demo, still right in the real product). See also Challenges.

### Consider

**1.4 A greeting as the first suggested question.** "Hi! What can you help me with?" sits first among data questions and is the only one with "Hi!". It works as the way into the introduction, but it reads as a chat-bot gimmick next to four analyst questions. Consider "What can you help me with?" on the card (the answer's greeting still works). This is a question-text change, so it needs the owner's OK.

---

## 2. First screen (Try board) vs opening reply on load (Q3b board)

Not decided; trade-offs only, with a recommendation at the end.

| | Try: first screen with a question box | Q3b: opening reply on load |
|---|---|---|
| First 10 seconds | One question, one disabled box with the restriction, five cards. The visitor sees at once that this is a demo and what to click. | A ~180-word introduction fills the first screen; on an 800px window the sticky "Try asking" block (~300px) covers it after 4 bullets (seen at 812px). The restriction is in the placeholder, below the fold of attention. |
| For a returning PM (monthly) | Fast: they skip the intro and click a question. | They scroll past the same intro every visit. |
| For a hiring manager | Looks like a modern AI product (Claude/ChatGPT pattern); the demo framing is clear. | Shows the assistant's voice and the page map immediately, without a click. |
| What it costs | The introduction (page map, what Ask AI can't do) is one click away and easy to skip, so the "I can't give setup steps, explain why…" limits are seen less. | Repeats Overview/Trends information on every load; one of its five versions is random, so the first screen differs per visit. |
| Layout | One bordered panel, fixed height; internal scroll. Good on laptops, weak on phones (see 3.1). | Normal page scroll; works on phones; but the conversation is left-aligned with ~450px empty on the right at 1500px. |
| Consistency with other pages | Breaks "page title = menu item" unless 1.2 is applied. | Same header pattern as Overview and Trends. |

Recommendation: the first screen (Try board), with fix 1.2 (visible "Ask AI" and product name) and a narrow-screen plan (3.1). It fits a once-a-month PM who comes with a question, and it shows the demo restriction before anything else. The introduction stays one click away as the first card.

---

## 3. Design basics

### Must fix

**3.1 The one-panel layout has no narrow-screen plan.**
- Where: Try board, `main` is `height: 100vh` with the panel inside; on widths ≤ 800px the sidebar sits on top and the page scrolls; at ≤ 700px `.qrow` stacks the five cards in one column.
- What's wrong (from the source; not resized, see "What I could not check"): on a phone the five cards (5 × ~44px with gaps), the 44px box and the note take ~330px of a ~700px panel before the header, leaving roughly 250–300px for the answer, and that panel scrolls inside a page that also scrolls (scroll inside scroll). Long answers like T35 (250 words plus 13 review rows) become a narrow window inside a window.
- Rule: Narrow screens get a different control, not a squeezed one (§3 Disclosure and density).
- Fix: below 800px drop the fixed-height panel and let the page scroll (as Q3b does); replace the five stacked cards under the conversation with one 36px "Suggested questions" control (a dropdown or a single horizontally scrolling row of cards). Keep the first screen as is (it already centers and wraps).

### Should fix

**3.2 Two different disabled boxes.**
- Where: first screen: 760px-wide box, ~100px tall, gray `surface-muted`, lock icon, placeholder "…you can only click the suggested questions below.", round-cornered gray arrow button. Conversation view: one-line 44px input, no lock, placeholder "…you can only ask the suggested questions above.", black "Send" text button at 40% opacity.
- What's wrong: the same control looks like two components, and on the first screen it is the largest element under the heading, larger than the cards that are the real action. Visitors are drawn to click a box that does nothing.
- Fix: one component in both places: one line, 44px (or 36px, see 3.5), lock icon, the same placeholder, the same disabled send button. On the first screen this shrinks the box and lets the cards carry the weight.

**3.3 Placeholder contrast.**
- Where: both disabled inputs. The first-screen input sets `color: var(--ink-muted)`, but placeholders use the browser default; the conversation input sets nothing. In the screenshots both placeholders render light gray, close to #999 on `#f2f2f3` (about 2.5:1).
- What's wrong: this placeholder is the only on-page explanation of the restriction, so it is content, not decoration, and needs ≥ 4.5:1.
- Fix: `::placeholder { color: var(--ink-muted); opacity: 1 }` (#62656c on #f2f2f3 = 5.2:1). Also reference the explanation with `aria-describedby` so screen readers announce it on the disabled field.

**3.4 Citation chips are small click targets.**
- Where: `.cite`, 18 × 18px, 11px bold numbers, inline in the answer; often two to four side by side.
- What's wrong: below the 24 × 24px minimum target (WCAG 2.2 AA), and on touch the tap goes straight to the review row (the chip is a link), so the preview is barely seen.
- Fix: keep the 18px visual, give the link 3px of invisible padding (24px hit area); on touch, first tap opens the preview with a "See full review" link inside, second tap follows it.

**3.5 Control sizes off the 36px rule.**
- Where: conversation input and Send button 44px high; cards `min-height: 36px` (fine); "New chat" 36px (fine).
- Rule: every in-page control a 36px rectangle with 8px corners (§3 System).
- Fix: either make the box 36px, or record a chat-box exception with the owner. A one-line 44px box is common for chat, so this is a judgment call, not a defect.

**3.6 Laptop height: about 40% of the panel is fixed chrome.**
- Where: Try board conversation view at 812px window: header ~64px, cards (two rows) ~82px, box 44px, note and padding ~60px. In the canvas player the visible conversation area was ~390px; on a real 800px page it would be ~490px.
- What's wrong: a D34 answer (first paragraph, three bullets, "Reviews behind this answer (6)") just fits; T35 and D14 (13 reviews) need several scrolls.
- Fix: after the first question, collapse the five cards into one row with "More questions ▾", or keep the cards but remove the note line from the conversation view (it is already on the first screen and in the placeholder). Either gains ~40–60px.

**3.7 Long review rows under each answer.**
- Where: "Reviews behind this answer (N)", every review in full (e.g. #2348037, Netherlands, 8 lines at 1500px).
- Rule: Show everything when it fits; fold only when it doesn't: reviews longer than 6 lines fold to 4 with "Read more" (§3 Disclosure and density).
- Fix: apply the same rule as Overview inside the answer's review list.

### Consider

**3.8 Card wrap on the first screen.** The five cards are centered and wrap into a ragged 2-1-1-1 pyramid at 1500px (widths 222, 346, 563, 416, 439px). A left-aligned single column of full-width cards (max 760px, the box width) would read as a list and align with the box edges.

**3.9 The clicked card keeps a cyan focus ring after the answer loads** (seen on "What can you help me with?"). It reads as "selected", which no longer means anything once the answer is in the thread. Use `:focus-visible` only (keyboard), not mouse focus.

---

## 4. The answer

### Must fix

**4.1 D34 sends the reader to a page that doesn't have the numbers.**
- Where: the last line of all five D34 answers, e.g. answer 1: "For monthly counts, see the Trends page."; answer 2: "Check the monthly counts on the Trends page."; answer 5: "For month-by-month counts, see the Trends page." (C4 board and the Try board, `demo_answers.json`). D05's "Monthly counts are on the Trends page." is fine (Trends has the TikTok Ads area by month), and so is D14's (Trends has 1–2★ reviews by month).
- What's wrong: the answer is about one category (product sync and mapping). Trends shows totals and areas, not categories, so a PM who follows the link finds no product-sync counts. Overview does show each category's reviews per month.
- Fix: the demo answers are already hand-corrected (CLAUDE.md, Dec 3), so correct this sentence by hand in every D34 answer that has it: "To see product sync and mapping month by month, use the Overview page." (or simply delete the sentence). For the product prompt, note it for the next prompt round: point to Trends only for area or total counts.

**4.2 D05 counts stop at October, but the answers say "2026".**
- Where: D05 answers 1, 4 and 5 ("…were 8.3% of reviews reporting a problem in 2026 (10 of 120)", "Ads-related reviews were a small part of 2026 problem reports", "Of the reviews reporting a problem in 2026…"). Answers 2 and 3 say "(Jan–Oct)".
- What's wrong: the window now includes November 2026 (CLAUDE.md, Monthly refresh), and Trends will show November. A PM comparing "10 of 120 in 2026" with Trends will find a different total.
- Fix: until D05 is regenerated, edit the first sentence of answers 1, 4 and 5 to name "January to October 2026", as answers 2 and 3 already do.

**4.2b A review ID shows as a raw number in T35 answer 5.**
- Where: T35 answer 5, last bullet of "Areas worth investigating": "Business verification steps that restart during connection (2165086)". The model wrote the ID in parentheses instead of brackets, so the page did not turn it into a citation; the Try board shows "(2165086)" as plain text.
- What's wrong: an internal ID in the answer text, unlike every other citation, and not linked to a review row.
- Fix: hand-edit to "[2165086]" so it renders as a numbered citation; add a code check for bare 7-digit IDs outside brackets before publishing.

### Should fix

**4.3 The Try board drops the suggested question from two opening answers.**
- Where: Try board, opening answers 1 and 3 (`a_D36_0`, `a_D36_2`) end at "…use data beyond these reviews."; in `demo_answers.json` and on the Q3b board they end with "Try this question: …".
- What's wrong: the answer text is the checked output and the page should not edit it (decided). If the drop is deliberate (the cards are right below), it should be the same for all five versions and recorded; now three of five versions keep the line.
- Fix: either keep all five lines (simplest, matches the decision) or remove the last line from all five on the first-screen layout with the owner's OK.

**4.4 "Written by AI from 6 reviews. Check the reviews before acting on it." repeats the count and sits far from the answer.**
- Where: muted line after the last review row; the heading above the rows already says "Reviews behind this answer (6)".
- What's wrong: duplicate number; with 13 rows the line is several screens below the text it qualifies.
- Fix: move it directly under the answer text, before the review list, and drop the count: "Written by AI. Check the reviews below before acting on it."

**4.5 Citation preview copy assumes a mouse.** "Click to see the full review below" in every preview. Use "Full review below" (works for click and tap).

### Consider

**4.6 The term tooltip calls the thing by a different name.** The answer underlines "reviews reporting a problem"; the tooltip begins "A review counts as a problem review when…". The definition is approved and shared across pages, so keep it; but if the owner ever revises it, "A review counts as reporting a problem when…" would match the term the answers use (answers are told never to say "problem reviews").

**4.7 Review ID format.** Rows show "#2308730" after the country. Overview shows the ID in muted small text (CLAUDE.md, review 5.13); check that both pages use the same format (with or without "#").

**4.8 Answer authorship marker.** The Try board removed the small sparkle tile before each answer (Q3b has it). With a right-aligned question bubble the speaker is clear, so this is fine; just keep it the same in the final build.

---

## 5. States

### Should fix

**5.1 No error board for the first-screen layout.** The Try board's source has the error branch ("This answer didn't load. Check your connection and try again." + "Try again"), but no board shows it.
- Suggested look: under the question bubble, in place of the answer, one line in `ink-body` and a 36px secondary "Try again" button, no box (as C3). Copy: "This answer didn't load. Try again, or pick another question." "Check your connection" blames the visitor and is unlikely to be the cause on a static site (a missing file is more likely).
- Rule: a failed step says what is missing and what still works, in neutral words (§2 States).

**5.2 Repeating a question gives a different answer with no explanation.** Clicking "Top problem reported in Q3 2026?" twice adds a second D34 answer with different bullets (answers 1 and 2 group the same reviews differently). A PM may read that as instability.
- Suggested look: on the second and later answers to the same question, a muted line above the answer: "Another answer to the same question, also written in advance." This adds a label; it doesn't change the decided behavior.

### Consider

**5.3 New chat.** Works (returns to the first screen; no confirmation needed since nothing is saved). The button sits at the panel's top right at the column edge; fine. On the first screen it is hidden, correctly.

**5.4 Loading.** Dots plus text, `role="status"`, newest question pinned to the top with blank space below. Fine. Only the wording (1.3) and the C2 board title ("about 1 second", now 2.5 s) need updating.

**5.5 Empty first screen.** Vertically centered slightly above the middle; reads well at 1500 × 812. No missing state.

---

## 6. Consistency with Overview and Trends

### Should fix

**6.1 The Q3b board still uses the old outline chips**, not the chosen style E black cards, and full-width one-per-line. If the owner compares the two starts side by side, compare like with like: update Q3b's chips to style E.

**6.2 Placeholder verbs and directions differ.** First screen "you can only click the suggested questions below"; conversation (all boards) "you can only ask the suggested questions above". Use one sentence that works in both places: "To keep this demo secure and within budget, you can only click the suggested questions." (no direction).

### Colors and elements outside Creator Commerce (for the owner's list)

| Element | Value | Where |
|---|---|---|
| Red dot on logo and bot antenna | `#fe2c55` (hard-coded, not the `primary` token `#e90046`) | sidebar logo, first-screen bot icon |
| Bot illustration | cyan tile, white face, red antenna dot | first screen (new) |
| Lock icon | line icon, `ink-muted` | first-screen box (new) |
| Sparkle icon on cards | cyan `accent` stroke | style E cards (new) |
| Card hover ring | 1px `accent` border plus 1px `accent` shadow | style E cards |
| Star color | `#B07D1F` (`data-rating`, already listed) | review rows and previews |
| Popover shadow | `rgba(14,17,27,.12)` | citation preview, term tooltip |
| Disabled send fill | `line-strong` used as a fill | first-screen send button |

Matches: dates ("Jul 6, 2026", "Q3 2026 (July to September 2026)"), sentence case ("Reviews behind this answer", "New chat", "Try asking"), masked store names (≤ 6 stars), "Translated from German", one red button in the sidebar, external Shopify link with ↗ and in-site page links without.

---

## 7. Copy

All strings are in `docs/ask-ai-copy-2026-12-03.md`. The findings that matter most:

- **7.1 (Should fix)** Card labels on the Try board's conversation view are paraphrases (see Top 5, item 1): "What can you help me with?", "Top problem reported in Q3 2026?", "Why can't merchants connect TikTok?", "What did 1–2★ reviews complain about, Aug–Oct 2026?", "Which TikTok ads problems did merchants report in 2026?". "Why can't merchants connect TikTok?" also changes meaning (connecting "TikTok" vs their TikTok account; "can't" vs "have trouble"). Use the full questions; order D36, D34, D14, T35, D05 as on the first screen. If the full text is too long for two rows, let the cards wrap to three rows, or use the collapsed control from 3.6.
- **7.2 (Consider)** The opening reply says "I can't give setup steps, explain why problems happen, identify stores…", and the next card asks "Why do merchants have trouble connecting their TikTok account?". The T35 answer handles it ("The reviews don't show why…") and showing that behavior is the point of the question, so keep it; just be aware a visitor will read the two side by side. See Challenges.
- **7.3 (Should fix)** "pipeline" in the approved note is an internal word (§2 Voice); see 1.1.

---

## Challenges to decided items

1. **The restriction lives only in the placeholder** (owner, Dec 3: the note's first sentence became the placeholder). New evidence: the placeholder renders at about 2.5:1 on the boards, and placeholders of disabled inputs are not reliably read by screen readers. Cost of keeping it: the one sentence that explains why the box doesn't work is the hardest text on the page to read. Cheapest fix that keeps the decision: 3.3 (contrast plus `aria-describedby`).
2. **"Reading the reviews…" for 2.5 s on pre-generated answers** (loading decided Dec 3). The duration can stay; the wording is the issue (1.3). Cost of keeping both: a reviewer who reads the note can call the loading state theatre, which undercuts the honesty the note is there for.
3. **A "why" question in a five-question demo** (T35, decided Dec 3). It shows the soft "why" behavior well, but it sits right under an introduction that says "I can't … explain why problems happen", and its answers run to the 250-word limit with two lists ("Areas worth investigating" and a "Worth checking…" line). Cost: the longest, most hedged answer is one of four first impressions. An alternative with the same reviews: "What goes wrong when merchants connect their TikTok account?" (would need new answers).
4. **The whole "Ask AI" bullet in bold** in the opening reply (owner doc comment, Dec 3). In answers 2, 4 and 5 it is a 3–4 line bold paragraph, the heaviest block on the screen. Bolding only "Ask AI: this page" would keep the emphasis without a wall of bold.

---

## What I could not check

- **Phone width:** the Chrome window did not resize while the canvas was in full-screen play (stayed at 1500 × 812). Findings 3.1 and the narrow-screen notes come from the source CSS, not from a rendered phone view.
- **Touch:** hover previews and term tooltips on tap were not tested (no touch emulation).
- **Static boards C2 loading, C3 error, C4 answer:** read from source only; not played. Their behavior was seen in the clickable boards (loading on Try; answer with citations on Try).
- **Q3b:** only the first screen at load was seen in the browser; asking questions on it was not clicked through.
- **Real page height:** the canvas player's toolbar takes ~127px, so laptop-height numbers in 3.6 are estimated for a real 800px window.
- **Exact placeholder color:** judged from screenshots (about #999); not measured with dev tools.
- Not opened: board A, board B, "Suggested-question cards · 5 styles" (out of scope per the brief).
