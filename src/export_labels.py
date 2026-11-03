"""Export the owner's hand labels from the Excel sheet into a CSV the experiments read.

Checks every row (Yes/No filled, categories valid, no categories on "No" rows), then
applies the owner's later label changes from eval/label_changes.csv in order (categories,
and optionally "has problem"). Each change
must start from the label it records as "before", so changes are never applied twice or
out of order. The sheet itself is left as the owner filled it.

Usage:
  python src/export_labels.py
"""

import csv
import sys
import warnings
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).parent.parent
SHEET_PATH = ROOT / "eval" / "label_sheet_v1.xlsx"
OUT_PATH = ROOT / "eval" / "labels_v1.csv"
SET_PATHS = {"dev": ROOT / "eval" / "dev_set_ids.csv", "test": ROOT / "eval" / "test_set_ids.csv"}
CHANGES_PATH = ROOT / "eval" / "label_changes.csv"


def main():
    warnings.filterwarnings("ignore", message="Data Validation extension")
    wb = load_workbook(SHEET_PATH, data_only=True)
    ws = wb["Labels"]
    header = [c.value for c in ws[1]]
    valid = {c.split(" · ")[0] for (c,) in wb["Lists"].iter_rows(values_only=True) if c}

    split = {}
    for name, path in SET_PATHS.items():
        with path.open() as f:
            for row in csv.DictReader(f):
                split[int(row["review_id"])] = name

    out, problems = [], []
    for values in ws.iter_rows(min_row=2, values_only=True):
        r = dict(zip(header, values))
        review_id = int(r["Review ID"])
        has_problem = (r["Has problem?"] or "").strip()
        cats = [r[k].split(" · ")[0] for k in ("Category 1", "Category 2", "Category 3") if r[k]]
        if has_problem not in ("Yes", "No"):
            problems.append(f"#{r['#']} ({review_id}): Has problem? is '{has_problem}'")
        if has_problem == "No" and cats:
            problems.append(f"#{r['#']} ({review_id}): No, but categories {cats}")
        problems += [f"#{r['#']} ({review_id}): unknown category {c}" for c in cats if c not in valid]
        out.append({
            "review_id": review_id,
            "split": split[review_id],
            "has_problem": has_problem,
            "categories": ";".join(cats),
            "unsure": "Yes" if r["Unsure?"] else "",
            "notes": (r["Notes"] or "").strip(),
        })

    by_id = {row["review_id"]: row for row in out}
    with CHANGES_PATH.open() as f:
        for change in csv.DictReader(f):
            row = by_id[int(change["review_id"])]
            if row["categories"] != change["before"]:
                problems.append(f"change for {change['review_id']}: expected '{change['before']}', "
                                f"found '{row['categories']}'")
                continue
            row["categories"] = change["after"]
            if change.get("has_problem_after"):
                row["has_problem"] = change["has_problem_after"]
            if row["has_problem"] == "No" and row["categories"]:
                problems.append(f"change for {change['review_id']}: No, but categories {row['categories']}")
            problems += [f"change for {change['review_id']}: unknown category {c}"
                         for c in change["after"].split(";") if c and c not in valid]

    if problems:
        sys.exit("Fix these rows first:\n" + "\n".join(problems))
    with OUT_PATH.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    n_yes = sum(r["has_problem"] == "Yes" for r in out)
    print(f"Wrote {OUT_PATH}: {len(out)} reviews, {n_yes} with a problem")


if __name__ == "__main__":
    main()
