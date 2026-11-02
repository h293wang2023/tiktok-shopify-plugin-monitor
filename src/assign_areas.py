"""Assign each problem snippet to a product area (Haiku).

Areas:
  marketing    - TikTok ads run through the app
  tiktok_shop  - selling on TikTok Shop
  app_setup    - the app itself and linking Shopify to TikTok accounts (affects both)
  general      - no context to tell the area, e.g. "support never replies"

The model sees the full review next to its snippets, because a snippet such as
"Support: could not fix the issue" belongs to whatever area the review is about.

Usage:
  python src/assign_areas.py
"""

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
MODEL = "claude-haiku-5-5"
PROMPT_VERSION = "areas-v2"
SNIPPET_PROMPT_VERSION = "snippets-v2"
WORKERS = 4

Area = Literal["marketing", "tiktok_shop", "app_setup", "general"]

SYSTEM_PROMPT = """You sort problems from merchant reviews of the TikTok app on the Shopify \
App Store into product areas. The app connects a Shopify store to TikTok so the merchant \
can run TikTok ads, sell on TikTok Shop, or both.

Areas:
- marketing: TikTok ads through the app. Pixel and event tracking, conversion data, \
product catalog used for ads (catalog or shopping ads), ad and campaign creation, ad \
account review, ad spend, billing and budgets, targeting, ad results.
- tiktok_shop: selling on TikTok Shop. Seller registration and shop creation, business \
or identity verification for the shop, product listing and approval, product and \
inventory sync for the shop, order sync, fulfilment and shipping, payouts and fees, \
promotions and discounts, policy enforcement, shop suspension.
- app_setup: the app itself and account linking, which affect both ads and shop. \
Installing, opening or updating the app, app errors and speed, the app's interface and \
setup steps, connecting or disconnecting the Shopify store and TikTok accounts, login.
- general: the review gives no context to tell which area the problem belongs to, e.g. \
"support never replies" with nothing else, or unwanted email volume.

Rules:
- Decide from the whole review, not the snippet alone. A support, fee or speed complaint \
belongs to the area of the problem it is about.
- Catalog or product sync with no sign of whether it is for ads or for the shop: \
tiktok_shop. This includes sync screens that hang or keep loading.
- Business or identity verification, and support about verification: tiktok_shop.
- Affiliate or creator programs, free samples for creators, deals and promotions: \
tiktok_shop, even when the merchant calls them marketing.
- Use general only when the review truly gives no context.
- Return one area per snippet, in the same order as the snippets."""


class SnippetArea(BaseModel):
    snippet_index: int
    area: Area


class Areas(BaseModel):
    areas: list[SnippetArea]


SCHEMA = """
CREATE TABLE IF NOT EXISTS snippet_areas (
    review_id      INTEGER NOT NULL,
    content_hash   TEXT NOT NULL,
    snippet_idx    INTEGER NOT NULL,
    snippet        TEXT NOT NULL,
    area           TEXT NOT NULL,
    model          TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    created_at     TEXT NOT NULL,
    PRIMARY KEY (review_id, content_hash, snippet_idx, model, prompt_version)
);
"""


def pending(conn) -> list[tuple]:
    """Reviews with snippets that have no area yet for this model and prompt version."""
    return conn.execute(
        """SELECT s.review_id, s.content_hash, s.problems_json, r.body
           FROM snippet_runs s JOIN reviews r
             ON r.review_id = s.review_id AND r.content_hash = s.content_hash
           WHERE s.prompt_version = ? AND json_array_length(s.problems_json) > 0
             AND NOT EXISTS (
                 SELECT 1 FROM snippet_areas a
                 WHERE a.review_id = s.review_id AND a.content_hash = s.content_hash
                   AND a.model = ? AND a.prompt_version = ?)
           ORDER BY s.review_id""",
        (SNIPPET_PROMPT_VERSION, MODEL, PROMPT_VERSION),
    ).fetchall()


def assign(client, review_id: int, body: str, snippets: list[str]) -> list[str]:
    listed = "\n".join(f"{i}. {s}" for i, s in enumerate(snippets))
    content = f"<review id=\"{review_id}\">\n{body}\n</review>\n\n<snippets>\n{listed}\n</snippets>"
    response = client.messages.parse(
        model=MODEL,
        max_tokens=1024,
        output_config={"effort": "low"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": content}],
        output_format=Areas,
    )
    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise RuntimeError(f"no parsed output ({response.stop_reason})")
    by_index = {a.snippet_index: a.area for a in response.parsed_output.areas}
    if set(by_index) != set(range(len(snippets))):
        raise RuntimeError(f"expected {len(snippets)} areas, got indexes {sorted(by_index)}")
    return [by_index[i] for i in range(len(snippets))]


def main():
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.executescript(SCHEMA)
    todo = pending(conn)
    print(f"{len(todo)} reviews to process with {MODEL} / {PROMPT_VERSION}")

    def work(row):
        review_id, content_hash, problems_json, body = row
        snippets = json.loads(problems_json)
        try:
            return row, snippets, assign(client, review_id, body, snippets)
        except (anthropic.APIError, RuntimeError) as e:
            print(f"  failed {review_id}: {e}")
            return row, snippets, None

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    failed = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for (review_id, content_hash, _, _), snippets, areas in pool.map(work, todo):
            if areas is None:
                failed += 1
                continue
            conn.executemany(
                "INSERT INTO snippet_areas VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [(review_id, content_hash, i, s, a, MODEL, PROMPT_VERSION, now)
                 for i, (s, a) in enumerate(zip(snippets, areas))],
            )
            conn.commit()

    counts = conn.execute(
        "SELECT area, COUNT(*) FROM snippet_areas WHERE prompt_version = ? "
        "GROUP BY area ORDER BY COUNT(*) DESC",
        (PROMPT_VERSION,),
    ).fetchall()
    print(f"Done, {failed} failed. Snippets per area: {dict(counts)}")


if __name__ == "__main__":
    main()
