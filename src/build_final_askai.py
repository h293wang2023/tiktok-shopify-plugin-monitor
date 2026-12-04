"""Merge the approved Ask AI page into the final prototype (plan 4.3, Dec 4, 2026).

The final prototype (design canvas, "Final design" page) has one page file per board, all built
from the same App frame v3: Overview, Trends, Ask AI, How it works. Ask AI there was a "Planned"
placeholder. The approved Ask AI page lives on the draft canvas as the board
"AskAI-L1-landing.dc.html" (built by src/build_askai_boards.py). This script takes that board's
Ask AI panel, styles and logic and puts them into an App frame file in place of the placeholder:

- the Ask AI panel replaces the placeholder card; the sidebar loses its "Planned" tag;
- Ask AI styles are added (rules for classes the frame already has are left as the frame has them);
- the Ask AI state, methods and values join the frame's component; page names in answers
  (Overview, Trends, How it works) switch the page, as decided Dec 3, 2026;
- START_VIEW and START_THREAD let a board open on Ask AI, or on an answer that didn't load.

Usage:
  python src/build_final_askai.py <ask board .dc.html> <frame .dc.html> <out .dc.html> [view] [error]
    view: overview (default) or ask; error: add "error" to open on the D34 answer that didn't load.
"""
import json
import re
import sys

SHARED = r"(card|card-h|card-t|tile|muted|small|h1|nav-btn|pill-primary|btn|select|tag)"


def ask_css(ask):
    css = re.search(r"<style>\n(.*?)</style>", ask, re.S).group(1)
    out, skip = [], False
    for line in css.split("\n"):
        if line.startswith(":root{"):
            skip = True
        if skip:
            skip = not line.startswith("}")
            continue
        if re.match(r"(body|a|a:hover|button:focus-visible)[{,]", line):
            continue
        if re.match(r"\." + SHARED + r"(?![\w-])", line):
            continue
        if line.startswith(".chat{margin-left:auto"):
            # Drop the draft board's own sticky sidebar rule: the frame's .side does that.
            line = re.sub(r"@media \(min-width: 801px\)\{nav\[aria-label=\"Main\"\]\{[^}]*\}\}", "", line)
            # The frame's main already has padding; the narrow heading rule only for Ask AI's first screen.
            line = line.replace(".ask-main{height:auto!important;padding:var(--space-4)!important}",
                                ".ask-main{height:auto!important;min-height:0!important}")
            line = line.replace(".h1{font-size:24px}", ".ask-land .h1{font-size:24px}")
        out.append(line)
    out.append("/* Ask AI inside the app frame: the panel fills the window under the main padding (24px + 32px). */")
    out.append(".ask-main{height:calc(100vh - 56px);min-height:560px;display:flex;flex-direction:column}")
    return "\n".join(l for l in out if l.strip()) + "\n"


def ask_markup(ask):
    inner = re.search(r'<main class="ask-main"[^>]*>\n(.*?)</main>', ask, re.S).group(1)
    pages = {"Overview": "goOverview", "Trends": "goTrends", "How it works": "goHow"}
    for name, fn in pages.items():
        inner = inner.replace(f'<a class="page-link" href="#">{name}</a>',
                              f'<a class="page-link" href="#" onClick="{{{{ item.{fn} }}}}">{name}</a>')
    assert 'class="page-link" href="#">' not in inner, "a page link was not wired"
    return '<sc-if value="{{isAsk}}" hint-placeholder-val="{{ false }}">\n<div class="ask-main">\n' + inner + "</div>\n</sc-if>"


def ask_logic(ask):
    script = re.search(r'<script type="text/x-dc"[^>]*>\n(.*?)</script>', ask, re.S).group(1)
    consts = script[: script.index("class Component")]
    consts = consts.replace("const LANDING = true;", "const LANDING = true;  // Ask AI opens on the first screen (owner, Dec 4, 2026)")
    methods = script[script.index("  ask(qid) {"): script.index("  renderVals() {")]
    vals = script[script.index("  renderVals() {"):]
    vals = vals[: vals.rindex("}\n")]          # drop the class's closing brace
    vals = vals.replace("  renderVals() {", "  askVals() {", 1)
    go = ("isLoading: t.loading, isError: !t.loading && t.error, retry: () => this.retry(t.key),\n"
          "        goOverview: () => this.goPage('overview'), goTrends: () => this.goPage('trends'), goHow: () => this.goPage('how')")
    vals = vals.replace("isLoading: t.loading, isError: !t.loading && t.error, retry: () => this.retry(t.key)", go, 1)
    assert "goOverview" in vals
    methods += ("  // Page names in an answer are in-site links, same tab (owner, Dec 3, 2026).\n"
                "  goPage(v) { this.switchView(v); if (window.scrollTo) window.scrollTo(0, 0); }\n"
                "  // Leaving Ask AI and coming back keeps the conversation where it was, scrolled to the same\n"
                "  // place, not back at the top (owner, Dec 4, 2026). The panel is rebuilt on return, so the\n"
                "  // newest question's min-height (bringToTop) is set again before the scroll is restored.\n"
                "  switchView(v) {\n"
                "    if (this.state.view === 'ask') {\n"
                "      const c = document.querySelector('.ask-scroll');\n"
                "      this.askScroll = { inner: c ? c.scrollTop : 0, page: window.scrollY || 0 };\n"
                "    }\n"
                "    this.setState({ view: v });\n"
                "    if (v !== 'ask' || !this.askScroll) return;\n"
                "    const saved = this.askScroll, th = this.state.thread;\n"
                "    setTimeout(() => {\n"
                "      const c = document.querySelector('.ask-scroll');\n"
                "      const last = th.length ? document.getElementById(th[th.length - 1].key) : null;\n"
                "      if (c && last && /(auto|scroll)/.test(getComputedStyle(c).overflowY)) {\n"
                "        last.setAttribute('data-newest', '1');\n"
                "        last.style.minHeight = Math.max(0, c.clientHeight - 48) + 'px';\n"
                "      }\n"
                "      if (c) c.scrollTop = saved.inner;\n"
                "      if (window.scrollTo) window.scrollTo(0, saved.page);\n"
                "    }, 60);\n"
                "  }\n")
    return consts, methods, vals


def merge(ask, app, view="overview", error=False):
    # Sidebar: Ask AI is no longer "Planned".
    app, n = re.subn(r'<span class="tag" style="background: rgba\(255,255,255,0\.14\); color: var\(--ink-inverse\)">Planned</span>', "", app)
    assert n == 1, "Planned tag not found"
    # Styles.
    app = app.replace("</style>\n", ask_css(ask) + "</style>\n", 1)
    # Page.
    app, n = re.subn(r'<sc-if value="\{\{isAsk\}\}".*?</sc-if>', lambda m: ask_markup(ask), app, count=1, flags=re.S)
    assert n == 1, "Ask AI placeholder not found"
    # Logic.
    consts, methods, vals = ask_logic(ask)
    start = [{"key": "t0", "qid": "D34", "idx": 0, "loading": False, "error": True, "greeting": False}] if error else []
    consts += f"const START_VIEW = {json.dumps(view)};\nconst START_THREAD = {json.dumps(start)};\n"
    i = app.index("class Component extends DCLogic")
    app = app[:i] + consts + app[i:]
    old = 'this.state = { view: "overview", '
    assert old in app
    app = app.replace(old, "this.state = { view: START_VIEW, thread: START_THREAD.slice(), seq: START_THREAD.length + 1, qOpen: false, ", 1)
    app = app.replace("    this.state = { view: START_VIEW", "    this.next = {};\n    this.state = { view: START_VIEW", 1)
    app = app.replace("  scrollToSel(cat, page) {", methods + vals + "\n  scrollToSel(cat, page) {", 1)
    old = "go: function () { self.setState({ view: v }); }"
    assert app.count(old) == 1, "sidebar navigation not found"
    app = app.replace(old, "go: function () { self.switchView(v); }")
    old = "    return {\n      nav: {"
    assert app.count(old) == 1
    app = app.replace(old, "    return Object.assign(this.askVals(), {\n      nav: {")
    j = app.rindex("\n    };\n  }\n}\n</script>")
    app = app[:j] + "\n    });\n  }\n}\n</script>" + app[j + len("\n    };\n  }\n}\n</script>"):]
    return app


if __name__ == "__main__":
    ask = open(sys.argv[1]).read()
    app = open(sys.argv[2]).read()
    view = sys.argv[4] if len(sys.argv) > 4 else "overview"
    error = len(sys.argv) > 5 and sys.argv[5] == "error"
    open(sys.argv[3], "w").write(merge(ask, app, view, error))
    print("wrote", sys.argv[3])
