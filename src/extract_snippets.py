"""Split problem reviews into one short English snippet per problem (Haiku).

Input pool (test set excluded, reviews with text only):
  - every review in the MVP window, any rating (5-star reviews can report problems too)
  - 1-3 star reviews from the 12-month clustering window
Results are stored per review version, model and prompt version, so re-runs only
pay for reviews that are new or edited.

Usage:
  python src/extract_snippets.py               # whole pool
  python src/extract_snippets.py --limit 20    # first 20 pending reviews (trial)
"""

import argparse
import csv
import json
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).parent))
from periods import CLUSTER_PERIODS, MVP_PERIODS, complete_periods, period_end  # noqa: E402

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
TEST_SET_PATH = ROOT / "eval" / "test_set_ids.csv"
MODEL = "claude-haiku-5-5"
PROMPT_VERSION = "snippets-v2"
WORKERS = 4

SYSTEM_PROMPT = """You read merchant reviews of the TikTok app on the Shopify App Store. \
The app lets Shopify merchants connect their store to TikTok to run TikTok ads and sell \
on TikTok Shop.

Your job: list the distinct problems the merchant reports, one item per problem. These \
items are later grouped across thousands of reviews to find recurring issues, so each \
item should be one problem another merchant could also have.

Rules:
- Write each problem as one short English phrase naming the feature or area and what went \
wrong, e.g. "Catalog sync: products stuck in pending review" or "Pixel: purchase events \
not tracked". Translate non-English reviews.
- A problem and its details, consequences, or the merchant's feelings about it are one \
item, not several. If the merchant describes the same problem twice or in different \
words, it is one item. Lost sales, wasted time, or "not worth it" are consequences, not \
separate problems.
- Make separate items only for problems with different features or areas, e.g. a catalog \
sync failure and a slow support reply are two items. Most reviews have one or two.
- Include every kind of problem: technical issues with the app or integration, and also \
TikTok policy, account review, support, fees, or results complaints.
- Report only what the merchant says. Do not add causes or guesses.
- Leave out praise, thanks, and vague negativity that names no feature or area (e.g. "bad \
app", "doesn't work well", "full of bugs", "waste of time"). If there is no concrete \
problem, return an empty list."""


class Problems(BaseModel):
    problems: list[str]


SCHEMA = """
CREATE TABLE IF NOT EXISTS snippet_runs (
    review_id      INTEGER NOT NULL,
    content_hash   TEXT NOT NULL,     -- review version the snippets were extracted from
    model          TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    problems_json  TEXT NOT NULL,     -- JSON list of problem snippets, may be empty
    input_tokens   INTEGER,
    output_tokens  INTEGER,
    created_at     TEXT NOT NULL,
    PRIMARY KEY (review_id, content_hash, model, prompt_version)
);
"""


def pending_reviews(conn) -> list[tuple]:
    """Reviews in the pool that have no result yet for this model and prompt version."""
    mvp = complete_periods(MVP_PERIODS)
    mvp_from, window_to = mvp[0].isoformat(), period_end(mvp[-1]).isoformat()
    cluster_from = complete_periods(CLUSTER_PERIODS)[0].isoformat()
    with TEST_SET_PATH.open() as f:
        test_ids = {int(row["review_id"]) for row in csv.DictReader(f)}

    rows = conn.execute(
        """SELECT r.review_id, r.content_hash, r.body FROM reviews r
           WHERE r.body != ''
             AND r.review_date <= :to
             AND (r.review_date >= :mvp_from OR (r.rating <= 3 AND r.review_date >= :cl_from))
             AND NOT EXISTS (
                 SELECT 1 FROM snippet_runs s
                 WHERE s.review_id = r.review_id AND s.content_hash = r.content_hash
                   AND s.model = :model AND s.prompt_version = :pv)
           ORDER BY r.review_id""",
        {"to": window_to, "mvp_from": mvp_from, "cl_from": cluster_from,
         "model": MODEL, "pv": PROMPT_VERSION},
    ).fetchall()
    return [r for r in rows if r[0] not in test_ids]


def extract(client: anthropic.Anthropic, review_id: int, body: str):
    response = client.messages.parse(
        model=MODEL,
        max_tokens=1024,
        output_config={"effort": "low"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"<review id=\"{review_id}\">\n{body}\n</review>"}],
        output_format=Problems,
    )
    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise RuntimeError(f"review {review_id}: no parsed output ({response.stop_reason})")
    return response.parsed_output.problems, response.usage


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=int, help="only process this many pending reviews")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.executescript(SCHEMA)

    todo = pending_reviews(conn)
    if args.limit:
        todo = todo[: args.limit]
    print(f"{len(todo)} reviews to process with {MODEL} / {PROMPT_VERSION}")

    def work(row):
        review_id, content_hash, body = row
        try:
            return row, *extract(client, review_id, body)
        except (anthropic.APIError, RuntimeError) as e:
            print(f"  failed {review_id}: {e}")
            return row, None, None

    done = failed = tokens_in = tokens_out = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for (review_id, content_hash, _), problems, usage in pool.map(work, todo):
            if problems is None:
                failed += 1
                continue
            conn.execute(
                "INSERT INTO snippet_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (review_id, content_hash, MODEL, PROMPT_VERSION, json.dumps(problems),
                 usage.input_tokens, usage.output_tokens,
                 datetime.now(timezone.utc).isoformat(timespec="seconds")),
            )
            conn.commit()
            done += 1
            tokens_in += usage.input_tokens
            tokens_out += usage.output_tokens
            if done % 50 == 0:
                print(f"  {done}/{len(todo)} done")

    cost = tokens_in * 0.10 / 1e6 + tokens_out * 0.50 / 1e6
    print(f"Done: {done} saved, {failed} failed. Tokens in/out: {tokens_in}/{tokens_out} "
          f"(~${cost:.3f} at Haiku 5.5 list price)")


if __name__ == "__main__":
    main()
