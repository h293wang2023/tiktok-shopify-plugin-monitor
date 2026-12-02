"""Ask AI count tool: the only source of numbers in Ask AI answers (Ask AI PRD: counts come
from the database through tool use, never counted by the model).

Read-only. It counts either all reviews (with or without text, as on the dashboard) or problem
reviews (classification run window-2026-11-05 with owner overrides, as on the dashboard), over a
range of whole months inside the data window, with optional filters and grouping. It also
returns both totals for the same months so a share can name its denominator.

Usage:
  python src/count_tool.py selftest   # checks against numbers already on the dashboard
"""

import sqlite3
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
FIRST_MONTH, LAST_MONTH = "2025-11", "2026-10"

CATEGORIES = {
    "S1": "Seller verification and approval", "S2": "Policy enforcement and suspensions",
    "S3": "New-seller limits and category access", "S4": "Product sync and mapping",
    "S5": "Orders, shipping and fulfilment", "S6": "Payouts and seller-funded promotions",
    "S7": "Shop support", "S8": "Other TikTok Shop issue",
    "M1": "Pixel and catalog issues", "M2": "Ad creation and performance",
    "M3": "Ads support and other",
    "A1": "Account connection and login", "A2": "App errors and installation",
    "A3": "Setup complexity and interface", "G1": "Support, area unclear",
    "G3": "Other general issue",
}
AREAS = {"S": "TikTok Shop", "M": "TikTok Ads", "A": "General App Issue", "G": "General App Issue"}

TOOL = {
    "name": "count_reviews",
    "description": (
        "Count reviews of the TikTok app on the Shopify App Store from the dashboard database "
        f"(data covers {FIRST_MONTH} to {LAST_MONTH}; a review counts in the month of its date, "
        "or its edit date if edited). Use it for every number in an answer: how many, what share, "
        "which is most or least. "
        "measure: 'all_reviews' counts every review, with or without text; 'problem_reviews' counts "
        "reviews whose text reports a specific problem (the dashboard's problem reviews). "
        "Negative reviews are all_reviews with stars [1, 2]. "
        "area and categories apply only to problem_reviews. One review can be in more than one "
        "category and area, so grouped counts can add up to more than the total. "
        "Every result also gives the totals of all reviews and of problem reviews in the same months, "
        "for shares. Categories: "
        + "; ".join(f"{k} {v}" for k, v in CATEGORIES.items())
        + ". Areas: TikTok Shop (S1-S8), TikTok Ads (M1-M3), General App Issue (A1-A3, G1, G3)."),
    "input_schema": {
        "type": "object",
        "properties": {
            "from_month": {"type": "string", "description": "First month, YYYY-MM"},
            "to_month": {"type": "string", "description": "Last month, YYYY-MM (inclusive)"},
            "measure": {"type": "string", "enum": ["all_reviews", "problem_reviews"]},
            "stars": {"type": "array", "items": {"type": "integer", "minimum": 1, "maximum": 5},
                      "description": "Only these star ratings"},
            "country": {"type": "string", "description": "Only this country, e.g. 'United States'"},
            "area": {"type": "string", "enum": ["TikTok Shop", "TikTok Ads", "General App Issue"]},
            "categories": {"type": "array", "items": {"type": "string", "enum": list(CATEGORIES)},
                           "description": "Reviews in any of these categories"},
            "group_by": {"type": "string", "enum": ["none", "month", "category", "area"]},
        },
        "required": ["from_month", "to_month", "measure"],
    },
}


@lru_cache(maxsize=1)
def _data():
    """(all reviews: [(month, stars, country)], problem reviews: [(month, stars, country, cats)])."""
    from why_round import load_reviews
    conn = sqlite3.connect(DB_PATH)
    all_rows = [(d[:7], r, c or "unknown") for d, r, c in conn.execute(
        "SELECT review_date, rating, country FROM reviews WHERE review_date BETWEEN ? AND ?",
        (FIRST_MONTH + "-01", LAST_MONTH + "-31"))]
    problems = [(m, s, c, frozenset(cats)) for m, s, c, _, cats in load_reviews().values()]
    return all_rows, problems


def count_reviews(from_month, to_month, measure, stars=None, country=None, area=None,
                  categories=None, group_by="none") -> dict:
    if from_month > to_month:
        return {"error": "from_month is after to_month"}
    if from_month < FIRST_MONTH or to_month > LAST_MONTH:
        return {"error": f"No data outside {FIRST_MONTH} to {LAST_MONTH}."}
    if measure == "all_reviews" and (area or categories or group_by in ("category", "area")):
        return {"error": "area and categories apply only to problem_reviews"}
    all_rows, problems = _data()

    def in_months(m):
        return from_month <= m <= to_month

    total_all = sum(in_months(m) for m, _, _ in all_rows)
    total_problem = sum(in_months(p[0]) for p in problems)
    rows = []
    if measure == "all_reviews":
        for m, s, c in all_rows:
            if in_months(m) and (not stars or s in stars) and (not country or c == country):
                rows.append((m, frozenset()))
    else:
        for m, s, c, cats in problems:
            if not in_months(m) or (stars and s not in stars) or (country and c != country):
                continue
            if area and not any(AREAS[x[0]] == area for x in cats):
                continue
            if categories and not cats & set(categories):
                continue
            rows.append((m, cats))
    out = {"count": len(rows), "months": f"{from_month} to {to_month}",
           "total_all_reviews_in_months": total_all,
           "total_problem_reviews_in_months": total_problem}
    if group_by == "month":
        out["groups"] = dict(sorted(Counter(m for m, _ in rows).items()))
    elif group_by == "category":
        g = Counter(c for _, cats in rows for c in cats
                    if not categories or c in categories)
        out["groups"] = {f"{k} {CATEGORIES[k]}": v for k, v in g.most_common()}
    elif group_by == "area":
        g = Counter(a for _, cats in rows for a in {AREAS[c[0]] for c in cats})
        out["groups"] = dict(g.most_common())
    return out


def selftest():
    checks = [
        ({"from_month": "2026-10", "to_month": "2026-10", "measure": "all_reviews"}, 224),
        ({"from_month": "2026-10", "to_month": "2026-10", "measure": "all_reviews", "stars": [1, 2]}, 5),
        ({"from_month": "2025-11", "to_month": "2026-10", "measure": "all_reviews"}, 5995),
        ({"from_month": "2025-11", "to_month": "2026-10", "measure": "problem_reviews"}, 141),
        ({"from_month": "2025-11", "to_month": "2026-10", "measure": "problem_reviews", "area": "TikTok Shop"}, 75),
        ({"from_month": "2026-08", "to_month": "2026-10", "measure": "problem_reviews"}, 26),
        ({"from_month": "2026-08", "to_month": "2026-10", "measure": "all_reviews"}, 955),
        ({"from_month": "2026-06", "to_month": "2026-06", "measure": "problem_reviews"}, 20),
        ({"from_month": "2025-11", "to_month": "2026-10", "measure": "problem_reviews", "stars": [1]}, 79),
        ({"from_month": "2026-05", "to_month": "2026-10", "measure": "problem_reviews", "categories": ["S4"]}, 15),
    ]
    ok = True
    for args, want in checks:
        got = count_reviews(**args)["count"]
        ok &= got == want
        print(f"{'ok ' if got == want else 'BAD'} {got:>5} (want {want}) {args}")
    print("all ok" if ok else "MISMATCH")


if __name__ == "__main__":
    selftest()
