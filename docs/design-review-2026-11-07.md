# Design and content review: App frame v3 / 设计与文案评审：App frame v3

> Bilingual by owner request (Nov 9, 2026): each English paragraph is followed by its Chinese version in a quote block. The English text is the original review, unchanged.
>
> 应 owner 要求（2026-11-09）改为中英双语：每段英文原文后面紧跟一段中文（引用块）。英文部分是评审原文，没有改动。

Date: Nov 7, 2026
Reviewer role: senior product designer and content designer (opinions only, no files changed besides this one and `copy-and-tooltips-2026-11-07.md`)
How reviewed: live prototype (board "App frame v3 — Overview, Trends, Ask AI, How it works (v2 website style, real data, clickable)", played full screen in a ~1560px browser: stepped October → June → February, clicked "1 review →", opened the App Store page check tooltip), plus the prototype source `App-v3.dc.html`, the seven screenshots in `docs/images/`, CLAUDE.md (Dashboard), PRD §3, §4, §5, and the Creator Commerce README and tokens. Phone width was judged from the source only (no phone rendering was taken); I did not resize the window.

> 日期：2026 年 11 月 7 日
> 评审角色：资深产品设计师兼内容设计师（只提意见，除本文件和 `copy-and-tooltips-2026-11-07.md` 外没有改任何文件）
> 评审方式：在约 1560px 宽的浏览器里全屏播放可交互原型（画板 "App frame v3"），依次切到 10 月、6 月、2 月，点了"1 review →"，打开了 App Store 页面检查的提示框；另外读了原型源码 `App-v3.dc.html`、`docs/images/` 里的 7 张截图、CLAUDE.md（Dashboard 部分）、PRD §3、§4、§5，以及 Creator Commerce 的 README 和 tokens。手机宽度只根据源码判断（没有实际渲染手机画面），没有调整窗口大小。

## Summary / 总结

**Verdict.** The prototype is the right kind of product: a calm, white, card-based internal report with one accent color, real data, and a clear top-to-bottom story (health → summary → evidence). The summary-to-reviews link works well and is the strongest part of the design. The main weaknesses are not visual taste but **counting and wording**: the Overview never says "problem" next to its counts, so "6 reviews" beside an area can be read as all reviews; counts add up differently in three places with no explanation; and the same idea ("a problem") is described in three different ways across pages. There are also a few real bugs to fix before development: text clamped with no "Read more" on narrow panels, zero values drawn as bars, an external link that leaves the page, and a sidebar that fills the whole screen between 761 and 800px.

> **结论。** 这个原型做对了产品类型：一份安静的白底卡片式内部报告，只有一个强调色，用真实数据，从上到下讲清一个故事（健康状况 → 总结 → 证据）。从总结跳到评论的链接很好用，是整个设计最强的部分。主要弱点不在视觉品味，而在**计数和措辞**：Overview 的数字旁边从不写"problem"，所以区域旁的"6 reviews"可能被读成全部评论；三个地方的数字加起来各不相同，也没有解释；同一个概念（"一个问题"）在不同页面有三种说法。另外有几个开发前必须修的真 bug：窄面板上文字被截断却没有"Read more"、数值 0 也画了柱子、外部链接直接离开页面、宽度在 761–800px 之间时侧栏占满整个屏幕。

**Top 5 changes / 最重要的 5 项修改**

1. **Say "problem reviews" wherever a count means problem reviews** (Overview area bands, issue-list bands, the selected category's count line), and add one ⓘ tooltip that explains why area and category counts add up to more than the month's total. (Findings 5.1, 5.2)
2. **Use one definition of "a problem", in one wording, everywhere** (summary description, Trends caption, How it works), and include the two exceptions the classifier actually applies: every support complaint and every data-privacy worry counts. (Finding 5.3)
3. **Fix four behaviour bugs before building:** the sidebar becomes a full-viewport block between 761 and 800px; 0 is drawn as a 2px bar; "View app listing" and "View on Shopify" leave the dashboard in the same tab, and "View on Shopify" lands on page 1 of 16,000 reviews; "Read more" depends on character count, not on whether text is actually clamped. (Findings 2.9, 2.5, 2.6, 2.7, 2.4)
4. **Make the issue section work on a phone and after a jump:** no fixed 640px panels on a phone (use the page scroll), land on the reviews panel rather than the list, and order categories the same way in the summary and in the list. (Findings 2.9, 2.10, 3.6)
5. **Make How it works match its own numbers and the rest of the site:** fix the subtitle ("how well each step was measured"), give every metric its "x of y", mark the one result below target (78% vs 80%), say who made the answer key, and add the category list with one-line definitions, which no page currently shows. (Section 4 and findings 5.9–5.12)

> 1. **凡是数的是"有问题的评论"，就写"problem reviews"**（Overview 的区域色带、评论区列表的色带、选中类别的数量行），并加一个 ⓘ 提示，解释为什么区域和类别的数字加起来会超过当月总数。（发现 5.1、5.2）
> 2. **"问题"只用一个定义、一种措辞，全站通用**（总结说明、Trends 图注、How it works），并写上分类器实际执行的两个例外：所有客服投诉、所有数据隐私担忧都算问题。（发现 5.3）
> 3. **开发前修好四个行为 bug：** 宽度 761–800px 时侧栏变成占满整屏的一块；0 被画成 2px 的柱子；"View app listing"和"View on Shopify"在当前标签页离开 dashboard，而且"View on Shopify"落在 16,000 条评论的第 1 页；"Read more"取决于字数，而不是文字是否真的被截断。（发现 2.9、2.5、2.6、2.7、2.4）
> 4. **让评论区在手机上和跳转后都好用：** 手机上不用固定 640px 高的面板（改用页面本身的滚动），跳转后落在评论面板而不是列表上，总结和列表里的类别顺序保持一致。（发现 2.9、2.10、3.6）
> 5. **让 How it works 和自己的数字、和网站其他部分对得上：** 修正副标题（"每一步测量得多好"）、每个指标都写"x of y"、标出唯一没达标的结果（78% 对 80%）、说明答案标签是谁做的，并加上带一句话定义的类别列表——目前没有任何页面展示它。（第 4 节和发现 5.9–5.12）

---

## 1. Positioning and style / 定位与风格

**1.1 Overall fit: good.** *No change.*
White page, black sidebar, one red button, cards with hairlines and no shadows match Creator Commerce and read as an internal tool rather than a marketing site. Type sizes (32px page title, 20px section titles, 14px body) are right for a dense report.

> **1.1 整体契合度：好。** *不用改。*
> 白色页面、黑色侧栏、一个红色按钮、细线边框且无阴影的卡片，符合 Creator Commerce，看起来是内部工具而不是营销网站。字号（页面标题 32px、区块标题 20px、正文 14px）适合信息密集的报告。

**1.2 Should fix. In-page controls mix two button shapes.**
Location: Overview, month stepper (`lt-btn`, 40px pills) vs "Show 1 more" and review paging (`btn`, 32px, 8px corners) vs Trends range selector (segmented control, 28px).
Creator Commerce has two shape languages: pills for marketing CTAs and navigation, small rectangles for seller-center style actions. CLAUDE.md also records "buttons 36px high, radius 4–8px" for this tool. The month stepper is a 40px marketing pill and the month label inside it looks like a button but does nothing (a `span` styled as `lt-btn`, `cursor: default`). A PM will click "October 2026" expecting a month menu.
Suggestion: use the rectangular 36px style for every in-page control (stepper arrows, Show more, paging). Make the month label a real dropdown listing all 12 months (stepping from October 2026 to November 2025 takes 11 clicks otherwise), or style it as plain bold text between the arrows. Keep pills only for the sidebar button.

> **1.2 应该改。页面内的控件混用了两种按钮形状。**
> 位置：Overview 的月份切换（`lt-btn`，40px 胶囊形），对比"Show 1 more"和评论翻页（`btn`，32px，8px 圆角），再对比 Trends 的时间范围选择（分段控件，28px）。
> Creator Commerce 有两套形状语言：胶囊形用于营销按钮和导航，小矩形用于 Seller Center 风格的操作。CLAUDE.md 也为这个工具写明"按钮高 36px，圆角 4–8px"。月份切换是 40px 的营销胶囊，里面的月份文字看起来像按钮却没有功能（一个套了 `lt-btn` 样式的 `span`，`cursor: default`）。PM 会点"October 2026"，期待弹出月份菜单。
> 建议：页面内所有控件（切换箭头、Show more、翻页）都用 36px 的矩形样式。把月份文字做成真正的下拉菜单，列出全部 12 个月（否则从 2026 年 10 月切到 2025 年 11 月要点 11 次），或者把它做成两个箭头之间的普通粗体文字。胶囊形只留给侧栏按钮。

**1.3 Consider. The tinted How it works metric tiles use the TikTok Shop band color.**
Location: How it works, steps 3 and 4, `.metric` tiles on `--tint-teal` (#d1f3f2), the same value as `--band-shop`.
On a site where pale teal means "TikTok Shop", seven teal tiles on How it works carry an accidental meaning. Use `surface-subtle` (#f5f5f5) for the metric tiles. (The four Overview KPI cards have the same issue; that layout is recorded as decided, so see "Challenges to decided items".)

> **1.3 可以考虑。How it works 的指标卡片用了 TikTok Shop 的色带颜色。**
> 位置：How it works 第 3、4 步，`.metric` 卡片底色是 `--tint-teal`（#d1f3f2），和 `--band-shop` 是同一个值。
> 在一个浅青色代表"TikTok Shop"的网站上，How it works 的七张青色卡片会带上一层无意的含义。指标卡片改用 `surface-subtle`（#f5f5f5）。（Overview 的四张 KPI 卡片也有同样问题；那个布局已记为已定决定，所以放在"对已定决定的质疑"里。）

**1.4 Consider. The segmented control uses a shadow.**
Location: Trends, `.seg button[aria-pressed="true"]` has `box-shadow: 0 1px 2px …`. Creator Commerce allows a shadow only on dropdown menus. Use a 1px `line-strong` border for the selected segment instead.

> **1.4 可以考虑。分段控件用了阴影。**
> 位置：Trends，`.seg button[aria-pressed="true"]` 带有 `box-shadow: 0 1px 2px …`。Creator Commerce 只允许下拉菜单用阴影。选中的分段改用 1px 的 `line-strong` 边框。

## 2. Design basics / 设计基本功

**2.1 Should fix. The first screen leads with health cards, not with what went wrong.**
Location: Overview, first screen at 1280×~800 (`overview.jpg`).
The fold falls just under the User Feedback Summary title; no summary point is visible on the first screen. The PM's monthly task is "scan for what went wrong", and the four health cards are mostly stable (overall 4.8★ never changes; page check is almost always "Working"). The page title block plus the stepper on its own row use ~150px.
Suggestion (no re-ordering, which is decided): put the month stepper on the title row, right-aligned (saves ~60px), and reduce the KPI card padding from 20/24px to 16/20px (the `.kpi` default). That brings the area bands and the first point of each area above the fold at 800px height.

> **2.1 应该改。第一屏先给的是健康卡片，而不是出了什么问题。**
> 位置：Overview，1280×约 800 的第一屏（`overview.jpg`）。
> 第一屏底部正好落在 User Feedback Summary 标题下方，第一屏看不到任何一条总结。PM 每月的任务是"扫一眼哪里出了问题"，而四张健康卡片大多数时候不变（总体 4.8★ 从不变；页面检查几乎总是"Working"）。页面标题区加上单独一行的月份切换占了约 150px。
> 建议（不调整顺序，顺序已定）：把月份切换放到标题行右侧（省约 60px），把 KPI 卡片内边距从 20/24px 减到 16/20px（`.kpi` 的默认值）。这样在 800px 高度下，区域色带和每个区域的第一条总结都能出现在第一屏。

**2.2 Should fix. Two month-independent values sit in a month-scoped section without saying so.**
Location: App Health Overview, "Overall rating 4.8★ from all reviews" and "App Store page check · Working".
Stepping to February 2026 changes two cards and leaves these two unchanged. Nothing says the rating is all-time or when the page was checked, so a PM reading February will assume the page check is February's.
Suggestion: overall rating subline "All time · 15,962 reviews" (real count from the fetch). Page check subline "Checked Nov 1, 2026" (date of the last check), and in the tooltip say it shows the latest check, not the selected month.

> **2.2 应该改。两个和月份无关的数值放在按月显示的区块里，却没有说明。**
> 位置：App Health Overview 的"Overall rating 4.8★ from all reviews"和"App Store page check · Working"。
> 切到 2026 年 2 月时，两张卡片变了，这两张不变。页面没说评分是全部时间的，也没说页面是什么时候检查的，所以看 2 月的 PM 会以为页面检查结果是 2 月的。
> 建议：总体评分下面写"All time · 15,962 reviews"（抓取到的真实数量）。页面检查下面写"Checked Nov 1, 2026"（最近一次检查的日期），并在提示框里说明显示的是最新一次检查，不是所选月份的。

**2.3 Should fix. Link text fails contrast on the selected and hovered summary point.**
Location: User Feedback Summary, "N reviews →" (12px, `--link` #1f6fe5) on the pressed/hover background `--surface-muted` (#f2f2f3).
About 4.2:1, below 4.5:1 for small text. The pre-selected point is in this state on every page load. Suggestion: on the selected point use a 3px left border in the area color and keep the white background (the issue list already uses this pattern), or darken the link on that state to `--ink`.

> **2.3 应该改。选中和悬停的总结条目上，链接文字对比度不够。**
> 位置：User Feedback Summary 的"N reviews →"（12px，`--link` #1f6fe5），背景是按下/悬停状态的 `--surface-muted`（#f2f2f3）。
> 对比度约 4.2:1，低于小字要求的 4.5:1。每次页面加载时，默认选中的条目就处于这个状态。建议：选中的条目用区域色的 3px 左边框、保持白色背景（评论区列表已经这样做了），或者在这个状态下把链接颜色加深为 `--ink`。

**2.4 Should fix. "Read more" is decided by character count, not by what is actually hidden.**
Location: User Reviews by Issue Category, review text. `long = r.text.length > 170` decides both whether the text is clamped to two lines and whether "Read more" appears.
Nothing is ever hidden without a "Read more", but the two don't line up with the layout: on the wide panel a 171–190 character review can fit in two lines and still show a "Read more" that expands nothing; on a phone (~310px wide) a 160-character review runs to four lines unclamped while a 175-character one is clamped to two, so the list looks uneven. Suggestion: always clamp to two lines and show "Read more" only when the rendered text overflows (compare `scrollHeight` with `clientHeight`).

> **2.4 应该改。"Read more"按字数决定，而不是看实际有没有被隐藏。**
> 位置：User Reviews by Issue Category 的评论正文。`long = r.text.length > 170` 同时决定文字是否截成两行、是否显示"Read more"。
> 不会出现文字被藏起来却没有"Read more"的情况，但两者和实际排版对不上：宽面板上 171–190 字的评论两行就放得下，却仍显示一个点了也展不开什么的"Read more"；手机上（约 310px 宽）160 字的评论不截断、占四行，175 字的却被截成两行，列表看起来参差不齐。建议：一律截成两行，只在渲染后的文字确实溢出时才显示"Read more"（比较 `scrollHeight` 和 `clientHeight`）。

**2.5 Should fix. Zero is drawn as a bar.**
Location: Trends, every bar chart; `bar()` uses `Math.max(2, …)` so 0 gets a 2px bar. Visible in `trends.jpg` (TikTok Ads, Dec, Apr, Aug, Sep, Oct).
A PM reads a sliver as "a little". Suggestion: draw nothing for 0 and keep the "0" label on the baseline.

> **2.5 应该改。0 被画成了柱子。**
> 位置：Trends 的所有柱状图；`bar()` 用了 `Math.max(2, …)`，所以 0 也有 2px 的柱子。`trends.jpg` 里可以看到（TikTok Ads 的 12 月、4 月、8 月、9 月、10 月）。
> PM 会把一条细线读成"有一点"。建议：0 不画柱子，只在基线上保留"0"的标签。

**2.6 Should fix. External links leave the dashboard in the same tab and don't say they go to Shopify.**
Location: sidebar "View app listing"; every review's "View on Shopify".
Both are plain `<a href>` with no `target`. A PM checking five reviews loses their place (month, selected category, expanded points) five times. Suggestion: open in a new tab and add a small external-link icon (↗) after the label.

> **2.6 应该改。外部链接在当前标签页离开 dashboard，也没说明是去 Shopify。**
> 位置：侧栏的"View app listing"；每条评论的"View on Shopify"。
> 两者都是普通的 `<a href>`，没有 `target`。PM 查看五条评论，就会丢失五次当前位置（月份、选中的类别、展开的条目）。建议：在新标签页打开，并在文字后加一个小的外链图标（↗）。

**2.7 Should fix. "View on Shopify" goes to the first page of 16,000 reviews, not to the review.**
Location: every review card; `href="https://apps.shopify.com/tiktok/reviews"`.
PRD §5.8 says "Each links to the original on Shopify." Landing on the newest-first list, a PM cannot find an October review among ~7 new reviews a day. I can't tell from the materials whether Shopify offers a per-review anchor. Suggestion: link to the exact review if Shopify supports it; otherwise link to the page the fetcher found it on (with `sort_by=newest&page=N`, accepting drift) and change the label to "Find on Shopify" so the promise matches.

> **2.7 应该改。"View on Shopify"打开的是 16,000 条评论的第一页，而不是那条评论。**
> 位置：每张评论卡片；`href="https://apps.shopify.com/tiktok/reviews"`。
> PRD §5.8 写的是"每条都链接到 Shopify 上的原文"。落在按最新排序的列表上，每天约有 7 条新评论，PM 找不到一条 10 月的评论。从资料里我看不出 Shopify 是否提供单条评论的锚点。建议：如果 Shopify 支持，就直接链接到那条评论；否则链接到抓取时找到它的那一页（`sort_by=newest&page=N`，接受页码会漂移），并把文字改成"Find on Shopify"，让承诺和实际一致。

**2.8 Should fix. Translated reviews have no way to show the original text.**
Location: review card, "Translated from Italian · View on Shopify".
PRD and CLAUDE.md say "link to the original". The only link is the Shopify list (see 2.7), which won't show the review. For the reviews whose translations have been wrong before (Italian "importa"), the PM needs the original one click away. Suggestion: "Translated from Italian · Show original" toggling the original text in place.

> **2.8 应该改。翻译过的评论没办法看原文。**
> 位置：评论卡片上的"Translated from Italian · View on Shopify"。
> PRD 和 CLAUDE.md 都写着"链接到原文"。唯一的链接是 Shopify 列表（见 2.7），看不到那条评论。对于以前译错过的评论（意大利语"importa"），PM 需要一键就能看到原文。建议：改成"Translated from Italian · Show original"，点击后在原处切换显示原文。

**2.9 Must fix. Layout breaks between 761 and 800px, and the phone layout traps scrolling.**
Location: frame and issue section; `@media (max-width:760px)` vs flex basis 240px + 560px.
- Between ~761 and 800px the main column wraps under the sidebar while the sidebar is still `position: sticky; height: 100vh`, so the sidebar fills the first full screen. Fix: set the breakpoint to 800px, or give main `flex-basis: 0` so it never wraps above the breakpoint.
- On a phone, the category list and the review panel stack, each with `max-height: 640px` and its own scroll, inside a scrolling page: two scroll traps, each taller than most phone screens. Fix: below 760px remove `max-height` and `overflow-y` from both panels and replace the category list with a select (`catGroups` and `pickCat` already exist in the script, unused).
- Main padding is 24/32px on every width; Creator Commerce sets the phone gutter at 20px (`space-5`), the artifact rules at 16px. Fix: 16px side padding below 760px.
- The by-area chart needs 12 × (3 × 16px + gaps) ≈ 620px; at phone width the bars overflow their columns and "Nov 2025" labels overlap. Fix: below 760px default to Last 6 months, or let the chart scroll horizontally inside its card.

> **2.9 必须改。宽度 761–800px 时布局会坏，手机布局会卡住滚动。**
> 位置：整体框架和评论区；`@media (max-width:760px)` 与 flex 基准宽度 240px + 560px 冲突。
> - 宽度约 761–800px 时，主栏换行到侧栏下方，而侧栏仍是 `position: sticky; height: 100vh`，于是侧栏占满整个第一屏。修法：断点改为 800px，或者给主栏 `flex-basis: 0`，让它在断点以上永不换行。
> - 手机上，类别列表和评论面板上下叠放，各自 `max-height: 640px`、各自滚动，又套在一个会滚动的页面里：两个滚动陷阱，每个都比大多数手机屏幕还高。修法：760px 以下去掉两个面板的 `max-height` 和 `overflow-y`，并把类别列表换成下拉选择框（脚本里已经有 `catGroups` 和 `pickCat`，只是没用上）。
> - 主栏内边距在任何宽度都是 24/32px；Creator Commerce 规定手机边距 20px（`space-5`），artifact 规则是 16px。修法：760px 以下左右内边距用 16px。
> - 按区域分组的图表需要 12 ×（3 × 16px + 间距）≈ 620px；手机宽度下柱子溢出各自的列，"Nov 2025"标签互相重叠。修法：760px 以下默认显示最近 6 个月，或者让图表在卡片内横向滚动。

**2.10 Should fix. After "N reviews →", there is no way back, and on short categories the jump lands awkwardly.**
Location: "N reviews →" handler (`scrollToSel`).
In the live prototype, clicking "1 review →" on "Other general issue" scrolled to the bottom of the page; the section title was not at the top because the page can't scroll further, and the PM loses the summary they were reading. Suggestion: add "↑ Back to summary" in the "From the summary" box that scrolls back to the clicked point. On a phone, scroll to the review panel, not to the section title (see 2.9).

> **2.10 应该改。点"N reviews →"之后回不去；类别评论少时，跳转落点很别扭。**
> 位置："N reviews →"的处理函数（`scrollToSel`）。
> 在实际原型里，点"Other general issue"的"1 review →"后页面滚到最底部；因为页面已经滚不动了，区块标题没有出现在顶部，PM 也找不到刚才在读的总结。建议：在"From the summary"框里加"↑ Back to summary"，点了滚回刚才点击的那条总结。手机上滚到评论面板，而不是区块标题（见 2.9）。

**2.11 Should fix. The rating chart's axis hides its range.**
Location: Trends, "Average rating, every month"; y range 4.60–4.90, ticks only at 4.70 and 4.80.
A drop from 4.83 to 4.69 fills half the chart height, which is fine for spotting change, but nothing tells the reader the axis doesn't start at 0 or even at 4.0. Suggestion: label the baseline "4.60" and the top "4.90". Also use a different hue from the "All reviews" bars (both are `--data-volume` green) so the two measures aren't read as one series.

> **2.11 应该改。评分图的纵轴隐藏了它的范围。**
> 位置：Trends 的"Average rating, every month"；纵轴范围 4.60–4.90，只在 4.70 和 4.80 有刻度。
> 从 4.83 降到 4.69 就占了半个图高，用来看变化没问题，但没有任何地方告诉读者纵轴不是从 0、甚至不是从 4.0 开始的。建议：在底线标"4.60"、顶部标"4.90"。另外换一个和"All reviews"柱子不同的颜色（两者现在都是 `--data-volume` 绿色），免得两个指标被读成同一组数据。

**2.12 Consider. Hard-coded chart maxima.**
Location: Trends script; max 5% for both share charts, 15 for by-area, 25 for problem count.
April already reaches 4.4% negative share. A month above the max draws a bar taller than the plot. For development: compute the max from the data and round up to a tick.

> **2.12 可以考虑。图表最大值是写死的。**
> 位置：Trends 脚本；两个占比图最大 5%，按区域图最大 15，问题数图最大 25。
> 4 月的差评占比已经到了 4.4%。一旦某月超过最大值，柱子就会画出图外。开发时：根据数据计算最大值，再向上取整到一个刻度。

**2.13 Should fix. ARIA tabs without tab behaviour.**
Location: issue list, `role="tablist"` per area and `role="tab"` per category.
Screen readers announce tabs and expect arrow-key movement, which isn't there, and the three tablists share one `tabpanel`. Suggestion: plain buttons with `aria-pressed` (or `aria-current="true"`) and keep the panel as a region labelled by the category name.

> **2.13 应该改。标成了 ARIA 标签页，却没有标签页的行为。**
> 位置：评论区列表，每个区域是 `role="tablist"`，每个类别是 `role="tab"`。
> 读屏软件会读出"标签页"，并期待能用方向键切换，但实际不行；而且三个 tablist 共用一个 `tabpanel`。建议：改成带 `aria-pressed`（或 `aria-current="true"`）的普通按钮，面板保留为一个以类别名为标签的区域。

**2.14 Consider. The pre-selected summary point looks like a highlight.**
Location: Overview on load and after every month change; the top point is shown in the pressed state.
A PM opening the page sees one point in a gray box and may read it as "most important". Suggestion: pre-select the category in the issue list (so the right panel isn't empty) but don't mark the summary point until the user clicks one.

> **2.14 可以考虑。默认选中的总结条目看起来像被特别强调。**
> 位置：Overview 加载时和每次切换月份后；第一条总结显示为按下状态。
> PM 打开页面，看到一条总结在灰色框里，可能会理解成"最重要的一条"。建议：在评论区列表里默认选中这个类别（这样右侧面板不是空的），但在用户点击之前，不要标记总结条目。

**2.15 Consider. Very long masked store names.**
Location: review cards, e.g. "G***********************************************n" (49 characters) in October.
The mask leaks the name length and takes a line on its own on narrow panels. Suggestion: cap the stars at 6 ("G******n"). The first and last letter still help find it on Shopify.

> **2.15 可以考虑。打码后的店名太长。**
> 位置：评论卡片，例如 10 月的"G***********************************************n"（49 个字符）。
> 打码泄露了店名长度，在窄面板上还独占一行。建议：星号最多 6 个（"G******n"）。首尾字母仍然可以帮助在 Shopify 上找到它。

## 3. Consistency across pages / 页面之间的一致性

**3.1 Should fix. Page title doesn't match the menu item.**
Location: menu "Overview" → page title "TikTok app on Shopify · monthly report". Other pages use the menu name as title ("Trends", "Ask AI", "How it works").
Suggestion: title "Overview" with the month in the description, or keep the long title and rename the menu. I'd use "Overview" and put "Monthly report on Shopify App Store reviews of the TikTok app" in the description.

> **3.1 应该改。页面标题和菜单项不一致。**
> 位置：菜单"Overview" → 页面标题"TikTok app on Shopify · monthly report"。其他页面都用菜单名做标题（"Trends"、"Ask AI"、"How it works"）。
> 建议：标题用"Overview"，月份放进描述；或者保留长标题、改菜单名。我会用"Overview"，描述写"Monthly report on Shopify App Store reviews of the TikTok app"。

**3.2 Should fix. "Plugin" vs "app".**
Location: sidebar subline "TikTok plugin · Shopify App Store"; everywhere else "TikTok app" ("TikTok app on Shopify", "the TikTok app's page", "View app listing").
Suggestion: "TikTok app · Shopify App Store".

> **3.2 应该改。"plugin"和"app"混用。**
> 位置：侧栏副标题"TikTok plugin · Shopify App Store"；其他地方都是"TikTok app"（"TikTok app on Shopify"、"the TikTok app's page"、"View app listing"）。
> 建议："TikTok app · Shopify App Store"。

**3.3 Should fix. Title Case on Overview, sentence case elsewhere.**
Location: Overview section titles "App Health Overview", "User Feedback Summary", "User Reviews by Issue Category"; area name "General App Issue". Trends chart titles, How it works step titles and Ask AI card title are sentence case. Creator Commerce specifies sentence case.
Suggestion: "App health", "Summary of problems", "Reviews by issue category". (Area name "General App Issue" is decided; if it stays, it reads as a proper name, which is acceptable.)

> **3.3 应该改。Overview 用每词首字母大写，其他地方只大写句首。**
> 位置：Overview 的区块标题"App Health Overview"、"User Feedback Summary"、"User Reviews by Issue Category"；区域名"General App Issue"。Trends 的图表标题、How it works 的步骤标题和 Ask AI 的卡片标题都只大写句首。Creator Commerce 规定只大写句首。
> 建议："App health"、"Summary of problems"、"Reviews by issue category"。（区域名"General App Issue"已定；如果保留，它读起来像专有名词，可以接受。）

**3.4 Should fix. Page header pattern differs on every page.**
- Overview: title, description, stepper on its own row, right-aligned.
- Trends: title, description, then date text left and range selector right.
- Ask AI: title only, no description.
- How it works: title and description with 2px gap (`span`, not `p`), max width 880px; other pages 4px gap, full width.
Suggestion: every page = title + one-line description + optional control row (context text left, control right). On Overview the left side can say "7 problem reviews in October 2026" (see Challenges) or stay empty. Give Ask AI a description.

> **3.4 应该改。每个页面的页头结构都不一样。**
> - Overview：标题、描述，月份切换单独一行、靠右。
> - Trends：标题、描述，然后左边日期文字、右边时间范围选择。
> - Ask AI：只有标题，没有描述。
> - How it works：标题和描述间距 2px（用的是 `span` 而不是 `p`），最大宽度 880px；其他页面间距 4px、全宽。
> 建议：每页都是"标题 + 一行描述 + 可选的控件行（左边说明文字，右边控件）"。Overview 的左边可以写"7 problem reviews in October 2026"（见"质疑"部分），也可以空着。给 Ask AI 加一行描述。

**3.5 Should fix. Date formats.**
- Month stepper "October 2026"; KPI "Rating, October"; selected category "3 reviews in October"; Trends range "Nov 2025 – Oct 2026".
- Trends x-axis: rating and by-area charts show "Nov 2025 … Jan 2026 …"; the five other bar charts show "Nov Dec Jan …" with no year at the year boundary (`single()` uses `MON[]` only). CLAUDE.md says month names only on bar charts, but the by-area chart is a bar chart and does show years.
- Review date tag "Oct 23" with no year.
Suggestion: one rule: full month and year in headings and controls ("October 2026"), short month on axes with the year at the first month and at January, on every chart. Review dates "Oct 23, 2026", and "Edited Oct 23, 2026" when edited (counts follow the edit date, so the PM should see it).

> **3.5 应该改。日期格式不统一。**
> - 月份切换"October 2026"；KPI"Rating, October"；选中类别"3 reviews in October"；Trends 范围"Nov 2025 – Oct 2026"。
> - Trends 横轴：评分图和按区域图显示"Nov 2025 … Jan 2026 …"；其他五个柱状图显示"Nov Dec Jan …"，跨年处也没有年份（`single()` 只用了 `MON[]`）。CLAUDE.md 说柱状图只写月份名，但按区域图也是柱状图，却显示了年份。
> - 评论日期标签"Oct 23"，没有年份。
> 建议：统一一条规则：标题和控件里写完整月份和年份（"October 2026"），所有图表横轴写月份缩写，并在第一个月和每年 1 月加上年份。评论日期写"Oct 23, 2026"，编辑过的写"Edited Oct 23, 2026"（计数按编辑日期算，PM 应该看得到）。

**3.6 Should fix. Categories are ordered differently in the summary and in the list.**
Location: February 2026, TikTok Shop. Summary: S1, S6, S2, S3, S4, S5, then Shop support, then Other TikTok Shop issue (support and Other last). Issue list: S1, S6, S2, Shop support, Other TikTok Shop issue, S3, S4, S5 (count only).
The two sections sit one above the other and describe the same categories. Suggestion: use the summary's order in the list too (support and Other last).

> **3.6 应该改。总结和列表里的类别顺序不同。**
> 位置：2026 年 2 月，TikTok Shop。总结：S1、S6、S2、S3、S4、S5，然后 Shop support，然后 Other TikTok Shop issue（客服和"其他"放最后）。评论区列表：S1、S6、S2、Shop support、Other TikTok Shop issue、S3、S4、S5（只按数量排）。
> 这两个区块上下相邻，讲的是同一批类别。建议：列表也用总结的顺序（客服和"其他"放最后）。

**3.7 Should fix. "No reports this month" in three versions.**
- Summary empty area: "No reports this month." (with period)
- Issue list empty area: "No reports this month" (bold, no period), then "Categories: Pixel and catalog issues, …"
- Issue list partly empty area: "No reports this month: Policy enforcement and suspensions, …"
Suggestion: one phrase, see 5.4, used in all three.

> **3.7 应该改。"No reports this month"有三个版本。**
> - 总结里的空区域："No reports this month."（有句号）
> - 评论区列表的空区域："No reports this month"（粗体，无句号），后面跟"Categories: Pixel and catalog issues, …"
> - 评论区列表部分为空的区域："No reports this month: Policy enforcement and suspensions, …"
> 建议：三处统一用同一句话，见 5.4。

**3.8 Should fix. Number formats.**
Overall rating "4.8★" (1 decimal) next to "4.78★" (2 decimals); How it works "93%" next to PRD's 93.2%; shares "2.2%" one decimal. Suggestion: ratings always 2 decimals (4.80★ would look odd, so keep the all-time card at 1 and label it as all-time, see 2.2; or show both at 2 decimals). Percentages: whole numbers on How it works, one decimal on shares. Note the choice once in the build notes.

> **3.8 应该改。数字格式不统一。**
> 总体评分"4.8★"（1 位小数）紧挨着"4.78★"（2 位小数）；How it works 写"93%"，PRD 里是 93.2%；占比"2.2%"是 1 位小数。建议：评分一律 2 位小数（4.80★ 看起来会怪，所以全部时间的卡片可以保留 1 位并标明是全部时间，见 2.2；或者两个都显示 2 位）。百分比：How it works 用整数，占比用 1 位小数。在开发说明里把这个选择记一次。

**3.9 Consider. Card widths.**
Overview and Trends cards fill the width; Ask AI card max 640px; How it works max 880px. Fine for reading pages, but the jump is visible when switching menus. Suggestion: one reading width (880px) for both Ask AI and How it works.

> **3.9 可以考虑。卡片宽度。**
> Overview 和 Trends 的卡片占满宽度；Ask AI 卡片最宽 640px；How it works 最宽 880px。对阅读型页面来说没问题，但切换菜单时能看出宽度跳动。建议：Ask AI 和 How it works 统一用一个阅读宽度（880px）。

## 4. Room for Ask AI and How it works / 给 Ask AI 和 How it works 留出空间

**Navigation.** Four items in a sidebar leave plenty of room. Keep "Ask AI" in the menu with the "Planned" tag; the tag also appears on the page, which is enough. Don't add more top-level items for future features; put them inside pages.

> **导航。** 侧栏只有四项，空间很充裕。保留菜单里带"Planned"标签的"Ask AI"；页面上也有这个标签，足够了。以后的新功能不要再加一级菜单，放进页面里。

### Proposed frame: Ask AI / 建议框架：Ask AI

Draw these now, disabled, so the space and the promise are visible:

1. **Header** (same pattern as other pages): "Ask AI" + "Ask about merchant reviews on this site. Answers cite the reviews they come from."
2. **Scope line** under the input, always visible: "Searches the 1,798 reviews with text from Nov 2025 to Oct 2026 (real figure from the database). Does not know about support tickets, Seller Center data or anything outside these reviews."
3. **Input** with a send button (disabled, "Planned" tag). Two optional filters as chips: month range and area. Default = all months, all areas.
4. **Example questions** as clickable chips (disabled now), not a bullet list. Keep the current three; replace "What do merchants say about TikTok Ads setup?" with one that shows a comparison the summary can't give, e.g. "Which problems came up in more than one month?"
5. **Answer area**: answer text with numbered citations [1] [2]; under it, the cited reviews rendered with the same review card as the Overview (stars, date, masked store, text, "Read more"), so one component serves both. Footer line: "Answer written by AI from N reviews. Check the reviews before acting on it."
6. **Empty and failure states**: "No reviews mention this" (with a suggestion to widen the range), "Couldn't answer right now".
7. **Entry points from Overview**: a small "Ask about this →" text link in the "From the summary" box and next to each category title in the review panel, opening Ask AI with the month and category pre-filled ("What else do merchants say about Product sync and mapping in October 2026?"). This is how most PMs will arrive.

> 现在就把这些画出来（设为不可用状态），让空间和承诺都看得见：
>
> 1. **页头**（和其他页面同一结构）："Ask AI" + "Ask about merchant reviews on this site. Answers cite the reviews they come from."（询问本站的商家评论，回答会引用来源评论。）
> 2. **范围说明**放在输入框下方，始终可见："Searches the 1,798 reviews with text from Nov 2025 to Oct 2026"（数字来自数据库）。说明它不了解客服工单、Seller Center 数据或这些评论以外的任何内容。
> 3. **输入框**加发送按钮（不可用，带"Planned"标签）。两个可选筛选做成小标签：月份范围和区域。默认 = 全部月份、全部区域。
> 4. **示例问题**做成可点击的小标签（目前不可用），不要用项目符号列表。保留现有三个；把"What do merchants say about TikTok Ads setup?"换成一个能体现总结做不到的比较的问题，例如"Which problems came up in more than one month?"（哪些问题出现在不止一个月？）
> 5. **回答区**：回答文字带编号引用 [1] [2]；下面用和 Overview 相同的评论卡片显示被引用的评论（星级、日期、打码店名、正文、"Read more"），一个组件两处共用。底部一行："Answer written by AI from N reviews. Check the reviews before acting on it."（由 AI 根据 N 条评论写成，行动前请先看评论。）
> 6. **空状态和失败状态**："No reviews mention this"（并建议扩大范围），"Couldn't answer right now"。
> 7. **从 Overview 进入的入口**：在"From the summary"框里和评论面板每个类别标题旁边，加一个小的"Ask about this →"文字链接，打开 Ask AI 并预填月份和类别（"What else do merchants say about Product sync and mapping in October 2026?"）。大多数 PM 会从这里进来。

### Proposed frame: How it works / 建议框架：How it works

The four numbered steps are the right backbone and readable for a PM. Changes:

1. **Fix the subtitle** (see 5.9).
2. **Add a short "What counts as a problem" box** at the top, the same definition as on Overview and Trends, with the two exceptions (support complaints, privacy worries). This is the question PMs ask first.
3. **Step 2: add the category list.** A compact three-column table (one per area) with each category's name and one-line definition. Today no page defines "Setup complexity and interface" or "Support, area unclear". Link category names in the issue list to this table (or show the definition in a tooltip there).
4. **Steps 3 and 4: make every metric card read the same way:** big number, plain meaning, "x of y", target, and a status word ("Meets target" / "Below target"). Coverage (78%, target 80%) must be visibly below target; today it looks the same as the others.
5. **Add one "Limits" line per step**, using numbers already in the PRD: step 3, "Most test reviews were older than 12 months; answer key drafted by Claude Opus and checked by the project owner." Step 4, "Checked by Claude Opus, not by people; its scores agreed with the owner's on 84% of a 20-point sample."
6. **Add a short step between 3 and 4, or a note in 3: translation and privacy.** "Non-English reviews are translated by Claude Sonnet. Store names are partly hidden."
7. **Footer:** "Last updated" date and a link to the PRD or repository for people who want more.

> 四个编号步骤是对的主干，PM 也读得懂。修改如下：
>
> 1. **修正副标题**（见 5.9）。
> 2. **在顶部加一个简短的"什么算问题"说明框**，和 Overview、Trends 用同一个定义，并写上两个例外（客服投诉、隐私担忧）。这是 PM 最先会问的问题。
> 3. **第 2 步：加上类别列表。** 一个紧凑的三栏表格（每个区域一栏），列出每个类别的名称和一句话定义。目前没有任何页面解释"Setup complexity and interface"或"Support, area unclear"是什么。评论区列表里的类别名链接到这张表（或者在那里用提示框显示定义）。
> 4. **第 3、4 步：每张指标卡片用同一种读法：** 大数字、通俗含义、"x of y"、目标值、状态词（"Meets target" / "Below target"）。Coverage（78%，目标 80%）必须一眼看出没达标；现在它和其他卡片看起来一样。
> 5. **每一步加一行"局限"**，用 PRD 里已有的数字：第 3 步，"Most test reviews were older than 12 months; answer key drafted by Claude Opus and checked by the project owner."（大多数测试评论超过 12 个月；答案标签由 Claude Opus 起草、项目负责人检查。）第 4 步，"Checked by Claude Opus, not by people; its scores agreed with the owner's on 84% of a 20-point sample."（由 Claude Opus 而不是人来检查；在 20 条样本上与负责人打分的一致率为 84%。）
> 6. **在第 3、4 步之间加一个小步骤，或在第 3 步加一条说明：翻译和隐私。** "Non-English reviews are translated by Claude Sonnet. Store names are partly hidden."（非英文评论由 Claude Sonnet 翻译，店名部分隐藏。）
> 7. **页脚：** "Last updated"日期，以及给想了解更多的人的 PRD 或代码仓库链接。

## 5. Copy / 文案

**5.1 Must fix. Counts on Overview never say "problem".**
Location: summary area bands "6 reviews", "0 reviews"; issue list bands "6 reviews"; category header "3 reviews in October".
On the same screen the KPI says "from 224 reviews". "TikTok Shop · 6 reviews" reads as "TikTok Shop got 6 reviews". Trends uses "Reviews reporting a problem". Suggestion: "6 problem reviews" in bands; "3 problem reviews in October 2026" in the category header. Use the same term on Trends titles (see copy doc).

> **5.1 必须改。Overview 上的数字从不说"problem"。**
> 位置：总结的区域色带"6 reviews"、"0 reviews"；评论区列表色带"6 reviews"；类别标题"3 reviews in October"。
> 同一屏上 KPI 写着"from 224 reviews"。"TikTok Shop · 6 reviews"会被读成"TikTok Shop 收到了 6 条评论"。Trends 用的是"Reviews reporting a problem"。建议：色带写"6 problem reviews"；类别标题写"3 problem reviews in October 2026"。Trends 的标题也用同一个词（见文案文档）。

**5.2 Must fix. Counts add up differently with no explanation.**
Location: October 2026. Area bands: TikTok Shop 6 + General App Issue 2 = 8; Trends says 7 problem reviews in October. TikTok Shop's points: 3 + 2 + 2 + 1 + 1 = 9 reviews, band says 6. Trends by-area has a tooltip for this; Overview has none.
A PM checking the numbers will think the tool is wrong. Suggestion: one ⓘ next to the band count in the summary: text in the copy doc. Remove the duplicate tooltip on the Trends by-area chart (its caption already says it).

> **5.2 必须改。数字加起来各不相同，也没有解释。**
> 位置：2026 年 10 月。区域色带：TikTok Shop 6 + General App Issue 2 = 8；Trends 说 10 月有 7 条问题评论。TikTok Shop 各条总结：3 + 2 + 2 + 1 + 1 = 9 条评论，色带却写 6。Trends 的按区域图对此有提示框；Overview 没有。
> 核对数字的 PM 会以为工具算错了。建议：在总结色带的数字旁加一个 ⓘ，文字见文案文档。删掉 Trends 按区域图上重复的提示框（图注已经说了）。

**5.3 Must fix. "A problem" is defined three different ways, and none states the real rule.**
- Overview: "points to a clear, actionable issue, not just general complaints or praise."
- Trends: "points to a specific, actionable problem … General praise, vague complaints and reviews without text are not counted."
- How it works: "decides whether it reports a clear problem".
The classifier also counts every support complaint and every data-privacy worry, even vague ones (PRD §5.5). The prototype shows exactly such points ("Merchants worry TikTok Shop wants their money and data"), which contradict "not just general complaints". Suggestion: one definition, reused verbatim, in the copy doc.

> **5.3 必须改。"问题"有三种定义，没有一种说出真实规则。**
> - Overview："points to a clear, actionable issue, not just general complaints or praise."（指出明确、可行动的问题，而不只是一般抱怨或夸奖。）
> - Trends："points to a specific, actionable problem … General praise, vague complaints and reviews without text are not counted."（指出具体、可行动的问题……一般夸奖、模糊抱怨和没有文字的评论不算。）
> - How it works："decides whether it reports a clear problem"（判断它是否报告了一个明确的问题）。
> 分类器其实还把所有客服投诉和所有数据隐私担忧都算作问题，哪怕说得很模糊（PRD §5.5）。原型里正好有这样的总结（"Merchants worry TikTok Shop wants their money and data"），和"不只是一般抱怨"相矛盾。建议：用一个定义，逐字复用，见文案文档。

**5.4 Should fix. "No reports this month" collides with "monthly report".**
The product calls each month a "report". "No reports this month" can be read as "this month's report wasn't generated". Suggestion: "No problems reported this month."

> **5.4 应该改。"No reports this month"和"monthly report"撞词。**
> 产品把每个月叫作一份"report"。"No reports this month"可能被读成"这个月的报告没生成"。建议："No problems reported this month."

**5.5 Should fix. Internal area name leaks into a category name.**
Location: issue list, TikTok Ads empty line: "Marketing support and other". "Marketing" is the internal area name; the page says "TikTok Ads". Suggestion: "Ads support and other". Similarly "Support, area unclear" uses "area", which the page never defines; suggest "Support, unclear if Shop or Ads". (Display names only; IDs unchanged.)

> **5.5 应该改。内部区域名漏进了类别名。**
> 位置：评论区列表，TikTok Ads 的空行："Marketing support and other"。"Marketing"是内部区域名，页面上叫"TikTok Ads"。建议："Ads support and other"。同样，"Support, area unclear"里的"area"页面从未定义；建议改为"Support, unclear if Shop or Ads"。（只改显示名称，ID 不变。）

**5.6 Should fix. Header description repeats the title.**
"TikTok app on Shopify · monthly report" / "Shopify App Store reviews of the TikTok app, sorted by issue and summarized every month." Both lines say TikTok app, Shopify, monthly. See copy doc.

> **5.6 应该改。页头描述重复了标题。**
> "TikTok app on Shopify · monthly report" / "Shopify App Store reviews of the TikTok app, sorted by issue and summarized every month." 两行都在说 TikTok app、Shopify、每月。见文案文档。

**5.7 Should fix. Internal copy on a control.**
Location: Trends, "Custom" segment, `title="Not in this mockup"`. "Mockup" is an internal term. If Custom ships later, the tooltip should say "Coming soon"; if not in the MVP, hide it.

> **5.7 应该改。控件上出现内部用语。**
> 位置：Trends 的"Custom"分段，`title="Not in this mockup"`。"Mockup"是内部用语。如果 Custom 以后会上线，提示应写"Coming soon"；如果不在 MVP 里，就隐藏它。

**5.8 Should fix. Said twice on the by-area chart.**
Caption ends "One review can count in more than one area." and the ⓘ says "One review can mention problems in more than one area, so the areas can add up to more than the total." Keep the caption; delete the tooltip, or the other way around.

> **5.8 应该改。按区域图上同一句话说了两遍。**
> 图注结尾是"One review can count in more than one area."，ⓘ 又说"One review can mention problems in more than one area, so the areas can add up to more than the total."保留图注、删掉提示框，或者反过来。

**5.9 Must fix. How it works subtitle is wrong.**
"How reviews become the summary on the Overview page, and how well each step was measured." The page shows how well each step *performed* when tested, not how well it was measured.

> **5.9 必须改。How it works 的副标题说错了。**
> "How reviews become the summary on the Overview page, and how well each step was measured."（评论如何变成 Overview 页的总结，以及每一步测量得多好。）页面展示的是每一步在测试中*表现*得多好，而不是测量得多好。

**5.10 Should fix. Metric labels on How it works.**
- "of real problems found (82 of 88)" is the only card with counts. Add "82 of 83" and "74 of 81" to the others (PRD §4).
- "flagged reviews" introduces a new verb; the rest of the site says "picked out".
- "put in the right areas" overstates the metric: it checks that every area the reviewer tagged got at least one category; extra areas don't count against it. Suggest "reached every area they belong in".
- "flag a shared problem only when it is" is unclear. Suggest "say 'several merchants' only when 3 or more reviews share the problem".
- "Checked by Claude Opus on 59 points from 6 months never used to write the prompt" uses "prompt", an internal term. Suggest "never used while writing the instructions".

> **5.10 应该改。How it works 上的指标说明。**
> - "of real problems found (82 of 88)"是唯一写了具体数字的卡片。其他卡片也加上"82 of 83"和"74 of 81"（PRD §4）。
> - "flagged reviews"引入了一个新动词；网站其他地方都说"picked out"。
> - "put in the right areas"夸大了这个指标：它检查的是标注者标的每个区域是否至少有一个类别；多出来的区域不扣分。建议改为"reached every area they belong in"。
> - "flag a shared problem only when it is"意思不清楚。建议改为"say 'several merchants' only when 3 or more reviews share the problem"（只有 3 条以上评论有同一问题时才说"多位商家"）。
> - "Checked by Claude Opus on 59 points from 6 months never used to write the prompt"用了内部用语"prompt"。建议改为"never used while writing the instructions"。

**5.11 Should fix. Step 2 uses "snippets".**
"526 reviews were split into 200 short problem snippets, grouped by meaning, named with Claude, then reviewed by hand." "Snippets" is an internal term, and the ratio (526 → 200) reads oddly without saying most reviews had no problem. See copy doc.

> **5.11 应该改。第 2 步用了"snippets"。**
> "526 reviews were split into 200 short problem snippets, grouped by meaning, named with Claude, then reviewed by hand." "Snippets"是内部用语；而且不说明大多数评论没有问题的话，526 → 200 这个比例读起来很奇怪。见文案文档。

**5.12 Should fix. The same fact in two forms.**
How it works: "About 30% of reviews have written text"; Trends: "About 3 in 10 include text". Pick one ("About 3 in 10").

> **5.12 应该改。同一个事实用了两种写法。**
> How it works："About 30% of reviews have written text"；Trends："About 3 in 10 include text"。选一个（"About 3 in 10"）。

**5.13 Consider. Review ID is the most prominent item in a review header.**
Location: review card, "#2405694" in 500 weight. It means nothing to a PM. Keep it (decided) but in muted small text after the store name.

> **5.13 可以考虑。评论编号是评论卡片顶部最显眼的东西。**
> 位置：评论卡片，"#2405694"用 500 字重。它对 PM 没有意义。保留它（已定），但改成店名后面的灰色小字。

**5.14 Consider (content, not design). A single-review point reads like several.**
Location: October 2026, Seller verification and approval, 1 review: "Merchants report documents rejected, verification loops, AI denials and slow or repeated shop reviews before approval." The one review describes multiple AI review rounds and a denial; "documents rejected" and "slow" are not in it. The owner accepted plural "Merchants" (Nov 6), so the wording is decided; but this point also adds details. Worth checking on the real build; the "1 review →" link right under it is the safeguard, so keep it close to the text.

> **5.14 可以考虑（内容问题，不是设计问题）。只有一条评论的总结读起来像有好几条。**
> 位置：2026 年 10 月，Seller verification and approval，1 条评论："Merchants report documents rejected, verification loops, AI denials and slow or repeated shop reviews before approval." 那条评论讲的是多轮 AI 审核和一次拒绝；"documents rejected"和"slow"并不在评论里。owner 已接受复数"Merchants"（11 月 6 日），所以措辞已定；但这条总结还添加了细节。正式版上值得检查；紧贴在下面的"1 review →"链接是保障，所以要让它离文字近。

**5.15 Consider. The summary description is long for its job.**
"Specific problems merchants raised this month, picked out by AI as worth the product team's attention. A review is included when it points to a clear, actionable issue, not just general complaints or praise." Two sentences at 12px. The content is decided; a tighter version is in the copy doc, with the full definition in an ⓘ.

> **5.15 可以考虑。总结区的说明对它的作用来说太长。**
> "Specific problems merchants raised this month, picked out by AI as worth the product team's attention. A review is included when it points to a clear, actionable issue, not just general complaints or praise." 12px 字号的两句话。内容已定；文案文档里有一个更紧凑的版本，完整定义放进 ⓘ。

## 6. Tooltips and copy / 提示框与文案

See `docs/copy-and-tooltips-2026-11-07.md` (one row per string, grouped by page).

> 见 `docs/copy-and-tooltips-2026-11-07.md`（每条文字一行，按页面分组）。

## 7. Nice-to-have features / 锦上添花的功能

PRD lists I would do first: **Email digests (Roadmap 3)**, because the user opens the site once a month and needs a reason to; it's cheap with a static site (one email with the summary points and a link per area). Then **"Needs attention" (Backlog 1)**, since "is this new?" is the first question a PM asks after reading a point.

> PRD 已列出的功能里，我会先做：**邮件摘要（Roadmap 3）**，因为用户一个月才打开一次网站，需要一个打开的理由；静态网站做起来成本很低（一封邮件，包含各条总结和每个区域的链接）。其次是 **"Needs attention"（Backlog 1）**，因为 PM 读完一条总结后问的第一个问题就是"这是新问题吗？"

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

| 功能 | 用户的问题 | 价值 | 工作量 | 风险 |
| --- | --- | --- | --- | --- |
| 就地显示类别定义（每个类别名旁加 ⓘ，并从 How it works 链接过来） | PM 看到"Setup complexity and interface"，不知道里面装什么、某条评论为什么被分到这里 | 信任分类；少一些"分错了"的疑问 | 小（定义已在 `docs/categories_v3.md` 里） | 无 |
| 每条总结加"复制总结和链接" | PM 想把发现贴到 Slack、文档或工单里 | 不用做回写功能，就能把发现带进团队工作流 | 小 | 粘贴出去的文字失去打码的上下文；只包含打码后的店名 |
| 评论区列表里每个类别加逐月迷你图（最近 6 个月，小柱子） | 想知道"这个类别在增长吗？"得跳到 Trends，而 Trends 没有按类别的视图 | 不用 backlog 里的标注逻辑和评估，就能直观回答"是否激增" | 中 | 数量很小（1–3）时折线噪声大；显示数字，不画折线 |
| Trends 页按类别看趋势（选择一个类别） | Trends 只按区域拆分 | 负责某个区域的 PM 可以追踪自己的类别 | 中 | 同样有小数字噪声 |
| 评论面板里按星级或国家筛选评论 | 准备和合作伙伴或某个地区沟通的 BD 只想看英国或 1★ 的评论 | 更快地往下钻 | 小 | 国家筛选 + 打码店名，在小市场可能缩小到可识别的店铺；保持打码 |
| 每条评论加"报告分类错误"链接（存到一个由 owner 审核的文件里） | PM 发现分错的评论，却没地方反馈 | 为下一个测试集免费获得标签；增加信任 | 中（需要一个可写入的地方，网站是静态的） | 未经训练的用户给的标签，未经 owner 审核不能进入答案标签（CLAUDE.md 的标注规则） |
| 永久链接：URL 包含月份和选中的类别（`#2026-10/S4`） | PM 想把"看看这个"分享给同事 | 证据可分享；能和邮件摘要配合 | 小 | 无 |
| 侧栏加数据新鲜度说明（"Data to Oct 31, 2026 · updated Nov 5"） | PM 分不清最新的月份数据是否完整 | 避免根据不完整的月份得出错误结论 | 小 | 无 |

## Challenges to decided items / 对已定决定的质疑

**C1. No overall problem total on Overview.** (CLAUDE.md: "no overall total".)
Reason: the month's single most useful number for a PM ("7 problem reviews in October 2026, down from 7 in September") appears only on Trends. Without it, the area bands invite adding them up (6 + 0 + 2 = 8 ≠ 7), which is the confusion in 5.2. Cost of keeping: a PM's first number has to be computed or looked up on another page, and the sum will be wrong. Low-cost alternative: show it as plain text in the header row left of the stepper ("7 problem reviews this month"), not as a fifth card.

> **C1. Overview 上没有当月问题评论总数。**（CLAUDE.md："no overall total"。）
> 理由：对 PM 来说当月最有用的一个数字（"2026 年 10 月有 7 条问题评论，9 月是 7 条"）只出现在 Trends 上。没有它，读者会忍不住把区域色带加起来（6 + 0 + 2 = 8 ≠ 7），这正是 5.2 的困惑。保持现状的代价：PM 最想要的第一个数字得自己算，或者去别的页面查，而且算出来是错的。低成本的替代方案：在页头行、月份切换的左边用普通文字显示（"7 problem reviews this month"），不做成第五张卡片。

**C2. Four differently tinted KPI cards (mint, teal, peach, lilac).** (CLAUDE.md, "Look".)
Reason: teal and peach are also the TikTok Shop and TikTok Ads band colors, two rows below. "Overall rating" in teal and "Rating, October" in peach suggest Shop and Ads. Cost of keeping: a color code that means area in one section and nothing in the next. Alternative: all four cards on `surface-subtle`, or all on mint (the "health" color), keeping the tinted-panel look from the design system.

> **C2. 四张不同底色的 KPI 卡片（薄荷绿、青、桃、淡紫）。**（CLAUDE.md，"Look"部分。）
> 理由：青色和桃色也是下面两行 TikTok Shop 和 TikTok Ads 的色带颜色。青色的"Overall rating"和桃色的"Rating, October"会让人联想到 Shop 和 Ads。保持现状的代价：同一种颜色在一个区块代表区域，在下一个区块又什么都不代表。替代方案：四张卡片都用 `surface-subtle`，或者都用薄荷绿（"健康"色），保留设计系统里带底色面板的观感。

**C3. Top 4 points, then "Show N more", also when N is 1.**
Reason: in October, TikTok Shop shows "Show 1 more"; the button takes almost the space of the hidden point. Cost of keeping: an extra click for one line, every month an area has 5 points. Alternative: show all points when only one would be hidden (threshold "top 4 unless 5").

> **C3. 先显示 4 条，再显示"Show N more"，N 为 1 时也一样。**
> 理由：10 月的 TikTok Shop 显示"Show 1 more"；这个按钮占的空间几乎和被藏起来的那条一样。保持现状的代价：每当某个区域有 5 条总结，就为一行内容多点一次。替代方案：只会藏一条时就全部显示（规则改为"显示前 4 条，除非一共 5 条"）。

**C4. The red "View app listing" as the sidebar's one prominent button.**
Reason: the brightest element on every page is an exit link to a page PMs rarely need; it draws the eye before the data. Cost of keeping: attention pulled to the sidebar on every visit. I understand it's decided as the only red element; an alternative that keeps it visible is the outline style (`dk-btn`, already in the source) with the red reserved for a future real action (for example "Ask AI" once built).

> **C4. 红色"View app listing"作为侧栏唯一的醒目按钮。**
> 理由：每个页面上最亮的元素，是一个通往 PM 很少需要的页面的离开链接；它比数据更先吸引视线。保持现状的代价：每次访问，注意力都被拉到侧栏。我理解它已被定为唯一的红色元素；一个仍能保持可见的替代方案是描边样式（`dk-btn`，源码里已有），把红色留给以后真正的操作（例如上线后的"Ask AI"）。
