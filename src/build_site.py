"""Build the public dashboard in site/ from the final prototype and the database (plan 4.4, Dec 4, 2026).

The approved prototype (the Final design App frame board, copied to src/site/app_template.dc.html) is the
source of the page: its markup, CSS, copy and page logic are used unchanged. This script swaps in the
current data and turns the canvas-only template into a static page:

  - monthly data from data/dashboard_months.json (src/build_prototype_data.py; every month in data/window.json)
  - the Trends numbers, counted from data/reviews.db (all reviews, 1-2 star, average rating) and the
    count tool (reviews reporting a problem, by area)
  - the overall rating and review count from the live Shopify listing (fallback: the template's numbers)
  - the template markup parsed into a small JSON tree that site/dc-lite.js renders with React

No model calls. Ask AI shows the pre-generated demo answers already in the template.

Usage:
  .venv/bin/python src/build_site.py            # writes site/index.html, site/dc-lite.js, site/how-shopify-listing.jpg
"""
import hashlib
import json
import re
import shutil
import sqlite3
import sys
from html.parser import HTMLParser
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
import count_tool  # noqa: E402
import window  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "src" / "site" / "app_template.dc.html"
OUT = ROOT / "site"
DB = ROOT / "data" / "reviews.db"
LISTING = "https://apps.shopify.com/tiktok"
FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
        "October", "November", "December"]

# Demo answers whose numbers no longer match the data after November 2026 was loaded (Dec 4, 2026):
# D05's totals were "of 120" problem reviews Jan-Oct 2026, now 121 (one late October review); every
# percentage rounds the same. D14 answer 4 (index 3) gives shares "of 26", now 27, so it is left out.
TEXT_FIXES = [("of 120", "of 121", 13)]  # all 13 are in the D05 answers
DROP_ANSWERS = ["D14_3"]

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def label(month):
    y, m = month.split("-")
    return f"{FULL[int(m) - 1]} {y}"


def trend_rows():
    months = count_tool.month_range(window.FIRST_MONTH, window.LAST_MONTH)
    conn = sqlite3.connect(DB)
    rows = []
    for m in months:
        n, low, avg = conn.execute(
            "SELECT COUNT(*), SUM(rating <= 2), AVG(rating) FROM reviews WHERE substr(review_date, 1, 7) = ?",
            (m,)).fetchone()
        prob = count_tool.count_reviews(m, m, "reviews_reporting_a_problem", group_by="area")
        areas = {k: v["count"] for k, v in prob.get("groups", {}).items()}
        rows.append({"m": m, "n": n, "low": low or 0, "prob": prob["count"],
                     "shop": areas.get("TikTok Shop", 0), "mkt": areas.get("TikTok Ads", 0),
                     "gen": areas.get("General App Issue", 0), "avg": round(avg, 2)})
    return rows


def listing_numbers():
    """(rating, review count) from the listing's structured data; None if the page can't be read."""
    try:
        html = requests.get(LISTING, headers={"User-Agent": "Mozilla/5.0 (portfolio dashboard build)"}, timeout=20).text
        count = re.search(r'"ratingCount"\s*:\s*"?(\d+)', html)
        value = re.search(r'"ratingValue"\s*:\s*"?([\d.]+)', html)
        if count and value:
            return f"{float(value.group(1)):.1f}", int(count.group(1))
    except Exception as e:  # noqa: BLE001
        print("listing not read:", e)
    return None


def replace_line(t, prefix, new):
    lines = t.split("\n")
    hits = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(hits) == 1, prefix
    lines[hits[0]] = new
    return "\n".join(lines)


def swap_data(t):
    months = json.loads((ROOT / "data" / "dashboard_months.json").read_text())
    months = list(reversed(months))  # newest first, as in the template
    mj = json.dumps(months, ensure_ascii=False)
    # A few merchants wrote Markdown bold (**...**) in their reviews; the page shows plain text, so drop the
    # markers and keep the words. Masked store names (S******e) can't match: the text between needs no stars.
    mj, n = re.subn(r"\*\*([^*\"]+?)\*\*", r"\1", mj)
    print(f"review text: {n} bold markers removed")
    t = replace_line(t, "var MONTHS = ", "var MONTHS = " + mj + ";")
    order = [m["label"] for m in reversed(months)]
    t = replace_line(t, "var ORDER = ", "var ORDER = " + json.dumps(order) + ";")
    keys = {label(m): m for m in count_tool.month_range(window.FIRST_MONTH, window.LAST_MONTH)}
    assert set(keys) == set(order), (set(keys) ^ set(order))
    t = replace_line(t, "var MONTH_KEY = ", "var MONTH_KEY = " + json.dumps(dict(reversed(list(keys.items())))) + ";")
    start = t.index("var TREND = [")
    end = t.index("];", start) + 2
    body = ",\n".join("  { m: \"%s\", n: %d, low: %d, prob: %d, shop: %d, mkt: %d, gen: %d, avg: %.2f }" % (
        r["m"], r["n"], r["low"], r["prob"], r["shop"], r["mkt"], r["gen"], r["avg"]) for r in trend_rows())
    t = t[:start] + "var TREND = [\n" + body + "\n];" + t[end:]
    live = listing_numbers()
    if live:
        rating, count = live
        old = '<span class="kpi-v num">4.8<span class="kpi-u">★</span></span>\n<!-- Total from the Shopify listing (15,962 in the PRD, Oct 2026); the site build reads the live count. -->\n<span class="muted small num">All time · 15,962 reviews</span>'
        assert t.count(old) == 1
        t = t.replace(old, f'<span class="kpi-v num">{rating}<span class="kpi-u">★</span></span>\n'
                           f'<span class="muted small num">All time · {count:,} reviews</span>')
        print(f"listing: {rating} stars, {count:,} reviews")
    for old, new, n in TEXT_FIXES:
        assert t.count(old) == n, (old, t.count(old))
        t = t.replace(old, new)
    line = [l for l in t.split("\n") if l.startswith("const INCLUDED = ")][0]
    inc = json.loads(line[len("const INCLUDED = "):].rstrip(";"))
    inc = [k for k in inc if k not in DROP_ANSWERS]
    t = replace_line(t, "const INCLUDED = ", "const INCLUDED = " + json.dumps(inc) + ";")
    return t, order


class Tree(HTMLParser):
    """Template markup -> [tag, {attr: value}, [children]] / "text"."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = ["#root", {}, []]
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = [tag, {k: ("" if v is None else v) for k, v in attrs}, []]
        self.stack[-1][2].append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1][2].append([tag, {k: ("" if v is None else v) for k, v in attrs}, []])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if not data.strip() and self.stack[-1][0] == "#root":
            return
        self.stack[-1][2].append(data)  # whitespace kept as written, as an HTML page would

    def handle_comment(self, data):
        pass


def parse_template(markup):
    p = Tree()
    p.feed(markup)
    p.close()
    return p.root[2]


def build():
    src = TEMPLATE.read_text()
    src, order = swap_data(src)
    helmet = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
    body = re.search(r"</helmet>(.*?)</x-dc>", src, re.S).group(1)
    script = re.search(r"<script type=\"text/x-dc\" data-dc-script[^>]*>(.*?)</script>", src, re.S).group(1)
    tree = [n for n in parse_template(body) if not (isinstance(n, str) and not n.strip())]
    assert len(tree) == 1, "template must have one root element"
    OUT.mkdir(exist_ok=True)
    (OUT / "app.js").write_text(
        "// Generated by src/build_site.py from the final prototype. Do not edit by hand.\n"
        "window.DC_TREE = " + json.dumps(tree[0], ensure_ascii=False, separators=(",", ":")) + ";\n"
        + script.strip() + "\nwindow.DC_COMPONENT = Component;\n")
    shutil.copy(ROOT / "src" / "site" / "dc-lite.js", OUT / "dc-lite.js")
    shutil.copy(ROOT / "src" / "site" / "how-shopify-listing.jpg", OUT / "how-shopify-listing.jpg")
    first, last = order[0], order[-1]
    # file hashes in the script URLs, so a browser never runs an old app.js or dc-lite.js after an update
    ver = {f: hashlib.sha1((OUT / f).read_bytes()).hexdigest()[:10] for f in ("app.js", "dc-lite.js")}
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>App Review Monitor · TikTok app on the Shopify App Store</title>
<meta name="description" content="What merchants reported about the TikTok app on the Shopify App Store, {first} to {last}, read and summarized by AI. An independent portfolio project.">
{helmet.strip()}
</head>
<body>
<div id="root"></div>
<noscript>This dashboard needs JavaScript.</noscript>
<script src="https://unpkg.com/react@18.3.1/umd/react.production.min.js" crossorigin></script>
<script src="https://unpkg.com/react-dom@18.3.1/umd/react-dom.production.min.js" crossorigin></script>
<script src="dc-lite.js?v={ver['dc-lite.js']}"></script>
<script src="app.js?v={ver['app.js']}"></script>
<script>DCLite.mount(document.getElementById("root"), window.DC_COMPONENT, window.DC_TREE);</script>
</body>
</html>
"""
    (OUT / "index.html").write_text(page)
    (OUT / ".nojekyll").write_text("")
    print("wrote", OUT / "index.html", f"({first} to {last})")


if __name__ == "__main__":
    build()
