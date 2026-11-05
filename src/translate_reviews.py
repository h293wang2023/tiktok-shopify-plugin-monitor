"""Translate non-English evaluation reviews into English for the hand-label sheet (Haiku).

Translation only: the model is not asked whether a review reports a problem or which
category it fits, so the owner's labels are not influenced by model judgments.

Usage:
  python src/translate_reviews.py                            # dev and test set reviews
  python src/translate_reviews.py --model claude-sonnet-5-5  # another model
  # Reference translations for specific reviews (e.g. to check the classifier's translations):
  python src/translate_reviews.py --model claude-sonnet-5-5 --ids 2273299,2248767
  # Dashboard translations (owner, Nov 4): Sonnet for every non-English problem review in the
  # MVP window, as found by a production classification run:
  python src/translate_reviews.py --model claude-sonnet-5-5 --window-run window-2026-11-04
"""

import argparse
import csv
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
SET_PATHS = [ROOT / "eval" / "dev_set_ids.csv", ROOT / "eval" / "test_set_ids.csv"]
MODEL = "claude-haiku-5-5"
PROMPT_VERSION = "translate-v2"
WORKERS = 4

SYSTEM_PROMPT = """You translate merchant reviews of the TikTok app on the Shopify App Store \
into English. The app connects a Shopify store to TikTok to run ads and sell on TikTok Shop, \
so reviews often describe technical features: importing or syncing products, orders and \
customer data, connecting accounts, verification, pixels.

- If the review is already in English, set is_english to true and leave translation empty.
- Otherwise give the source language name in English (e.g. "Spanish") and a faithful \
English translation. Keep the merchant's meaning, tone and details. Do not summarize, \
explain, fix facts or add anything.
- Read words in this technical context. For example, Italian "importa" or Spanish \
"importa" next to data or products usually means "imports", not "matters".
- A review mixing languages counts as English only if it is mostly English.
- A review with no real words (e.g. "booooo", emoji only) counts as English: leave \
translation empty."""


class Translation(BaseModel):
    is_english: bool
    language: str
    translation: str


SCHEMA = """
CREATE TABLE IF NOT EXISTS translations (
    review_id      INTEGER NOT NULL,
    content_hash   TEXT NOT NULL,
    model          TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    is_english     INTEGER NOT NULL,
    language       TEXT,
    translation    TEXT,
    created_at     TEXT NOT NULL,
    PRIMARY KEY (review_id, content_hash, model, prompt_version)
);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--ids", help="comma-separated review IDs instead of the dev and test sets")
    parser.add_argument("--window-run", help="production run name (data/runs/<name>): translate its "
                        "non-English problem reviews in the MVP window, or in the run's own date window")
    args = parser.parse_args()
    model = args.model

    ids = set()
    if args.ids:
        ids = {int(x) for x in args.ids.split(",") if x.strip()}
    elif args.window_run:
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        from periods import MVP_PERIODS, complete_periods, period_end
        cfg_path = ROOT / "data" / "runs" / args.window_run / "config.txt"
        cfg = dict(l.split(": ", 1) for l in cfg_path.read_text().splitlines() if ": " in l)
        starts = complete_periods(MVP_PERIODS)
        first, last = starts[0].isoformat(), period_end(starts[-1]).isoformat()
        if "window" in cfg:  # runs with an explicit date window, e.g. "2025-11-01 to 2026-10-31 (...)"
            first, last = cfg["window"].split(" (")[0].split(" to ")
        ids = {r[0] for r in sqlite3.connect(DB_PATH).execute(
            """SELECT c.review_id FROM classifications c JOIN reviews r
                 ON r.review_id = c.review_id AND r.content_hash = c.content_hash
               WHERE c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ?
                 AND c.has_problem = 1 AND c.is_english = 0
                 AND r.review_date BETWEEN ? AND ?""",
            (cfg["model"], cfg["prompt_version"], cfg["prompt_hash"],
             first, last))}
    else:
        for path in SET_PATHS:
            with path.open() as f:
                ids |= {int(r["review_id"]) for r in csv.DictReader(f)}

    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.executescript(SCHEMA)
    marks = ",".join("?" * len(ids))
    todo = conn.execute(
        f"""SELECT r.review_id, r.content_hash, r.body FROM reviews r
            WHERE r.review_id IN ({marks}) AND NOT EXISTS (
                SELECT 1 FROM translations t
                WHERE t.review_id = r.review_id AND t.content_hash = r.content_hash
                  AND t.model = ? AND t.prompt_version = ?)""",
        (*ids, model, PROMPT_VERSION),
    ).fetchall()
    print(f"{len(todo)} reviews to check with {model} / {PROMPT_VERSION}")

    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()

    def work(row):
        review_id, content_hash, body = row
        try:
            response = client.messages.parse(
                model=model,
                max_tokens=2048,
                output_config={"effort": "medium"},
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": f"<review>\n{body}\n</review>"}],
                output_format=Translation,
            )
            if response.stop_reason == "refusal" or response.parsed_output is None:
                raise RuntimeError(f"no parsed output ({response.stop_reason})")
            return row, response.parsed_output
        except (anthropic.APIError, RuntimeError) as e:
            print(f"  failed {review_id}: {e}")
            return row, None

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    failed = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for (review_id, content_hash, _), t in pool.map(work, todo):
            if t is None:
                failed += 1
                continue
            conn.execute(
                "INSERT INTO translations VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (review_id, content_hash, model, PROMPT_VERSION, int(t.is_english),
                 None if t.is_english else t.language,
                 None if t.is_english else t.translation, now),
            )
            conn.commit()

    langs = conn.execute(
        "SELECT COALESCE(language, 'English'), COUNT(*) FROM translations "
        "WHERE model = ? AND prompt_version = ? GROUP BY 1 ORDER BY 2 DESC",
        (model, PROMPT_VERSION),
    ).fetchall()
    print(f"Done, {failed} failed. Languages: {dict(langs)}")


if __name__ == "__main__":
    main()
