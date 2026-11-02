"""Build an HTML page for the owner to review the draft clusters.

Shows each cluster's draft name, definition and notes (grouped by product area when
the runs are per area), then every snippet with
its star rating, date, original review text and a link to the review on Shopify.
Store names are left out.

Usage:
  python src/build_taxonomy_review.py --runs kmeans-k12
  python src/build_taxonomy_review.py --out taxonomy-review-by-area.html \
      --runs tiktok_shop-kmeans-k7 app_setup-kmeans-k4 marketing-kmeans-k2 general-kmeans-k2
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
h2.area { font-size:22px; margin:36px 0 14px; }
blockquote { margin:6px 0 0; padding:8px 12px; border-left:3px solid var(--line);
  white-space:pre-wrap; font-size:14px; }
"""


AREA_NAMES = {
    "tiktok_shop": "TikTok Shop",
    "app_setup": "App & account setup",
    "marketing": "Marketing",
    "general": "General",
}


def area_of(run_id: str) -> str | None:
    return next((a for a in AREA_NAMES if run_id.startswith(f"{a}-")), None)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", nargs="+", default=["kmeans-k12"],
                        help="one clustering run, or one run per product area")
    parser.add_argument("--out", help="output file name in docs/")
    args = parser.parse_args()
    run_set = "+".join(args.runs)
    out_path = ROOT / "docs" / (args.out or f"taxonomy-review-{args.runs[0]}.html")

    conn = sqlite3.connect(DB_PATH)
    drafts_json, model = conn.execute(
        "SELECT drafts_json, model FROM cluster_drafts WHERE run_id = ? "
        "ORDER BY created_at DESC LIMIT 1",
        (run_set,),
    ).fetchone()
    # Older drafts key groups by cluster number, newer ones by "area/cluster".
    drafts = {str(d.get("group", d.get("cluster"))): d for d in json.loads(drafts_json)}

    sections = []  # (area name or None, {group key: [snippet rows]})
    for run_id in args.runs:
        area = area_of(run_id)
        groups = defaultdict(list)
        for cluster, snippet, review_id, rating, review_date, body in conn.execute(
            """SELECT c.cluster, c.snippet, r.review_id, r.rating, r.review_date, r.body
               FROM clusters c JOIN reviews r USING (review_id)
               WHERE c.run_id = ? ORDER BY c.cluster, r.rating, r.review_date DESC""",
            (run_id,),
        ):
            key = f"{area}/{cluster}" if area else str(cluster)
            groups[key].append((snippet, review_id, rating, review_date, body))
        sections.append((AREA_NAMES.get(area), groups))

    total = sum(len(v) for _, g in sections for v in g.values())
    n_groups = sum(len(g) for _, g in sections)
    e = html.escape

    def anchor(key):
        return "g-" + key.replace("/", "-")

    parts = [
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        f"<title>Category Draft Review</title><style>{CSS}</style></head><body><main>",
        "<h1>Category draft review</h1>",
        f"<p class='lead'>{total} problem snippets from merchant reviews, grouped automatically "
        f"into {n_groups} groups. Names, definitions and notes are drafts by {e(model)} for you "
        "to merge, split and rename. Test-set reviews are excluded.</p>",
        "<div class='tablewrap'><table><tr><th>Area</th><th>Draft name</th><th>Snippets</th>"
        "<th>Reviews</th></tr>",
    ]
    for area_name, groups in sections:
        for key in sorted(groups, key=lambda k: -len(groups[k])):
            d = drafts.get(key, {})
            n_reviews = len({s[1] for s in groups[key]})
            parts.append(
                f"<tr><td class='id'>{e(area_name or '')}</td>"
                f"<td><a href='#{anchor(key)}'>{e(d.get('name', '(no draft)'))}</a></td>"
                f"<td class='num'>{len(groups[key])}</td><td class='num'>{n_reviews}</td></tr>"
            )
    parts.append("</table></div>")

    for area_name, groups in sections:
        if area_name:
            n = sum(len(v) for v in groups.values())
            parts.append(f"<h2 class='area'>{e(area_name)} <span class='id'>· {n} snippets</span></h2>")
        for key in sorted(groups, key=lambda k: -len(groups[k])):
            d = drafts.get(key, {})
            examples = set(d.get("example_review_ids", []))
            scope = d.get("scope")
            pill = (f"<span class='pill {e(scope)}'>{SCOPE_LABEL.get(scope, '')}</span>"
                    if scope else "")
            parts.append(
                f"<section class='card' id='{anchor(key)}'><div class='head'>"
                f"<span class='id'>{e(key)}</span><h2>{e(d.get('name', '(no draft)'))}</h2>{pill}"
                f"</div><p class='def'>{e(d.get('definition', ''))}</p>"
            )
            if d.get("note"):
                parts.append(f"<div class='note'><strong>Note:</strong> {e(d['note'])}</div>")
            parts.append(f"<div class='meta'>{len(groups[key])} snippets</div><ul class='snips'>")
            for snippet, review_id, rating, review_date, body in groups[key]:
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
