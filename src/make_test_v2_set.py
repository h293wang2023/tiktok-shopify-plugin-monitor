"""Draw test set v2: every review with text that was never used before.

"Used" means: snippet extraction for the category list, the dev set, or the first test set.
After the Nov 3 fetch this pool is about 138 reviews rated 1-3 stars (mostly Sep 2024 -
Dec 2025, older than the dev set) and 63 rated 4-5 stars (MVP window onward). All of them
go in; nothing is sampled. Refuses to overwrite an existing file.

Classifiers must not run on this set until its labels are final.

Usage:
  python src/make_test_v2_set.py
"""

import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
OUT_PATH = ROOT / "eval" / "test_v2_set_ids.csv"
NEW_FROM = "2026-10-16"  # dated after the first fetch


def ids_from_csv(path: Path) -> set[int]:
    with path.open() as f:
        return {int(row["review_id"]) for row in csv.DictReader(f)}


def stratum(rating: int, review_date: str) -> str:
    stars = "1-3 star" if rating <= 3 else "4-5 star"
    if review_date >= NEW_FROM:
        when = "after Oct 15, 2026"
    elif review_date < "2025-11-03":
        when = "older than 12 months"
    else:
        when = "last 12 months"
    return f"{stars}, {when}"


def main():
    if OUT_PATH.exists():
        sys.exit(f"{OUT_PATH} already exists; the test set is fixed once drawn.")

    conn = sqlite3.connect(DB_PATH)
    used = {r[0] for r in conn.execute("SELECT DISTINCT review_id FROM snippet_runs")}
    used |= ids_from_csv(ROOT / "eval" / "dev_set_ids.csv")
    used |= ids_from_csv(ROOT / "eval" / "test_set_ids.csv")

    rows = conn.execute(
        "SELECT review_id, rating, review_date FROM reviews WHERE TRIM(body) != '' "
        "ORDER BY review_id"
    ).fetchall()
    picked = [r for r in rows if r[0] not in used]

    with OUT_PATH.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["review_id", "rating", "review_date", "stratum"])
        for review_id, rating, review_date in picked:
            writer.writerow([review_id, rating, review_date, stratum(rating, review_date)])

    counts = {}
    for review_id, rating, review_date in picked:
        s = stratum(rating, review_date)
        counts[s] = counts.get(s, 0) + 1
    print(f"Test set v2: {len(picked)} reviews -> {OUT_PATH}")
    for s, n in sorted(counts.items()):
        print(f"  {s}: {n}")


if __name__ == "__main__":
    main()
