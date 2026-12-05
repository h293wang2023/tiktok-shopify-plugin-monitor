"""Three layout options for the How it works page (Dec 4, 2026, owner: "the layout looks messy,
especially the first part; give me a few versions").

The words are the approved ones from src/build_final_how.py; only the layout changes. All three share
the same fixes for sections 1-3 (a wider page, lessons as small cards, the cost as two columns) and
differ in the intro:

  A  Side by side: the story on the left, the Shopify screenshot on the right.
  B  Heading "Why I built this" with the story and the screenshot side by side; the hook and the two
     questions removed (owner canvas comments, Dec 4, 2026: first the black band, then its content).
  C  Intro card: the intro becomes a card like the other sections, the two questions in a callout.

Usage:
  python src/build_final_how_options.py <frame .dc.html> <out .dc.html> <A|B|C>
The board opens on How it works.
"""
import re
import sys

from build_final_how import GITHUB, card, flow_svg

HOOK = "Over 16,000 merchant reviews, and reading them was nobody's job."
P_PM = ("As a PM on TikTok Ads, working on ad signals, I saw many Shopify merchants send their Pixel events "
        "through the TikTok plugin. The plugin does much more: it connects a store to TikTok Shop, TikTok Ads and "
        "TikTok accounts, and many stores rely on it every day.")
P_NOBODY = ("Its reviews were one of the few places merchants said plainly what broke. But the plugin was built with "
            "Shopify and sits between TikTok Shop and TikTok Ads, so reading its reviews was nobody's job.")
P_16K = ("The plugin has over 16,000 reviews. Most say nothing specific, and the useful ones rarely say which product "
         "failed. Finding a pattern meant scrolling page after page.")
P_BUILT = "So I built the tool I wished I'd had."
P_QUESTIONS = ("This dashboard reads every public review of the TikTok plugin on the Shopify App Store to answer two "
               "questions: how is the plugin doing, and what went wrong from the merchant's point of view?")
Q1 = "How is the plugin doing?"
Q2 = "What went wrong from the merchant's point of view?"
P_LEARN = ("I built this dashboard as a personal project, and as a way to learn hands-on what building with AI takes: "
           "sorting messy text, testing prompts, comparing models, and proving the answers can be trusted.")

SHOT = """<figure class="hv-shot">
<a class="hv-shot-img" href="https://apps.shopify.com/tiktok" target="_blank" rel="noopener" aria-label="The TikTok plugin on the Shopify App Store (opens in a new tab)"><img src="./how-shopify-listing.jpg" alt="The TikTok app listing on the Shopify App Store: name, 4.8 rating, video and description" width="1084" height="604"></a>
<figcaption class="muted small">The TikTok plugin on the Shopify App Store. Merchants install it to connect their store to TikTok Shop and TikTok Ads. <a href="https://apps.shopify.com/tiktok" target="_blank" rel="noopener">View on Shopify ↗</a></figcaption>
</figure>"""

CSS = """
/* How it works layout options (Dec 4, 2026). */
.hv{display:flex;flex-direction:column;gap:var(--space-6);max-width:1120px}
.hv p{margin:0}
.hv-text{display:flex;flex-direction:column;gap:var(--space-3);color:var(--ink-body);max-width:68ch}
.hv-hook{font-family:var(--font-display);font-size:24px;line-height:32px;font-weight:700;color:var(--ink);margin:0}
.hv-shot{margin:0;display:flex;flex-direction:column;gap:var(--space-2)}
.hv-shot-img{display:block;border:1px solid var(--line);border-radius:var(--radius-sm);overflow:hidden}
.hv-shot-img img{display:block;width:100%;height:auto}
.hv-split{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:var(--space-8);align-items:start}
@media (max-width: 1000px){.hv-split{grid-template-columns:1fr;gap:var(--space-5)}}
.hv-hero{display:flex;flex-direction:column;gap:var(--space-4)}
.hv-hero .hv-hook{font-size:28px;line-height:36px}
.hv-hero-sub{color:var(--ink-body);max-width:68ch}
.hv-qs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:var(--space-3)}
.hv-q{display:flex;gap:var(--space-3);align-items:flex-start;padding:var(--space-4);border-radius:var(--radius-sm);font-weight:700;line-height:1.35}
.hv-hero .hv-q{background:var(--surface-subtle);color:var(--ink)}
.hv-callout .hv-q{background:var(--surface);color:var(--ink);border:1px solid var(--line)}
.hv-q-n{flex:none;width:24px;height:24px;border-radius:var(--radius-xs);background:var(--accent);color:var(--ink);display:grid;place-items:center;font-size:12px}
.hv-callout{display:flex;flex-direction:column;gap:var(--space-3);padding:var(--space-4) var(--space-5);border-radius:var(--radius-sm);background:var(--surface-subtle)}
.hv-body{padding:var(--space-5) var(--space-6) var(--space-6);display:flex;flex-direction:column;gap:var(--space-5);color:var(--ink-body)}
.hv-h2{margin:0;font-family:var(--font-display);font-size:20px;line-height:28px;font-weight:700;color:var(--ink)}
.hv-h3{margin:0;font-family:var(--font-display);font-size:18px;line-height:26px;font-weight:700;color:var(--ink)}
.hv-lessons{display:grid;grid-template-columns:1fr;gap:var(--space-4)}
.hv-lesson{display:flex;flex-direction:column;gap:var(--space-2);padding:var(--space-4) var(--space-5);border-radius:var(--radius-sm);background:var(--surface-subtle)}
.hv-lesson-wide{grid-column:1/-1}
.hv-lesson h4{margin:0;font-size:15px;line-height:22px;font-weight:700;color:var(--ink)}
.hv-tried{display:grid;grid-template-columns:1fr;gap:var(--space-3)}
.hv-tried > div{padding:var(--space-3) var(--space-4);border-radius:var(--radius-sm);background:var(--surface);border:1px solid var(--line)}
.hv-tag{display:block;font-size:12px;line-height:16px;font-weight:700;color:var(--ink-muted);margin-bottom:2px}
.hv-fail{display:block;margin-top:var(--space-2);font-size:13px;line-height:18px;font-weight:600;color:var(--ink-muted)}
.hv-ok{display:block;margin-top:var(--space-2);font-size:13px;line-height:18px;font-weight:600;color:var(--success)}
.hv-cost{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--space-6)}
@media (max-width: 760px){.hv-cost{grid-template-columns:1fr}}
.hv-col{display:flex;flex-direction:column;gap:var(--space-3)}
.hv-rows{display:flex;flex-direction:column;border-top:1px solid var(--line)}
.hv-row{display:grid;grid-template-columns:1fr auto;gap:2px var(--space-4);padding:var(--space-3) 0}
.hv-row b{color:var(--ink)}.hv-row .num{font-weight:700;color:var(--ink);text-align:right}
.hv-row .muted{grid-column:1/-1;font-size:13px}
.hv-cheap{margin:0;padding-left:20px;display:flex;flex-direction:column;gap:var(--space-2)}
.hv-note{padding:var(--space-4) var(--space-5);border-radius:var(--radius-sm);color:var(--ink-body)}
/* One rule for the page (owner, Dec 4, 2026, color version b of design review 1.4): every panel is
   light gray; color is not used to mark the monthly report, Ask AI or testing, because the Overview KPI
   tints already mean something else. The black tags on the two flow rows name the parts. */
.hv .hv-m{background:var(--surface-subtle);border:1px solid var(--line)}
.hv .hv-a{background:var(--surface-subtle);border:1px solid var(--line)}
.hv-lesson .fl-tag{align-self:flex-start}
.hv-rows{gap:var(--space-2);border-top:0}
.hv .hv-row{border-radius:var(--radius-sm);padding:var(--space-3) var(--space-4)}
"""


EVAL_CSS = """
/* Evaluation diagram in HTML (design review 1.2, owner, Dec 4, 2026). */
.ev{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr) minmax(0,1fr);gap:var(--space-6);align-items:start}
.ev-ph{position:relative;display:flex;flex-direction:column;gap:var(--space-3);padding:var(--space-4);border-radius:var(--radius-md, 12px);border:1px solid var(--line);background:var(--surface-subtle)}
.ev-ph + .ev-ph::before{content:"→";position:absolute;left:calc(-1 * var(--space-6));width:var(--space-6);top:calc(50% - 12px);text-align:center;font-size:18px;line-height:24px;color:var(--ink-muted)}
.ev-dev{background:var(--surface-subtle);border-color:var(--line)}
.ev-h{display:flex;align-items:center;gap:var(--space-2);font-weight:700;color:var(--ink);font-size:15px;line-height:22px}
.ev-steps{display:flex;flex-direction:column;gap:var(--space-5)}
.ev-step{position:relative;display:flex;flex-direction:column;gap:2px;padding:var(--space-3) var(--space-4);border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface)}
.ev-step + .ev-step::before{content:"↓";position:absolute;left:0;right:0;top:calc(-1 * var(--space-5));line-height:var(--space-5);text-align:center;font-size:16px;color:var(--ink-muted)}
.ev-final{border:1.5px solid var(--ink)}
.ev-rep{display:flex;align-items:center;gap:var(--space-2);font-size:13px;line-height:18px;font-weight:600;color:var(--ink-body)}
.ev-rep::before{content:"↻";font-size:18px;line-height:18px;color:var(--ink)}
.ev-res{margin-top:var(--space-2);padding-top:var(--space-2);border-top:1px solid var(--line);font-size:13px;line-height:19px;color:var(--ink-body)}
@media (max-width: 800px){.ev{grid-template-columns:1fr}.ev-ph + .ev-ph::before{content:"↓";left:0;right:0;width:auto;top:calc(-1 * var(--space-6));line-height:var(--space-6);font-size:16px}}
"""


def eval_html():
    """The evaluation diagram as HTML panels, like the flow diagram (design review 1.2; replaces eval_svg here).
    The result list is gone (review 1.1): the results sit on the flow diagram's step cards."""
    def steps(items):
        return "".join(f'<div class="ev-step{c}"><span class="fl-t">{n}</span><span class="fl-d">{d}</span>{x}</div>'
                       for n, d, c, x in items)

    def ph(n, title, body, cls="", extra=""):
        return (f'<div class="ev-ph{cls}"><div class="ev-h"><span class="fl-n">{n}</span>{title}</div>'
                f'<div class="ev-steps">{body}</div>{extra}</div>')

    p1 = steps([("Define success", "Define metrics and targets", "", ""),
                ("Build answer keys", "200 hand-labeled reviews, 92 golden questions", "", ""),
                ("Split dev and test", "Tune on dev; the test set stays sealed", "", "")])
    p2 = steps([("Change one thing", "Prompt, model or examples", "", ""),
                ("Run it twice", "To see the normal noise", "", ""),
                ("Score and read errors", "Code checks + AI judge", "", ""),
                ("Keep or roll back", "Keep gains beyond the noise", "", "")])
    p3 = steps([("Test run, once", "On reviews and questions never used for tuning", " ev-final", "")])
    return ('<div class="ev" role="group" aria-label="Decide what good means, tune on one set, prove it once on another">'
            + ph(1, "Before any tuning", p1)
            + ph(2, "Tune on the dev set", p2, " ev-dev", '<span class="ev-rep">Repeat</span>')
            + ph(3, "Prove it once", p3) + "</div>")


def hcard(hid, icon, title, body):
    """card() from the final builder, with the roomier body of the options."""
    return card(hid, icon, title, body).replace('<div class="how-body">', '<div class="hv-body">', 1)


def intro(v):
    story = f"<p>{P_PM}</p>\n<p>{P_NOBODY}</p>\n<p>{P_16K}</p>"
    if v == "A":
        return f"""<div class="hv-split">
<div class="hv-text">
<p class="hv-hook">{HOOK}</p>
{story}
<p>{P_BUILT} <strong>{P_QUESTIONS}</strong></p>
<p>{P_LEARN}</p>
</div>
{SHOT}
</div>"""
    if v == "B":
        # Hero removed with its content (owner canvas comments, Dec 4, 2026).
        return f"""<div class="hv-split">
<div class="hv-text">
<h2 class="hv-h2">Why I built this</h2>
{story}
<p>{P_LEARN}</p>
</div>
{SHOT}
</div>"""
    return hcard("how-why-h", "flow", "Why I built this", f"""<div class="hv-split">
<div class="hv-text">
<p class="hv-hook">{HOOK}</p>
{story}
</div>
{SHOT}
</div>
<div class="hv-callout">
<p>{P_BUILT} This dashboard reads every public review of the TikTok plugin on the Shopify App Store to answer two questions:</p>
<div class="hv-qs"><div class="hv-q"><span class="hv-q-n">1</span>{Q1}</div><div class="hv-q"><span class="hv-q-n">2</span>{Q2}</div></div>
</div>
<p style="max-width: 68ch">{P_LEARN}</p>""").replace("M4 6h6M14 6h6M4 18h6M14 18h6", "M12 3v3M12 18v3M3 12h3M18 12h3", 1)


def sections():
    s1 = hcard("how-flow-h", "flow", "From public reviews to answers", f"""<p>Every month, the system pulls the new reviews from the Shopify App Store, and AI reads each one: does it describe a real problem, and which part of TikTok is it about? Then AI writes a short summary of the month. Ask AI answers questions from the same reviews, and a second AI call checks each answer before it is shown.</p>
<figure class="how-fig">
<div class="how-scroll" style="max-width: 900px">{flow_svg()}</div>
</figure>""")
    s2 = hcard("how-eval-h", "check", "Evaluation: how I knew it worked", f"""<p>A demo can look great and still be wrong half the time. So every AI step went through the same three stages: decide what good means and build an answer key; tune on one set of reviews and questions; then prove the result once on a set the AI had never seen.</p>
<figure class="how-fig">
{eval_html()}
</figure>
<h3 class="hv-h3">What the tests taught me</h3>
<div class="hv-lessons">
<div class="hv-lesson hv-lesson-wide hv-a"><h4>Background knowledge works better written than retrieved.</h4><p>To understand TikTok's products, the AI needed background knowledge. I tried one way and ruled out another before finding one that worked:</p>
<div class="hv-tried"><div><span class="hv-tag">Tried first: RAG</span>I cut the help-center pages into passages and fetched the matching ones for each question. The search mostly brought back the wrong passages: in a pilot with test questions, fewer than half of the top 5 passages for each question were relevant.<span class="hv-fail">Didn't work</span></div>
<div><span class="hv-tag">Ruled out: help pages in the prompt</span>Help center docs are full of concrete steps and happy paths, which don't teach the AI how the products fit together.</div>
<div><span class="hv-tag">Then: my own background brief</span>I wrote my own background brief, about 860 words. TikTok runs many separate systems (Seller Center, Business Center, Ads Manager, TikTok for Business), each with its own terms, and the same word can mean different things in each. For example, "catalog" can be the shop's product list or the catalog behind ads; "verification" can happen in Seller Center or in Business Center. Merchants rarely say which one they mean. <strong>The brief explains what each product is for, how the accounts connect, and how to read these ambiguous words.</strong><span class="hv-ok">Worked</span></div></div></div>
<div class="hv-lesson hv-m"><h4>Examples (few-shot) can make a model worse.</h4><p>Adding example reviews to a prompt is the textbook fix, so I tried 4 examples. The model started copying the examples' labels onto reviews that only looked similar, and it found fewer of the right categories: 85% before, about 80% with examples. I took the examples out and kept clear rules instead.</p></div>
<div class="hv-lesson hv-m"><h4>The bigger model isn't always better.</h4><p>I expected Sonnet to write better summaries. In a blind comparison, the smaller Haiku made fewer mistakes (1 vs 4), always stayed under 20 words, and I preferred it 6 times out of 10. Haiku got the job, at a lower cost.</p></div>
<div class="hv-lesson hv-lesson-wide hv-a"><h4>A second check beat a longer prompt.</h4><p>At first, only 73% of Ask AI's answers were fully backed by the reviews they cited. Then I added a second step: another AI call rereads each answer against its reviews and fixes what they don't support, while code makes sure no number or citation changes. That reached 98% while tuning, and 93% on the held-out test.</p></div>
</div>""")
    s3 = hcard("how-cost-h", "cost", "What it cost", """<p>Building and testing everything cost about $31 in AI calls. About three quarters of that went to a bigger model checking a smaller one's work, not to the work itself:</p>
<div class="hv-cost">
<div class="hv-col">
<div class="hv-rows">
<div class="hv-row hv-a"><b>Ask AI</b><span class="num">about $19</span><span class="muted">About $11 for Opus judging answers, about $3 for Opus drafting answer keys, the rest for Haiku answering and checking.</span></div>
<div class="hv-row hv-m"><b>Finding and sorting problems</b><span class="num">about $8</span><span class="muted">Mostly Opus labeling a test set ($6.56).</span></div>
<div class="hv-row hv-m"><b>Monthly summaries</b><span class="num">about $4</span><span class="muted">Mostly Opus judging the summaries.</span></div>
</div>
<h3 class="hv-h3" style="font-size: 15px; line-height: 22px">Running it</h3>
<div class="hv-rows">
<div class="hv-row hv-m"><b>Each month's new data</b><span class="num">about $0.03</span><span class="muted">Adding November 2026 (169 new reviews, its summary and translations) cost $0.025. One Ask AI answer, with its check, costs less than a cent.</span></div>
</div>
</div>
<div class="hv-col">
<h3 class="hv-h3" style="font-size: 15px; line-height: 22px">How I kept it cheap</h3>
<ul class="hv-cheap"><li><strong>Haiku, the smallest model, does the daily work:</strong> reading reviews, writing summaries, answering questions. I tried Sonnet on summaries (a tie) and Gemini Flash on Ask AI (less accurate and much slower); Haiku held up.</li>
<li><strong>Bigger models only check or help prepare.</strong> Opus labels test data and judges answers; Sonnet translates non-English reviews for display.</li>
<li><strong>Judging ran through the Batch API,</strong> at half price.</li>
<li><strong>No paying twice for the same work:</strong> every AI result is stored with the model and prompt that produced it. When I rerun a step, reviews already processed with the same model and prompt reuse the stored result, so only new or changed reviews cost money.</li></ul>
</div>
</div>
<p class="hv-note hv-a"><strong>A demo that can't be misused.</strong> An open question box on a public site invites people to trick the AI, and every question costs money. So visitors pick from suggested questions, and each answer was written ahead of time by the same system and checked before going live.</p>""")
    return s1, s2, s3


def page(v):
    s1, s2, s3 = sections()
    return f"""<sc-if value="{{{{isHow}}}}" hint-placeholder-val="{{{{ false }}}}">
<div class="hv">
<div style="display: flex; flex-direction: column; gap: 2px">
<h1 class="h1">How it works</h1>
<span class="muted">The story behind this dashboard and the AI behind each page.</span>
</div>
{intro(v)}
{s1}
{s2}
{s3}
<p class="how-foot" style="margin: 0">Full experiment records, prompts and code are on <a href="{GITHUB}" target="_blank" rel="noopener">GitHub ↗</a></p>
</div>
</sc-if>"""


def build(app, v):
    app, n = re.subn(r'<sc-if value="\{\{isHow\}\}".*?</sc-if>', lambda m: page(v), app, count=1, flags=re.S)
    assert n == 1, "How it works view not found"
    app = app.replace("</style>\n", (CSS + EVAL_CSS).lstrip("\n") + "</style>\n", 1)
    app, n = re.subn(r'const START_VIEW = "[a-z]+";', 'const START_VIEW = "how";', app, count=1)
    assert n == 1, "START_VIEW not found"
    return app


if __name__ == "__main__":
    app = open(sys.argv[1]).read()
    open(sys.argv[2], "w").write(build(app, sys.argv[3]))
    print("wrote", sys.argv[2])
