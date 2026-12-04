# Brief for the Ask AI design and content review (sub-agent prompt, Dec 3, 2026)

You are a senior product designer and content designer. Review the current design of the **Ask AI** page of a dashboard prototype and write two documents. You give opinions only: do not change any file except the two you write, and do not publish, edit or comment on any artifact.

## The product

**App Review Monitor** is a monthly report on what merchants say about the TikTok app in its Shopify App Store reviews (about 16,000 public reviews). Pages: Overview (one month: health cards, AI summary of problems, reviews by issue category), Trends (charts by month), **Ask AI**, How it works (method and measured test results; not designed yet).

- **Users:** TikTok product managers who own the app or work with it, plus partnership BD. Busy, data-literate, know TikTok's products, did not build this tool. They open it about once a month.
- **Ask AI:** a PM asks a question about the reviews and gets a short answer that cites the reviews behind it. Counts come from a database tool, never from the model. Answers were tested on 57 held-out questions (Faithful 93%, declines correctly 98%).
- **The public demo** (this is what the page is): it is published on a public portfolio site (GitHub Pages). For security and budget, visitors cannot type; they click one of 5 suggested questions. Each question has 5 answers generated and checked in advance; a click shows one of them at random, after a short "Reading the reviews…" state, so it behaves like the real product. The question box is shown, disabled, with a note saying why. It is a portfolio piece: hiring managers will look at it as well as PMs.
- **Owner's stance on design:** it doesn't need to be fancy. It must be clear, consistent and correct, in the owner's design system, Creator Commerce, adapted to a data-dense tool.

## Materials

Read all of these before writing anything.

0. **The live canvas (Claude in Chrome).** Open https://claude.ai/artifact/Br2tWAVBnSZgjReuMd41w2 (the owner is signed in) in your own new tab, and close it when done. Look and click only: do not comment, edit, draw, move boards, share, duplicate or publish. To play a board: click the "▷ 播放" (Play) button above it and choose "全屏播放" (play full screen); the back arrow at the top left returns to the canvas. If a click only selects a board, press Escape, wait for the canvas to load and try again. Boards to review:
   - **"Try · first screen with a question box"** (clickable): the current direction. First screen: bot icon, the question "What would you like to know about merchant reviews?", disabled question box, 5 suggested questions, a demo note. Clicking a question opens the conversation view inside one bordered panel: bot avatar on top, the question and its answer, the 5 questions as black cards and the disabled box at the bottom of the panel. "New chat" returns to the first screen.
   - **"Clickable · questions stack like a chat (Q3b, chosen)"**: the earlier v2 layout, which shows the opening reply as soon as the page opens (no first screen). Whether the page starts with the first screen or with the opening reply is **not decided**: compare the two and give the trade-offs; do not pick for the owner, but you may recommend.
   - **C2 loading, C3 error, C4 answer with citations**: static states drawn in the v2 layout. The first-screen board has no separate error board yet. (C2's title says "about 1 second"; the loading time is now 2.5 seconds.)
   - Ignore boards A and B (early drafts, kept for the record) and "Suggested-question cards · 5 styles" (the owner chose style E, the black cards, on Dec 3).
   - Read the gray and yellow stickies under the boards: they explain each board.
1. **Board source files** (HTML with template bindings `{{…}}`, `sc-for`, `sc-if`, and a script at the bottom holding the questions and all demo answers), in `/private/tmp/claude-501/s/563906291261/scratchpad/askai_boards/root/project/`: `AskAI-L1-landing.dc.html` (first-screen board, current), `AskAI-Q3b-stack.dc.html`, `AskAI-S2-loading.dc.html`, `AskAI-S3-error.dc.html`, `AskAI-S5-answer.dc.html`. Read the markup for structure and copy and the script for every computed text.
2. **The demo answers** as published: `eval/experiments/DEMO-1/demo_answers.json` (5 questions plus the opening question, 5 answers each).
3. **Decided design and standards**, in `/Users/hejinwang/Claude/Projects/tiktok-shopify-plugin-monitor/`:
   - `docs/design-standards.md`: the owner's design and copy standards. Judge against them and cite the rule a finding breaks.
   - `CLAUDE.md`, section **Current status**, every bullet starting "Ask AI" from Nov 13, 2026 on, and the **Dashboard** section for the frame shared with the other pages.
   - `docs/PRD-ask-ai.md` (requirements, demo, non-goals).
4. **The design system:** the token values are in the `:root` block at the top of each board source file.

## Decisions already made

Don't argue for reversing these in the main findings. If you strongly believe one is wrong, put it in the separate section "Challenges to decided items", with the new evidence and the cost of keeping it.

- Chat layout; one turn per click, no follow-ups; questions stack like a chat, newest scrolled into view; "New chat" clears.
- Visitors can only click suggested questions; the disabled box stays, with the note on why.
- 5 demo questions (opening question "Hi! What can you help me with?" plus 4); each has 5 pre-generated answers, one shown at random; repeating a question shows another.
- Answer display: review IDs become numbers [1] [2] with a hover/tap preview and a click to the review row; "reviews reporting a problem" and "all reviews" get a dotted underline with the definition on hover; Overview, Trends, How it works become in-site links; the answer text itself is the checked model output and is not edited by the page.
- Question cards: style E (black, white text, cyan sparkle, 36px). Loading state 2.5 seconds. No refusal states in the demo.
- Store names masked; one red button in the sidebar; all copy on the boards is draft unless the CLAUDE.md bullets say the owner approved it.

## What to review

1. **Positioning and first impression.** In 10 seconds, does a PM (or a hiring manager) understand what this page is, what it can answer, and that it is a demo with pre-generated answers? Does the restriction feel honest rather than broken?
2. **First screen vs opening reply on load.** Trade-offs of the two starts (Try board vs Q3b board) for this user and for the demo.
3. **Design basics.** Hierarchy, spacing and alignment, type, contrast (text ≥ 4.5:1, graphics ≥ 3:1), click targets, the disabled box (does it look disabled, is it confusing), scrolling inside the panel, how much of the answer is visible on a laptop-height window (about 800px), long answers, the review rows under an answer, phone width (judge from the source if you can't resize).
4. **The answer.** Is the answer format readable and trustworthy: citations, term definitions, review rows, links to other pages? Anything a PM would misread?
5. **States.** Loading, error, repeat question, New chat, empty first screen. What is missing (e.g. an error state in the first-screen layout)? Suggest how each should look.
6. **Consistency** with Overview and Trends (from the standards and CLAUDE.md): header, controls, terms, dates, capitalization, button styles, colors outside Creator Commerce (list them).
7. **Copy.** Every visible string, including computed ones: clear, earns its place, no internal terms, no repetition or contradiction (e.g. the box placeholder on the first screen says "click the suggested questions below" while the conversation box says "ask the suggested questions above").

## Output

Write two Markdown files, in English, in `/Users/hejinwang/Claude/Projects/tiktok-shopify-plugin-monitor/docs/`:

1. **`ask-ai-design-review-2026-12-03.md`**
   - Summary: overall verdict in 3–5 sentences and the top 5 changes you would make.
   - Findings grouped by the review items above, ordered by severity (**Must fix**, **Should fix**, **Consider**), each with location (board, area, element; quote copy exactly), what's wrong and why it matters to this user, the rule it breaks in `docs/design-standards.md` if any, and a concrete fix.
   - The first screen vs opening reply comparison.
   - "Challenges to decided items" (may be empty).
   - "What I could not check" (e.g. phone width not resized, hover on touch, a board only seen as a thumbnail).
2. **`ask-ai-copy-2026-12-03.md`**: one table, one row per string: location, current text (or "none"), suggested text, type (rewrite / delete / new / tooltip), reason.

## Rules

- Base every finding on what you actually read or saw. Quote copy exactly. Don't invent data, research or metrics.
- Be specific and brief. No generic advice without saying where and how.
- Prefer the simplest fix that fits the design system.
- When you finish, reply with only the two file paths, your top 5 changes, and anything you could not open.
