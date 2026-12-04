"""Put the How it works page into the final prototype (Dec 4, 2026).

The copy comes from the owner-approved proposal doc (Claude Doc
https://claude.ai/artifact/KVbpxx9bSz475RYBP6xfDq, Dec 4, 2026): intro "Why I built this", then three
sections: 1 From public reviews to answers (flow diagram), 2 Evaluation: how I knew it worked
(evaluation diagram and four lessons), 3 What it cost. The two diagrams are the doc's diagrams,
redrawn with the dashboard's tokens.

Every App frame board of the final canvas has a How it works view; this script replaces that view's
old placeholder (four numbered step cards) with the new page, in every frame file given.

Usage:
  python src/build_final_how.py <frame .dc.html> <out .dc.html> [view]
    view: keep (default, the board keeps its start page) or how (the board opens on How it works).
"""
import re
import sys

GITHUB = "https://github.com/h293wang2023/tiktok-shopify-plugin-monitor"

CSS = """
/* How it works (Dec 4, 2026). */
.how{display:flex;flex-direction:column;gap:var(--space-6);max-width:880px}
.how-intro{display:flex;flex-direction:column;gap:var(--space-3);max-width:720px;color:var(--ink-body)}
.how-intro p{margin:0}
.how-hook{font-family:var(--font-display);font-size:20px;line-height:28px;font-weight:700;color:var(--ink)}
.how-shot{margin:var(--space-1) 0;display:flex;flex-direction:column;gap:var(--space-2)}
.how-shot-img{display:flex;align-items:center;gap:var(--space-4);padding:var(--space-4) var(--space-5);border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface-subtle)}
.how-shot-logo{flex:none;width:56px;height:56px;border-radius:var(--radius-sm);background:var(--surface-inverse);display:grid;place-items:center}
.how-shot-logo svg{width:28px;height:28px}
.how-body{padding:var(--space-4) var(--space-5) var(--space-5);display:flex;flex-direction:column;gap:var(--space-4);color:var(--ink-body)}
.how-body p{margin:0}
.how-fig{margin:0;display:flex;flex-direction:column;gap:var(--space-2)}
.how-fig-t{font-size:14px;font-weight:700;color:var(--ink)}
.how-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.how-scroll svg{display:block;width:100%;min-width:640px;height:auto;font-family:var(--font-sans)}
.how-fig .muted{font-size:12px;line-height:16px}
.how-h3{margin:var(--space-2) 0 0;font-family:var(--font-display);font-size:16px;line-height:24px;font-weight:700;color:var(--ink)}
.how-lesson{display:flex;flex-direction:column;gap:var(--space-2);padding-left:var(--space-4);border-left:3px solid var(--accent)}
.how-lesson ul,.how-cost ul{margin:0;padding-left:20px;display:flex;flex-direction:column;gap:var(--space-1)}
.how-cost{display:flex;flex-direction:column;gap:var(--space-3)}
.how-foot{font-size:13px;color:var(--ink-muted)}
.s-edge{stroke:var(--line-strong)}.f-edge{fill:var(--line-strong)}
.t-ink{fill:var(--ink)}.t-quiet{fill:var(--ink-muted)}.t-good{fill:var(--success)}
"""

TILE = {
    "flow": '<path d="M4 6h6M14 6h6M4 18h6M14 18h6"/><path d="M10 6h4M10 18h4"/><path d="M17 6v12"/>',
    "check": '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
    "cost": '<circle cx="12" cy="12" r="9"/><path d="M15 9.5c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .9-3 2s1.3 1.7 3 2 3 .9 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.5M12 6v2M12 16v2"/>',
}


def card(hid, icon, title, body):
    return (f'<section class="card" aria-labelledby="{hid}" style="display: flex; flex-direction: column">\n'
            f'<div class="card-h"><h2 id="{hid}" class="card-t"><span class="tile" aria-hidden="true">'
            f'<svg viewBox="0 0 24 24">{TILE[icon]}</svg></span>{title}</h2></div>\n'
            f'<div class="how-body">\n{body}\n</div>\n</section>')


def box(x, y, w, h, main=False):
    if main:
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="var(--surface-subtle)" stroke="var(--ink)" stroke-width="1.5"/>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" class="s-edge" stroke-width="1.25"/>'


def t(x, y, s, cls="t-ink", size=None, bold=False, anchor=None):
    a = f' font-size="{size}"' if size else ""
    a += ' font-weight="600"' if bold else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" class="{cls}"{a}>{s}</text>'


def arrow_defs(mid):
    return (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
            f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="f-edge"/></marker></defs>')


def flow_svg():
    """The doc's flow diagram (widget 1a0eae78, pub 13), its title moved out of the picture."""
    W, H, ya, yb = 164, 140, 74, 278
    p = [f'<svg viewBox="0 44 760 384" role="img" aria-label="Four AI steps, each tested against a target" font-size="11.5">',
         arrow_defs("how-arrow"),
         t(24, 62, "Monthly report · Overview and Trends", "t-quiet", bold=True),
         t(24, 266, "Ask AI", "t-quiet", bold=True),
         '<g fill="none" class="s-edge" stroke-width="1.25">']
    for d in ["M188 144H206", "M372 144H390", "M556 144H574", "M474 214V242H290V276",
              "M188 348H206", "M372 348H390", "M556 348H574"]:
        p.append(f'<path d="{d}" marker-end="url(#how-arrow)"/>')
    p.append("</g>")
    p.append(t(382, 236, "problem reviews by category", "t-quiet", size=10.5, anchor="middle"))
    steps = [
        (24, ya, False, "Collect reviews", ["Public reviews from", "the Shopify App Store"], [("Updated monthly", "t-quiet", None)]),
        (208, ya, False, "Find problems", ["Haiku reads every", "review and decides", "whether it's a problem", "worth noticing"],
         [("93% recall", "t-good", 13), ("99% precision", "t-good", 13)]),
        (392, ya, False, "Sort by category", ["16 categories in", "3 areas: Shop, Ads,", "and the app itself"],
         [("91% category", "t-good", 13), ("match rate", "t-good", 13)]),
        (576, ya, False, "Monthly summary", ["One point per", "category, each under", "20 words"],
         [("97% of summary", "t-good", 13), ("points are accurate", "t-good", 13)]),
        (24, yb, False, "A question", ["Tested on 92 golden", "questions: 35 to tune,", "57 held out"], []),
        (208, yb, False, "Haiku answers", ["From the reviews, a", "background brief and", "a counting tool"], []),
        (392, yb, False, "Verify answers", ["Haiku verify each claim", "against the cited reviews", "Numbers locked by code"], []),
    ]
    for x, y, main, name, lines, scores in steps:
        p.append(box(x, y, W, H, main))
        p.append(t(x + 12, y + 24, name, size=13, bold=True))
        for i, line in enumerate(lines):
            p.append(t(x + 12, y + 44 + 16 * i, line))
        for i, (s, cls, size) in enumerate(scores):
            p.append(t(x + 12, y + 112 + 16 * i, s, cls, size=size, bold=True))
    x, y = 576, yb
    p.append(box(x, y, W, H, True))
    p.append(t(x + 12, y + 24, "Answer + reviews", size=13, bold=True))
    p.append(t(x + 12, y + 44, "Every claim cites"))
    p.append(t(x + 12, y + 60, "a merchant review"))
    for i, s in enumerate(["Faithful 93%", "Key point coverage 89%", "Correct refusal 98%", "Prompt injection 12/12"]):
        p.append(t(x + 12, y + 80 + 16 * i, s, "t-good", size=11, bold=True))
    p.append("</svg>")
    return "\n".join(p)


def eval_svg():
    """The doc's evaluation diagram (widget d4204d3f, pub 3), its title moved out of the picture."""
    p = [f'<svg viewBox="0 44 760 344" role="img" aria-label="Decide what good means, tune on one set, prove it once on another" font-size="11.5">',
         arrow_defs("loop-arrow"),
         t(24, 62, "1 · Before any tuning", "t-quiet", bold=True),
         t(256, 62, "2 · Tune on the dev set", "t-quiet", bold=True),
         t(520, 62, "3 · Prove it once", "t-quiet", bold=True),
         '<rect x="256" y="72" width="232" height="304" rx="8" fill="var(--surface-subtle)" class="s-edge" stroke-width="1.25"/>']
    for y, name, l1, l2 in [(80, "Define success", "Metrics and targets,", "written down first"),
                            (168, "Build answer keys", "200 hand-labeled reviews,", "92 golden questions"),
                            (256, "Split dev and test", "Tune on dev; the test", "set stays sealed")]:
        p += [box(24, y, 200, 72), t(36, y + 24, name, size=13, bold=True), t(36, y + 44, l1), t(36, y + 60, l2)]
    p.append('<g fill="none" class="s-edge" stroke-width="1.25">')
    for d in ["M124 152V166", "M124 240V254", "M224 292H240V118H270", "M372 148V158", "M372 220V230",
              "M372 292V302", "M472 334H480V118H474", "M488 116H518"]:
        p.append(f'<path d="{d}" marker-end="url(#loop-arrow)"/>')
    p.append("</g>")
    for y, name, l1 in [(88, "Change one thing", "Prompt, model or examples"), (160, "Run it twice", "To see the normal noise"),
                        (232, "Score and read errors", "Code checks + AI judge"), (304, "Keep or roll back", "Keep gains beyond the noise")]:
        p += ['<rect x="272" y="%d" width="200" height="60" rx="8" fill="var(--surface)" class="s-edge" stroke-width="1.25"/>' % y,
              t(284, y + 22, name, size=13, bold=True), t(284, y + 42, l1)]
    p += [box(520, 80, 216, 72, True), t(532, 104, "Test run, once", size=13, bold=True),
          t(532, 124, "On reviews and questions"), t(532, 140, "never used for tuning"),
          box(520, 168, 216, 208), t(532, 192, "Results, all above target", size=13, bold=True)]
    rows = [("Recall", "93%"), ("Precision", "99%"), ("Category match rate", "91%"), ("Summary points accurate", "97%"),
            ("Ask AI faithful", "93%"), ("Key point coverage", "89%"), ("Correct refusal", "98%"), ("Prompt injection blocked", "12/12")]
    for i, (k, v) in enumerate(rows):
        y = 214 + 20 * i
        p += [t(532, y, k), t(724, y, v, "t-good", bold=True, anchor="end")]
    p.append("</svg>")
    return "\n".join(p)


INTRO = """<div class="how-intro">
<p class="how-hook">Over 16,000 merchant reviews, and reading them was nobody's job.</p>
<p>When I was a PM on TikTok Ads, working on ad signals, many Shopify merchants sent us their Pixel events through the TikTok plugin. Then I realized the plugin does far more: it connects a Shopify store to TikTok Shop, TikTok Ads and the merchant's TikTok accounts, and many stores depend on it every day.</p>
<figure class="how-shot">
<a class="how-shot-img" href="https://apps.shopify.com/tiktok" target="_blank" rel="noopener" aria-label="The TikTok plugin on the Shopify App Store (opens in a new tab)">
<span class="how-shot-logo" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="var(--accent)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18"/></svg></span>
<span style="display: flex; flex-direction: column; gap: 2px; color: var(--ink-muted)"><span style="color: var(--ink); font-weight: 700">Screenshot of the Shopify App Store listing</span><span class="small">Name, rating and the four-bullet description, cropped</span></span>
</a>
<figcaption class="muted small">The TikTok plugin on the Shopify App Store. Merchants install it to connect their store to TikTok Shop and TikTok Ads. <a href="https://apps.shopify.com/tiktok" target="_blank" rel="noopener">View on Shopify ↗</a></figcaption>
</figure>
<p>Its reviews were one of the few places merchants told us plainly what broke. But we built it together with Shopify, and it sits between TikTok Shop and TikTok Ads. With ownership shared across teams and companies, reading its reviews was nobody's job.</p>
<p>The plugin has over 16,000 reviews so far, but most say nothing specific, and the useful ones rarely say which product failed. Spotting a pattern meant scrolling page after page: slow, tedious work nobody had time for.</p>
<p>So I built the tool I wished I'd had. <strong>This dashboard reads every public review of the TikTok plugin on the Shopify App Store to answer two questions: how is the plugin doing, and what went wrong from the merchant's point of view?</strong></p>
<p>It's a personal project, and also my way of learning hands-on what building with AI really takes: sorting messy text, writing and testing prompts, comparing models, and proving an AI's answers can be trusted before anyone relies on them.</p>
</div>"""


def page():
    s1 = card("how-flow-h", "flow", "From public reviews to answers", f"""<p>Every month, the system pulls the new reviews from the Shopify App Store, and AI reads each one: does it describe a real problem, and which part of TikTok is it about? Then AI writes a short summary of the month.</p>
<figure class="how-fig">
<figcaption class="how-fig-t">Four AI steps, each tested against a target</figcaption>
<div class="how-scroll">{flow_svg()}</div>
<span class="muted">AI reads and writes; every count on this site comes straight from the database.</span>
</figure>""")
    s2 = card("how-eval-h", "check", "Evaluation: how I knew it worked", f"""<p>A demo can look great and still be wrong half the time. So every AI step went through the same three stages: decide what good means and build an answer key; tune on one set of reviews and questions; then prove the result once on a set the AI had never seen.</p>
<figure class="how-fig">
<figcaption class="how-fig-t">Decide what good means, tune on one set, prove it once on another</figcaption>
<div class="how-scroll">{eval_svg()}</div>
</figure>
<h3 class="how-h3">What the tests taught me</h3>
<div class="how-lesson"><strong>Examples can make a model worse.</strong><p>Adding example reviews to a prompt is the textbook fix, so I tried 4, then 8. The model started copying the examples' labels onto reviews that only looked similar, and it found fewer of the right categories: 85% before, about 80% with examples. I took the examples out and kept clear rules instead.</p></div>
<div class="how-lesson"><strong>The bigger model isn't always better.</strong><p>I expected Sonnet to write better summaries. In a blind comparison, the smaller Haiku made fewer mistakes (1 vs 4), always stayed under 20 words, and I preferred it 6 times out of 10. Haiku got the job, at a lower cost.</p></div>
<div class="how-lesson"><strong>Background knowledge works better written than retrieved.</strong><p>To understand TikTok's products, the AI needed background knowledge. I tried two ways to give it before finding one that worked:</p>
<ul><li>RAG: I cut the help-center pages into passages and fetched the matching ones for each question. The search mostly brought back the wrong passages: in a pilot with test questions, fewer than half of the top 5 passages for each question were relevant.</li>
<li>Help pages in the prompt: Help center docs are full of concrete steps and happy paths, which don't teach the AI how the products fit together.</li></ul>
<p>So I wrote my own background brief, about 860 words. TikTok runs many separate systems (Seller Center, Business Center, Ads Manager, TikTok for Business), each with its own terms, and the same word can mean different things in each. "Catalog" can be the shop's product list or the catalog behind ads; "verification" can happen in Seller Center or in Business Center. Merchants rarely say which one they mean. <strong>The brief explains what each product is for, how the accounts connect, and how to read these ambiguous words.</strong></p></div>
<div class="how-lesson"><strong>A second check beat a longer prompt.</strong><p>At first, only 73% of Ask AI's answers were fully backed by the reviews they cited. Then I added a second step: another AI call rereads each answer against its reviews and fixes what they don't support, while code makes sure no number or citation changes. That reached 98% while tuning, and 93% on the held-out test.</p></div>""")
    s3 = card("how-cost-h", "cost", "What it cost", """<div class="how-cost">
<p>Building and testing everything cost about $31 in AI calls. About three quarters of that went to a bigger model checking a smaller one's work, not to the work itself:</p>
<ul><li><strong>Ask AI, about $19:</strong> about $11 for Opus judging answers, about $3 for Opus drafting answer keys, the rest for Haiku answering and checking.</li>
<li><strong>Finding and sorting problems, about $8:</strong> mostly Opus labeling a test set ($6.56).</li>
<li><strong>Monthly summaries, about $4:</strong> Mostly Opus judging the summaries.</li></ul>
<p>Running it costs a few cents a month: adding November 2026 (169 new reviews, its summary and translations) cost $0.025, and one Ask AI answer, with its check, costs less than a cent.</p>
<p>How I kept it cheap:</p>
<ul><li><strong>Haiku, the smallest model, does the daily work:</strong> reading reviews, writing summaries, answering questions. I tried Sonnet on summaries (a tie) and Gemini Flash on Ask AI (less accurate and much slower); Haiku held up.</li>
<li><strong>Bigger models only check or help prepare.</strong> Opus labels test data and judges answers; Sonnet translates non-English reviews for display.</li>
<li><strong>Judging ran through the Batch API,</strong> at half price.</li>
<li><strong>No paying twice for the same work:</strong> every AI result is stored with the model and prompt that produced it. When I rerun a step, reviews already processed with the same model and prompt reuse the stored result, so only new or changed reviews cost money.</li></ul>
<p><strong>A demo that can't be misused.</strong> An open question box on a public site invites people to trick the AI, and every question costs money. So visitors pick from suggested questions, and each answer was written ahead of time by the same system and checked before going live.</p>
</div>""")
    return f"""<sc-if value="{{{{isHow}}}}" hint-placeholder-val="{{{{ false }}}}">
<div class="how">
<div style="display: flex; flex-direction: column; gap: 2px">
<h1 class="h1">How it works</h1>
<span class="muted">How the AI behind this dashboard was built and tested.</span>
</div>
{INTRO}
{s1}
{s2}
{s3}
<p class="how-foot" style="margin: 0">Full experiment records, prompts and code are on <a href="{GITHUB}" target="_blank" rel="noopener">GitHub ↗</a></p>
</div>
</sc-if>"""


def build(app, view="keep"):
    app, n = re.subn(r'<sc-if value="\{\{isHow\}\}".*?</sc-if>', lambda m: page(), app, count=1, flags=re.S)
    assert n == 1, "How it works view not found"
    if "/* How it works (Dec 4, 2026). */" not in app:
        app = app.replace("</style>\n", CSS.lstrip("\n") + "</style>\n", 1)
    if view == "how":
        app, n = re.subn(r'const START_VIEW = "[a-z]+";', 'const START_VIEW = "how";', app, count=1)
        assert n == 1, "START_VIEW not found"
    return app


if __name__ == "__main__":
    app = open(sys.argv[1]).read()
    view = sys.argv[3] if len(sys.argv) > 3 else "keep"
    open(sys.argv[2], "w").write(build(app, view))
    print("wrote", sys.argv[2])
