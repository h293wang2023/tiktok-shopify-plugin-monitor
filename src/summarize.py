"""Write the monthly User Feedback Summary: one point per category, grouped by area.

Input per month: the problem reviews found by a production classification run, in English
(Sonnet display translation if there is one, else the classifier's translation), grouped by
category. The model sees no star rating, store name or country, same as the classifier.
The model writes one point per category that has reviews; code decides which categories and
which reviews belong together, so the model only writes the text.

Results are saved in the `summaries` table with the model, prompt version and prompt hash,
and a hash of the input, so a re-run never pays twice for the same summary.

Usage:
  python src/summarize.py --run window-2026-11-05 --months 2026-06,2026-09 --experiment S1-try
  python src/summarize.py --run window-2026-11-05 --split dev --experiment S1 --model claude-sonnet-5-5
  # Same prompt again, to measure run-to-run variation (the repeat number forces fresh calls):
  python src/summarize.py --run window-2026-11-05 --split dev --experiment S1-r2 --repeat 2
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).parent))
from score import AREAS, CATEGORY_ORDER, REFERENCE_TRANSLATION  # noqa: E402
import overrides  # noqa: E402

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
CATEGORIES_PATH = ROOT / "docs" / "categories_v3.md"
MONTHS_PATH = ROOT / "eval" / "summary_months.csv"
MODEL = "claude-haiku-5-5"  # owner, Nov 5, 2026 (S1 vs S2, eval/summary_experiment_record.md)
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}
PROMPT_VERSION = "summarize-v6"
AREA_ORDER = ["TikTok Shop", "Marketing", "General & app setup"]

PROMPT = """You write the monthly summary of merchant feedback on the TikTok app for Shopify. \
Readers are TikTok product managers. They scan it to see what went wrong for merchants this \
month and decide what to look into. If they want detail, they open the reviews, which the page \
lists right under each point. So the summary must not retell the reviews: it says what they \
add up to.

The reviews below were already sorted into categories. Write one point per category.

Rules:
1. Write exactly one point for each category given, and only for those.
2. Each point is one sentence of about 15 words, at most 20. The page shows the category name \
in bold right before your text, so start directly with the problems. Never restate the \
category ("Order issues include …", "Seller verification involves …").
3. Cover all the kinds of problems in the category, not just one. Group reviews that describe \
the same kind of problem and name each kind in a few general words. Leave out case details, \
except a country or region when the problem depends on it (verification, a feature that \
doesn't work in one place); do not add the country to problems like support or emails.
4. When reviews describe unrelated problems, list them side by side. Never join them with \
words that imply a link ("with", "because", "so", "leading to") unless a review states that \
link.
5. Keep the meaning of what merchants wrote. A worry stays a worry ("merchants worry the app \
shares their data"), not a fact. When a review explains what happened and what it led to (who \
did what, and the result), keep that chain whole or leave the problem out; never cut it into \
pieces that read differently.
6. A category with a single review still gets a summary, not a retelling: name the problem in \
general words, without the merchant's story.
7. When at least 3 reviews of a category describe the same specific problem, lead the point \
with that problem and say that several merchants report it (for example "Several merchants \
report the same error when …"), so a PM notices it. Count only reviews that describe the same \
thing, not reviews that merely share the category. Below 3, do not emphasize anything.
8. A review can sit in more than one category. In each point, use only the part of the review \
that fits that category. If a review says nothing specific to this category, state its problem \
plainly; never invent a link between the review and the category.
9. Use the merchants' words or plain everyday words. Do not use technical terms the reviews \
don't use. Where a review is vague, stay as vague as it is; do not fill in what it might mean. \
If a review doesn't name the thing it is about, use a general noun ("a form"), not an unclear \
"it".
10. Report only what merchants wrote. Do not guess causes, suggest fixes, or add judgments. \
Keep a neutral tone: no strong words from the reviews ("terrible", "garbage") and no blame of \
any team.
11. Do not write review counts, review IDs or category names in the text; the page shows them \
next to each point.
12. Plain English, present tense.

Return JSON: a list of points, each with the category ID and the text."""


class Point(BaseModel):
    category: str
    text: str


class Summary(BaseModel):
    points: list[Point]


SCHEMA = """
CREATE TABLE IF NOT EXISTS summaries (
    month          TEXT NOT NULL,   -- YYYY-MM
    run            TEXT NOT NULL,   -- classification run the reviews came from
    model          TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    prompt_hash    TEXT NOT NULL,
    input_hash     TEXT NOT NULL,   -- hash of the reviews sent, so new input means a new call
    output         TEXT NOT NULL,   -- JSON: points with category, text, review_ids
    input_tokens   INTEGER,
    output_tokens  INTEGER,
    created_at     TEXT NOT NULL,
    PRIMARY KEY (month, model, prompt_version, prompt_hash, input_hash)
);
"""


def category_info() -> dict:
    """Category ID -> (name, definition), from the frozen category list."""
    rows = re.findall(r"^\| ([SMAG]\d) \| ([^|]+?) \| ([^|]+?) \|", CATEGORIES_PATH.read_text(), re.M)
    return {cid: (name, definition) for cid, name, definition in rows}


def month_reviews(conn, cfg: dict, month: str) -> dict:
    """Category ID -> list of (review_id, English text), for the month's problem reviews."""
    ref = dict(conn.execute(
        "SELECT review_id, translation FROM translations WHERE model = ? AND prompt_version = ?",
        REFERENCE_TRANSLATION).fetchall())
    rows = conn.execute(
        """SELECT r.review_id, r.body, c.has_problem, c.categories, c.is_english, c.translation
           FROM reviews r JOIN classifications c
             ON r.review_id = c.review_id AND r.content_hash = c.content_hash
           WHERE c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ?
             AND substr(r.review_date, 1, 7) = ?
           ORDER BY r.review_date, r.review_id""",
        (cfg["model"], cfg["prompt_version"], cfg["prompt_hash"], month)).fetchall()
    fixes = overrides.load()
    by_cat = {}
    for rid, body, hp, cats, is_en, tr in rows:
        hp, cats = fixes.get(rid, (bool(hp), [c for c in cats.split(";") if c]))
        if not hp:
            continue
        text = body if is_en else (ref.get(rid) or tr or body)
        for cid in cats:
            by_cat.setdefault(cid, []).append((rid, " ".join(text.split())))
    return by_cat


def user_message(by_cat: dict, info: dict) -> str:
    parts = []
    for area in AREA_ORDER:
        cats = [c for c in CATEGORY_ORDER if c in by_cat and AREAS[c[0]] == area]
        if not cats:
            continue
        parts.append(f"## Area: {area}")
        for cid in cats:
            name, definition = info[cid]
            parts.append(f'<category id="{cid}" name="{name}">\nDefinition: {definition}')
            for rid, text in by_cat[cid]:
                parts.append(f'<review id="{rid}">{text}</review>')
            parts.append("</category>")
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", required=True, help="classification run under data/runs/")
    parser.add_argument("--months", help="comma-separated YYYY-MM")
    parser.add_argument("--split", choices=["dev", "test"], help="months from eval/summary_months.csv")
    parser.add_argument("--experiment", required=True, help="output goes to eval/experiments/<name>/")
    parser.add_argument("--model", default=MODEL, choices=list(PRICES))
    parser.add_argument("--repeat", type=int, help="repeat number, to re-run the same prompt")
    args = parser.parse_args()
    version = PROMPT_VERSION + (f"-r{args.repeat}" if args.repeat else "")
    if bool(args.months) == bool(args.split):
        parser.error("give --months or --split")
    if args.months:
        months = args.months.split(",")
    else:
        with MONTHS_PATH.open() as f:
            months = [r["month"] for r in csv.DictReader(f) if r["split"] == args.split]

    cfg_path = ROOT / "data" / "runs" / args.run / "config.txt"
    cfg = dict(line.split(": ", 1) for line in cfg_path.read_text().splitlines() if ": " in line)
    prompt_hash = hashlib.sha256(PROMPT.encode()).hexdigest()[:12]
    out_dir = ROOT / "eval" / "experiments" / args.experiment
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "prompt.txt").write_text(PROMPT)
    (out_dir / "config.txt").write_text(
        f"model: {args.model}\nprompt_version: {version}\nprompt_hash: {prompt_hash}\n"
        f"classification run: {args.run}\nmonths: {','.join(months)}\n")

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    info = category_info()
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    price_in, price_out = PRICES[args.model]
    cost = 0.0
    report = [f"# {args.experiment}: {args.model}, {version} ({prompt_hash})", ""]

    for month in months:
        by_cat = month_reviews(conn, cfg, month)
        message = user_message(by_cat, info)
        input_hash = hashlib.sha256(message.encode()).hexdigest()[:12]
        row = conn.execute(
            """SELECT output FROM summaries WHERE month = ? AND model = ? AND prompt_version = ?
               AND prompt_hash = ? AND input_hash = ?""",
            (month, args.model, version, prompt_hash, input_hash)).fetchone()
        if row:
            points = json.loads(row[0])
            print(f"{month}: saved result reused")
        else:
            try:
                response = client.messages.parse(
                    model=args.model, max_tokens=16000, system=PROMPT,
                    messages=[{"role": "user", "content": message}], output_format=Summary)
            except (anthropic.APIError, ValueError) as e:  # pydantic errors subclass ValueError
                print(f"{month}: failed: {str(e)[:200]}")
                continue
            if response.parsed_output is None:
                print(f"{month}: no parsed output ({response.stop_reason})")
                continue
            # Review IDs come from the input, not the model: each point cites its category's reviews.
            points = [{"category": p.category, "text": p.text,
                       "review_ids": [rid for rid, _ in by_cat.get(p.category, [])]}
                      for p in response.parsed_output.points]
            u = response.usage
            cost += u.input_tokens * price_in / 1e6 + u.output_tokens * price_out / 1e6
            conn.execute("INSERT INTO summaries VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         (month, args.run, args.model, version, prompt_hash, input_hash,
                          json.dumps(points), u.input_tokens, u.output_tokens,
                          datetime.now(timezone.utc).isoformat(timespec="seconds")))
            conn.commit()
            print(f"{month}: {len(points)} points, {u.input_tokens} in / {u.output_tokens} out")

        expected = [c for c in CATEGORY_ORDER if c in by_cat]
        got = [p["category"] for p in points]
        report += [f"## {month}", ""]
        if sorted(got) != sorted(expected):
            report += [f"**Category mismatch:** expected {expected}, got {got}", ""]
        for area in AREA_ORDER:
            area_points = [p for p in points if p["category"][:1] in AREAS and AREAS[p["category"][0]] == area]
            area_points.sort(key=lambda p: (-len(p["review_ids"]), CATEGORY_ORDER.index(p["category"])
                                            if p["category"] in CATEGORY_ORDER else 99))
            report.append(f"### {area}")
            if not area_points:
                report += ["No reports this month.", ""]
                continue
            for p in area_points:
                name = info.get(p["category"], ("?", ""))[0]
                words = len(p["text"].split())
                report.append(f"- **{name}** ({len(p['review_ids'])} reviews, {words} words): {p['text']}")
            report.append("")

    (out_dir / "summaries.md").write_text("\n".join(report) + "\n")
    print(f"Wrote {out_dir / 'summaries.md'}; new calls cost ~${cost:.3f}")


if __name__ == "__main__":
    main()
