"""Score monthly summary points with an LLM judge (Opus), on the same hand checks the owner uses.

Owner decision (Nov 5, 2026): the owner scores a 20-point calibration sample
(eval/summary_score_sheet_calib.xlsx); the judge scores all points of the blind sheet. The
judge's scores are used only if they agree with the owner's on the calibration sample.

The judge sees one point at a time: the category name and definition, that category's reviews
for the month, and the point. It does not see the other version of the point or which model
wrote it. For each check it returns a one-line reason and Pass or Fail.

Reads the blind sheet (row IDs match the key CSV, which this script never opens). Results are
saved in the `judge_scores` table (judge model, prompt version and hash, hash of the input),
so a re-run never pays twice, and written to eval/experiments/<name>/judge_scores.csv.

Usage:
  python src/judge_summary.py --sheet dev --experiment J1
  python src/judge_summary.py --sheet dev --experiment J1 --rows 1,2,3   # a few rows only
"""

import argparse
import csv
import hashlib
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import anthropic
from dotenv import load_dotenv
from openpyxl import load_workbook
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).parent))
import summarize  # noqa: E402

ROOT = Path(__file__).parent.parent
MODEL = "claude-opus-5-5"
PRICE_IN, PRICE_OUT = 4.00, 20.00  # $ per million tokens
PROMPT_VERSION = "judge-v1"
WORKERS = 4
CHECKS = ["Accurate", "Coverage", "Readable", "Emphasis"]

PROMPT = """You check one point of a monthly summary of merchant reviews of the TikTok app for \
Shopify. Readers are TikTok product managers who scan the summary to see what went wrong for \
merchants this month. The page shows the category name in bold right before the point, and \
lists the reviews right under it, so a point is meant to say what the reviews add up to in \
one short sentence (about 15 words, at most 20), not to retell them.

You get the category (name and definition), all of that category's reviews for the month, and \
the point written for them. Judge the point on four checks, each Pass or Fail. Judge each \
check on its own: a point can fail one check and pass the others.

1. Accurate: the point says only what the reviews say.
   Fail if it states something no review says; guesses a cause; links two problems with words \
like "because", "so", "with" or "leading to" when no review states that link; turns a worry \
into a fact (a merchant who fears the app shares data has not shown that it does); cuts a \
chain of events into pieces that read differently from the review; or changes what a review \
means.
   Do not fail it for leaving out details, for general wording, or for a neutral tone that \
drops the merchant's strong words.

2. Coverage: the point names every kind of problem the reviews raise that fits this category.
   Group reviews that describe the same kind of problem; each kind needs to be named, in a \
few general words. Case details (amounts, dates, product names, each merchant's story) are \
not needed. A review can sit in several categories: only the part that fits this category \
counts here. Mild remarks (for example "approval took a few days" in an otherwise happy \
review) are kinds of problems too.
   Fail if any kind of problem is missing.

3. Readable: a product manager understands the point without reading the reviews.
   Fail if it is vague in a way that hides what went wrong ("issues with the process"), uses \
an unclear "it" or "this", uses technical terms the reader would have to decode, or is so \
convoluted that it has to be read twice.
   Do not fail it for staying vague where the reviews themselves are vague.

4. Emphasis: the point flags a problem that several merchants report, when and only when \
they do.
   Count the reviews that describe the same specific problem (the same error, the same step \
that fails, the same charge), not reviews that merely share the category.
   If at least 3 reviews describe the same specific problem: Pass only if the point leads \
with that problem and says several merchants report it.
   If fewer than 3 do: Pass only if the point makes no such claim.

Length is checked separately; ignore it.

For each check, give a one-sentence reason first, then Pass or Fail. For a Fail, the reason \
names exactly what is wrong or missing."""


class Check(BaseModel):
    reason: str
    result: Literal["Pass", "Fail"]


class Verdict(BaseModel):
    accurate: Check
    coverage: Check
    readable: Check
    emphasis: Check


SCHEMA = """
CREATE TABLE IF NOT EXISTS judge_scores (
    input_hash     TEXT NOT NULL,   -- hash of category, reviews and point sent to the judge
    model          TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    prompt_hash    TEXT NOT NULL,
    output         TEXT NOT NULL,   -- JSON verdict
    input_tokens   INTEGER,
    output_tokens  INTEGER,
    created_at     TEXT NOT NULL,
    PRIMARY KEY (input_hash, model, prompt_version, prompt_hash)
);
"""


def sheet_rows(name: str) -> list[dict]:
    """Rows of the blind scoring sheet, with each block's review texts filled in for row B."""
    ws = load_workbook(ROOT / "eval" / f"summary_score_sheet_{name}.xlsx")["Score"]
    header = [c.value for c in ws[1]]
    rows, reviews = [], ""
    for values in ws.iter_rows(min_row=2, values_only=True):
        r = dict(zip(header, values))
        if r["Version"] == "A":
            reviews = r["Review texts"]
        r["Review texts"] = reviews
        rows.append(r)
    return rows


def user_message(row: dict, info: dict) -> str:
    cid = row["Category"].split()[0]
    name, definition = info[cid]
    return (f'<category id="{cid}" name="{name}">\nDefinition: {definition}\n</category>\n'
            f"<reviews>\n{row['Review texts']}\n</reviews>\n<point>{row['Point']}</point>")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sheet", required=True, help="sheet name suffix, e.g. dev")
    parser.add_argument("--experiment", required=True, help="output goes to eval/experiments/<name>/")
    parser.add_argument("--rows", help="comma-separated row numbers (default: all)")
    args = parser.parse_args()

    rows = sheet_rows(args.sheet)
    if args.rows:
        wanted = {int(x) for x in args.rows.split(",")}
        rows = [r for r in rows if r["Row"] in wanted]
    info = summarize.category_info()
    prompt_hash = hashlib.sha256(PROMPT.encode()).hexdigest()[:12]
    out_dir = ROOT / "eval" / "experiments" / args.experiment
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "prompt.txt").write_text(PROMPT)
    (out_dir / "config.txt").write_text(
        f"model: {MODEL}\nprompt_version: {PROMPT_VERSION}\nprompt_hash: {prompt_hash}\n"
        f"sheet: {args.sheet}\nrows: {args.rows or 'all'}\n")

    conn = sqlite3.connect(summarize.DB_PATH)
    conn.executescript(SCHEMA)
    messages = {r["Row"]: user_message(r, info) for r in rows}
    hashes = {k: hashlib.sha256(m.encode()).hexdigest()[:12] for k, m in messages.items()}
    saved = {h: o for h, o in conn.execute(
        "SELECT input_hash, output FROM judge_scores WHERE model = ? AND prompt_version = ? "
        "AND prompt_hash = ?", (MODEL, PROMPT_VERSION, prompt_hash))}
    todo = [k for k in messages if hashes[k] not in saved]
    print(f"{len(rows)} points, {len(todo)} to judge ({MODEL} / {PROMPT_VERSION} / {prompt_hash})")

    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()

    def work(k):
        try:
            response = client.messages.parse(
                model=MODEL, max_tokens=16000, system=PROMPT,
                messages=[{"role": "user", "content": messages[k]}], output_format=Verdict)
            if response.parsed_output is None:
                raise RuntimeError(f"no parsed output ({response.stop_reason})")
            return k, response.parsed_output, response.usage
        except (anthropic.APIError, RuntimeError, ValueError) as e:
            print(f"  failed row {k}: {str(e)[:200]}")
            return k, None, None

    cost = 0.0
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for k, verdict, usage in pool.map(work, todo):
            if verdict is None:
                continue
            output = verdict.model_dump_json()
            conn.execute("INSERT INTO judge_scores VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                         (hashes[k], MODEL, PROMPT_VERSION, prompt_hash, output,
                          usage.input_tokens, usage.output_tokens, now))
            conn.commit()
            saved[hashes[k]] = output
            cost += usage.input_tokens * PRICE_IN / 1e6 + usage.output_tokens * PRICE_OUT / 1e6

    out_path = out_dir / "judge_scores.csv"
    with out_path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Row", "Month", "Category", "Version", *CHECKS,
                    *[f"{c} reason" for c in CHECKS]])
        missing = 0
        for r in rows:
            if hashes[r["Row"]] not in saved:
                missing += 1
                continue
            v = Verdict.model_validate_json(saved[hashes[r["Row"]]])
            checks = [v.accurate, v.coverage, v.readable, v.emphasis]
            w.writerow([r["Row"], r["Month"], r["Category"], r["Version"],
                        *[c.result for c in checks], *[c.reason for c in checks]])
    print(f"Wrote {out_path} ({len(rows) - missing} points, {missing} missing); "
          f"new calls cost ~${cost:.2f}")


if __name__ == "__main__":
    main()
