"""Ask AI step 1.3b: help center RAG pilot (product sync S4 and seller verification S1).

Stage 1 (this file so far): compare two ways of searching the help center.
  A  the visitor's question as it is
  B  the question rewritten by Haiku into a search query in help center words
Each retrieves the top K passages from `help_chunks` (`src/help_chunks.py`). The owner
marks every retrieved passage relevant or not in a blind sheet (passages of A and B
mixed and shuffled, method hidden); `score` then reports how many of each method's
top K the owner found relevant.

Usage:
  python src/rag_pilot.py rewrite [--round ads|shop]   # Haiku rewrites the pilot questions (saved, paid once)
  python src/rag_pilot.py sheet     # build the blind relevance sheet + hidden key
  python src/rag_pilot.py score     # after the owner marks the sheet
"""

import argparse
import csv
import random
import sqlite3
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
import help_chunks as hc  # noqa: E402

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
# Rounds: "shop" (S4 + S1, Nov 19, 2026; set aside, owner not confident judging TikTok Shop
# passages) and "ads" (Marketing + A1 account connection, the owner's domain).
OUT = QUESTIONS = QUERIES = KEY = SHEET = None


def set_round(name):
    global OUT, QUESTIONS, QUERIES, KEY, SHEET
    OUT = ROOT / "eval" / "experiments" / "RAG-pilot" / name
    QUESTIONS = OUT / "questions.csv"
    QUERIES = OUT / "queries.csv"
    KEY = OUT / "relevance_key.csv"  # which method retrieved which passage; don't open before marking
    SHEET = ROOT / "eval" / f"rag_pilot_relevance_{name}.xlsx"


K = 5
SEED = 20261119

MODEL = "claude-haiku-5-5"
PRICES = {"claude-haiku-5-5": (0.10, 0.50)}  # USD per million tokens (input, output), as in summarize.py
PROMPT_VERSION = "rewrite-v1"
PROMPT = """You turn a question about merchant reviews of the TikTok app for Shopify into a \
search query for help center articles from TikTok Shop, TikTok Ads and Shopify.

The help center explains how features, settings and steps work. It contains no merchant \
complaints. So write the query in the words a help article would use: feature names, settings, \
steps, requirements, error or status names. Leave out words about merchants, reviews, \
complaints or "problems reported".

Return only the query: one line, at most 15 words, no quotes."""


def read_csv(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def rewrite():
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    rows, cost = [], 0.0
    for q in read_csv(QUESTIONS):
        resp = client.messages.create(
            model=MODEL, max_tokens=200, system=PROMPT,
            messages=[{"role": "user", "content": q["question"]}],
        )
        query = " ".join(resp.content[0].text.split()).strip('"')
        u = resp.usage
        cost += (u.input_tokens * PRICES[MODEL][0] + u.output_tokens * PRICES[MODEL][1]) / 1e6
        rows.append({**q, "query": query, "model": MODEL, "prompt_version": PROMPT_VERSION,
                     "input_tokens": u.input_tokens, "output_tokens": u.output_tokens})
        print(f"{q['qid']}: {query}")
    write_csv(QUERIES, rows, list(rows[0].keys()))
    print(f"saved {QUERIES.relative_to(ROOT)}; cost ${cost:.4f}")


def sheet():
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    con = sqlite3.connect(DB_PATH)
    model = hc.load_model()
    queries = read_csv(QUERIES)
    key, items = [], []
    rng = random.Random(SEED)
    for q in queries:
        hits = {}
        for method, text in (("A", q["question"]), ("B", q["query"])):
            for rank, (score, cid, title, url, passage) in enumerate(hc.search(con, text, K, model), 1):
                key.append({"qid": q["qid"], "method": method, "rank": rank,
                            "chunk_id": cid, "score": f"{score:.4f}"})
                hits[cid] = (title, url, passage)
        block = [(q["qid"], cid, *v) for cid, v in hits.items()]
        rng.shuffle(block)
        items.extend(block)
    OUT.mkdir(parents=True, exist_ok=True)
    write_csv(KEY, key, ["qid", "method", "rank", "chunk_id", "score"])

    wb = openpyxl.Workbook()
    bold, wrap = Font(bold=True), Alignment(wrap_text=True, vertical="top")
    head = PatternFill("solid", fgColor="E8E8E8")

    ws = wb.active
    ws.title = "How to use"
    notes = [
        "Help center search check (Ask AI pilot, step 1.3b)",
        "",
        "Goal: before comparing answers with and without the help center, check that the search finds "
        "the right help center passages. If it finds the wrong ones, the answer comparison means nothing.",
        "",
        "Two search methods are being compared. Each picked its top 5 passages for every question. "
        "The passages of both are mixed and shuffled here, and the method is hidden, so your marks are "
        "not influenced by which method found a passage. A passage found by both appears once.",
        "",
        "You judge one thing only: does this passage fit this question? Each row of 'Passages' is one "
        "question plus one passage. 'Help page' only shows where the passage comes from (click to see it "
        "in context); the pages themselves were already chosen, so don't judge them.",
        "",
        "Ask yourself: if the AI read this passage while answering the question, would it understand "
        "the merchants' reviews better? Mark 'Relevant?':",
        "  Yes    - it explains the feature, step or rule behind what merchants describe",
        "  Partly - on the right topic but too general, or only one sentence of it helps",
        "  No     - wrong topic",
        "",
        "Each passage starts with where it sits on its page: 'Page › Section › Subsection'.",
        "You don't need to read every passage to the end: judge whether its topic fits the question.",
        "Sheet 'Questions' shows the 5 pilot questions; mark whether each is OK as a pilot question.",
    ]
    for i, line in enumerate(notes, 1):
        ws.cell(i, 1, line).alignment = Alignment(wrap_text=True)
    ws["A1"].font = Font(bold=True, size=13)
    ws.column_dimensions["A"].width = 110

    wq = wb.create_sheet("Questions")
    wq.append(["Question #", "Category", "Problem reviews (12 months)", "Question", "OK as pilot question?", "Owner notes"])
    for q in queries:
        wq.append([q["qid"], q["category"], int(q["reviews"]), q["question"], "", ""])
    dvq = DataValidation(type="list", formula1='"Yes,Change"', allow_blank=True)
    wq.add_data_validation(dvq)
    dvq.add(f"E2:E{len(queries) + 1}")
    for col, w in zip("ABCDEF", (11, 22, 14, 70, 14, 40)):
        wq.column_dimensions[col].width = w

    wr = wb.create_sheet("Passages")
    wr.append(["Item", "Question #", "Question", "Help page", "Passage", "Relevant?", "Owner notes"])
    qtext = {q["qid"]: q["question"] for q in queries}
    for n, (qid, cid, title, url, passage) in enumerate(items, 1):
        wr.append([n, qid, qtext[qid], title, passage, "", ""])
        wr.cell(n + 1, 4).hyperlink = url
    dv = DataValidation(type="list", formula1='"Yes,Partly,No"', allow_blank=True)
    wr.add_data_validation(dv)
    dv.add(f"F2:F{len(items) + 1}")
    for col, w in zip("ABCDEFG", (6, 11, 34, 26, 90, 11, 30)):
        wr.column_dimensions[col].width = w

    for s in (wq, wr):
        for c in s[1]:
            c.font, c.fill = bold, head
        for row in s.iter_rows(min_row=2):
            for c in row:
                c.alignment = wrap
        s.freeze_panes = "A2"
    wb.save(SHEET)
    print(f"{len(items)} passages to mark ({len(key)} retrieved, overlap removed) -> {SHEET.relative_to(ROOT)}")


def score():
    import openpyxl
    ws = openpyxl.load_workbook(SHEET)["Passages"]
    hdr = [c.value for c in ws[1]]
    marks = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        d = dict(zip(hdr, r))
        if d["Item"] is None:
            continue
        marks[(d["Question #"], d["Help page"], d["Passage"])] = (d["Relevant?"] or "").strip()
    con = sqlite3.connect(DB_PATH)
    chunk = {cid: (t, x) for cid, t, x in con.execute("SELECT chunk_id, page_title, text FROM help_chunks")}
    pts = {"Yes": 1.0, "Partly": 0.5, "No": 0.0}
    res = {}
    for k in read_csv(KEY):
        title, text = chunk[k["chunk_id"]]
        m = marks.get((k["qid"], title, text), "")
        res.setdefault((k["qid"], k["method"]), []).append(m)
    print("Relevant in top 5 (Yes = 1, Partly = 0.5)")
    for method in ("A", "B"):
        total, n = 0.0, 0
        for (qid, meth), ms in sorted(res.items()):
            if meth != method:
                continue
            s = sum(pts.get(m, 0) for m in ms)
            total, n = total + s, n + len(ms)
            missing = sum(1 for m in ms if m not in pts)
            print(f"  {method} {qid}: {s:.1f} / {len(ms)}" + (f"  ({missing} unmarked)" if missing else ""))
        print(f"  {method} overall: {total:.1f} / {n} = {total / n:.0%}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["rewrite", "sheet", "score"])
    ap.add_argument("--round", default="ads", choices=["shop", "ads"])
    args = ap.parse_args()
    set_round(args.round)
    {"rewrite": rewrite, "sheet": sheet, "score": score}[args.step]()


if __name__ == "__main__":
    main()
