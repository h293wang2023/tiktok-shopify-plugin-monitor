"""Build the blind scoring sheet for monthly summary points (owner scores the hand checks).

For each month and category, the sheet shows the category's reviews once and the two points
written for it (e.g. Sonnet S1 and Haiku S2) in random order as "A" and "B", so the owner can't
tell which model wrote which. The key (row -> experiment) goes to a separate CSV; the scorer
should not open it until scoring is done.

Hand checks (PRD §6), each Pass / Fail: Accurate, Coverage, Readable, Emphasis.

With one experiment (e.g. the test months, one model), every point is version "A".

Usage:
  python src/build_summary_sheet.py --experiments S1,S2 --name dev
  python src/build_summary_sheet.py --experiments S2-test --name test
"""

import argparse
import csv
import random
import sqlite3
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).parent))
import summarize  # noqa: E402
from score import AREAS, CATEGORY_ORDER  # noqa: E402
from score_summary import load_points, read_config  # noqa: E402

ROOT = Path(__file__).parent.parent
SEED = 20261105
CHECKS = ["Accurate", "Coverage", "Readable", "Emphasis"]
AREA_NAMES = {"TikTok Shop": "TikTok Shop", "Marketing": "TikTok Ads",
              "General & app setup": "General App Issue"}

GUIDE = [
    ("How to score", ""),
    ("1", "Each block is one category in one month. Read its reviews (column F) once, then score "
          "points A and B. A and B were written by different models, in random order."),
    ("2", "Each check is Pass or Fail. Add a note when something fails, so it can be fixed."),
    ("Accurate", "Says only what the reviews say. Worries stay worries; no invented or chopped-up "
                 "cause and effect; no guessed causes."),
    ("Coverage", "Names every kind of problem in the category, not just one."),
    ("Readable", "Makes sense without reading the reviews."),
    ("Emphasis", "Pass if it says several merchants report the same thing when at least 3 reviews "
                 "describe the same specific problem, or makes no such claim when fewer do. "
                 "Fail otherwise."),
    ("Length", "Not scored here: code checks it (at most 20 words)."),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--experiments", required=True, help="one or two, e.g. S1,S2")
    parser.add_argument("--name", required=True, help="sheet name suffix, e.g. dev")
    args = parser.parse_args()
    names = args.experiments.split(",")
    assert len(names) in (1, 2), "give one or two experiments"

    cfgs = [read_config(n) for n in names]
    months = cfgs[0]["months"].split(",")
    assert all(months == c["months"].split(",") for c in cfgs), "experiments cover different months"
    run_path = ROOT / "data" / "runs" / cfgs[0]["classification run"] / "config.txt"
    run_cfg = dict(l.split(": ", 1) for l in run_path.read_text().splitlines() if ": " in l)
    info = summarize.category_info()
    conn = sqlite3.connect(summarize.DB_PATH)
    rng = random.Random(SEED)

    wb = Workbook()
    ws = wb.active
    ws.title = "Score"
    headers = ["Row", "Month", "Area", "Category", "Reviews", "Review texts", "Version", "Point",
               *CHECKS, "Note"]
    ws.append(headers)
    key = []
    row_id = 0
    fills = [PatternFill("solid", fgColor="F3F4F2"), PatternFill("solid", fgColor="FFFFFF")]
    block = 0
    for month in months:
        results = []
        for cfg in cfgs:
            by_cat, points = load_points(conn, cfg, run_cfg, month)
            if points is None:
                raise SystemExit(f"{month}: missing result for {cfg['prompt_version']} / {cfg['model']}")
            results.append({p["category"]: p["text"] for p in points})
        for cid in [c for c in CATEGORY_ORDER if c in by_cat]:
            reviews = "\n\n".join(f"#{rid}: {text}" for rid, text in by_cat[cid])
            order = list(range(len(cfgs)))
            rng.shuffle(order)
            for label, i in zip("AB", order):
                row_id += 1
                ws.append([row_id, month, AREA_NAMES[AREAS[cid[0]]], f"{cid} {info[cid][0]}",
                           len(by_cat[cid]), reviews if label == "A" else "(same as above)",
                           label, results[i].get(cid, "(no point written)"), *[""] * len(CHECKS), ""])
                for cell in ws[ws.max_row]:
                    cell.fill = fills[block % 2]
                key.append({"row": row_id, "month": month, "category": cid, "version": label,
                            "experiment": names[i], "model": cfgs[i]["model"]})
            block += 1

    widths = [6, 9, 16, 30, 8, 80, 8, 50, 11, 11, 11, 11, 30]
    for col, w in zip("ABCDEFGHIJKLM", widths):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "A2"
    dv = DataValidation(type="list", formula1='"Pass,Fail"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"I2:L{ws.max_row}")

    guide = wb.create_sheet("Guide", 0)
    for a, b in GUIDE:
        guide.append([a, b])
    guide.column_dimensions["A"].width = 14
    guide.column_dimensions["B"].width = 110
    guide["A1"].font = Font(bold=True)
    for row in guide.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    out = ROOT / "eval" / f"summary_score_sheet_{args.name}.xlsx"
    wb.save(out)
    key_path = ROOT / "eval" / f"summary_score_key_{args.name}.csv"
    with key_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(key[0]))
        w.writeheader()
        w.writerows(key)
    print(f"Wrote {out} ({row_id} points) and {key_path} (do not open before scoring)")


if __name__ == "__main__":
    main()
