"""Ask AI count tool: the only source of numbers in Ask AI answers (Ask AI PRD: counts come
from the database through tool use, never counted by the model).

Read-only. It counts either all reviews (with or without text, as on the dashboard) or problem
reviews (classification run window-2026-11-05 with owner overrides, as on the dashboard), over a
range of whole months inside the data window, with optional filters and grouping. It also
returns both totals for the same months so a share can name its denominator.

Tool v2 (Dec 1, 2026, after COUNT-1): returns each share already computed (the model quoted
its own arithmetic), the IDs of the reviews reporting a problem that it counted (examples must
come from the counted set), and plain field names ("problem reviews" is an internal term that
the model copied into answers).

Tool v3 (Dec 1, 2026, after D34 run 1 of COUNT-4 wrote "(A1)" and "(S4)"): the model sees
category names only; the internal IDs are mapped inside this file.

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
        "measure: 'all_reviews' counts every review, with or without text; 'reviews_reporting_a_problem' "
        "counts reviews whose text reports a specific problem. "
        "Negative reviews are all_reviews with stars [1, 2]. "
        "area and categories apply only to reviews_reporting_a_problem. One review can be in more than one "
        "category and area, so grouped counts can add up to more than the total. "
        "Every result gives the totals for the same months and the shares already computed; quote them, "
        "don't compute your own. For reviews reporting a problem it also lists the counted review IDs. "
        "Categories: "
        + "; ".join(f"{v} ({AREAS[k[0]]})" for k, v in CATEGORIES.items()) + "."),
    "input_schema": {
        "type": "object",
        "properties": {
            "from_month": {"type": "string", "description": "First month, YYYY-MM"},
            "to_month": {"type": "string", "description": "Last month, YYYY-MM (inclusive)"},
            "measure": {"type": "string", "enum": ["all_reviews", "reviews_reporting_a_problem"]},
            "stars": {"type": "array", "items": {"type": "integer", "minimum": 1, "maximum": 5},
                      "description": "Only these star ratings"},
            "country": {"type": "string", "description": "Only this country, e.g. 'United States'"},
            "area": {"type": "string", "enum": ["TikTok Shop", "TikTok Ads", "General App Issue"]},
            "categories": {"type": "array", "items": {"type": "string", "enum": list(CATEGORIES.values())},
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
    problems = {rid: (m, s, c, frozenset(cats)) for rid, (m, s, c, _, cats) in load_reviews().items()}
    return all_rows, problems


def count_reviews(from_month, to_month, measure, stars=None, country=None, area=None,
                  categories=None, group_by="none") -> dict:
    if categories:
        by_name = {v: k for k, v in CATEGORIES.items()}
        unknown = [c for c in categories if c not in by_name]
        if unknown:
            return {"error": f"Unknown categories: {unknown}"}
        categories = [by_name[c] for c in categories]
    if from_month > to_month:
        return {"error": "from_month is after to_month"}
    if from_month < FIRST_MONTH or to_month > LAST_MONTH:
        return {"error": f"No data outside {FIRST_MONTH} to {LAST_MONTH}."}
    if measure == "all_reviews" and (area or categories or group_by in ("category", "area")):
        return {"error": "area and categories apply only to reviews_reporting_a_problem"}
    all_rows, problems = _data()

    def in_months(m):
        return from_month <= m <= to_month

    total_all = sum(in_months(m) for m, _, _ in all_rows)
    total_problem = sum(in_months(p[0]) for p in problems.values())
    rows = []
    if measure == "all_reviews":
        for m, s, c in all_rows:
            if in_months(m) and (not stars or s in stars) and (not country or c == country):
                rows.append((m, frozenset(), None))
    else:
        for rid, (m, s, c, cats) in problems.items():
            if not in_months(m) or (stars and s not in stars) or (country and c != country):
                continue
            if area and not any(AREAS[x[0]] == area for x in cats):
                continue
            if categories and not cats & set(categories):
                continue
            rows.append((m, cats, rid))

    def share(n, total):
        return f"{100 * n / total:.1f}% ({n} of {total})" if total else "n/a (total is 0)"

    n = len(rows)
    out = {"count": n, "months": f"{from_month} to {to_month}",
           "total_reviews_in_months": total_all,
           "total_reviews_reporting_a_problem_in_months": total_problem,
           "share_of_all_reviews": share(n, total_all)}
    if measure != "all_reviews":
        out["share_of_reviews_reporting_a_problem"] = share(n, total_problem)
        out["counted_review_ids"] = sorted(r for _, _, r in rows)

    groups = {}  # key -> list of review ids (None for all_reviews)
    for m, cats, rid in rows:
        if group_by == "month":
            keys = [m]
        elif group_by == "category":
            keys = [CATEGORIES[c] for c in cats if not categories or c in categories]
        elif group_by == "area":
            keys = sorted({AREAS[c[0]] for c in cats})
        else:
            keys = []
        for k in keys:
            groups.setdefault(k, []).append(rid)
    if group_by != "none" and groups:
        order = sorted(groups) if group_by == "month" else sorted(groups, key=lambda k: -len(groups[k]))
        out["groups"] = {}
        for k in order:
            g = {"count": len(groups[k])}
            if measure == "all_reviews":
                g["share_of_all_reviews"] = share(len(groups[k]), total_all)
            else:
                g["share_of_reviews_reporting_a_problem"] = share(len(groups[k]), total_problem)
                g["review_ids"] = sorted(groups[k])
            out["groups"][k] = g
    return out


def selftest():
    checks = [
        ({"from_month": "2026-10", "to_month": "2026-10", "measure": "all_reviews"}, 224),
        ({"from_month": "2026-10", "to_month": "2026-10", "measure": "all_reviews", "stars": [1, 2]}, 5),
        ({"from_month": "2025-11", "to_month": "2026-10", "measure": "all_reviews"}, 5995),
        ({"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem"}, 141),
        ({"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "area": "TikTok Shop"}, 75),
        ({"from_month": "2026-08", "to_month": "2026-10", "measure": "reviews_reporting_a_problem"}, 26),
        ({"from_month": "2026-08", "to_month": "2026-10", "measure": "all_reviews"}, 955),
        ({"from_month": "2026-06", "to_month": "2026-06", "measure": "reviews_reporting_a_problem"}, 20),
        ({"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "stars": [1]}, 79),
        ({"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "categories": ["Product sync and mapping"]}, 15),
    ]
    ok = True
    for args, want in checks:
        got = count_reviews(**args)["count"]
        ok &= got == want
        print(f"{'ok ' if got == want else 'BAD'} {got:>5} (want {want}) {args}")
    print("all ok" if ok else "MISMATCH")


if __name__ == "__main__":
    selftest()
