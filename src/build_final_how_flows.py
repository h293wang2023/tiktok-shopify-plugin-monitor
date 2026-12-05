"""Three redesigns of the How it works flow diagram (Dec 4, 2026, owner canvas comment on the SVG
diagram: "this design doesn't work, it doesn't look good, redo it").

The old diagram was an SVG with small fixed text, empty boxes and scores squeezed in as green lines.
These versions are plain HTML on the dashboard tokens, so text keeps the page's sizes and the layout
reflows on narrow screens. Same steps, same numbers:

  1  Step cards: four numbered cards per row with arrows between them; each tested step ends with
     its result as a large number.
  2  Step list: each row is a numbered list, step on the left and its result on the right, like a
     table.
  3  Results first: the steps as one compact chip row, the results below as stat tiles naming the
     step they test.

Each is built on option B (src/build_final_how_options.py, owner's pick, Dec 4, 2026) with only the
flow diagram swapped. Rows first sat on the Overview KPI tints (mint, lilac); since design review 1.4 (owner, Dec 4, 2026,
version b) they are light gray, like every panel on the page.

Owner's pick (Dec 4, 2026): option B with flow diagram 1, now the How it works page in every final
board (built with --keep-view so each board keeps its start page).

Usage:
  python src/build_final_how_flows.py <frame .dc.html> <out .dc.html> <1|2|3> [--keep-view]
"""
import re
import sys

import build_final_how_options as opt
from build_final_how import flow_svg

MONTHLY = [
    ("Collect reviews", "Public reviews from the Shopify App Store, fetched every month.", []),
    ("Find problems", "Haiku reads every review and decides whether it describes a problem worth noticing.",
     [("93%", "recall"), ("99%", "precision")]),
    ("Sort by category", "16 categories in 3 areas: TikTok Shop, TikTok Ads and the app itself.",
     [("91%", "category match rate")]),
    ("Monthly summary", "One point per category, each under 20 words.", [("97%", "of summary points accurate")]),
]
ASK = [
    ("A question", "Tested on 92 golden questions: 35 to tune, 57 held out.", []),
    ("Haiku answers", "From the reviews, a background brief and a counting tool.", []),
    ("Verify answers", "A second Haiku call checks each claim against the cited reviews; code locks the numbers.", []),
    ("Answer + reviews", "Every claim cites a merchant review.",
     [("93%", "faithful"), ("89%", "key point coverage"), ("98%", "correct refusal"), ("12/12", "prompt injections blocked")]),
]
LANES = [("Monthly report", "Overview and Trends", MONTHLY, "fl-lane-m"), ("Ask AI chatbot", "Ask AI", ASK, "fl-lane-a")]
# Design review 2.1 (owner, Dec 4, 2026): in v1 the Ask AI results sit in a strip under the four cards, so the
# first three cards aren't stretched to the height of card 4.
STRIP_LANES = {"Ask AI chatbot"}
HANDOFF = "Ask AI answers from the problem reviews found and sorted above."

CSS = """
/* How it works flow diagram redesigns (Dec 4, 2026). */
.fl{display:flex;flex-direction:column;gap:var(--space-5)}
.fl-lane{display:flex;flex-direction:column;gap:var(--space-3);padding:var(--space-4) var(--space-5) var(--space-5);border-radius:var(--radius-md, 12px)}
.fl-lane-m{background:var(--surface-subtle);border:1px solid var(--line)}
.fl-lane-a{background:var(--surface-subtle);border:1px solid var(--line)}
.fl-lane-m .fl3-tile,.fl-lane-a .fl3-tile{background:var(--surface)}
.fl-lane .fl1-final{background:var(--surface)}
.fl-lane-h{display:flex;align-items:center;gap:var(--space-2);flex-wrap:wrap}
.fl-tag{display:inline-block;background:var(--surface-inverse);color:var(--ink-inverse);font-size:13px;line-height:20px;font-weight:700;padding:2px 10px;border-radius:var(--radius-xs, 4px)}
.fl-where{font-size:13px;color:var(--ink-muted)}
.fl-hand{display:flex;padding-left:var(--space-5);align-items:center;gap:var(--space-2);font-size:13px;color:var(--ink-muted)}
.fl-hand::before{content:"↓";font-size:16px;color:var(--ink-muted)}
.fl-n{flex:none;width:24px;height:24px;border-radius:var(--radius-xs, 4px);background:var(--surface-inverse);color:var(--accent);font-size:12px;font-weight:700;display:grid;place-items:center}
.fl-t{font-weight:700;color:var(--ink);font-size:15px;line-height:22px}
.fl-d{font-size:13px;line-height:19px;color:var(--ink-body)}
.fl-big{font-size:22px;line-height:28px;font-weight:700;color:var(--success)}
.fl-lab{font-size:12px;line-height:16px;color:var(--ink-muted)}
.fl-stat{display:flex;flex-direction:column}
/* 1 step cards */
.fl1-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:var(--space-6)}
.fl1-step{position:relative;display:flex;flex-direction:column;gap:var(--space-2);padding:var(--space-4);border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface)}
.fl1-step + .fl1-step::before{content:"→";position:absolute;left:calc(-1 * var(--space-6));width:var(--space-6);top:calc(50% - 12px);text-align:center;font-size:18px;line-height:24px;color:var(--ink-muted)}
.fl1-final{background:var(--surface-subtle);border:1.5px solid var(--ink)}
.fl1-res{margin-top:auto;padding-top:var(--space-3);border-top:1px solid var(--line);display:flex;flex-wrap:wrap;gap:var(--space-2) var(--space-5)}
.fl1-final .fl1-res{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));border-top-color:var(--line-strong)}
@media (max-width: 1000px){.fl1-steps{grid-template-columns:repeat(2,minmax(0,1fr))}.fl1-step:nth-child(odd)::before{display:none}}
.fl1-strip{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:var(--space-3) var(--space-5);padding:var(--space-3) var(--space-4);border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface)}
@media (max-width: 1000px){.fl1-strip{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* Design review 3.3 (owner, Dec 4, 2026): on a phone the steps become a compact numbered list:
   number and title on one line, the description and any result under it (a result beside the title
   squeezed long labels such as "of summary points accurate" over the title). */
@media (max-width: 560px){
.fl1-steps{grid-template-columns:1fr;gap:0;border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface);overflow:hidden}
.fl1-step{display:grid;grid-template-columns:24px minmax(0,1fr);grid-template-areas:"n t" ". d" ". r";column-gap:var(--space-3);row-gap:2px;padding:var(--space-3);border:0;border-radius:0;background:var(--surface)}
.fl1-step + .fl1-step{border-top:1px solid var(--line)}
.fl1-step + .fl1-step::before,.fl1-step:nth-child(odd)::before{display:none}
.fl1-step .fl-n{grid-area:n}.fl1-step .fl-t{grid-area:t;align-self:center}.fl1-step .fl-d{grid-area:d}
.fl1-final{border:0;box-shadow:inset 3px 0 0 var(--ink)}
.fl1-res,.fl1-final .fl1-res{grid-area:r;display:flex;flex-wrap:wrap;gap:0 var(--space-4);margin:var(--space-1, 4px) 0 0;padding:0;border:0}
.fl1-res .fl-stat{flex-direction:row;align-items:baseline;gap:var(--space-1, 4px)}
.fl1-res .fl-big{font-size:16px;line-height:22px}
.fl1-strip{grid-template-columns:repeat(2,minmax(0,1fr))}
}
/* 2 step list */
.fl2-list{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:var(--radius-sm);overflow:hidden}
.fl2-row{display:grid;grid-template-columns:24px minmax(0,1fr) minmax(0,auto);gap:var(--space-4);align-items:center;padding:var(--space-3) var(--space-4)}
.fl2-row + .fl2-row{border-top:1px solid var(--line)}
.fl2-list{background:var(--surface)}
.fl2-final{background:var(--surface-subtle)}
.fl2-final .fl-t::after{content:"Final output";margin-left:var(--space-2);font-size:12px;font-weight:600;color:var(--ink-muted)}
.fl2-res{display:flex;gap:var(--space-5);justify-content:flex-end;text-align:right}
.fl2-res .fl-big{font-size:20px;line-height:26px}
@media (max-width: 760px){.fl2-row{grid-template-columns:24px minmax(0,1fr)}.fl2-res{grid-column:2;justify-content:flex-start;text-align:left;flex-wrap:wrap}}
/* 3 results first */
.fl3-chips{display:flex;align-items:center;flex-wrap:wrap;gap:var(--space-2)}
.fl3-chip{display:inline-flex;align-items:center;gap:var(--space-2);height:36px;padding:0 var(--space-3);border:1px solid var(--line);border-radius:var(--radius-sm);font-size:14px;font-weight:600;color:var(--ink);background:var(--surface)}
.fl3-chip .fl-n{width:20px;height:20px;font-size:11px}
.fl3-final{background:var(--surface-inverse);color:var(--ink-inverse);border-color:var(--surface-inverse)}
.fl3-arrow{color:var(--ink-muted)}
.fl3-tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:var(--space-3)}
.fl3-tile{display:flex;flex-direction:column;gap:2px;padding:var(--space-4);border-radius:var(--radius-sm);background:var(--surface-subtle)}
.fl3-tile .fl-big{font-size:24px;line-height:30px}
.fl3-tile .fl-lab{font-size:13px;line-height:18px;color:var(--ink)}
.fl3-step{font-size:12px;line-height:16px;color:var(--ink-muted);margin-top:var(--space-1, 4px)}
@media (max-width: 1000px){.fl3-tiles{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""


def lane_head(tag, where):
    return f'<div class="fl-lane-h"><span class="fl-tag">{tag}</span><span class="fl-where">Shown on {where}</span></div>'


def stats(res):
    return "".join(f'<div class="fl-stat"><span class="fl-big">{n}</span><span class="fl-lab">{l}</span></div>' for n, l in res)


def v1():
    lanes = []
    for tag, where, steps, tint in LANES:
        cards = []
        strip = ""
        for i, (name, desc, res) in enumerate(steps):
            final = i == len(steps) - 1
            if res and tag in STRIP_LANES:
                strip = f'<div class="fl1-strip">{stats(res)}</div>'
                res = []
            r = f'<div class="fl1-res">{stats(res)}</div>' if res else ""
            cards.append(f'<div class="fl1-step{" fl1-final" if final else ""}"><span class="fl-n">{i + 1}</span>'
                         f'<span class="fl-t">{name}</span><span class="fl-d">{desc}</span>{r}</div>')
        lanes.append(f'<div class="fl-lane {tint}">{lane_head(tag, where)}<div class="fl1-steps">{"".join(cards)}</div>{strip}</div>')
    return f'<div class="fl">{lanes[0]}<div class="fl-hand">{HANDOFF}</div>{lanes[1]}</div>'


def v2():
    lanes = []
    for tag, where, steps, tint in LANES:
        rows = []
        for i, (name, desc, res) in enumerate(steps):
            final = i == len(steps) - 1
            rows.append(f'<div class="fl2-row{" fl2-final" if final else ""}"><span class="fl-n">{i + 1}</span>'
                        f'<div><div class="fl-t">{name}</div><div class="fl-d">{desc}</div></div>'
                        f'<div class="fl2-res">{stats(res)}</div></div>')
        lanes.append(f'<div class="fl-lane {tint}">{lane_head(tag, where)}<div class="fl2-list">{"".join(rows)}</div></div>')
    return f'<div class="fl">{lanes[0]}<div class="fl-hand">{HANDOFF}</div>{lanes[1]}</div>'


def v3():
    lanes = []
    for tag, where, steps, tint in LANES:
        chips = []
        tiles = []
        for i, (name, desc, res) in enumerate(steps):
            final = i == len(steps) - 1
            if i:
                chips.append('<span class="fl3-arrow" aria-hidden="true">→</span>')
            chips.append(f'<span class="fl3-chip{" fl3-final" if final else ""}" title="{desc}"><span class="fl-n">{i + 1}</span>{name}</span>')
            for n, l in res:
                tiles.append(f'<div class="fl3-tile"><span class="fl-big">{n}</span><span class="fl-lab">{l[0].upper() + l[1:]}</span>'
                             f'<span class="fl3-step">Tests step {i + 1}, {name}</span></div>')
        lanes.append(f'<div class="fl-lane {tint}">{lane_head(tag, where)}<div class="fl3-chips">{"".join(chips)}</div>'
                     f'<div class="fl3-tiles">{"".join(tiles)}</div></div>')
    return f'<div class="fl">{lanes[0]}<div class="fl-hand">{HANDOFF}</div>{lanes[1]}</div>'


FLOWS = {"1": v1, "2": v2, "3": v3}


def build(app, v, keep_view=False):
    """keep_view: keep the board's start page (for the final boards that open on Overview or Ask AI)."""
    start = re.search(r'const START_VIEW = "[a-z]+";', app).group(0)
    app = opt.build(app, "B")
    if keep_view:
        app = re.sub(r'const START_VIEW = "[a-z]+";', start, app, count=1)
    old = f'<div class="how-scroll" style="max-width: 900px">{flow_svg()}</div>'
    assert old in app, "flow diagram not found"
    app = app.replace(old, FLOWS[v](), 1)
    return app.replace("</style>\n", CSS.lstrip("\n") + "</style>\n", 1)


if __name__ == "__main__":
    app = open(sys.argv[1]).read()
    open(sys.argv[2], "w").write(build(app, sys.argv[3], keep_view="--keep-view" in sys.argv))
    print("wrote", sys.argv[2])
