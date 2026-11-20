"""Fetch the help center pages the owner marked "Yes" (Ask AI step 1.3 -> 3.1).

Reads `docs/help-center/help_center_candidates.xlsx` (sheet "Candidates", column
"Include?"), opens each page in a headless browser (Playwright + Chromium) and stores
the article text in the `help_pages` table of `data/reviews.db`. The database is not
in git: these are copies of third-party pages, kept only for our own processing.

Why a browser: a plain download misses text the pages build with JavaScript
(setup steps behind "Path 1 / Path 2" choices, FAQ answers), e.g. the Seller
University FAQ came back with 9,954 characters by download vs 23,364 in a browser.

Headings are kept as Markdown marks ("## Title", one # per level) and list items as "- ",
so `src/help_chunks.py` can cut passages at section borders (first version, Nov 19, 2026,
kept only plain lines and passages were cut mid-section; old table kept as `help_pages_v1`).
Buttons, forms and similar controls are removed before the text is read.

Pages whose article text equals a page already stored (a redirect) are kept as a row with
`duplicate_of` set and no text, so the same article is not indexed twice.

Usage:
  python src/fetch_help_pages.py            # fetch all Yes pages not stored yet
  python src/fetch_help_pages.py --refetch  # fetch all Yes pages again
  python src/fetch_help_pages.py --report   # print what is stored
"""

import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import openpyxl
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent.parent
SHEET = ROOT / "docs" / "help-center" / "help_center_candidates.xlsx"
DB_PATH = ROOT / "data" / "reviews.db"
DELAY_MS = 2500
MIN_CHARS = 800  # below this, check the page by hand
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)

# The element holding the article body on each site (found by inspecting the pages).
SELECTORS = [
    ("help.shopify.com", "article.article"),
    ("ads.tiktok.com/resources/help/article", ".article_wrapper_slug_center"),
    ("ads.tiktok.com/business", "main"),
    ("seller-us.tiktok.com/university", "article.article-main"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS help_pages (
    row_id       INTEGER PRIMARY KEY,  -- '#' in the candidates sheet
    source       TEXT,
    title        TEXT,                 -- title in the sheet
    page_title   TEXT,                 -- the page's own <h1>
    url          TEXT,                 -- address in the sheet
    final_url    TEXT,                 -- address after redirects
    categories   TEXT,                 -- related categories from the sheet
    duplicate_of INTEGER,              -- row_id of the same page, if a redirect
    fetched_at   TEXT,
    chars        INTEGER,
    text         TEXT
)
"""


def yes_rows():
    ws = openpyxl.load_workbook(SHEET)["Candidates"]
    hdr = [c.value for c in ws[1]]
    rows = [dict(zip(hdr, r)) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
    return [r for r in rows if (r["Include?"] or "").strip() == "Yes"]


def selector_for(url):
    for prefix, sel in SELECTORS:
        if prefix in url:
            return sel
    return "main"


def clean(text):
    lines = [" ".join(l.split()) for l in text.splitlines()]
    out = []
    for l in lines:
        if not l or l in ("Was the information helpful?", "Yes", "No"):
            continue
        if out and out[-1] == l:
            continue
        out.append(l)
    return "\n".join(out)


# Runs in the page before reading the text: marks headings and list items, removes controls.
MARK_JS = """(sel) => {
  const el = document.querySelector(sel) || document.body;
  el.querySelectorAll('script,style,svg,iframe,form,button,input,select,nav').forEach(n => n.remove());
  el.querySelectorAll('h1,h2,h3,h4,h5,h6').forEach(h => {
    const level = Number(h.tagName[1]);
    h.prepend(document.createTextNode('#'.repeat(level) + ' '));
  });
  el.querySelectorAll('li').forEach(li => li.prepend(document.createTextNode('- ')));
}"""


def fetch(page, url):
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector("h1", timeout=30000)
    page.wait_for_timeout(2000)  # let late scripts fill in the article
    sel = selector_for(page.url)
    h1 = page.query_selector("h1")
    title = h1.inner_text().strip() if h1 else ""
    page.evaluate(MARK_JS, sel)
    el = page.query_selector(sel) or page.query_selector("body")
    return page.url, title, clean(el.inner_text())


def report(con):
    print(f"{'#':>3} {'chars':>6}  title / note")
    for rid, chars, title, dup in con.execute(
            "SELECT row_id, chars, page_title, duplicate_of FROM help_pages ORDER BY row_id"):
        note = f"  (same page as #{dup})" if dup else ("  <- check by hand" if chars < MIN_CHARS else "")
        print(f"{rid:>3} {chars:>6}  {title}{note}")
    n, total = con.execute(
        "SELECT COUNT(*), SUM(chars) FROM help_pages WHERE duplicate_of IS NULL").fetchone()
    print(f"\n{n} distinct pages, {total:,} characters (~{total // 4:,} tokens)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refetch", action="store_true")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    con = sqlite3.connect(DB_PATH)
    if args.refetch:
        con.execute("DROP TABLE IF EXISTS help_pages")
    con.execute(SCHEMA)
    if args.report:
        report(con)
        return

    done = {r[0] for r in con.execute("SELECT row_id FROM help_pages")}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(user_agent=USER_AGENT, viewport={"width": 1300, "height": 900})
        for row in yes_rows():
            if row["#"] in done:
                continue
            try:
                final_url, h1, text = fetch(page, row["URL"])
            except Exception as e:  # noqa: BLE001 - report and move on
                print(f"#{row['#']:>2} failed: {type(e).__name__}")
                continue
            # same article text as a page already stored (a redirect to it) -> duplicate
            hit = con.execute(
                "SELECT row_id FROM help_pages WHERE text = ? AND duplicate_of IS NULL", (text,)
            ).fetchone()
            dup = hit[0] if hit else None
            con.execute(
                "INSERT OR REPLACE INTO help_pages VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (row["#"], row["Source"], row["Title"], h1, row["URL"], final_url,
                 row["Related categories"], dup,
                 datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 0 if dup else len(text), None if dup else text),
            )
            con.commit()
            print(f"#{row['#']:>2} {len(text):>6} chars  {h1}" + (f"  (same page as #{dup})" if dup else ""))
            page.wait_for_timeout(DELAY_MS)
        browser.close()
    report(con)


if __name__ == "__main__":
    main()
