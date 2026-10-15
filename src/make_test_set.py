"""Hold out the classification test set before anything else touches the reviews.

The test set is drawn once and never used for clustering, category design or prompt
tuning, so its scores stay honest. It is only labeled after the category list is frozen.

  - 30 reviews rated 1-3 stars, from the 12-month pool
  - 50 reviews rated 4-5 stars, from the MVP window
Only reviews with text are eligible. Refuses to overwrite an existing test set.

Usage:
  python src/make_test_set.py
"""

import csv
import random
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from periods import CLUSTER_PERIODS, MVP_PERIODS, complete_periods, period_end  # noqa: E402

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
OUT_PATH = ROOT / "eval" / "test_set_ids.csv"
SEED = 20261015
LOW_STAR_N = 30
HIGH_STAR_N = 50


def main():
    if OUT_PATH.exists():
        sys.exit(f"{OUT_PATH} already exists; the test set is fixed once drawn.")

    mvp = complete_periods(MVP_PERIODS)
    mvp_from, window_to = mvp[0].isoformat(), period_end(mvp[-1]).isoformat()
    cluster_from = complete_periods(CLUSTER_PERIODS)[0].isoformat()

    conn = sqlite3.connect(DB_PATH)
    query = """SELECT review_id, rating, review_date FROM reviews
               WHERE body != '' AND rating BETWEEN ? AND ? AND review_date BETWEEN ? AND ?
               ORDER BY review_id"""
    low = conn.execute(query, (1, 3, cluster_from, window_to)).fetchall()
    high = conn.execute(query, (4, 5, mvp_from, window_to)).fetchall()

    rng = random.Random(SEED)
    picked = [("1-3 star, 12 months", r) for r in rng.sample(low, LOW_STAR_N)]
    picked += [("4-5 star, MVP window", r) for r in rng.sample(high, HIGH_STAR_N)]

    with OUT_PATH.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["review_id", "rating", "review_date", "stratum"])
        for stratum, (review_id, rating, review_date) in picked:
            writer.writerow([review_id, rating, review_date, stratum])

    print(f"Held out {len(picked)} reviews ({LOW_STAR_N} of {len(low)} low-star, "
          f"{HIGH_STAR_N} of {len(high)} high-star) -> {OUT_PATH}")


if __name__ == "__main__":
    main()
