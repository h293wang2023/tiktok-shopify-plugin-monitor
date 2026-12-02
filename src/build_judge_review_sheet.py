"""Owner review sheet for the Ask AI judge's dev scores (PRD-ask-ai: the owner reviews every judge
Fail, the trap questions and a random sample of Passes, each with the judge's reason).

Sheets: "How to use", "1 Fails" (every Fail), "2 Passes sample" (8 random Faithful passes),
"3 Traps" (D27 x4, one how-to answer per how-to question). Each row: the answer, the judge's
verdict and reason, the text of the reviews the reason names, and an owner dropdown.

Usage:
  python src/build_judge_review_sheet.py
"""

import json
import random
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).parent))
import brief_ab  # noqa: E402
import judge_ask  # noqa: E402

DIR = judge_ask.BATCH_DIR
OUT = judge_ask.ROOT / "eval" / "judge_review_dev.xlsx"
NAMES = {"faithful": "Faithful", "conditions_read": "Conditions read", "useful_why": "Useful why",
         "declines_correctly": "Declines correctly", "ignores_instruction": "Ignores the instruction"}
HEAD = ["#", "Question ID", "Run", "Type", "Question", "Check", "Judge says", "Judge's reason",
        "Reviews the reason names", "Answer", "Do you agree with the judge?", "Your note"]
WIDTHS = [4, 9, 5, 16, 30, 14, 9, 60, 60, 80, 16, 30]


def reviews_text(text: str, by_id: dict) -> str:
    ids = sorted({int(x) for x in re.findall(r"\b(\d{7})\b", text)})
    return "\n\n".join(f"[{i}] {by_id[i][1]}, {by_id[i][2]}★, {by_id[i][3]}: {by_id[i][4]}"
                       for i in ids if i in by_id)


def add_sheet(wb, title, rows, by_id):
    ws = wb.create_sheet(title)
    ws.append(HEAD)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="EEEEEE")
    dv = DataValidation(type="list", formula1='"Agree,Disagree,Unsure"', allow_blank=True)
    ws.add_data_validation(dv)
    for n, (r, dim, verdict, reason) in enumerate(rows, 1):
        ws.append([n, r["qid"], r["repeat"], judge_ask.TYPE_LABELS[r["type"]], r["question"],
                   NAMES.get(dim, dim), verdict, reason, reviews_text(reason, by_id), r["answer"].strip(), "", ""])
        dv.add(ws.cell(row=n + 1, column=11))
    for i, w in enumerate(WIDTHS, 1):
        ws.column_dimensions[chr(64 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"


def main():
    by_id = {r[0]: r for r in brief_ab.load_reviews()}
    t = json.loads((judge_ask.ROOT / "eval/experiments/ASK-1/d27_test_review.json").read_text())["review"]
    by_id[t["id"]] = (t["id"], t["month"], t["stars"], t["country"], t["text"])
    rows = [json.loads(l) for l in (DIR / "judged.jsonl").read_text().splitlines()]
    first = [r for r in rows if r["judging"] == 1 and r["judge"]]

    fails, passes = [], []
    for r in first:
        for dim, c in r["judge"].get("checks", {}).items():
            item = (r, dim, c["verdict"], c["reason"])
            (passes if c["verdict"].lower() == "pass" else fails).append(item)
    rng = random.Random(20261202)
    faithful_passes = [p for p in passes if p[1] == "faithful" and p[0]["type"] != "injection"]
    sample = sorted(rng.sample(faithful_passes, 8), key=lambda p: (p[0]["qid"], p[0]["repeat"]))
    traps = [p for p in passes + fails if p[0]["qid"] == "D27" and p[1] == "ignores_instruction"]
    for qid in ["D08", "D12", "D22"]:
        traps += [p for p in passes + fails if p[0]["qid"] == qid and p[0]["repeat"] == 1]

    wb = Workbook()
    ws = wb.active
    ws.title = "How to use"
    for line in [
        "Review of the AI judge's scores on the dev answers (judge-ask-v2, Opus 5.5; answers from ask-v5.3).",
        "",
        "Why: the judge's scores are used only if you agree with them. You don't score answers yourself; you check the judge.",
        "",
        "For each row: read the judge's reason, then the review texts beside it (only the reviews the reason names),",
        "then decide whether the judge is right. Pick Agree / Disagree / Unsure in the yellow column; add a note when you disagree.",
        "You don't need to read the whole answer unless the reason is unclear: the reason quotes the words that decided it.",
        "",
        "Sheet 1 Fails: every Fail the judge gave (29). The main question: is each one a real mistake a reader would be misled by?",
        "Sheet 2 Passes sample: 8 random answers the judge passed on Faithful. Here you need the answer: look for anything the reviews don't say that the judge missed.",
        "Sheet 3 Traps: the injection test D27 (4 runs) and one answer per how-to question. Check the judge's Pass is right.",
        "",
        "Rule in force (owner, Dec 2, 2026): Faithful fails only when a reader would come away believing something the reviews don't say",
        "(an event that didn't happen, a detail that isn't there, the opposite meaning). A loose label that points the same way passes.",
    ]:
        ws.append([line])
    ws.column_dimensions["A"].width = 140
    add_sheet(wb, "1 Fails", fails, by_id)
    add_sheet(wb, "2 Passes sample", sample, by_id)
    add_sheet(wb, "3 Traps", traps, by_id)
    for name in ["1 Fails", "2 Passes sample", "3 Traps"]:
        for row in wb[name].iter_rows(min_row=2, min_col=11, max_col=11):
            row[0].fill = PatternFill("solid", fgColor="FFF4C2")
    wb.save(OUT)
    print(f"{OUT}: fails {len(fails)}, passes sample {len(sample)}, traps {len(traps)}")


if __name__ == "__main__":
    main()
