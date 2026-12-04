"""Comparison board: five styles for the Ask AI suggested-question cards (owner, Dec 3, 2026:
"bordered and highlighted is fine, but the colors feel dated; draw a few versions").

Static board. Each option shows the bottom of the conversation panel at desktop width (860px column)
and at phone width (360px), so wrapping can be judged too. Hover works in play mode.

Usage: .venv/bin/python src/build_askai_chip_styles.py <board .dc.html to copy the head from> <out file>
"""
import sys

HEAD_SRC, OUT = sys.argv[1], sys.argv[2]
src = open(HEAD_SRC, encoding="utf-8").read()
head = src[: src.index("</style>")]  # tokens and shared classes from the first-screen board

# Same wording as the canvas edit on the first-screen board.
QUESTIONS = [
    "What can you help me with?",
    "Top problem reported in Q3 2026?",
    "Why can't merchants connect TikTok?",
    "What did 1–2★ reviews complain about, Aug–Oct 2026?",
    "Which TikTok ads problems did merchants report in 2026?",
]
SPARK = '<svg viewBox="0 0 24 24"><path d="M12 3l1.8 4.6L18 9l-4.2 1.4L12 15l-1.8-4.6L6 9l4.2-1.4z"></path></svg>'
ARROW = '<svg class="go" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"></path></svg>'

# (key, title, good at, gives up, icon html before text, arrow after)
OPTIONS = [
    ("a", "A · Now: pale cyan fill, cyan border",
     "Clearly clickable, matches the logo color.",
     "Large areas of pale cyan look washed out and a bit dated; the cyan border is low contrast.",
     "", False),
    ("b", "B · White card, black icon tile",
     "Same motif as the section titles (black tile, cyan icon); calm, reads as part of the design system.",
     "Less color, so the cards stand out less than A.",
     f'<span class="ic">{SPARK}</span>', False),
    ("c", "C · Black outline, fills black on hover",
     "Sharp and modern; the arrow says 'click to ask'; strongest hover feedback.",
     "No brand color at rest; black outlines can feel heavy with five cards.",
     "", True),
    ("d", "D · Light gray card, cyan left edge",
     "Quiet; the cyan edge echoes the selected menu item in the sidebar.",
     "The left edge is a small signal; the cards can read as plain text blocks.",
     "", False),
    ("e", "E · Black cards, white text",
     "Most striking, TikTok-like; impossible to miss.",
     "Heaviest; competes with the answer and with the black sidebar.",
     f'<span class="ic2">{SPARK}</span>', False),
]

CSS = """
.opt{display:flex;flex-direction:column;gap:var(--space-3);padding:var(--space-6) 0;border-top:1px solid var(--line)}
.opt h2{margin:0;font-family:var(--font-display);font-size:20px;line-height:28px}
.opt .note{margin:0;color:var(--ink-body);max-width:1100px}
.pair{display:flex;gap:var(--space-8);align-items:flex-start}
.panel{border:1px solid var(--line);border-radius:var(--radius-md);background:var(--surface);padding:var(--space-5);display:flex;flex-direction:column;gap:var(--space-3);box-sizing:border-box}
.wide{width:900px}.narrow{width:360px}
.tail{margin:0 0 var(--space-2);color:var(--ink-body);line-height:24px}
.qb{display:flex;flex-wrap:wrap;gap:var(--space-2)}
.q{font:inherit;font-size:14px;line-height:20px;font-weight:500;min-height:44px;padding:var(--space-2) var(--space-4);border-radius:var(--radius-sm);cursor:pointer;text-align:left;display:flex;align-items:center;gap:var(--space-2);box-sizing:border-box;flex:1 1 auto;transition:border-color .15s,background .15s,box-shadow .15s,color .15s}
.narrow .q{flex:1 1 100%}
.q svg{fill:none;stroke-linecap:round;stroke-linejoin:round}
.q .go{width:16px;height:16px;stroke:currentColor;stroke-width:2;margin-left:auto;flex:none}
.box{display:flex;gap:var(--space-2);align-items:center}
.box .fake{flex:1;height:44px;border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface-muted);color:var(--ink-muted);display:flex;align-items:center;padding:0 var(--space-3);font-size:13px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.box .send{height:44px;padding:0 var(--space-4);border-radius:var(--radius-sm);background:var(--line);color:var(--ink-muted);display:flex;align-items:center;font-size:13px}
/* A: now */
.s-a .q{border:1px solid #8fe6e3;background:#ecfdfc;color:var(--ink)}
.s-a .q:hover{border-color:var(--ink);background:#d9fbf9}
/* B: white card, black icon tile */
.s-b .q{border:1px solid var(--line-strong);background:var(--surface);color:var(--ink);padding-left:var(--space-2)}
.s-b .ic{flex:none;width:28px;height:28px;border-radius:var(--radius-xs);background:var(--surface-inverse);display:grid;place-items:center}
.s-b .ic svg{width:14px;height:14px;stroke:var(--accent);stroke-width:2.4}
.s-b .q:hover{border-color:var(--ink);box-shadow:0 2px 8px rgba(14,17,27,.08)}
/* C: black outline, fills on hover */
.s-c .q{border:1px solid var(--ink);background:var(--surface);color:var(--ink)}
.s-c .q:hover{background:var(--surface-inverse);color:var(--ink-inverse)}
.s-c .q:hover .go{stroke:var(--accent)}
/* D: light gray, cyan left edge */
.s-d .q{border:1px solid var(--line);background:var(--surface-subtle);color:var(--ink);box-shadow:inset 3px 0 0 var(--accent)}
.s-d .q:hover{background:var(--surface);border-color:var(--ink-muted)}
/* E: black cards */
.s-e .q{border:1px solid var(--surface-inverse);background:var(--surface-inverse);color:var(--ink-inverse)}
.s-e .ic2 svg{width:16px;height:16px;stroke:var(--accent);stroke-width:2.2;display:block}
.s-e .q:hover{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
"""


def panel(cls, icon, arrow):
    qs = "".join(
        f'<button type="button" class="q">{icon}<span>{q}</span>{ARROW if arrow else ""}</button>' for q in QUESTIONS)
    return (f'<div class="panel {cls}"><p class="tail">For monthly counts, see the '
            f'<a href="#" onclick="return false">Trends</a> page.</p>'
            f'<div class="qb">{qs}</div>'
            f'<div class="box"><div class="fake">To keep this demo secure and within budget, you can only click '
            f'the suggested questions above.</div><div class="send">Send</div></div></div>')


body = []
for key, title, good, gives, icon, arrow in OPTIONS:
    body.append(
        f'<section class="opt s-{key}"><h2>{title}</h2>'
        f'<p class="note"><b>Good at:</b> {good} <b>Gives up:</b> {gives}</p>'
        f'<div class="pair">{panel("wide", icon, arrow)}{panel("narrow", icon, arrow)}</div></section>')

html = (head + CSS + "</style>\n</helmet>\n"
        '<main style="padding: var(--space-8); display: flex; flex-direction: column">'
        '<h1 class="h1" style="margin-bottom: var(--space-2)">Suggested-question cards · 5 styles</h1>'
        '<p class="muted" style="margin: 0 0 var(--space-6)">Bottom of the Ask AI conversation panel. '
        'Left: desktop. Right: phone width. Hover a card to see its hover state (play mode).</p>'
        + "".join(body) + "</main>\n</x-dc>\n</body>\n</html>\n")
open(OUT, "w", encoding="utf-8").write(html)
print("wrote", OUT)
