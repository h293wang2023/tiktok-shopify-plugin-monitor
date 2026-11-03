"""Classify reviews against the frozen category list (Haiku).

The prompt is built from docs/categories_v3.md (placement rules, area descriptions and
category definitions), so the labels and the classifier follow one written source. The
model sees only the review ID and text: no star rating, store name or country. Category
IDs are constrained by the output schema, so the model cannot invent a category.

Every run saves the exact prompt and its hash to the experiment folder, and every result
is stored with the model, prompt version and prompt hash, so re-runs never pay twice.

Usage:
  python src/classify.py --set dev --experiment C1
  python src/classify.py --set dev --experiment C3 --examples eval/fewshot_examples_v1.json
  # Re-run a saved prompt to measure run-to-run noise (the repeat number forces fresh calls):
  python src/classify.py --set dev --experiment C2a-r2 \
      --prompt-file eval/experiments/C2/prompt.txt --prompt-version classify-v2 --repeat 2
"""

import argparse
import csv
import hashlib
import json
import re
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
CATEGORIES_PATH = ROOT / "docs" / "categories_v3.md"
SET_PATHS = {"dev": ROOT / "eval" / "dev_set_ids.csv", "test": ROOT / "eval" / "test_set_ids.csv"}
MODEL = "claude-haiku-5-5"
PROMPT_VERSION = "classify-v4"
WORKERS = 4

CategoryId = Literal["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8",
                     "M1", "M2", "M3", "A1", "A2", "A3", "G1", "G3"]


class Classification(BaseModel):
    has_problem: bool
    categories: list[CategoryId]
    is_english: bool
    language: str
    translation: str


INTRO = """You classify merchant reviews of the TikTok app on the Shopify App Store. The app \
connects a Shopify store to TikTok: it links TikTok Business Center, TikTok Ads Manager and \
TikTok accounts, syncs products and orders, and lets merchants run TikTok ads and sell on \
TikTok Shop. Your results feed a dashboard that product managers use to find issues to fix.

For each review:
- has_problem: does the review report a problem, as defined by the rules below?
- categories: if it does, every category it belongs to (one or more IDs from the list). \
If it does not, an empty list. If it reports a problem with too little information to place \
anywhere, has_problem is true and the list is empty.
- Language: if the review is in English, set is_english to true and leave translation \
empty. Otherwise give the language name in English and a faithful English translation."""


def build_prompt() -> str:
    """Turn the category list into the system prompt."""
    text = CATEGORIES_PATH.read_text()
    rules = text.split("## Placement rules", 1)[1].split("\n## ", 1)[0].strip()
    # The schema already blocks invented categories, so this rule is not for the model.
    rules = re.sub(r"(?:- |\d+\. )A category name the classifier invents.*?logged\.\n?", "", rules,
                   flags=re.S)
    rules = re.sub(r" \(Owner, Nov 2, 2026; the dashboard\s+is for PMs\.\)", "", rules)

    sections = []
    for block in text.split("\n## ")[1:]:
        title, _, body = block.partition("\n")
        if title.strip() == "Placement rules":
            continue
        intro = body.split("| ID |", 1)[0].strip()
        # Notes about how the list was built are for people, not the model.
        intro = re.sub(r"\s*Few reviews so far.*?rather than clusters\.", "", intro, flags=re.S)
        rows = re.findall(r"^\| ([SAMG]\d) \| (.+?) \| (.+?) \|", body, flags=re.M)
        lines = [f"## Area: {title.strip()}"]
        if intro:
            lines.append(" ".join(intro.split()))
        lines += [f"- {cid} {name}: {definition}" for cid, name, definition in rows]
        sections.append("\n".join(lines))

    return f"{INTRO}\n\n# Rules\n\n{rules}\n\n# Categories\n\n" + "\n\n".join(sections)


def examples_block(path: Path) -> tuple[str, str]:
    """Format fixed few-shot examples (the same for every review) as a prompt section."""
    data = json.loads(path.read_text())
    parts = ["# Examples",
             "Worked examples showing how the rules apply. Use them to understand the rules, "
             "not as a list to match word for word."]
    for ex in data["examples"]:
        cats = ", ".join(ex["categories"]) if ex["categories"] else "none"
        parts.append(
            f"<review id=\"{ex['review_id']}\">\n{ex['text']}\n</review>\n"
            f"has_problem: {'true' if ex['has_problem'] else 'false'}; categories: {cats}\n"
            f"Why: {ex['why']}"
        )
    return "\n\n".join(parts), data["version"]


SCHEMA = """
CREATE TABLE IF NOT EXISTS classifications (
    review_id      INTEGER NOT NULL,
    content_hash   TEXT NOT NULL,
    model          TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    prompt_hash    TEXT NOT NULL,
    has_problem    INTEGER NOT NULL,
    categories     TEXT NOT NULL,     -- semicolon-separated category IDs
    is_english     INTEGER NOT NULL,
    language       TEXT,
    translation    TEXT,
    input_tokens   INTEGER,
    output_tokens  INTEGER,
    created_at     TEXT NOT NULL,
    PRIMARY KEY (review_id, content_hash, model, prompt_version, prompt_hash)
);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--set", choices=list(SET_PATHS), required=True)
    parser.add_argument("--experiment", required=True, help="e.g. C1; output goes to eval/experiments/<name>/")
    parser.add_argument("--prompt-file", help="use this saved prompt instead of building one now")
    parser.add_argument("--prompt-version", help="version label for --prompt-file")
    parser.add_argument("--repeat", type=int, help="repeat number, to re-run the same prompt")
    parser.add_argument("--examples", help="JSON file of fixed few-shot examples to append")
    args = parser.parse_args()

    if args.prompt_file:
        if not args.prompt_version:
            parser.error("--prompt-file needs --prompt-version")
        prompt = Path(args.prompt_file).read_text()
        version = args.prompt_version
    else:
        prompt = build_prompt()
        version = PROMPT_VERSION
    if args.examples:
        block, ex_version = examples_block(Path(args.examples))
        prompt = f"{prompt}\n\n{block}"
        version = f"{version}+{ex_version}"
    if args.repeat:
        version = f"{version}-r{args.repeat}"
    prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()[:12]
    out_dir = ROOT / "eval" / "experiments" / args.experiment
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "prompt.txt").write_text(prompt)
    (out_dir / "config.txt").write_text(
        f"model: {MODEL}\nprompt_version: {version}\nprompt_hash: {prompt_hash}\n"
        f"effort: default (not set)\nset: {args.set}\n"
        f"prompt source: {args.prompt_file or CATEGORIES_PATH.name}\n"
        f"examples: {args.examples or 'none'}\n"
    )

    with SET_PATHS[args.set].open() as f:
        ids = [int(r["review_id"]) for r in csv.DictReader(f)]
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.executescript(SCHEMA)
    todo = conn.execute(
        f"""SELECT r.review_id, r.content_hash, r.body FROM reviews r
            WHERE r.review_id IN ({",".join("?" * len(ids))}) AND NOT EXISTS (
                SELECT 1 FROM classifications c
                WHERE c.review_id = r.review_id AND c.content_hash = r.content_hash
                  AND c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ?)""",
        (*ids, MODEL, version, prompt_hash),
    ).fetchall()
    print(f"{len(todo)} of {len(ids)} {args.set} reviews to classify "
          f"({MODEL} / {version} / {prompt_hash})")

    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()

    def work(row):
        review_id, content_hash, body = row
        try:
            response = client.messages.parse(
                model=MODEL,
                max_tokens=4096,
                system=prompt,
                messages=[{"role": "user",
                           "content": f"<review id=\"{review_id}\">\n{body}\n</review>"}],
                output_format=Classification,
            )
            if response.stop_reason == "refusal" or response.parsed_output is None:
                raise RuntimeError(f"no parsed output ({response.stop_reason})")
            return row, response.parsed_output, response.usage
        except (anthropic.APIError, RuntimeError) as e:
            print(f"  failed {review_id}: {e}")
            return row, None, None

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    failed = tokens_in = tokens_out = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for (review_id, content_hash, _), c, usage in pool.map(work, todo):
            if c is None:
                failed += 1
                continue
            cats = list(dict.fromkeys(c.categories))  # drop repeats, keep order
            conn.execute(
                "INSERT INTO classifications VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (review_id, content_hash, MODEL, version, prompt_hash,
                 int(c.has_problem), ";".join(cats), int(c.is_english),
                 None if c.is_english else c.language,
                 None if c.is_english else c.translation,
                 usage.input_tokens, usage.output_tokens, now),
            )
            conn.commit()
            tokens_in += usage.input_tokens
            tokens_out += usage.output_tokens

    cost = tokens_in * 0.10 / 1e6 + tokens_out * 0.50 / 1e6
    print(f"Done: {len(todo) - failed} saved, {failed} failed. Tokens in/out: "
          f"{tokens_in}/{tokens_out} (~${cost:.3f} at Haiku 5.5 list price)")


if __name__ == "__main__":
    main()
