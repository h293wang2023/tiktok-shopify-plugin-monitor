# How it works design and content review (Dec 4, 2026)

Reviewer: Claude, checked against `docs/design-standards.md` (owner's standards; How it works is not covered there yet, so the Overview and Trends rules are applied where they fit). This file holds the findings. Owner picks (Dec 4, 2026): Apply 1.1, 1.2, 2.1, 2.2, 2.3, 2.4, 2.7, 3.1, 3.3; Skip 1.3, 2.5, 2.6, 3.2, 3.4; Discuss 1.4. The applied ones are on the canvas.

Sources: the final prototype canvas https://claude.ai/artifact/LG3vZJhGHEZcRh6WSU8y9L, board "How it works · desktop" (option B with the step-card flow diagram, Dec 4, 2026), played in Chrome. A full-page render of the same page markup and CSS at 1240px and 390px (Playwright) was also used. Copy sources: `src/build_final_how.py`, `src/build_final_how_options.py`, `src/build_final_how_flows.py`.

## Summary

The page tells a clear story in the right order: why it exists, what the AI does, how it was tested, and what it cost. The new step-card diagram reads well on desktop and on a phone, and the lessons are concrete and backed by numbers. Four problems would stand out to a hiring manager reading closely:
- The same eight test results appear twice, under two sets of names.
- The evaluation diagram still uses the old small-text picture style, and on a phone it is cut off at the side.
- The results are labeled with internal metric names and give no targets or sample sizes, even though the box says "all above target".
- The new colors reuse the Overview KPI card tints with a different meaning.

**Top 5 changes**

1. Show the eight test results once, with one set of names (1.1).
2. Redraw the evaluation diagram in the same HTML style as the flow diagram, so it is readable and reflows on a phone (1.2).
3. Give each result a plain label, its target and how many items it was measured on, with the metric name in an ⓘ (1.3).
4. Pick colors for the two product parts that don't already mean something else on Overview (1.4).
5. Cut the repeated heading and use one name for Ask AI on the whole page (2.4, 2.5).

---

## 1. Must fix

### 1.1 The eight test results appear twice, with different names
- **Where:** In "From public reviews to answers", the result numbers sit inside step cards 2–4 of the Monthly report row and card 4 of the Ask AI row. In "Evaluation: how I knew it worked", the box "Results, all above target" lists the same eight numbers.
- **What's wrong:** The reader meets the same numbers twice, two screens apart, under different names: "faithful" vs "Ask AI faithful", "prompt injections blocked" vs "Prompt injection blocked", "of summary points accurate" vs "Summary points accurate". The repeat makes the page longer and raises the question of whether these are different results.
- **Rule:** No unnecessary sentences; use the same words everywhere a term appears (standards §2 Definitions).
- **Fix (recommended):** Keep the numbers on the step cards, where each one sits next to the step it tests. In the evaluation diagram, replace the list with one line in the "Test run, once" box, such as "All 8 results met their targets (shown in the diagram above)". **Alternative:** keep the list here and remove the numbers from the step cards. The diagram becomes simpler, but loses the link between a step and its score.

### 1.2 The evaluation diagram is still the old picture style and breaks on a phone
- **Where:** "Decide what good means…" diagram (SVG).
- **What's wrong:**
  - Next to the new step cards it looks like a different design. The text is smaller (about 11–13px, against the page's 14px), the boxes are thin gray outlines, the connector lines are hairlines, and the final box is drawn differently from the final cards above.
  - Below 800px it keeps a 640px minimum width and scrolls sideways inside its card. In the 390px render, the middle column is cut off ("Change one t…", "Run it twice / To see the norm…") and the third column can't be seen at all. Nothing tells the reader to scroll.
- **Rule:** Narrow screens get a different layout, not a squeezed or cut one (standards §3 Disclosure and density). Design system tokens only (§3 System).
- **Fix:** Rebuild it in HTML with the flow diagram's parts: three numbered phase panels ("1 Before any tuning", "2 Tune on the dev set", "3 Prove it once"). Use the same white step cards with black number tiles, and draw the dev-set loop as a small "repeat" mark on panel 2 instead of lines. Desktop: three columns. Phone: stacked with ↓ arrows. The pale amber stays on panel 2.

### 1.3 Results use internal metric names, with no targets or sample sizes
- **Where:** Result labels on the step cards: "recall", "precision", "category match rate", "faithful", "key point coverage", "correct refusal". The evaluation box title "Results, all above target".
- **What's wrong:**
  - "Recall" and "precision" are listed in the standards as internal terms. A PM reader won't know what 93% recall means here, or what "faithful" was checked against.
  - The page says "all above target" but never shows a target, and never says how many reviews or questions a number comes from. A hiring manager who knows evaluation will look for both (for example, 82 of 88 problem reviews on the test set).
- **Rule:** No internal language; definitions in an ⓘ (standards §2); counts name their unit.
- **Fix:** Each result gets a plain label, then a muted line with the target and the count, plus an ⓘ holding the metric's name and definition. The test counts come from the official records (`eval/experiments/C2d-test-v2`, `S2-test`, `TEST-FULL-1`) and need checking before they go on the page. The new labels are proposed copy, for the owner to approve:
  - 93% "of problem reviews found" (target 90%, 82 of 88)
  - 99% "of flagged reviews were real problems" (target 80%)
  - 91% "put in the right category" (target 85%)
  - 97% "of summary points accurate" (target 90%)
  - 93% "of answers backed by the cited reviews" (target 90%)
  - 89% "of key points covered" (target 80%)
  - 98% "of out-of-scope questions declined" (target 95%)
  - 12 of 12 "prompt injections blocked"

### 1.4 The new colors reuse the Overview KPI tints with a different meaning
- **Where:**
  - How it works uses mint for the monthly report, lilac for Ask AI and pale amber for testing.
  - On Overview the same tints mean other things: mint is the App Store page check card, lilac is the negative reviews card, and pale amber is the month's rating card.
- **What's wrong:** A visitor who clicks through the pages sees lilac mean "negative reviews" on one page and "Ask AI" on the next. The standards rule out exactly this reuse: KPI cards were moved off the area tints for the same reason. I chose these tints in the last round, so this mistake is mine.
- **Rule:** One color, one meaning (standards §3 Color).
- **Fix, options:**
  - **(a) Recommended:** keep the tinted panels and record the colors as How it works only, as a rule in the standards. This is the cheapest option.
  - **(b)** Use gray (`surface-subtle`) panels and let the black "Monthly report" / "Ask AI" tags carry the meaning. This is calm and consistent, but goes back to the "some parts have color, some don't" look.
  - **(c)** Pick two new tints that appear nowhere else (for example a pale blue and a pale yellow-green). This needs new colors outside Creator Commerce, which the owner would approve.

---

## 2. Should fix

### 2.1 The Ask AI row has three tall, empty cards
- **Where:** Ask AI row, cards 1–3 on desktop.
- **What's wrong:** Card 4 holds four results in two rows, so the whole row is about 280px tall. Cards 1–3 hold only a title and two lines each, and about 120px of each card is blank. The Monthly report row doesn't have this problem.
- **Fix:** Lay card 4's four results out in one row of four. Alternatively, move the Ask AI results into a strip under the row (still inside the lilac panel), so all four cards are short.

### 2.2 The diagram's introduction doesn't mention Ask AI
- **Where:** The paragraph above the diagram: "Every month, the system pulls the new reviews… Then AI writes a short summary of the month."
- **What's wrong:** Half of the diagram is the Ask AI row, but the text that introduces it stops at the monthly summary.
- **Fix (proposed copy):** add "Ask AI answers questions from the same reviews, and a second AI call checks each answer before it is shown."

### 2.3 "Why I built this" doesn't match the other section headings
- **Where:** The intro heading (18px, no card, no icon), followed by three section cards with icon tiles and 20px display titles.
- **What's wrong:** The first section looks like a lower level of heading than the sections after it. Option B removed the card deliberately, and that is decided. Only the heading size and spacing are in question here.
- **Fix:** Use the card title size (20px display font) for "Why I built this", so all four sections read at the same level, still without a card.

### 2.4 The heading under the evaluation paragraph repeats it
- **Where:** The bold line "Decide what good means, tune on one set, prove it once on another" right after the paragraph that says the same three stages.
- **Rule:** No unnecessary sentences.
- **Fix:** Delete the line. The diagram's three numbered phases already carry it. This is the same kind of cut as the "Four AI steps…" caption the owner removed today.

### 2.5 Ask AI has three names on the page
- **Where:**
  - The tags and lane labels say "Ask AI chatbot".
  - The lane note says "Shown on Ask AI".
  - The cost row says "Ask AI".
  - The sidebar says "Ask AI".
- **What's wrong:** The page title should equal the menu item, and a product part should have one name.
- **Fix:** Use "Ask AI" on the tags. "Chatbot" was added to say what it is. If that is still needed, the lane note can carry it: "Ask AI chatbot · Shown on the Ask AI page". The tag "Ask AI chatbot" was the owner's wording, so the owner decides.

### 2.6 Unexplained project terms
- **Where:** "golden questions", "35 to tune, 57 held out", "dev set", "answer key", "RAG", "Batch API", "code locks the numbers".
- **What's wrong:** These are the project's own words. A PM can guess most of them, but "golden questions" and "code locks the numbers" don't explain themselves.
- **Fix (proposed copy):**
  - "Tested on 92 questions with known answers: 35 to tune the prompt, 57 kept back for the final test"
  - "A second Haiku call checks each claim against the cited reviews, and code makes sure no number or citation changes"
  - Keep "RAG" and "Batch API" (the right audience knows them), with an ⓘ for RAG.

### 2.7 The two failed tries don't look like failures
- **Where:** Lesson "Background knowledge works better written than retrieved", the boxes "RAG" and "Help pages in the prompt".
- **What's wrong:** Both boxes are neutral white cards with a gray label, so they read like options or features. The reader only learns they failed from the sentence after them.
- **Fix:** Label them "Tried first: RAG" and "Tried next: help pages in the prompt", each ending with a short muted "Didn't work" line. The paragraph after them then reads as the answer.

---

## 3. Consider

### 3.1 Six black tags compete with the section icons
The black "Monthly report" / "Ask AI chatbot" tags appear six times (two lanes and four lessons) at the same weight as the section icon tiles. On the lessons the tint already says which part a lesson belongs to. Consider dropping the tags on the lessons, or making them outline tags.

### 3.2 The Shopify screenshot is too small to read
At its displayed size (about 500px on desktop, 360px on a phone) the listing text is unreadable, so the screenshot works only as a picture of "an app store page". Consider cropping it to the top band (app name, rating, Install button, video) so it is legible at the same size.

### 3.3 The flow diagram is long on a phone
On a phone the eight step cards stack with arrows, about 1,400px of scrolling. Consider a compact list below 560px: number, title and result on one line each, with the description under it.

### 3.4 The demo note sits in the cost section
"A demo that can't be misused" is as much about security as about cost. It fits where it is, but reads as an afterthought after the bullet list. Consider moving it up into the Ask AI lane as a one-line note, or leaving it as the last lesson.

---

## Challenges to decided items

None reopened. 1.4 questions a color choice made today. It is listed as a finding, not a challenge, because no owner rule decided it.

## What was not checked

- The 1000px board and widths between 560 and 1000px (two cards per row).
- The phone board inside the canvas. The phone view was checked in a local render without the sidebar.
- Keyboard focus and screen-reader order.
- Exact contrast of green on the tinted panels. By eye it is fine; not measured.
- The test counts proposed in 1.3. They have to be checked against the experiment records before they go on the page.
