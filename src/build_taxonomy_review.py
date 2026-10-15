"""Build an HTML page for the owner to review the draft clusters.

Shows each cluster's draft name, definition, scope and notes, then every snippet with
its star rating, date, original review text and a link to the review on Shopify.
Store names are left out.

Usage:
  python src/build_taxonomy_review.py --run kmeans-k12
"""

import argparse
import html
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
REVIEW_URL = "https://apps.shopify.com/reviews/{}"

SCOPE_LABEL = {"plugin": "Plugin issue", "non-plugin": "Not a plugin issue", "mixed": "Mixed"}

CSS = """
:root { --bg:#fbfbfa; --card:#fff; --text:#1d1d1f; --muted:#6b6b70; --line:#e4e4e7;
  --plugin:#0b6e4f; --plugin-bg:#e3f4ec; --non:#8a4b00; --non-bg:#fcefdc;
  --mixed:#4b3fa8; --mixed-bg:#ece9fb; --link:#0b57d0; --note-bg:#fff8e1; }
@media (prefers-color-scheme: dark) { :root { --bg:#161618; --card:#1f1f22; --text:#ececee;
  --muted:#a0a0a8; --line:#34343a; --plugin:#6fd3a8; --plugin-bg:#173328; --non:#f0b765;
  --non-bg:#3a2a14; --mixed:#b3a8ff; --mixed-bg:#29244a; --link:#8ab4f8; --note-bg:#33301c; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--text);
  font:15px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
main { max-width: 980px; margin: 0 auto; padding: 32px 16px 64px; }
h1 { font-size: 26px; margin: 0 0 6px; }
h2 { font-size: 19px; margin: 0; }
p.lead { color: var(--muted); margin: 0 0 24px; }
a { color: var(--link); }
table { width:100%; border-collapse: collapse; background:var(--card);
  border:1px solid var(--line); border-radius:10px; overflow:hidden; margin-bottom:32px; }
th, td { text-align:left; padding:8px 12px; border-bottom:1px solid var(--line); vertical-align:top; }
th { font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); }
td.num { text-align:right; font-variant-numeric: tabular-nums; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px;
  padding:20px; margin-bottom:20px; }
.head { display:flex; gap:10px; align-items:baseline; flex-wrap:wrap; }
.id { color:var(--muted); font-variant-numeric: tabular-nums; }
.pill { font-size:12px; font-weight:600; padding:2px 8px; border-radius:999px; white-space:nowrap; }
.tablewrap { overflow-x:auto; margin-bottom:32px; }
.tablewrap table { margin-bottom:0; }
@media (max-width: 600px) { th, td { padding:6px 8px; } .card { padding:14px; } }
.pill.plugin { color:var(--plugin); background:var(--plugin-bg); }
.pill.non-plugin { color:var(--non); background:var(--non-bg); }
.pill.mixed { color:var(--mixed); background:var(--mixed-bg); }
.def { margin:8px 0; }
.note { background:var(--note-bg); border-radius:8px; padding:8px 12px; margin:8px 0 12px; }
.meta { color:var(--muted); font-size:13px; }
ul.snips { list-style:none; padding:0; margin:12px 0 0; }
ul.snips li { border-top:1px solid var(--line); padding:10px 0; }
.snip { font-weight:500; }
.example { font-size:12px; font-weight:600; color:var(--plugin); margin-left:6px; }
details { margin-top:4px; }
summary { cursor:pointer; color:var(--muted); font-size:13px; }
blockquote { margin:6px 0 0; padding:8px 12px; border-left:3px solid var(--line);
  white-space:pre-wrap; font-size:14px; }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", default="kmeans-k12")
    args = parser.parse_args()
    out_path = ROOT / "docs" / f"taxonomy-review-{args.run}.html"

    conn = sqlite3.connect(DB_PATH)
    drafts_json, model = conn.execute(
        "SELECT drafts_json, model FROM cluster_drafts WHERE run_id = ? "
        "ORDER BY created_at DESC LIMIT 1",
        (args.run,),
    ).fetchone()
    drafts = {d["cluster"]: d for d in json.loads(drafts_json)}

    snippets = defaultdict(list)
    for cluster, snippet, review_id, rating, review_date, body in conn.execute(
        """SELECT c.cluster, c.snippet, r.review_id, r.rating, r.review_date, r.body
           FROM clusters c JOIN reviews r USING (review_id)
           WHERE c.run_id = ? ORDER BY c.cluster, r.rating, r.review_date DESC""",
        (args.run,),
    ):
        snippets[cluster].append((snippet, review_id, rating, review_date, body))

    order = sorted(snippets, key=lambda c: -len(snippets[c]))
    total = sum(len(v) for v in snippets.values())
    e = html.escape

    parts = [
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        f"<title>Category Draft Review</title><style>{CSS}</style></head><body><main>",
        "<h1>Category draft review</h1>",
        f"<p class='lead'>{total} problem snippets from merchant reviews, grouped automatically "
        f"into {len(order)} clusters ({e(args.run)}). Names, definitions, scope and notes are "
        f"drafts by {e(model)} for you to merge, split and rename. Test-set reviews are "
        "excluded.</p>",
        "<div class='tablewrap'><table><tr><th>#</th><th>Draft name</th><th>Scope</th><th>Snippets</th>"
        "<th>Reviews</th></tr>",
    ]
    for c in order:
        d = drafts.get(c, {})
        n_reviews = len({s[1] for s in snippets[c]})
        parts.append(
            f"<tr><td class='id'>{c}</td><td><a href='#c{c}'>{e(d.get('name', '(no draft)'))}</a>"
            f"</td><td><span class='pill {e(d.get('scope', ''))}'>"
            f"{SCOPE_LABEL.get(d.get('scope'), '')}</span></td>"
            f"<td class='num'>{len(snippets[c])}</td><td class='num'>{n_reviews}</td></tr>"
        )
    parts.append("</table></div>")

    for c in order:
        d = drafts.get(c, {})
        examples = set(d.get("example_review_ids", []))
        parts.append(
            f"<section class='card' id='c{c}'><div class='head'><span class='id'>#{c}</span>"
            f"<h2>{e(d.get('name', '(no draft)'))}</h2><span class='pill {e(d.get('scope', ''))}'>"
            f"{SCOPE_LABEL.get(d.get('scope'), '')}</span></div>"
            f"<p class='def'>{e(d.get('definition', ''))}</p>"
        )
        if d.get("note"):
            parts.append(f"<div class='note'><strong>Note:</strong> {e(d['note'])}</div>")
        parts.append(f"<div class='meta'>{len(snippets[c])} snippets</div><ul class='snips'>")
        for snippet, review_id, rating, review_date, body in snippets[c]:
            tag = "<span class='example'>Example</span>" if review_id in examples else ""
            parts.append(
                f"<li><div class='snip'>{e(snippet)}{tag}</div>"
                f"<div class='meta'>{'★' * rating}{'☆' * (5 - rating)} · {review_date} · "
                f"<a href='{REVIEW_URL.format(review_id)}' target='_blank' rel='noopener'>"
                f"Review {review_id}</a></div>"
                f"<details><summary>Original review</summary><blockquote>{e(body)}"
                f"</blockquote></details></li>"
            )
        parts.append("</ul></section>")

    parts.append("</main></body></html>")
    out_path.write_text("\n".join(parts))
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
