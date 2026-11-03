"""Build the Excel sheet the owner uses to hand-label the evaluation set.

Reviews are shuffled with no split column, so dev and test are labeled the same way, and
earlier labels are never shown. Star ratings are hidden, because the classifier does not
see them either. Non-English reviews get an English translation (Sonnet, translation only).

Usage:
  python src/build_label_sheet.py                       # v1 sheet: dev + test (done Nov 2)
  python src/build_label_sheet.py --sets test --seed 20261104 \
      --out eval/label_sheet_test_v2.xlsx               # blank re-label of the test set
"""

import argparse
import csv
import random
import re
import sqlite3
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
SET_PATHS = {"dev": ROOT / "eval" / "dev_set_ids.csv", "test": ROOT / "eval" / "test_set_ids.csv"}
CATEGORIES_PATH = ROOT / "docs" / "categories_v3.md"
OUT_PATH = ROOT / "eval" / "label_sheet_v1.xlsx"
TRANSLATION_MODEL = "claude-sonnet-5-5"
TRANSLATION_PROMPT = "translate-v2"
REVIEW_URL = "https://apps.shopify.com/reviews/{}"
SEED = 20261102

HEADER_FILL = PatternFill("solid", fgColor="E8EEF7")
INPUT_FILL = PatternFill("solid", fgColor="FFF8E1")
WRAP = Alignment(wrap_text=True, vertical="top")


def load_categories() -> list[dict]:
    """Read areas and category rows from the frozen category list."""
    categories, area = [], None
    for line in CATEGORIES_PATH.read_text().splitlines():
        if line.startswith("## ") and "rules" not in line.lower():
            area = line[3:].strip()
        m = re.match(r"\| ([SAMG]\d) \| (.+?) \| (.+?) \| (.+?) \|", line)
        if m and area:
            cid, name, definition, examples = (g.strip() for g in m.groups())
            categories.append({"id": cid, "name": name, "area": area,
                               "definition": definition, "examples": examples})
    return categories


def load_rules() -> list[str]:
    """Numbered rules and their sub-points, one entry per line, as in the prompt."""
    text = CATEGORIES_PATH.read_text()
    block = text.split("## Placement rules", 1)[1].split("\n## ", 1)[0]
    rules = []
    for line in block.splitlines():
        stripped = line.strip()
        if re.match(r"(\d+\.|- )", line):
            rules.append(stripped)
        elif re.match(r"\s+- ", line):
            rules.append("      • " + stripped[2:])
        elif stripped and rules:
            rules[-1] += " " + stripped
    # Rules about the classifier's own behavior do not apply to human labelers.
    return [re.sub(r"\*\*(.+?)\*\*", r"\1", r) for r in rules if "classifier" not in r]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sets", default="dev,test", help="comma-separated: dev, test")
    parser.add_argument("--out", default=str(OUT_PATH))
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    out_path = Path(args.out)
    if out_path.exists():
        sys.exit(f"{out_path} already exists; rename or remove it before rebuilding.")

    ids = []
    for name in args.sets.split(","):
        with SET_PATHS[name.strip()].open() as f:
            ids += [int(r["review_id"]) for r in csv.DictReader(f)]
    random.Random(args.seed).shuffle(ids)

    conn = sqlite3.connect(DB_PATH)
    rows = {}
    for review_id, body, is_english, language, translation in conn.execute(
        f"""SELECT r.review_id, r.body, t.is_english, t.language, t.translation
            FROM reviews r LEFT JOIN translations t
              ON t.review_id = r.review_id AND t.content_hash = r.content_hash
             AND t.model = ? AND t.prompt_version = ?
            WHERE r.review_id IN ({",".join("?" * len(ids))})""",
        (TRANSLATION_MODEL, TRANSLATION_PROMPT, *ids),
    ):
        rows[review_id] = (body, is_english, language, translation)
    missing = [i for i in ids if i not in rows or rows[i][1] is None]
    if missing:
        sys.exit(f"Missing reviews or translations for: {missing}")

    categories = load_categories()
    if len(categories) != 16:
        sys.exit(f"Expected 16 categories in {CATEGORIES_PATH}, found {len(categories)}")
    choices = [f"{c['id']} · {c['name']}" for c in categories]

    wb = Workbook()

    # Sheet 1: how to label
    guide = wb.active
    guide.title = "How to label"
    lines = [
        ("How to label", True),
        ("", False),
        ("1. Go to the Labels sheet. Read each review (and the English translation if there is one).", False),
        ("2. Has problem?  Yes if the review reports a problem as defined in rule 1 below (specific "
         "enough to give a PM a to-do), or any support complaint or data-privacy concern (rules 2-3). "
         "No for praise, thanks, or general complaints with no detail.", False),
        ("3. Category 1-3: if Yes, pick every category the review belongs to (up to 3). Use the "
         "Categories sheet. If more than 3 apply, write the rest in Notes. Leave empty if No, or if "
         "the problem has too little information to place.", False),
        ("4. Unsure? Mark Yes when you are not confident; add a short note on why.", False),
        ("5. Decide from the review text only. Star ratings are hidden on purpose.", False),
        ("6. Label on your own judgment. Do not check what a model would say.", False),
        ("", False),
        ("Placement rules", True),
    ] + [(r, False) for r in load_rules()]
    for i, (text, bold) in enumerate(lines, start=1):
        cell = guide.cell(row=i, column=1, value=text)
        cell.font = Font(bold=bold, size=14 if bold and i == 1 else 11)
        cell.alignment = WRAP
    guide.column_dimensions["A"].width = 120

    # Sheet 2: labels
    ws = wb.create_sheet("Labels")
    headers = ["#", "Review ID", "Review (original)", "English translation", "Language",
               "Has problem?", "Category 1", "Category 2", "Category 3", "Unsure?", "Notes"]
    widths = [5, 11, 60, 60, 11, 12, 34, 34, 34, 10, 30]
    for col, (h, w) in enumerate(zip(headers, widths), start=1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEADER_FILL
        cell.alignment = WRAP
        ws.column_dimensions[cell.column_letter].width = w
    ws.freeze_panes = "C2"

    for n, review_id in enumerate(ids, start=1):
        body, is_english, language, translation = rows[review_id]
        r = n + 1
        ws.cell(row=r, column=1, value=n)
        link = ws.cell(row=r, column=2, value=review_id)
        link.hyperlink = REVIEW_URL.format(review_id)
        link.font = Font(color="0B57D0", underline="single")
        ws.cell(row=r, column=3, value=body)
        ws.cell(row=r, column=4, value=None if is_english else translation)
        ws.cell(row=r, column=5, value="English" if is_english else language)
        for col in range(1, 12):
            ws.cell(row=r, column=col).alignment = WRAP
        for col in range(6, 12):
            ws.cell(row=r, column=col).fill = INPUT_FILL

    last = len(ids) + 1
    # Dropdown lists live on a hidden sheet so long category names fit.
    lists = wb.create_sheet("Lists")
    for i, choice in enumerate(choices, start=1):
        lists.cell(row=i, column=1, value=choice)
    lists.sheet_state = "hidden"

    yes_no = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
    yes = DataValidation(type="list", formula1='"Yes"', allow_blank=True)
    cats = DataValidation(type="list", formula1=f"=Lists!$A$1:$A${len(choices)}",
                          allow_blank=True, showErrorMessage=True,
                          error="Pick a category from the list.")
    for dv, rng in ((yes_no, f"F2:F{last}"), (cats, f"G2:I{last}"), (yes, f"J2:J{last}")):
        ws.add_data_validation(dv)
        dv.add(rng)

    # Sheet 3: categories reference
    ref = wb.create_sheet("Categories")
    ref_headers = ["Area", "ID", "Category", "Definition", "Example reviews"]
    for col, (h, w) in enumerate(zip(ref_headers, [20, 6, 34, 90, 26]), start=1):
        cell = ref.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEADER_FILL
        ref.column_dimensions[cell.column_letter].width = w
    for i, c in enumerate(categories, start=2):
        for col, key in enumerate(["area", "id", "name", "definition", "examples"], start=1):
            ref.cell(row=i, column=col, value=c[key]).alignment = WRAP
    ref.freeze_panes = "A2"

    wb.active = wb.index(ws)
    wb.save(out_path)
    translated = sum(1 for i in ids if not rows[i][1])
    print(f"Wrote {out_path}: {len(ids)} reviews ({translated} translated), "
          f"{len(categories)} categories")


if __name__ == "__main__":
    main()
