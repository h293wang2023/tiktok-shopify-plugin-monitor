"""Build the Ask AI demo-state artboards (plan step 4.3) from the real demo answers.

Reads eval/experiments/DEMO-1/demo_answers.json and data/dashboard_months.json (review rows),
takes the shell (CSS, sidebar) from AskAI-B.dc.html, writes new .dc.html boards into OUT.

Usage: .venv/bin/python src/build_askai_boards.py <SRC> <OUT> [board file names...]
Since Dec 4, 2026 the first-screen board (L1) is built here too, with the canvas edits of Dec 3 folded in.
"""
import html
import json
import re
import sys
from pathlib import Path

PROJ = Path("/Users/hejinwang/Claude/Projects/tiktok-shopify-plugin-monitor")
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else ".")   # folder holding project/AskAI-B.dc.html
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else ".")   # folder to write project/*.dc.html into

demo = json.load(open(PROJ / "eval/experiments/DEMO-1/demo_answers.json"))
months = json.load(open(PROJ / "data/dashboard_months.json"))
REV = {r["id"][1:]: r for m in months for a in m["areas"] for c in a["cats"] for r in c["reviews"]}

ORDER = ["D36", "D34", "D14", "T35", "D05"]
QTEXT = {q: demo[q]["question"] for q in ORDER}

PROBLEM_DEF = ("A review counts as a problem review when its text names a specific product, feature or step and "
               "what went wrong. Praise, vague complaints (\"bad app\") and reviews without text don't count. "
               "Two exceptions always count: complaints about support, and worries about data or privacy.")
# "those months", not "the period" (internal term; owner, Dec 4, 2026).
ALL_DEF = "Every review posted or edited in those months, with or without text."

base = (SRC / "project/AskAI-B.dc.html").read_text()
css = base.split("<style>", 1)[1].split("</style>", 1)[0]
nav = "<nav" + base.split("<nav", 1)[1].split("</nav>", 1)[0] + "</nav>"

EXTRA_CSS = """
.chip-on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink);color:var(--ink);font-weight:500}
.ans p{margin:0 0 var(--space-3);color:var(--ink-body);line-height:24px}
.ans ul{margin:0 0 var(--space-3);padding-left:20px;color:var(--ink-body);line-height:24px}
.ans ul ul{margin:var(--space-1) 0 0}
.ans li{margin-bottom:var(--space-2)}
.ans strong{color:var(--ink)}
.ans>*:last-child{margin-bottom:0}
.page-link{color:var(--link);font-weight:inherit}
.cite-group{white-space:nowrap}
.cite-group .pop-wrap+.pop-wrap{margin-left:2px}
.inline-q{border:0;padding:0;background:none;font:inherit;color:var(--link);cursor:pointer;text-align:left}
.inline-q:hover{text-decoration:underline}
.dots span{display:inline-block;width:6px;height:6px;margin-right:4px;border-radius:50%;background:var(--ink-muted);animation:blink 1.2s infinite both}
.dots span:nth-child(2){animation-delay:.2s}.dots span:nth-child(3){animation-delay:.4s}
@keyframes blink{0%,80%,100%{opacity:.25}40%{opacity:1}}
.err{display:flex;flex-direction:column;gap:var(--space-3);align-items:flex-start;padding:var(--space-4);border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface-subtle)}
.mini-text{color:var(--ink-body);white-space:pre-line}
/* simplified layout (owner, Dec 3, 2026: "too many cards") */
.mini{border:0;border-radius:0;border-top:1px solid var(--line);padding:var(--space-3) 0;background:none}
.mini:target{box-shadow:none;background:var(--surface-subtle)}
.err{border:0;padding:0;background:none}
.chat{width:100%;max-width:860px;display:flex;flex-direction:column}
.tile-sm{flex:none;width:28px;height:28px;border-radius:var(--radius-sm);background:var(--surface-inverse);display:grid;place-items:center}
.tile-sm svg{width:16px;height:16px;stroke:var(--accent);fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
/* suggested-question cards, style E (owner, Dec 3, 2026): black, white 13px text, cyan sparkle, 36px */
.qbar{display:flex;flex-wrap:wrap;gap:var(--space-2)}
.qchip{font:inherit;font-size:13px;line-height:20px;font-weight:500;min-height:36px;padding:6px var(--space-3);border:1px solid var(--surface-inverse);border-radius:var(--radius-sm);background:var(--surface-inverse);color:var(--ink-inverse);cursor:pointer;text-align:left;display:flex;align-items:center;gap:6px;box-sizing:border-box;transition:border-color .15s,box-shadow .15s}
.qchip:hover{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
.qchip-sp{flex:none;display:block;width:12px;height:12px;fill:none;stroke:var(--accent);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.qchip-t{flex:1;min-width:0}
/* placeholder text readable on the gray box, 5.2:1 (design review 3.3, Dec 4, 2026) */
input::placeholder,textarea::placeholder{color:var(--ink-muted);opacity:1}
/* long reviews under an answer fold to 4 lines when longer than about 6 (Overview rule; design review 3.7) */
.rm{position:absolute;opacity:0;pointer-events:none}
.more{display:none;margin-top:var(--space-1);font-size:13px;font-weight:500;color:var(--link);cursor:pointer}
.more .less{display:none}
.rm:checked~.more .open{display:none}.rm:checked~.more .less{display:inline}
.fold-w{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden;white-space:normal}
.fold-w~.more{display:inline-block}
.rm:checked~.mini-text{display:block;-webkit-line-clamp:unset;overflow:visible;white-space:pre-line}
@media (max-width:800px){.fold-n{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden;white-space:normal}.fold-n~.more{display:inline-block}}
.qselect{display:none;width:100%}
"""


def stars(n):
    return f'<span class="stars" aria-label="{n} out of 5 stars">{"★" * n}{"☆" * (5 - n)}</span>'


def meta(r, with_id=False):
    parts = [html.escape(r["date"]), html.escape(r["store"])]
    if r["country"]:
        parts.append(html.escape(r["country"]))
    if with_id:
        parts.append(html.escape(r["id"]))
    if r["lang"]:
        parts.append(f"Translated from {html.escape(r['lang'])}")
    return stars(r["stars"]) + " " + " · ".join(parts)


def lines_at(text, per_line):
    return sum(max(1, -(-len(p) // per_line)) for p in text.split("\n"))


def review_text(rid, n):
    """Review text under an answer; longer than ~6 lines folds to 4 with Read more (design review 3.7)."""
    t = REV[rid]["text"]
    cls = " fold-w" if lines_at(t, 110) > 6 else (" fold-n" if lines_at(t, 42) > 6 else "")
    if not cls:
        return f'<div class="mini-text">{html.escape(t)}</div>'
    box = f'{{{{ item.key }}}}-rm-{n}'
    return (f'<input type="checkbox" class="rm" id="{box}"><div class="mini-text{cls}">{html.escape(t)}</div>'
            f'<label class="more" for="{box}"><span class="open">Read more</span><span class="less">Show less</span></label>')


def answer_html(qid, idx):
    ans = demo[qid]["answers"][idx]["answer"]
    order = []
    for rid in re.findall(r"\d{7}", ans):
        if rid not in order:
            order.append(rid)
    num = {rid: i + 1 for i, rid in enumerate(order)}
    ph, counter = [], {"term": 0}

    def hold(s):
        ph.append(s)
        return f"\x00{len(ph) - 1}\x00"

    def cite(rid):
        n, r = num[rid], REV[rid]
        return (f'<span class="pop-wrap"><a class="cite" href="#{{{{ item.key }}}}-rv-{n}" '
                f'aria-describedby="{{{{ item.key }}}}-pv-{n}">{n}</a><span class="pop" role="tooltip" '
                f'id="{{{{ item.key }}}}-pv-{n}"><span class="small muted" style="display: block; margin-bottom: 4px">'
                f'{meta(r)}</span><span class="clamp2">{html.escape(r["text"])}</span>'
                f'<span class="small muted" style="display: block; margin-top: 6px">Full review below'
                f'</span></span></span>')

    def term(m):
        t = m.group(0)
        # Only the first use of a term in an answer gets the dotted underline and definition
        # (canvas edit on the first-screen board, Dec 4, 2026; now the rule on every board).
        if counter["term"] >= 1:
            return t
        counter["term"] += 1
        d = PROBLEM_DEF if t.lower().startswith("reviews") else ALL_DEF
        i = counter["term"]
        return hold(f'<span class="pop-wrap"><button type="button" class="term" '
                    f'aria-describedby="{{{{ item.key }}}}-def-{i}">{html.escape(t)}</button><span class="pop" '
                    f'role="tooltip" id="{{{{ item.key }}}}-def-{i}">{html.escape(d)}</span></span>')

    def inline(text):
        text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", lambda m: hold(
            f'<a href="{html.escape(m.group(2))}" target="_blank" rel="noopener">{html.escape(m.group(1))} ↗</a>'), text)
        text = re.sub(r"\[(\d{7}(?:,\s*\d{7})*)\]", lambda m: hold(
            '<span class="cite-group">' + "".join(cite(i) for i in re.findall(r"\d{7}", m.group(1))) + "</span>"),
            text)
        for q in ORDER:  # a suggested question quoted in the opening answer becomes a button
            qt = QTEXT[q]
            text = text.replace(f'"{qt}"', hold(
                f'<button type="button" class="inline-q" onClick="{{{{ item.ask_{q} }}}}">“{html.escape(qt)}”</button>'))
        text = re.sub(r"(?i)\b(reviews reporting a problem|all reviews)\b", term, text)
        text = html.escape(text, quote=False)
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"\b(Overview|Trends|How it works)\b", r'<a class="page-link" href="#">\1</a>', text)
        while "\x00" in text:
            text = re.sub(r"\x00(\d+)\x00", lambda m: ph[int(m.group(1))], text)
        return text

    out, stack = [], []  # stack of open list depths
    for line in ans.split("\n"):
        m = re.match(r"^(\s*)- (.*)$", line)
        if m:
            depth = 1 if len(m.group(1)) >= 2 else 0
            while len(stack) > depth + 1:
                out.append("</li></ul>")
                stack.pop()
            if len(stack) == depth + 1:
                out.append("</li><li>")
            else:
                out.append("<ul><li>")
                stack.append(depth)
            out.append(inline(m.group(2)))
        else:
            while stack:
                out.append("</li></ul>")
                stack.pop()
            if line.strip():
                out.append(f"<p>{inline(line.strip())}</p>")
    while stack:
        out.append("</li></ul>")
        stack.pop()
    body = "".join(out)

    cards = ""
    if order:
        rows = "".join(
            f'<div class="mini" id="{{{{ item.key }}}}-rv-{num[rid]}"><span class="cite">{num[rid]}</span>'
            f'<div style="min-width: 0"><div class="small muted">{meta(REV[rid], True)}</div>'
            f'{review_text(rid, num[rid])}</div></div>' for rid in order)
        # the AI note closes the whole answer, after the reviews (owner canvas comment, Dec 4, 2026;
        # was right under the answer text, design review 4.5), so it says "above"
        cards = (f'<div style="display: flex; flex-direction: column; gap: var(--space-2); margin-top: var(--space-2)">'
                 f'<span class="small" style="font-weight: 700">Reviews behind this answer ({len(order)})</span>{rows}</div>'
                 '<p class="small muted" style="margin: 0">Written by AI. Check the reviews above before acting on it.</p>')
    return (f'<sc-if value="{{{{ item.a_{qid}_{idx} }}}}" hint-placeholder-val="{{{{ false }}}}">'
            f'<div class="ans">{body}</div>{cards}</sc-if>')


SPARK = ('<svg class="qchip-sp" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l1.8 4.6L18 9l-4.2 1.4L12 15l-1.8-4.6L6 9l4.2-1.4z">'
         '</path></svg>')
# Demo note: the owner's wording on the first-screen layout (canvas edit Dec 3, kept in the Dec 4 review, 1.1);
# the earlier v2 boards keep the Nov 13 wording.
NOTE_LANDING = "This demo shows answers the AI wrote ahead of time from real merchant reviews."
NOTE_V2 = "Each answer was generated in advance by the same AI pipeline and checked before publishing."
AI_TILE = ('<span class="tile-sm" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 3l1.8 4.6L18 9l-4.2 1.4L12 '
           '15l-1.8-4.6L6 9l4.2-1.4z"></path></svg></span>')
ASK = [q for q in ORDER if q != "D36"]


def board(title, initial, blocks, height, greeting_idx, landing=False, width=1440):
    """Ask AI page, stack mode (owner chose Q3b, Dec 3, 2026), opening reply shown on load.

    initial: thread items after the greeting. blocks: [(qid, idx)] answers to include.
    greeting_idx: which opening reply to show; -1 picks one at random on load.
    """
    blocks = sorted(set(blocks) | {("D36", i) for i in range(len(demo["D36"]["answers"]))
                                   if greeting_idx in (-1, i)})
    answers = "\n".join(answer_html(q, i) for q, i in blocks)
    n_answers = {q: len(demo[q]["answers"]) for q in ORDER}
    included = sorted({f"{q}_{i}" for q, i in blocks})
    js = f"""
const QS = {json.dumps([{"id": q, "label": QTEXT[q]} for q in ORDER])};
const ASK = {json.dumps(ASK)};
const N = {json.dumps(n_answers)};
const INCLUDED = {json.dumps(included)};
const GREETING = {greeting_idx};
const LANDING = {'true' if landing else 'false'};
// How long "Reading the reviews…" shows before the answer (owner, Dec 3, 2026: 1 s was too short).
const LOADING_MS = 2500;
const CHIPS = LANDING ? QS.map((q) => q.id) : ASK;
function greeting() {{
  const i = GREETING >= 0 ? GREETING : Math.floor(Math.random() * N.D36);
  return {{ key: 'g' + Date.now(), qid: 'D36', idx: i, loading: false, error: false, greeting: true }};
}}
class Component extends DCLogic {{
  constructor(props) {{
    super(props);
    this.state = {{ thread: (LANDING ? [] : [greeting()]).concat({json.dumps(initial)}), seq: 1 }};
    this.next = {{}};
  }}
  ask(qid) {{
    let idx = this.next[qid] || 0;
    for (let k = 0; k < N[qid] && INCLUDED.indexOf(qid + '_' + idx) < 0; k++) idx = (idx + 1) % N[qid];
    this.next[qid] = (idx + 1) % N[qid];
    const key = 't' + this.state.seq;
    const item = {{ key: key, qid: qid, idx: idx, loading: true, error: false, greeting: false }};
    this.setState({{ thread: this.state.thread.concat([item]), seq: this.state.seq + 1, qOpen: false }});
    setTimeout(() => {{
      this.setState({{ thread: this.state.thread.map((t) => t.key === key ? Object.assign({{}}, t, {{ loading: false }}) : t) }});
      setTimeout(() => this.bringToTop(key, true), 40);
    }}, LOADING_MS);
    setTimeout(() => this.bringToTop(key, false), 60);
  }}
  // Pin the newest question to the top of the conversation panel, so the question and its answer sit in
  // view (canvas edit, Dec 3, 2026). Without an inner scroll area (narrow screens, stack board) the page scrolls.
  bringToTop(key, smooth) {{
    const el = document.getElementById(key);
    if (!el) return;
    let c = el.parentElement;
    while (c && !/(auto|scroll)/.test(getComputedStyle(c).overflowY)) c = c.parentElement;
    if (!c) {{ if (el.scrollIntoView) el.scrollIntoView({{ behavior: smooth ? 'smooth' : 'auto', block: 'start' }}); return; }}
    document.querySelectorAll('[data-newest]').forEach((n) => {{ if (n !== el) {{ n.style.minHeight = ''; n.removeAttribute('data-newest'); }} }});
    el.setAttribute('data-newest', '1');
    el.style.minHeight = Math.max(0, c.clientHeight - 48) + 'px';
    const top = el.getBoundingClientRect().top - c.getBoundingClientRect().top + c.scrollTop - 24;
    c.scrollTo({{ top: top, behavior: smooth ? 'smooth' : 'auto' }});
  }}
  retry(key) {{
    this.setState({{ thread: this.state.thread.map((t) => t.key === key ? Object.assign({{}}, t, {{ loading: true, error: false }}) : t) }});
    setTimeout(() => {{
      this.setState({{ thread: this.state.thread.map((t) => t.key === key ? Object.assign({{}}, t, {{ loading: false }}) : t) }});
      setTimeout(() => this.bringToTop(key, true), 40);
    }}, LOADING_MS);
  }}
  renderVals() {{
    const thread = this.state.thread;
    const items = thread.map((t) => {{
      const o = Object.assign({{}}, t, {{ question: QS.find((q) => q.id === t.qid).label, showQuestion: !t.greeting,
        isLoading: t.loading, isError: !t.loading && t.error, retry: () => this.retry(t.key) }});
      INCLUDED.forEach((k) => {{ o['a_' + k] = !t.loading && !t.error && (t.qid + '_' + t.idx) === k; }});
      QS.forEach((q) => {{ o['ask_' + q.id] = () => this.ask(q.id); }});
      return o;
    }});
    return {{
      chips: CHIPS.map((id) => ({{ label: QS.find((q) => q.id === id).label, pick: () => this.ask(id) }})),
      thread: items,
      hasQuestions: LANDING ? thread.length > 0 : thread.length > 1,
      isLanding: LANDING && thread.length === 0,
      showChat: !(LANDING && thread.length === 0),
      newChat: () => this.setState({{ thread: LANDING ? [] : [greeting()] }}),
      qOpen: !!this.state.qOpen,
      toggleQ: () => this.setState({{ qOpen: !this.state.qOpen }}),
    }};
  }}
}}
"""
    header = '<header style="display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: var(--space-4); width: 100%; max-width: 860px; margin: 0 auto; padding: var(--space-4) var(--space-5); box-sizing: border-box">\n<span></span>\n<h1 style="margin: 0; display: flex; align-items: center; gap: var(--space-2); font-family: var(--font-display); font-size: 16px; line-height: 24px; font-weight: 700"><svg width="28" height="28" viewBox="0 0 64 64" aria-hidden="true" style="flex: none"><rect width="64" height="64" rx="16" fill="var(--accent)"></rect><path d="M32 14v6" stroke="var(--ink)" stroke-width="3" stroke-linecap="round"></path><circle cx="32" cy="12" r="3.5" fill="#fe2c55"></circle><rect x="15" y="21" width="34" height="27" rx="9" fill="var(--surface)" stroke="var(--ink)" stroke-width="3"></rect><path d="M12 31v8M52 31v8" stroke="var(--ink)" stroke-width="3" stroke-linecap="round"></path><circle cx="25.5" cy="33" r="3" fill="var(--ink)"></circle><circle cx="38.5" cy="33" r="3" fill="var(--ink)"></circle><path d="M27 40.5q5 4 10 0" fill="none" stroke="var(--ink)" stroke-width="2.6" stroke-linecap="round"></path></svg>Ask AI</h1>\n<div style="justify-self: end"><sc-if value="{{{{ hasQuestions }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" class="btn" onClick="{{{{ newChat }}}}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"></path></svg>New chat</button></sc-if></div>\n</header>' if landing else '<header style="display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: var(--space-4); max-width: 860px">\n<div style="display: flex; flex-direction: column; gap: var(--space-1)">\n<h1 class="h1">Ask AI</h1>\n<p class="muted" style="margin: 0; font-size: 15px">Ask about the merchant reviews on this site. Every answer cites the reviews it comes from.</p>\n</div>\n<sc-if value="{{{{ hasQuestions }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" class="btn" onClick="{{{{ newChat }}}}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"></path></svg>New chat</button></sc-if>\n</header>'
    header = header.replace("{{{{", "{{").replace("}}}}", "}}")  # copied from the escaped template text
    landing_css = (".chat{margin-left:auto;margin-right:auto}"
                   # the sidebar stays put while the page scrolls, as on Overview and Trends (owner, Dec 3, 2026)
                   "@media (min-width: 801px){nav[aria-label=\"Main\"]{position:sticky;top:0;height:100vh;"
                   "align-self:flex-start;overflow-y:auto}}"
                   # below 800px: no fixed-height panel, the page scrolls, one 36px question dropdown (review 3.1)
                   "@media (max-width: 800px){.ask-main{height:auto!important;padding:var(--space-4)!important}"
                   ".ask-panel,.ask-scroll,.ask-chatwrap{flex:none!important;overflow:visible!important}"
                   ".ask-land{padding:var(--space-8) var(--space-4)!important}"
                   ".h1{font-size:24px}.qbar-c{display:none!important}.qselect{display:block}"
                   "#q1{field-sizing:content}#q2{flex:1 1 0;height:auto!important;field-sizing:content;min-height:36px}}") if landing else ""
    if landing:  # one bordered panel holds the conversation, the suggested questions and the box (owner, Dec 3, 2026)
        main_style = ("flex: 999 1 560px; min-width: 0; height: 100vh; box-sizing: border-box; "
                      "padding: var(--space-6) var(--space-8); display: flex; flex-direction: column")
        panel_open = ('<section class="ask-panel" aria-label="Conversation" style="flex: 1; min-height: 0; display: flex; '
                      'flex-direction: column; border: 1px solid var(--line); border-radius: var(--radius-md); '
                      'background: var(--surface); overflow: hidden">\n')
        panel_close = "</section>\n"
        landing_style = ("flex: 1; min-height: 0; overflow-y: auto; box-sizing: border-box; display: flex; "
                         "flex-direction: column; align-items: center; justify-content: center; "
                         "gap: var(--space-5); padding: var(--space-6) var(--space-6) 64px")
        chat_wrap_style = "flex: 1; min-height: 0; display: flex; flex-direction: column"
        scroll_open = ('<div class="ask-scroll" style="flex: 1; min-height: 0; overflow-y: auto; '
                       'padding: var(--space-6) var(--space-5) var(--space-6)">')
        scroll_close = "</div>"
        bottom_style = ("gap: var(--space-3); padding: var(--space-3) 0 var(--space-4); "
                        "width: calc(100% - 2 * var(--space-5))")
    else:
        main_style = ("flex: 999 1 560px; min-width: 0; box-sizing: border-box; padding: var(--space-6) var(--space-8) "
                      "var(--space-8); display: flex; flex-direction: column; gap: var(--space-6)")
        panel_open = panel_close = scroll_open = scroll_close = ""
        landing_style = ("min-height: calc(100vh - 56px); box-sizing: border-box; display: flex; flex-direction: column; "
                         "align-items: center; justify-content: center; gap: var(--space-5); padding-bottom: 48px")
        chat_wrap_style = ("display: flex; flex-direction: column; gap: var(--space-6); min-height: calc(100vh - var(--space-6)); "
                           "margin-bottom: calc(-1 * var(--space-8))")
        bottom_style = ("gap: var(--space-3); padding-top: var(--space-5); padding-bottom: var(--space-6); border-top: 1px solid "
                        "var(--line); position: sticky; bottom: 0; z-index: 3; background: var(--ground)")
    chips_block = ('<div class="qbar qbar-c" role="group" aria-label="Suggested questions">\n'
                   f'<sc-for list="{{{{ chips }}}}" as="chip" hint-placeholder-count="{len(ORDER) if landing else len(ASK)}">'
                   f'<button type="button" class="qchip" onClick="{{{{ chip.pick }}}}">{SPARK}'
                   '<span class="qchip-t">{{ chip.label }}</span></button></sc-for>\n</div>')
    if landing:  # one 36px control instead of five stacked cards on narrow screens (design review 3.1)
        chips_block += ('\n<div class="qselect"><button type="button" class="btn" style="width: 100%; justify-content: space-between" '
                        'aria-expanded="{{ qOpen }}" onClick="{{ toggleQ }}">Suggested questions'
                        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"></path></svg></button>'
                        '<sc-if value="{{ qOpen }}" hint-placeholder-val="{{ false }}"><div class="qbar" style="margin-top: var(--space-2)">'
                        f'<sc-for list="{{{{ chips }}}}" as="chip" hint-placeholder-count="{len(ORDER)}">'
                        f'<button type="button" class="qchip" style="width: 100%" onClick="{{{{ chip.pick }}}}">{SPARK}'
                        '<span class="qchip-t">{{ chip.label }}</span></button></sc-for></div></sc-if></div>')
    root_min = "100vh" if landing else f"{height}px"  # the panel fills the window, so the page itself never scrolls
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&amp;display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=TikTok+Sans:wght@400;500;700&amp;display=swap" rel="stylesheet">
<style>{css}{EXTRA_CSS}{landing_css}</style>
</helmet>
<div style="display: flex; flex-wrap: wrap; align-items: stretch; min-height: {root_min}">

{nav}

<main class="ask-main" style="{main_style}">
{panel_open}
<sc-if value="{{{{ isLanding }}}}" hint-placeholder-val="{{{{ false }}}}">
<div class="ask-land" style="{landing_style}">
<svg width="64" height="64" viewBox="0 0 64 64" role="img" aria-label="Ask AI assistant" style="flex: none; margin-bottom: -4px"><rect width="64" height="64" rx="16" fill="var(--accent)"></rect><path d="M32 14v6" stroke="var(--ink)" stroke-width="3" stroke-linecap="round"></path><circle cx="32" cy="12" r="3.5" fill="#fe2c55"></circle><rect x="15" y="21" width="34" height="27" rx="9" fill="var(--surface)" stroke="var(--ink)" stroke-width="3"></rect><path d="M12 31v8M52 31v8" stroke="var(--ink)" stroke-width="3" stroke-linecap="round"></path><circle cx="25.5" cy="33" r="3" fill="var(--ink)"></circle><circle cx="38.5" cy="33" r="3" fill="var(--ink)"></circle><path d="M27 40.5q5 4 10 0" fill="none" stroke="var(--ink)" stroke-width="2.6" stroke-linecap="round"></path></svg>
<h1 class="h1" style="text-align: center">What would you like to know about merchant reviews of the TikTok app?</h1>
<div style="width: 100%; max-width: 760px; box-sizing: border-box; border: 1px solid var(--line); border-radius: var(--radius-md); background: var(--surface-muted); padding: var(--space-4); display: flex; flex-direction: column; gap: var(--space-4); cursor: not-allowed" aria-disabled="true">
<label for="q1" style="position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0)">Ask a question</label>
<div style="display: flex; align-items: center; gap: var(--space-2)"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--ink-muted)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex: none"><rect x="5" y="11" width="14" height="10" rx="2"></rect><path d="M8 11V7a4 4 0 0 1 8 0v4"></path></svg><textarea id="q1" rows="1" disabled placeholder="To keep this demo secure and within budget, you can only click the suggested questions." style="flex: 1; min-width: 0; font: inherit; font-size: 15px; border: 0; padding: 0; background: none; color: var(--ink-muted); cursor: not-allowed; outline: none; resize: none; line-height: 22px"></textarea></div>
<div style="display: flex; justify-content: flex-end"><button type="button" class="btn btn-dark" disabled aria-label="Send" style="width: 36px; padding: 0; background: var(--line-strong); border-color: var(--line-strong); cursor: not-allowed"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"></path></svg></button></div>
</div>
<div style="display: flex; flex-wrap: wrap; justify-content: center; gap: var(--space-2); max-width: 860px">
<sc-for list="{{{{ chips }}}}" as="chip" hint-placeholder-count="5"><button type="button" class="qchip" onClick="{{{{ chip.pick }}}}">{SPARK}<span class="qchip-t">{{{{ chip.label }}}}</span></button></sc-for>
</div>
<p class="small muted" style="margin: 0; text-align: center">{NOTE_LANDING}</p>
</div>
</sc-if>
<sc-if value="{{{{ showChat }}}}" hint-placeholder-val="{{{{ true }}}}">
<div class="ask-chatwrap" style="{chat_wrap_style}">
{header}

{scroll_open}<div class="chat" style="gap: var(--space-6); flex: 1">
<sc-for list="{{{{ thread }}}}" as="item" hint-placeholder-count="1">
<div id="{{{{ item.key }}}}" style="display: flex; flex-direction: column; gap: var(--space-4); scroll-margin-top: var(--space-6)">
<sc-if value="{{{{ item.showQuestion }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="bubble-user">{{{{ item.question }}}}</div></sc-if>
<div style="display: flex; gap: var(--space-3)">
{"" if landing else AI_TILE}
<div style="display: flex; flex-direction: column; gap: var(--space-3); min-width: 0; flex: 1; padding-top: 2px">
<sc-if value="{{{{ item.isLoading }}}}" hint-placeholder-val="{{{{ false }}}}">
<p class="muted" style="margin: 0; line-height: 24px" role="status"><span class="dots" aria-hidden="true"><span></span><span></span><span></span></span> Reading the reviews…</p>
</sc-if>
<sc-if value="{{{{ item.isError }}}}" hint-placeholder-val="{{{{ false }}}}">
<div class="err" role="alert"><p style="margin: 0; color: var(--ink-body)">This answer didn't load. Try again, or pick another question.</p><button type="button" class="btn" onClick="{{{{ item.retry }}}}">Try again</button></div>
</sc-if>
{answers}
</div>
</div>
</div>
</sc-for>
</div>{scroll_close}

<div class="chat" style="{bottom_style}">
{chips_block}
<div style="display: flex; flex-wrap: wrap; gap: var(--space-2); align-items: center; margin-top: var(--space-2)">
<label for="q2" style="position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0)">Ask a question</label>
<textarea id="q2" class="input" rows="1" style="height: 36px; font-size: 14px; line-height: 20px; padding-top: 7px; resize: none; background: var(--surface-muted); cursor: not-allowed" placeholder="To keep this demo secure and within budget, you can only click the suggested questions." disabled></textarea>
<button type="button" class="btn btn-dark" disabled style="height: 36px; padding: 0 var(--space-4); opacity: .4; cursor: not-allowed">Send</button>
</div>
<p class="small muted" style="margin: 0">{NOTE_LANDING if landing else NOTE_V2}</p>
</div>

</div>
</sc-if>
{panel_close}</main>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{width},"height":{height}}}}}'>{js}</script>
</body>
</html>
"""


ALL = [(q, i) for q in ORDER for i in range(len(demo[q]["answers"]))]
item = lambda q, i, **kw: dict({"key": "t0", "qid": q, "idx": i, "loading": False, "error": False, "greeting": False}, **kw)  # noqa: E731
BOARDS = {
    "AskAI-S1-start.dc.html": ("Ask AI · start", [], [], 1300, 0),
    "AskAI-S2-loading.dc.html": ("Ask AI · loading", [item("D34", 0, loading=True)], [], 1400, 0),
    "AskAI-S3-error.dc.html": ("Ask AI · error", [item("D34", 0, error=True)], [("D34", 0)], 1400, 0),
    "AskAI-S5-answer.dc.html": ("Ask AI · answer with citations", [item("D34", 0)], [("D34", 0)], 2200, 0),
    "AskAI-Q3b-stack.dc.html": ("Ask AI · clickable", [], ALL, 1400, -1),
    # first screen with a question box (owner chose it, Dec 4, 2026)
    "AskAI-L1-landing.dc.html": ("Ask AI · first screen with a question box", [], ALL, 1100, -1, True),
    "AskAI-L1-phone.dc.html": ("Ask AI · first screen, phone width", [], ALL, 844, -1, True, 390),
    "AskAI-L2-error.dc.html": ("Ask AI · first-screen layout, answer didn't load",
                               [item("D34", 0, error=True, showQuestion=True)], [("D34", 0)], 1100, -1, True),
}

if __name__ == "__main__":
    (OUT / "project").mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[3:])  # optional board file names to write
    for f, (t, init, blocks, h, g, *rest) in BOARDS.items():
        if only and f not in only:
            continue
        s = board(t, init, blocks, h, g, *rest)
        (OUT / "project" / f).write_text(s)
        print(f, len(s))
