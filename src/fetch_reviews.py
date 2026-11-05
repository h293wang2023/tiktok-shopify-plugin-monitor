"""Fetch public Shopify App Store reviews of the TikTok app into SQLite.

Two passes:
  newest  - all reviews, newest first, back to the start of the MVP window plus the 6
            earlier periods used to judge recurring problems
  lowstar - 1-3 star reviews only, back to the start of the 12-month clustering window

Usage:
  python src/fetch_reviews.py                 # both passes, full range
  python src/fetch_reviews.py --max-pages 2   # trial run: at most 2 pages per pass
  python src/fetch_reviews.py --lowstar-since 2024-11-04  # low-star pass further back
                                              # (for test set v2, from reviews never used)
  python src/fetch_reviews.py --since 2025-11-01 --newest-only
                                              # all reviews back to a date (12-month backfill)
"""

import argparse
import hashlib
import re
import sqlite3
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).parent))
from periods import CLUSTER_PERIODS, MVP_PERIODS, RECURRENCE_PERIODS, complete_periods  # noqa: E402

BASE_URL = "https://apps.shopify.com/tiktok/reviews"
DB_PATH = Path(__file__).parent.parent / "data" / "reviews.db"
DELAY_SECONDS = 2.5
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS reviews (
    review_id       INTEGER PRIMARY KEY,  -- Shopify's review ID
    rating          INTEGER NOT NULL,     -- 1-5 stars
    review_date     TEXT NOT NULL,        -- ISO date; the edit date if edited
    is_edited       INTEGER NOT NULL,     -- 1 if shown as "Edited <date>"
    body            TEXT NOT NULL,        -- review text, may be empty
    store_name      TEXT,
    country         TEXT,
    time_using_app  TEXT,                 -- e.g. "4 months using the app"
    content_hash    TEXT NOT NULL,        -- changes when the review is edited
    first_seen_at   TEXT NOT NULL,
    last_fetched_at TEXT NOT NULL,
    version_seen_at TEXT NOT NULL         -- when the current version was first fetched
);
"""


def parse_page(html: str) -> list[dict]:
    """Extract every review card from one reviews page."""
    soup = BeautifulSoup(html, "html.parser")
    reviews = []
    for card in soup.select("div[data-merchant-review][data-review-content-id]"):
        stars = card.find(attrs={"aria-label": re.compile(r"^\d out of 5 stars$")})
        date_div = stars.find_next_sibling("div")
        date_text = date_div.get_text(strip=True)
        is_edited = date_text.startswith("Edited")
        review_date = datetime.strptime(
            date_text.removeprefix("Edited").strip(), "%B %d, %Y"
        ).date()

        content = card.select_one("[data-truncate-content-copy]")
        paragraphs = content.find_all("p") if content else []
        body = "\n".join(p.get_text(strip=True) for p in paragraphs).strip()

        store = card.find("span", attrs={"title": True})
        meta = store.find_parent("div").find_next_siblings("div") if store else []
        meta_texts = [m.get_text(strip=True) for m in meta]
        time_using = next((t for t in meta_texts if "using the app" in t), None)
        country = next((t for t in meta_texts if t and t != time_using), None)

        reviews.append(
            {
                "review_id": int(card["data-review-content-id"]),
                "rating": int(stars["aria-label"][0]),
                "review_date": review_date.isoformat(),
                "is_edited": int(is_edited),
                "body": body,
                "store_name": store.get_text(strip=True) if store else None,
                "country": country,
                "time_using_app": time_using,
            }
        )
    return reviews


def content_hash(review: dict) -> str:
    key = f"{review['rating']}|{review['review_date']}|{review['body']}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def save(conn: sqlite3.Connection, reviews: list[dict]) -> dict:
    """Insert new reviews, replace edited ones, and count what happened."""
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    counts = {"new": 0, "edited": 0, "unchanged": 0}
    for r in reviews:
        h = content_hash(r)
        row = conn.execute(
            "SELECT content_hash FROM reviews WHERE review_id = ?", (r["review_id"],)
        ).fetchone()
        if row is None:
            conn.execute(
                """INSERT INTO reviews VALUES (:review_id, :rating, :review_date,
                   :is_edited, :body, :store_name, :country, :time_using_app,
                   :hash, :now, :now, :now)""",
                {**r, "hash": h, "now": now},
            )
            counts["new"] += 1
        elif row[0] != h:
            conn.execute(
                """UPDATE reviews SET rating = :rating, review_date = :review_date,
                   is_edited = :is_edited, body = :body, store_name = :store_name,
                   country = :country, time_using_app = :time_using_app,
                   content_hash = :hash, last_fetched_at = :now, version_seen_at = :now
                   WHERE review_id = :review_id""",
                {**r, "hash": h, "now": now},
            )
            counts["edited"] += 1
        else:
            conn.execute(
                "UPDATE reviews SET last_fetched_at = ? WHERE review_id = ?",
                (now, r["review_id"]),
            )
            counts["unchanged"] += 1
    conn.commit()
    return counts


def fetch(session: requests.Session, params: dict) -> str:
    """Download one page, retrying with a longer wait if Shopify pushes back."""
    for attempt in range(4):
        resp = session.get(BASE_URL, params=params, timeout=30)
        if resp.status_code == 200:
            return resp.text
        wait = 30 * (attempt + 1)
        print(f"  HTTP {resp.status_code}, waiting {wait}s before retrying")
        time.sleep(wait)
    resp.raise_for_status()
    return resp.text


def run_pass(conn, session, name: str, extra_params: dict, cutoff: date, max_pages):
    """Page back through reviews until every review on a page is older than cutoff."""
    print(f"\n[{name}] fetching back to {cutoff}")
    totals = {"new": 0, "edited": 0, "unchanged": 0}
    page = 1
    while max_pages is None or page <= max_pages:
        reviews = parse_page(fetch(session, {"sort_by": "newest", "page": page, **extra_params}))
        if not reviews:
            print(f"  page {page}: no reviews, stopping")
            break
        counts = save(conn, reviews)
        for k in totals:
            totals[k] += counts[k]
        dates = [r["review_date"] for r in reviews]
        print(f"  page {page}: {min(dates)} to {max(dates)}, {counts}")
        if max(dates) < cutoff.isoformat():
            break
        page += 1
        time.sleep(DELAY_SECONDS)
    print(f"[{name}] done: {totals}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--max-pages", type=int, help="limit pages per pass (for trial runs)")
    parser.add_argument("--lowstar-since", type=date.fromisoformat,
                        help="fetch 1-3 star reviews back to this date instead of the "
                             "start of the 12-month window")
    parser.add_argument("--since", type=date.fromisoformat,
                        help="fetch all reviews back to this date instead of the default window")
    parser.add_argument("--newest-only", action="store_true", help="skip the low-star pass")
    args = parser.parse_args()

    newest_start = args.since or complete_periods(MVP_PERIODS + RECURRENCE_PERIODS)[0]
    cluster_start = complete_periods(CLUSTER_PERIODS)[0]
    lowstar_start = min(cluster_start, args.lowstar_since or cluster_start)

    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT

    run_pass(conn, session, "newest", {}, newest_start, args.max_pages)
    if not args.newest_only:
        time.sleep(DELAY_SECONDS)
        low_star = {"ratings[]": ["1", "2", "3"]}
        run_pass(conn, session, "lowstar", low_star, lowstar_start, args.max_pages)

    total = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    print(f"\nDatabase now holds {total} reviews: {DB_PATH}")
    conn.close()


if __name__ == "__main__":
    main()
