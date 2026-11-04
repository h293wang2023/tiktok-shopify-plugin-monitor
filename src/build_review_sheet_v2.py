"""Build the owner's review sheet for test set v2 (Opus draft labels, owner review).

Labeling plan (owner, Nov 3, 2026; see eval/labeler_calibration.md):
  - Opus 5.5 drafted every label (experiment L1-test-v2).
  - Sheet "1 Check problems": reviews Opus called no-problem that the owner checks -
    every 1-3 star one (star rating is a signal independent of any Claude model, so it
    catches errors Opus and Haiku share) plus a fixed random sample of 20 rated 4-5 stars.
    Shuffled together, star ratings hidden.
  - Sheet "2 Check categories": every review Opus called a problem; the owner confirms or
    edits the categories (and may flip has-problem).
  - Reviews in neither sheet keep Opus's label, marked as not reviewed.
Answers are pre-filled with Opus's labels; the owner changes only what they disagree with.

Usage:
  python src/build_review_sheet_v2.py
"""

import csv
import random
import sqlite3
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).parent))
from build_label_sheet import (HEADER_FILL, INPUT_FILL, REVIEW_URL, WRAP,  # noqa: E402
                               load_categories, load_rules)

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
SET_PATH = ROOT / "eval" / "test_v2_set_ids.csv"
CONFIG_PATH = ROOT / "eval" / "experiments" / "L1-test-v2" / "config.txt"
OUT_PATH = ROOT / "eval" / "review_sheet_test_v2.xlsx"
HIGH_STAR_SAMPLE = 20
SEED = 20261103
OPUS_FILL = PatternFill("solid", fgColor="EEEEEE")

HEADERS = ["#", "Review ID", "Review (original)", "English translation", "Language",
           "Opus: problem?", "Opus: categories", "Has problem?", "Category 1", "Category 2",
           "Category 3", "Unsure?", "Notes"]
WIDTHS = [5, 11, 60, 60, 11, 10, 16, 12, 34, 34, 34, 10, 30]


def load_drafts(conn) -> dict:
    cfg = dict(line.split(": ", 1) for line in CONFIG_PATH.read_text().splitlines() if ": " in line)
    drafts = {}
    for rid, rating, body, hp, cats, is_en, lang, tr in conn.execute(
        """SELECT r.review_id, r.rating, r.body, c.has_problem, c.categories, c.is_english,
                  c.language, c.translation
           FROM classifications c JOIN reviews r
             ON r.review_id = c.review_id AND r.content_hash = c.content_hash
           WHERE c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ?""",
        (cfg["model"], cfg["prompt_version"], cfg["prompt_hash"]),
    ):
        drafts[rid] = {"rating": rating, "body": body, "has_problem": bool(hp),
                       "categories": [c for c in cats.split(";") if c],
                       "is_english": bool(is_en), "language": lang, "translation": tr}
    return drafts


def write_sheet(wb, title, ids, drafts, names, choices_count):
    ws = wb.create_sheet(title)
    for col, (h, w) in enumerate(zip(HEADERS, WIDTHS), start=1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEADER_FILL
        cell.alignment = WRAP
        ws.column_dimensions[cell.column_letter].width = w
    ws.freeze_panes = "C2"
    for n, rid in enumerate(ids, start=1):
        d = drafts[rid]
        r = n + 1
        cats = d["categories"]
        values = [n, rid, d["body"], None if d["is_english"] else d["translation"],
                  "English" if d["is_english"] else d["language"],
                  "Yes" if d["has_problem"] else "No", "; ".join(cats),
                  "Yes" if d["has_problem"] else "No",
                  *[names[c] for c in cats[:3]], *[None] * (3 - len(cats[:3])), None,
                  "Opus gave more than 3: " + "; ".join(cats[3:]) if len(cats) > 3 else None]
        for col, v in enumerate(values, start=1):
            cell = ws.cell(row=r, column=col, value=v)
            cell.alignment = WRAP
            if col in (6, 7):
                cell.fill = OPUS_FILL
            elif col >= 8:
                cell.fill = INPUT_FILL
        link = ws.cell(row=r, column=2)
        link.hyperlink = REVIEW_URL.format(rid)
        link.font = Font(color="0B57D0", underline="single")
    last = len(ids) + 1
    yes_no = DataValidation(type="list", formula1='"Yes,No"', allow_blank=False)
    yes = DataValidation(type="list", formula1='"Yes"', allow_blank=True)
    cat_dv = DataValidation(type="list", formula1=f"=Lists!$A$1:$A${choices_count}",
                            allow_blank=True, showErrorMessage=True,
                            error="Pick a category from the list.")
    for dv, rng in ((yes_no, f"H2:H{last}"), (cat_dv, f"I2:K{last}"), (yes, f"L2:L{last}")):
        ws.add_data_validation(dv)
        dv.add(rng)
    return ws


def main():
    if OUT_PATH.exists():
        sys.exit(f"{OUT_PATH} already exists; rename or remove it before rebuilding.")
    with SET_PATH.open() as f:
        ids = [int(r["review_id"]) for r in csv.DictReader(f)]
    conn = sqlite3.connect(DB_PATH)
    drafts = load_drafts(conn)
    missing = [i for i in ids if i not in drafts]
    if missing:
        sys.exit(f"No Opus draft for: {missing}")

    rng = random.Random(SEED)
    low_no = [i for i in ids if not drafts[i]["has_problem"] and drafts[i]["rating"] <= 3]
    high_no = [i for i in ids if not drafts[i]["has_problem"] and drafts[i]["rating"] >= 4]
    check = low_no + rng.sample(high_no, HIGH_STAR_SAMPLE)
    rng.shuffle(check)
    problems = [i for i in ids if drafts[i]["has_problem"]]
    rng.shuffle(problems)

    categories = load_categories()
    names = {c["id"]: f"{c['id']} · {c['name']}" for c in categories}
    choices = list(names.values())

    wb = Workbook()
    guide = wb.active
    guide.title = "How to review"
    lines = [
        ("How to review (test set v2)", True),
        ("", False),
        ("Opus 5.5 drafted every label with the classifier's rules. The yellow columns are "
         "pre-filled with its answers. Change only what you disagree with. Grey columns show "
         "Opus's original answer and are not read back.", False),
        (f"Sheet '1 Check problems' ({len(check)} reviews): Opus said these report no problem. "
         "Set 'Has problem?' to Yes where they do, and add categories.", False),
        (f"Sheet '2 Check categories' ({len(problems)} reviews): Opus said these report a "
         "problem. Fix the categories (up to 3; more in Notes). Set 'Has problem?' to No if "
         "they don't report one (and clear the categories).", False),
        ("Unsure? Mark Yes when you are not confident, with a short note.", False),
        ("Decide from the review text only; star ratings are hidden.", False),
        ("Watch for anchoring: read the review first, decide, then look at the pre-filled "
         "answer.", False),
        ("", False),
        ("Placement rules", True),
    ] + [(r, False) for r in load_rules()]
    for i, (text, bold) in enumerate(lines, start=1):
        cell = guide.cell(row=i, column=1, value=text)
        cell.font = Font(bold=bold, size=14 if bold and i == 1 else 11)
        cell.alignment = WRAP
    guide.column_dimensions["A"].width = 120

    lists = wb.create_sheet("Lists")
    for i, choice in enumerate(choices, start=1):
        lists.cell(row=i, column=1, value=choice)
    lists.sheet_state = "hidden"

    first = write_sheet(wb, "1 Check problems", check, drafts, names, len(choices))
    write_sheet(wb, "2 Check categories", problems, drafts, names, len(choices))

    ref = wb.create_sheet("Categories")
    for col, (h, w) in enumerate(zip(["Area", "ID", "Category", "Definition", "Example reviews"],
                                     [20, 6, 34, 90, 26]), start=1):
        cell = ref.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEADER_FILL
        ref.column_dimensions[cell.column_letter].width = w
    for i, c in enumerate(categories, start=2):
        for col, key in enumerate(["area", "id", "name", "definition", "examples"], start=1):
            ref.cell(row=i, column=col, value=c[key]).alignment = WRAP
    ref.freeze_panes = "A2"

    wb.active = wb.index(first)
    wb.save(OUT_PATH)
    print(f"Wrote {OUT_PATH}: check problems {len(check)} ({len(low_no)} rated 1-3, "
          f"{HIGH_STAR_SAMPLE} of {len(high_no)} rated 4-5), check categories {len(problems)}, "
          f"not reviewed {len(ids) - len(check) - len(problems)}")


if __name__ == "__main__":
    main()
