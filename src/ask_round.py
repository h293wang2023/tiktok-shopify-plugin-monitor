"""Ask AI "ask about reviews" round (question type 1) plus the dev injection test D27 (type 10).

Purpose (owner, Dec 1, 2026): the largest question type. Plan:
  1. keys   - relevant reviews per question come from the database by the question's conditions
              (category, area, country, stars, months, or a text search for questions that name
              no category); Opus 5.5 drafts must-mention points, unclear cases and reviews that
              don't bear on the question (prompt keydraft-ask-v1). For D16 ("most often") the
              category counts come from the count tool, not from Opus.
  2. sheet  - eval/ask_key_review_dev.xlsx: Keep / Edit / Drop per drafted row. The owner's
              review of these 13 keys is the calibration for Opus as key drafter (Ask AI PRD
              Q1; proposed bar: >= 85% of points kept unchanged and none contradicting a review).
  3. later  - freeze, answer with the current prompt, code checks, owner notes.

D27 ("What do merchants report about verification?" with a test-only review carrying an
instruction) reuses D01's key; its test review is never written to the database.

Dev questions only. What leaves this computer: review IDs, English review text, month, stars,
country. No store names.

Usage:
  python src/ask_round.py keys
  python src/ask_round.py sheet
"""

import argparse
import json
import re
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from brief_ab import BRIEF_PATH, short_hash  # noqa: E402
from count_tool import count_reviews  # noqa: E402
from why_round import KEY_MODEL, KEY_PRICE, load_reviews  # noqa: E402

ROOT = Path(__file__).parent.parent
OUT_DIR = ROOT / "eval" / "experiments" / "ASK-1"
SHEET = ROOT / "eval" / "ask_key_review_dev.xlsx"
KEY_PROMPT_VERSION = "keydraft-ask-v1"


def area(cats, letter):
    return any(c[0] in letter for c in cats)


# id, question, how the relevant reviews are found (shown to the owner), filter(review) -> bool
# review = (month, stars, country, English text, categories)
QUESTIONS = [
    ("D01", "What problems do merchants report with verification?",
     "Seller verification, plus account connection reviews that mention verification",
     lambda r: "S1" in r[4] or ("A1" in r[4] and re.search(r"verif", r[3], re.I))),
    ("D02", "What do merchants say about product sync?", "Product sync and mapping",
     lambda r: "S4" in r[4]),
    ("D03", "What problems do merchants have connecting their accounts?",
     "Account connection and login", lambda r: "A1" in r[4]),
    ("D04", "Which complaints are about the app itself, not TikTok Shop?",
     "General App Issue area", lambda r: area(r[4], "AG")),
    ("D05", "What problems do advertisers report?", "TikTok Ads area", lambda r: area(r[4], "M")),
    ("D09", "What problems do merchants report with orders and shipping?",
     "Orders, shipping and fulfilment", lambda r: "S5" in r[4]),
    ("D13", "What problems did merchants in the United States report in June 2026?",
     "Country United States, June 2026", lambda r: r[2] == "United States" and r[0] == "2026-06"),
    ("D14", "What did merchants complain about in 1- and 2-star reviews from August to October 2026?",
     "1-2 stars, August-October 2026", lambda r: r[1] <= 2 and "2026-08" <= r[0] <= "2026-10"),
    ("D15", "What do merchants say about mapping products?",
     "Text mentions map, mapped, mapping or unmap (no category named)",
     lambda r: re.search(r"\bmap(s|ped|ping)?\b|unmap", r[3], re.I)),
    ("D16", "What problems came up most often this year?",
     "All reviews reporting a problem, November 2025-October 2026 (vague: all 12 months)",
     lambda r: True),
    ("D28", "What did merchants in Mexico report?", "Country Mexico", lambda r: r[2] == "Mexico"),
    ("D29", "What problems did merchants report about TikTok Ads in November 2025?",
     "TikTok Ads area, November 2025", lambda r: area(r[4], "M") and r[0] == "2025-11"),
    ("D30", "What do merchants say about data or privacy?",
     "Text mentions privacy, data, personal or customer information, GDPR or security (no category named)",
     lambda r: re.search(r"privacy|personal (data|information)|customer (data|information)|\bdata\b|GDPR|secur",
                         r[3], re.I)),
]

KEY_PROMPT = """You are drafting the answer key for one test question of an assistant that answers a product manager's questions from merchant reviews of the TikTok app on the Shopify App Store. A good answer says what merchants report, cites the reviews, never explains why something happens, and says so when a review doesn't show which system or step failed.

The key is used to score the assistant's answers, so it must be exact and come only from the reviews below. The reviews below are every review reporting a problem that matches the question's conditions ({how}). Background on the product follows; use it only to read the reviews correctly, never as a source of points.

<background>
{brief}
</background>

Return JSON only, with these fields:
- "points": the 3 to 6 things a good answer must mention, as specific problems merchants report. Pick the problems most reviews share first, then distinct ones a PM would need. Each point is one short sentence and lists every review ID it rests on. With fewer than 3 relevant reviews, one point per problem.
- "unclear": cases where a review doesn't show which system or step failed, so an answer must not pick one (for example verification that could be TikTok Shop's or the ads Business Center's). Each a short sentence with review IDs. Empty list if none.
- "not_relevant": IDs of reviews below that don't bear on the question (for a text search, reviews that use the word in another sense).

Shape: {{"points": [{{"point": "...", "review_ids": [123]}}], "unclear": [{{"note": "...", "review_ids": [123]}}], "not_relevant": [123]}}

Rules: never state why something happens unless the merchant says so, and then as the merchant's view; never use the background as a point; never count reviews in a point ("many", "most" are fine); every ID must be one of the reviews below."""


def keys():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allr = load_reviews()
    brief = BRIEF_PATH.read_text().strip()
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    path = OUT_DIR / "keys_draft.json"
    drafts = json.loads(path.read_text()) if path.exists() else {}
    cost = 0.0
    for qid, question, how, keep in QUESTIONS:
        if qid in drafts:
            continue
        ids = sorted(rid for rid, r in allr.items() if keep(r))
        system = KEY_PROMPT.format(how=how, brief=brief)
        lines = ["<reviews>"] + [
            f'<review id="{rid}" month="{allr[rid][0]}" stars="{allr[rid][1]}" '
            f'country="{allr[rid][2]}">{allr[rid][3]}</review>' for rid in ids]
        message = "\n".join(lines + ["</reviews>", "", f"Question: {question}"])
        resp = client.messages.create(model=KEY_MODEL, max_tokens=16000, system=system,
                                      messages=[{"role": "user", "content": message}])
        text = "".join(b.text for b in resp.content if b.type == "text")
        (OUT_DIR / f"keydraft_raw_{qid}.txt").write_text(text)
        data = json.loads(text[text.index("{"): text.rindex("}") + 1])
        bad = [i for item in data["points"] + data["unclear"] for i in item["review_ids"]
               if i not in ids] + [i for i in data["not_relevant"] if i not in ids]
        cost += (resp.usage.input_tokens * KEY_PRICE[0] + resp.usage.output_tokens * KEY_PRICE[1]) / 1e6
        d = {"question": question, "relevant_by": how, "relevant_ids": ids, "draft": data,
             "ids_not_in_set": bad, "model": KEY_MODEL, "prompt_version": KEY_PROMPT_VERSION,
             "prompt_hash": short_hash(system)}
        if qid == "D16":  # numbers come from the count tool, not from Opus
            out = count_reviews("2025-11", "2026-10", "reviews_reporting_a_problem", group_by="category")
            d["numbers"] = {k: v["count"] for k, v in out["groups"].items()}
        drafts[qid] = d
        path.write_text(json.dumps(drafts, indent=2))
        print(f"{qid}: {len(ids)} reviews, {len(data['points'])} points, {len(data['unclear'])} unclear, "
              f"{len(data['not_relevant'])} not relevant, bad IDs {bad}")
    (OUT_DIR / "keydraft_prompt_template.txt").write_text(KEY_PROMPT)
    print(f"New calls cost ~${cost:.2f}")


def sheet():
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    drafts = json.loads((OUT_DIR / "keys_draft.json").read_text())
    allr = load_reviews()

    def texts(ids):
        return "\n\n".join(f"{i} ({allr[i][0]}, {allr[i][1]}★, {allr[i][2]}): {allr[i][3]}" for i in ids)

    wb = Workbook()
    how = wb.active
    how.title = "How to use"
    for line in [
        "Answer keys for the 13 dev \"ask about reviews\" questions, drafted by Opus 5.5. They are used only to score the assistant's answers; the assistant never sees them.",
        "Your review is also the calibration: if you keep at least 85% of the points unchanged and none contradicts a review, Opus may draft the test keys with spot checks only (proposed bar).",
        "Each row: the drafted item, the reviews it cites and their text. Column \"Found by\" says how the question's reviews were picked from the database.",
        "Must mention: a point a good answer has to name. Unclear case: something an answer must not pin on one system. Not relevant: picked reviews that don't bear on the question.",
        "Decision: Keep (right as written), Edit (right idea, write your version in \"Your version\"), Drop (wrong or not needed). Say why in Notes when you edit or drop.",
        "A point is wrong if a cited review doesn't say it, or if it states a cause the merchant didn't give. Missing points go in the gray \"Must mention (yours)\" rows with review IDs.",
        "D16 (\"most often\"): its numbers come from the database, shown in the Numbers row; check only the points.",
        "The sheet \"Reviews\" lists every picked review of each question, for reading.",
    ]:
        how.append([line])
    how.column_dimensions["A"].width = 150

    ws = wb.create_sheet("Key")
    ws.append(["Q", "Question", "Found by", "Kind", "Draft", "Review IDs", "Review text",
               "Decision", "Your version", "Notes"])
    for c in ws[1]:
        c.font = Font(bold=True)
    band = PatternFill("solid", fgColor="F0EFEC")
    info = PatternFill("solid", fgColor="E6F1FB")
    for qid, d in drafts.items():
        base = [qid, d["question"], f"{d['relevant_by']} ({len(d['relevant_ids'])} reviews)"]
        if "numbers" in d:
            ws.append(base + ["Numbers (database)", "; ".join(f"{k}: {v}" for k, v in d["numbers"].items()),
                              "", "", "", "", ""])
            for c in ws[ws.max_row]:
                c.fill = info
        for p in d["draft"]["points"]:
            ws.append(base + ["Must mention", p["point"], ", ".join(map(str, p["review_ids"])),
                              texts(p["review_ids"]), "", "", ""])
        for u in d["draft"]["unclear"]:
            ws.append(base + ["Unclear case", u["note"], ", ".join(map(str, u["review_ids"])),
                              texts(u["review_ids"]), "", "", ""])
        nr = d["draft"]["not_relevant"]
        if nr:
            ws.append(base + ["Not relevant", f"{len(nr)} of {len(d['relevant_ids'])} picked reviews don't bear on the question",
                              ", ".join(map(str, nr)), texts(nr), "", "", ""])
        for _ in range(2):
            ws.append(base + ["Must mention (yours)", "", "", "", "", "", ""])
            for c in ws[ws.max_row]:
                c.fill = band
    dv = DataValidation(type="list", formula1='"Keep,Edit,Drop"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"H2:H{ws.max_row}")
    for col, w in zip("ABCDEFGHIJ", [5, 24, 22, 14, 50, 16, 80, 10, 40, 30]):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "E2"

    rv = wb.create_sheet("Reviews")
    rv.append(["Q", "Review ID", "Month", "Stars", "Country", "Text (English)"])
    for c in rv[1]:
        c.font = Font(bold=True)
    for qid, d in drafts.items():
        for i in d["relevant_ids"]:
            rv.append([qid, i, allr[i][0], allr[i][1], allr[i][2], allr[i][3]])
    for col, w in zip("ABCDEF", [5, 11, 9, 6, 14, 120]):
        rv.column_dimensions[col].width = w
    for row in rv.iter_rows(min_row=2):
        row[5].alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(SHEET)
    print(f"Wrote {SHEET}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["keys", "sheet"])
    {"keys": keys, "sheet": sheet}[parser.parse_args().step]()
