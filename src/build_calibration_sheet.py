"""Build the owner's calibration sheet for the summary judge: a sample of blocks from a blind sheet.

The owner scores this sample by hand; the LLM judge (src/judge_summary.py) scores every point;
the two are compared on the sample before the judge's scores are trusted (owner, Nov 5, 2026).

Blocks (one category in one month, points A and B) are drawn by size so the sample includes
categories with several reviews, where the Emphasis check can fail: 4 blocks with 3 or more
reviews, 3 with 2, 3 with 1. Row numbers are kept, so they match the key and the judge output.

Usage:
  python src/build_calibration_sheet.py --sheet dev
"""

import argparse
import random
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).parent))
from build_summary_sheet import CHECKS, GUIDE  # noqa: E402
from judge_summary import sheet_rows  # noqa: E402

ROOT = Path(__file__).parent.parent
SEED = 20261106
DRAW = [(lambda n: n >= 3, 4), (lambda n: n == 2, 3), (lambda n: n == 1, 3)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sheet", required=True, help="blind sheet name suffix, e.g. dev")
    args = parser.parse_args()

    rows = sheet_rows(args.sheet)
    blocks = {}
    for r in rows:
        blocks.setdefault((r["Month"], r["Category"]), []).append(r)
    rng = random.Random(SEED)
    chosen = []
    for fits, k in DRAW:
        pool = sorted(b for b, rs in blocks.items() if fits(rs[0]["Reviews"]))
        chosen += rng.sample(pool, k)
    chosen.sort()

    wb = Workbook()
    ws = wb.active
    ws.title = "Score"
    headers = ["Row", "Month", "Area", "Category", "Reviews", "Review texts", "Version", "Point",
               *CHECKS, "Note"]
    ws.append(headers)
    fills = [PatternFill("solid", fgColor="F3F4F2"), PatternFill("solid", fgColor="FFFFFF")]
    for i, b in enumerate(chosen):
        for r in blocks[b]:
            ws.append([r["Row"], r["Month"], r["Area"], r["Category"], r["Reviews"],
                       r["Review texts"] if r["Version"] == "A" else "(same as above)",
                       r["Version"], r["Point"], *[""] * len(CHECKS), ""])
            for cell in ws[ws.max_row]:
                cell.fill = fills[i % 2]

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

    out = ROOT / "eval" / "summary_score_sheet_calib.xlsx"
    wb.save(out)
    print(f"Wrote {out}: {len(chosen)} blocks, {ws.max_row - 1} points; "
          f"reviews per block {[blocks[b][0]['Reviews'] for b in chosen]}")


if __name__ == "__main__":
    main()
