"""Count reviews available for test set v2: reviews with text that were never used for
the category list (snippet extraction), the dev set, or the first test set.

Counts are by quarter and star group; "new" means a review dated after the first fetch
(Oct 15, 2026). Writes docs/test-v2-pool.md.

Usage:
  python src/test_v2_pool.py
"""

import csv
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
OUT = ROOT / "docs" / "test-v2-pool.md"
FIRST_FETCH_END = "2026-10-16"  # reviews dated from this day on are new since the first fetch


def ids_from_csv(path: Path) -> set[int]:
    with path.open() as f:
        return {int(row["review_id"]) for row in csv.DictReader(f)}


def quarter(iso_date: str) -> str:
    year, month = iso_date[:4], int(iso_date[5:7])
    return f"{year}-Q{(month - 1) // 3 + 1}"


def main():
    conn = sqlite3.connect(DB_PATH)
    used_snippets = {r[0] for r in conn.execute("SELECT DISTINCT review_id FROM snippet_runs")}
    used_dev = ids_from_csv(ROOT / "eval" / "dev_set_ids.csv")
    used_test = ids_from_csv(ROOT / "eval" / "test_set_ids.csv")
    used = used_snippets | used_dev | used_test

    rows = conn.execute(
        "SELECT review_id, rating, review_date, body, first_seen_at FROM reviews"
    ).fetchall()
    total = len(rows)
    with_text = [r for r in rows if r[3].strip()]
    unused = [r for r in with_text if r[0] not in used]

    by_q = Counter()
    by_q_new = Counter()
    for rid, rating, rdate, body, first_seen in unused:
        group = "1-3" if rating <= 3 else "4-5"
        by_q[(quarter(rdate), group)] += 1
        if rdate >= FIRST_FETCH_END:
            by_q_new[(quarter(rdate), group)] += 1

    quarters = sorted({q for q, _ in by_q}, reverse=True)
    low_total = sum(v for (q, g), v in by_q.items() if g == "1-3")
    high_total = sum(v for (q, g), v in by_q.items() if g == "4-5")
    dates = sorted(r[2] for r in rows)

    lines = [
        "# Test set v2: available reviews",
        "",
        f"Database: {total} reviews, {dates[0]} to {dates[-1]}; {len(with_text)} with text.",
        f"Already used (category list, dev set, first test set): {len(used)} reviews.",
        f"**Unused with text: {low_total} rated 1-3 stars, {high_total} rated 4-5 stars.**",
        "",
        "Note: 4-5 star reviews were fetched only back to the start of the MVP window; "
        "1-3 star reviews back to Nov 2024.",
        "",
        "| Quarter | Unused 1-3 star | of which dated after Oct 15 | Unused 4-5 star |",
        "| --- | ---: | ---: | ---: |",
    ]
    for q in quarters:
        lines.append(f"| {q} | {by_q[(q, '1-3')]} | {by_q_new[(q, '1-3')]} | {by_q[(q, '4-5')]} |")
    lines.append(f"| **Total** | **{low_total}** | **{sum(v for (q, g), v in by_q_new.items() if g == '1-3')}** | **{high_total}** |")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nWrote {OUT}")


if __name__ == "__main__":
    main()
