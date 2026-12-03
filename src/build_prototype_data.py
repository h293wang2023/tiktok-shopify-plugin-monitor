"""Export one month's dashboard data (summary points and problem reviews) as JSON.

Used to load real months into the design prototype (App frame v3), and the first
piece of the `site/` build. Reads only stored results: the C2d classification run,
label overrides, Sonnet display translations and the Haiku summaries (S2 for dev
months, S2-test for test months). No model calls.

Usage:
  .venv/bin/python src/build_prototype_data.py --months 2025-11 ... 2026-10 --out months.json
"""
import argparse
import csv
import datetime
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import overrides  # noqa: E402
import summarize  # noqa: E402
from score import AREAS, CATEGORY_ORDER, REFERENCE_TRANSLATION  # noqa: E402
from score_summary import load_points, read_config  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
import window  # noqa: E402
RUN = ROOT / "data" / "runs" / window.RUN / "config.txt"  # data/window.json (was window-2026-11-05)
AREA_ORDER = ["TikTok Shop", "Marketing", "General & app setup"]
AREA_NAME = {"TikTok Shop": "TikTok Shop", "Marketing": "TikTok Ads", "General & app setup": "General App Issue"}
# Display-only names (owner, Nov 10, 2026); IDs and the frozen category list are unchanged.
DISPLAY_NAME = {"M3": "Ads support and other"}
# Haiku summaries (summarize-v6): dev months were run in S2, test months in S2-test, later months by
# src/monthly_refresh.py in S2-prod. All three share model, prompt version and prompt hash, and a
# stored summary is found by those plus the hash of the month's input, so one config finds them all.
SUMMARY_CONFIG = window.SUMMARY_EXPERIMENT


def mask(store: str) -> str:
    """First and last letter with at most 6 stars between (owner, Nov 10, 2026)."""
    s = (store or "").strip()
    if len(s) <= 2:
        return s[:1] + "*"
    return s[0] + "*" * min(len(s) - 2, 6) + s[-1]


def month_label(month: str) -> str:
    d = datetime.date.fromisoformat(month + "-01")
    return f"{d.strftime('%B')} {d.year}"


def build_month(conn, run_cfg, info, fixes, ref, month):
    name = lambda c: DISPLAY_NAME.get(c, info[c][0])  # noqa: E731
    rows = conn.execute(
        """SELECT r.review_id, r.rating, r.review_date, r.is_edited, r.body, r.store_name, r.country,
                  c.has_problem, c.categories, c.is_english, c.language, c.translation
           FROM reviews r JOIN classifications c ON r.review_id = c.review_id AND r.content_hash = c.content_hash
           WHERE c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ? AND substr(r.review_date, 1, 7) = ?
           ORDER BY r.review_date DESC, r.review_id DESC""",
        (run_cfg["model"], run_cfg["prompt_version"], run_cfg["prompt_hash"], month)).fetchall()
    reviews = {}
    for rid, rating, d, edited, body, store, country, hp, cs, is_en, lang, tr in rows:
        hp, cats = fixes.get(rid, (bool(hp), [c for c in cs.split(";") if c]))
        if not hp:
            continue
        text = body if is_en else (ref.get(rid) or tr or body)
        dt = datetime.date.fromisoformat(d)
        rv = {"id": f"#{rid}", "date": ("Edited " if edited else "") + f"{dt.strftime('%b')} {dt.day}, {dt.year}",
              "stars": rating, "store": mask(store), "country": country or "",
              "text": " ".join(text.split()), "lang": "" if is_en else (lang or "another language")}
        for c in cats:
            reviews.setdefault(c, []).append(rv)

    _, points = load_points(conn, read_config(SUMMARY_CONFIG), run_cfg, month)
    if points is None:
        raise SystemExit(f"{month}: no stored summary matches the current reviews; re-run src/summarize.py")
    areas = []
    for a in AREA_ORDER:
        here = [c for c in CATEGORY_ORDER if AREAS[c[0]] == a]
        with_rev = sorted([c for c in here if c in reviews], key=lambda c: (-len(reviews[c]), CATEGORY_ORDER.index(c)))
        pts = [{"cat": p["category"], "name": name(p["category"]), "text": p["text"],
                "n": len(reviews.get(p["category"], []))} for p in points if AREAS[p["category"][0]] == a]
        pts.sort(key=lambda p: -p["n"])
        ids = {r["id"] for c in with_rev for r in reviews[c]}
        areas.append({"key": a, "name": AREA_NAME[a], "count": len(ids), "points": pts,
                      "cats": [{"id": c, "name": name(c), "reviews": reviews[c]} for c in with_rev],
                      "empty": [name(c) for c in here if c not in reviews]})
    total = len({r["id"] for v in reviews.values() for r in v})
    label = month_label(month)
    return {"label": label, "short": label.split()[0], "total": total, "areas": areas}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--months", nargs="+", help="default: every month in data/window.json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    run_cfg = dict(l.split(": ", 1) for l in RUN.read_text().splitlines() if ": " in l)
    conn = sqlite3.connect(summarize.DB_PATH)
    ref = dict(conn.execute("SELECT review_id, translation FROM translations WHERE model = ? AND prompt_version = ?",
                            REFERENCE_TRANSLATION).fetchall())
    info, fixes = summarize.category_info(), overrides.load()
    months = [build_month(conn, run_cfg, info, fixes, ref, m) for m in (args.months or window.months())]
    Path(args.out).write_text(json.dumps(months, ensure_ascii=False, indent=1))
    for m in months:
        print(m["label"], m["total"], {a["name"]: (a["count"], len(a["points"])) for a in m["areas"]})


if __name__ == "__main__":
    main()
