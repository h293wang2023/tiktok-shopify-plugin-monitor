"""Read the owner's reviewed sheet for test set v2 and write the answer key.

Output: eval/labels_test_v2.csv with one row per test v2 review. `label_source` records
how each label was made:
  owner_confirmed   - in a review sheet, owner kept Opus's label
  owner_changed     - in a review sheet, owner changed has-problem or categories
  opus_not_reviewed - outside both sheets (4-5 star, Opus said no problem, not sampled)

Once this file exists, src/classify.py allows the classifier to run on test set v2.

Usage:
  python src/export_labels_test_v2.py
"""

import csv
import sys
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).parent))
from build_review_sheet_v2 import CONFIG_PATH, DB_PATH, SET_PATH, load_drafts  # noqa: E402

ROOT = Path(__file__).parent.parent
SHEET_PATH = ROOT / "eval" / "review_sheet_test_v2.xlsx"
OUT_PATH = ROOT / "eval" / "labels_test_v2.csv"
SHEETS = ["1 Check problems", "2 Check categories"]


def main():
    import sqlite3
    with SET_PATH.open() as f:
        set_rows = {int(r["review_id"]): r for r in csv.DictReader(f)}
    drafts = load_drafts(sqlite3.connect(DB_PATH))

    wb = load_workbook(SHEET_PATH)
    reviewed, problems = {}, []
    for name in SHEETS:
        ws = wb[name]
        header = [c.value for c in ws[1]]
        col = {h: i for i, h in enumerate(header)}
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[col["Review ID"]] is None:
                continue
            rid = int(row[col["Review ID"]])
            hp = row[col["Has problem?"]]
            cats = [str(row[col[f"Category {k}"]]).split(" · ")[0]
                    for k in (1, 2, 3) if row[col[f"Category {k}"]]]
            if hp not in ("Yes", "No"):
                problems.append(f"{rid}: 'Has problem?' is {hp!r}")
            if hp == "No" and cats:
                problems.append(f"{rid}: marked No but has categories {cats}")
            reviewed[rid] = {"has_problem": hp, "categories": cats,
                             "unsure": row[col["Unsure?"]] or "",
                             "notes": row[col["Notes"]] or "", "sheet": name}
    if problems:
        sys.exit("Fix these rows first:\n  " + "\n  ".join(problems))

    counts = {}
    with OUT_PATH.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["review_id", "split", "has_problem", "categories", "unsure", "notes",
                         "stratum", "label_source"])
        for rid, srow in set_rows.items():
            d = drafts[rid]
            opus_hp = "Yes" if d["has_problem"] else "No"
            if rid in reviewed:
                r = reviewed[rid]
                notes = r["notes"]
                # More than 3 categories can only be written in Notes; keep Opus's extras
                # only if the owner left that note untouched.
                same = (r["has_problem"] == opus_hp
                        and set(r["categories"]) == set(d["categories"][:3]))
                cats = r["categories"]
                if same and len(d["categories"]) > 3 and notes.startswith("Opus gave more than 3"):
                    cats = d["categories"]
                source = "owner_confirmed" if same else "owner_changed"
                row = [rid, "test_v2", r["has_problem"], ";".join(cats), r["unsure"], notes]
            else:
                source = "opus_not_reviewed"
                row = [rid, "test_v2", opus_hp, ";".join(d["categories"]), "", ""]
            writer.writerow(row + [srow["stratum"], source])
            counts[source] = counts.get(source, 0) + 1
    print(f"Wrote {OUT_PATH} ({len(set_rows)} reviews): {counts}")


if __name__ == "__main__":
    main()
