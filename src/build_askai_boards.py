"""Build the Ask AI demo-state artboards (plan step 4.3) from the real demo answers.

Reads eval/experiments/DEMO-1/demo_answers.json and data/dashboard_months.json (review rows),
takes the shell (CSS, sidebar) from AskAI-B.dc.html, writes new .dc.html boards into OUT.
"""
import html
import json
import re
import sys
from pathlib import Path

PROJ = Path("/Users/hejinwang/Claude/Projects/tiktok-shopify-plugin-monitor")
SRC = Path(sys.argv[1])          # folder holding project/AskAI-B.dc.html
OUT = Path(sys.argv[2])          # folder to write project/*.dc.html into

demo = json.load(open(PROJ / "eval/experiments/DEMO-1/demo_answers.json"))
months = json.load(open(PROJ / "data/dashboard_months.json"))
REV = {r["id"][1:]: r for m in months for a in m["areas"] for c in a["cats"] for r in c["reviews"]}

ORDER = ["D36", "D34", "D14", "T35", "D05"]
QTEXT = {q: demo[q]["question"] for q in ORDER}

PROBLEM_DEF = ("A review counts as a problem review when its text names a specific product, feature or step and "
               "what went wrong. Praise, vague complaints (\"bad app\") and reviews without text don't count. "
               "Two exceptions always count: complaints about support, and worries about data or privacy.")
ALL_DEF = "Every review posted or edited in the period, with or without text."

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
                f'<span class="small muted" style="display: block; margin-top: 6px">Click to see the full review below'
                f'</span></span></span>')

    def term(m):
        counter["term"] += 1
        t = m.group(0)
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
            f'<div class="mini-text">{html.escape(REV[rid]["text"])}</div></div></div>' for rid in order)
        cards = (f'<div style="display: flex; flex-direction: column; gap: var(--space-2); margin-top: var(--space-2)">'
                 f'<span class="small" style="font-weight: 700">Reviews behind this answer ({len(order)})</span>{rows}</div>'
                 f'<p class="small muted" style="margin: 0">Written by AI from {len(order)} reviews. '
                 f'Check the reviews before acting on it.</p>')
    return (f'<sc-if value="{{{{ item.a_{qid}_{idx} }}}}" hint-placeholder-val="{{{{ false }}}}">'
            f'<div class="ans">{body}</div>{cards}</sc-if>')


AI_TILE = ('<span class="tile" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 3l1.8 4.6L18 9l-4.2 1.4L12 15l'
           '-1.8-4.6L6 9l4.2-1.4z"></path></svg></span>')


def board(title, mode, initial, blocks, height):
    """mode: 'replace' or 'stack'. initial: list of thread items. blocks: [(qid, idx)] answers to include."""
    answers = "\n".join(answer_html(q, i) for q, i in blocks)
    new_chat = ('<sc-if value="{{ hasThread }}" hint-placeholder-val="{{ false }}"><button type="button" class="btn" '
                'onClick="{{ newChat }}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"></path></svg>'
                'New chat</button></sc-if>') if mode == "stack" else ""
    n_answers = {q: len(demo[q]["answers"]) for q in ORDER}
    included = sorted({f"{q}_{i}" for q, i in blocks})
    js = f"""
const MODE = {json.dumps(mode)};
const QS = {json.dumps([{"id": q, "label": QTEXT[q]} for q in ORDER])};
const N = {json.dumps(n_answers)};
const INCLUDED = {json.dumps(included)};
class Component extends DCLogic {{
  constructor(props) {{
    super(props);
    this.state = {{ thread: {json.dumps(initial)}, seq: 1 }};
    this.next = {{}};
  }}
  ask(qid) {{
    let idx = this.next[qid] || 0;
    // keep to the answers this board carries
    for (let k = 0; k < N[qid] && INCLUDED.indexOf(qid + '_' + idx) < 0; k++) idx = (idx + 1) % N[qid];
    this.next[qid] = (idx + 1) % N[qid];
    const key = 't' + this.state.seq;
    const item = {{ key: key, qid: qid, idx: idx, loading: true, error: false }};
    const thread = MODE === 'replace' ? [item] : this.state.thread.concat([item]);
    this.setState({{ thread: thread, seq: this.state.seq + 1 }});
    setTimeout(() => {{
      this.setState({{ thread: this.state.thread.map((t) => t.key === key ? Object.assign({{}}, t, {{ loading: false }}) : t) }});
    }}, 1000);
    setTimeout(() => {{
      const el = document.getElementById(key);
      if (el && el.scrollIntoView) el.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }}, 60);
  }}
  retry(key) {{
    this.setState({{ thread: this.state.thread.map((t) => t.key === key ? Object.assign({{}}, t, {{ loading: true, error: false }}) : t) }});
    setTimeout(() => {{
      this.setState({{ thread: this.state.thread.map((t) => t.key === key ? Object.assign({{}}, t, {{ loading: false }}) : t) }});
    }}, 1000);
  }}
  renderVals() {{
    const thread = this.state.thread;
    const cur = thread.length ? thread[thread.length - 1] : null;
    const items = thread.map((t) => {{
      const o = Object.assign({{}}, t, {{ question: QS.find((q) => q.id === t.qid).label,
        isLoading: t.loading, isError: !t.loading && t.error, retry: () => this.retry(t.key) }});
      INCLUDED.forEach((k) => {{ o['a_' + k] = !t.loading && !t.error && (t.qid + '_' + t.idx) === k; }});
      QS.forEach((q) => {{ o['ask_' + q.id] = () => this.ask(q.id); }});
      return o;
    }});
    return {{
      chips: QS.map((q) => ({{ label: q.label, pick: () => this.ask(q.id),
        cls: 'chip' + (MODE === 'replace' && cur && cur.qid === q.id ? ' chip-on' : '') }})),
      thread: items,
      isEmpty: thread.length === 0,
      hasThread: thread.length > 0,
      newChat: () => this.setState({{ thread: [] }}),
    }};
  }}
}}
"""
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
<style>{css}{EXTRA_CSS}</style>
</helmet>
<div style="display: flex; flex-wrap: wrap; align-items: stretch; min-height: {height}px">

{nav}

<main style="flex: 999 1 560px; min-width: 0; box-sizing: border-box; padding: var(--space-6) var(--space-8) var(--space-8); display: flex; flex-direction: column; gap: var(--space-5)">

<header style="display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: var(--space-4)">
<div style="display: flex; flex-direction: column; gap: var(--space-1); max-width: 760px">
<h1 class="h1">Ask AI</h1>
<p class="muted" style="margin: 0; font-size: 15px">Ask about the merchant reviews on this site. Every answer cites the reviews it comes from.</p>
</div>
{new_chat}
</header>

<section class="card" aria-label="Conversation" style="display: flex; flex-direction: column">
<div class="card-h">
<h2 class="card-t"><span class="tile"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg></span>Conversation</h2>
</div>

<div style="padding: var(--space-4) var(--space-5); border-bottom: 1px solid var(--line); background: var(--surface-subtle); display: flex; flex-direction: column; gap: var(--space-2)">
<span class="small" style="font-weight: 700">Try asking</span>
<div style="display: flex; flex-wrap: wrap; gap: var(--space-2)">
<sc-for list="{{{{ chips }}}}" as="chip" hint-placeholder-count="5"><button type="button" class="{{{{ chip.cls }}}}" onClick="{{{{ chip.pick }}}}">{{{{ chip.label }}}}</button></sc-for>
</div>
</div>

<div style="padding: var(--space-5); display: flex; flex-direction: column; gap: var(--space-6); background: var(--surface); min-height: 240px">
<sc-if value="{{{{ isEmpty }}}}" hint-placeholder-val="{{{{ false }}}}">
<div style="flex: 1; display: grid; place-items: center; min-height: 200px"><p class="muted" style="margin: 0">Pick a question above to see an answer.</p></div>
</sc-if>
<sc-for list="{{{{ thread }}}}" as="item" hint-placeholder-count="1">
<div id="{{{{ item.key }}}}" style="display: flex; flex-direction: column; gap: var(--space-5); scroll-margin-top: 16px">
<div class="bubble-user">{{{{ item.question }}}}</div>
<div class="ai">
{AI_TILE}
<div style="display: flex; flex-direction: column; gap: var(--space-3); min-width: 0; flex: 1">
<sc-if value="{{{{ item.isLoading }}}}" hint-placeholder-val="{{{{ false }}}}">
<p class="muted" style="margin: 0; line-height: 32px" role="status"><span class="dots" aria-hidden="true"><span></span><span></span><span></span></span> Reading the reviews…</p>
</sc-if>
<sc-if value="{{{{ item.isError }}}}" hint-placeholder-val="{{{{ false }}}}">
<div class="err" role="alert"><p style="margin: 0; color: var(--ink-body)">This answer didn't load. Check your connection and try again.</p><button type="button" class="btn" onClick="{{{{ item.retry }}}}">Try again</button></div>
</sc-if>
{answers}
</div>
</div>
</div>
</sc-for>
</div>

<div style="padding: var(--space-4) var(--space-5); border-top: 1px solid var(--line); background: var(--surface-subtle); display: flex; flex-direction: column; gap: var(--space-3)">
<p class="small" style="margin: 0; color: var(--ink-body)">To keep this demo secure and within budget, you can only ask the suggested questions above. Each answer was generated in advance by the same AI pipeline and checked before publishing.</p>
<div style="display: flex; flex-wrap: wrap; gap: var(--space-2); align-items: center">
<label for="q2" style="position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0)">Ask a question</label>
<input id="q2" class="input" type="text" placeholder="Pick a suggested question above" disabled style="background: var(--surface-muted); cursor: not-allowed">
<button type="button" class="btn btn-dark" disabled style="height: 44px; padding: 0 var(--space-5); opacity: .4; cursor: not-allowed">Send</button>
</div>
<p class="small muted" style="margin: 0">Answers come from the 1,798 reviews with text posted from November 2025 to October 2026. Ask AI doesn't know about support tickets, Seller Center data or anything outside these reviews.</p>
</div>
</section>

</main>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":{height}}}}}'>{js}</script>
</body>
</html>
"""


ALL = [(q, i) for q in ORDER for i in range(len(demo[q]["answers"]))]
item = lambda q, i, **kw: dict({"key": "t0", "qid": q, "idx": i, "loading": False, "error": False}, **kw)  # noqa: E731
BOARDS = {
    "AskAI-S1-start.dc.html": ("Ask AI · start", "replace", [], [], 1180),
    "AskAI-S2-loading.dc.html": ("Ask AI · loading", "replace", [item("D34", 0, loading=True)], [], 1180),
    "AskAI-S3-error.dc.html": ("Ask AI · error", "replace", [item("D34", 0, error=True)], [("D34", 0)], 1180),
    "AskAI-S4-opening.dc.html": ("Ask AI · opening answer", "replace", [item("D36", 0)], [("D36", 0)], 1300),
    "AskAI-S5-answer.dc.html": ("Ask AI · answer with citations", "replace", [item("D34", 0)], [("D34", 0)], 1700),
    "AskAI-Q3a-replace.dc.html": ("Ask AI · Q3a replace", "replace", [], ALL, 1700),
    "AskAI-Q3b-stack.dc.html": ("Ask AI · Q3b stack", "stack", [], ALL, 1700),
}
(OUT / "project").mkdir(parents=True, exist_ok=True)
for f, (t, mode, init, blocks, h) in BOARDS.items():
    s = board(t, mode, init, blocks, h)
    (OUT / "project" / f).write_text(s)
    print(f, len(s))
