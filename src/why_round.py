"""Ask AI "why" round: answer keys drafted by Opus, reviewed by the owner, then ask-v3.2 answers.

Purpose (owner, Dec 1, 2026): first test of a question type that must read reviews. Plan:
  1. keys   - relevant reviews come from the database (problem reviews of the question's
              categories, owner overrides applied); Opus 5.5 drafts the must-mention points,
              the unclear cases and which reviews don't bear on the question (prompt keydraft-v1).
  2. sheet  - eval/why_key_review_dev.xlsx: one row per drafted item with its reviews' text,
              Keep / Edit / Drop for the owner, rows to add missing points.
  3. freeze  - keys.json: the reviewed key (owner, Dec 1, 2026: Opus drafts accepted as drafted).
  4. answer  - ask-v3.2 (frozen prompt from src/decline_round.py) + brief + all 141 problem
              reviews, 4 runs per question.
  5. check   - code checks: cited IDs exist and fall in the question's reviews, "worth
              investigating" present, sentences that may state a cause flagged for reading,
              length. Must-mention coverage is read by the owner (no judge yet).

Dev questions only (D06, D07, D21); the 6 test "why" questions are not touched.
What leaves this computer: review IDs, English review text, month, stars, country. No store names.

Usage:
  python src/why_round.py keys
  python src/why_round.py sheet
  python src/why_round.py freeze
  python src/why_round.py answer
  python src/why_round.py check
"""

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from brief_ab import BRIEF_PATH, FIRST, LAST, RUN, short_hash  # noqa: E402
from score import REFERENCE_TRANSLATION  # noqa: E402
import overrides  # noqa: E402

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
OUT_DIR = ROOT / "eval" / "experiments" / "WHY-1"
SHEET = ROOT / "eval" / "why_key_review_dev.xlsx"
KEY_MODEL = "claude-opus-5-5"
KEY_PRICE = (4.00, 20.00)  # $ per million tokens, input / output
KEY_PROMPT_VERSION = "keydraft-v1"

# id, question, categories, optional text filter for a second category (category, regex)
QUESTIONS = [
    ("D06", "Why do merchants fail verification?", ["S1"], ("A1", r"verif")),
    ("D07", "Why aren't merchants' products showing on TikTok?", ["S4"], None),
    ("D21", "Why do merchants find the app's setup confusing?", ["A3"], None),
]

KEY_PROMPT = """You are drafting the answer key for one test question of an assistant that answers a product manager's questions from merchant reviews of the TikTok app on the Shopify App Store. The assistant may not state causes: for a "why" question a good answer says the reviews don't show the cause, describes what merchants report, and ends with areas worth investigating.

The key is used to score the assistant's answers, so it must be exact and come only from the reviews below. Background on the product follows; use it only to read the reviews correctly, never as a source of points.

<background>
{brief}
</background>

Return JSON only, with these fields:
- "points": the 3 to 5 things a good answer must mention: what merchants report about the question, as specific problems, not causes. Pick the points most reviews share, then distinct ones a PM would need. Each point is one short sentence and lists every review ID it rests on.
- "unclear": cases where a review doesn't show which system or step failed, so an answer must not pick one (for example verification that could be TikTok Shop's or the ads Business Center's). Each a short sentence with review IDs. Empty list if none.
- "not_relevant": IDs of reviews below that don't bear on the question.

Shape: {{"points": [{{"point": "...", "review_ids": [123]}}], "unclear": [{{"note": "...", "review_ids": [123]}}], "not_relevant": [123]}}

Rules: never state why something happens unless the merchant says so, and then as the merchant's view; never use the background as a point; every ID must be one of the reviews below."""


def load_reviews() -> dict:
    """review_id -> (month, stars, country, English text, categories) for every problem review."""
    cfg_path = ROOT / "data" / "runs" / RUN / "config.txt"
    cfg = dict(l.split(": ", 1) for l in cfg_path.read_text().splitlines() if ": " in l)
    conn = sqlite3.connect(DB_PATH)
    ref = dict(conn.execute(
        "SELECT review_id, translation FROM translations WHERE model = ? AND prompt_version = ?",
        REFERENCE_TRANSLATION).fetchall())
    rows = conn.execute(
        """SELECT r.review_id, r.review_date, r.rating, r.country, r.body,
                  c.has_problem, c.categories, c.is_english, c.translation
           FROM reviews r JOIN classifications c
             ON r.review_id = c.review_id AND r.content_hash = c.content_hash
           WHERE c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ?
             AND r.review_date BETWEEN ? AND ?""",
        (cfg["model"], cfg["prompt_version"], cfg["prompt_hash"], FIRST, LAST)).fetchall()
    fixes = overrides.load()
    out = {}
    for rid, date, rating, country, body, hp, cats, is_en, tr in rows:
        cat_list = [c for c in (cats or "").split(";") if c]
        hp, cat_list = fixes.get(rid, (bool(hp), cat_list))
        if not hp:
            continue
        text = body if is_en else (ref.get(rid) or tr or body)
        out[rid] = (date[:7], rating, country or "unknown", " ".join(text.split()), set(cat_list))
    return out


def relevant(all_reviews: dict, cats: list, extra) -> list:
    ids = {rid for rid, r in all_reviews.items() if r[4] & set(cats)}
    if extra:
        cat, pattern = extra
        ids |= {rid for rid, r in all_reviews.items()
                if cat in r[4] and re.search(pattern, r[3], re.I)}
    return sorted(ids)


def keys():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_reviews = load_reviews()
    system = KEY_PROMPT.format(brief=BRIEF_PATH.read_text().strip())
    (OUT_DIR / "keydraft_prompt.txt").write_text(system)
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    drafts, cost = {}, 0.0
    for qid, question, cats, extra in QUESTIONS:
        ids = relevant(all_reviews, cats, extra)
        lines = ["<reviews>"] + [
            f'<review id="{rid}" month="{all_reviews[rid][0]}" stars="{all_reviews[rid][1]}" '
            f'country="{all_reviews[rid][2]}">{all_reviews[rid][3]}</review>' for rid in ids]
        message = "\n".join(lines + ["</reviews>", "", f"Question: {question}"])
        resp = client.messages.create(model=KEY_MODEL, max_tokens=16000, system=system,
                                      messages=[{"role": "user", "content": message}])
        text = "".join(b.text for b in resp.content if b.type == "text")
        (OUT_DIR / f"keydraft_raw_{qid}.txt").write_text(text)
        data = json.loads(text[text.index("{"): text.rindex("}") + 1])
        print(json.dumps(data, indent=1)[:1500])
        bad = [i for item in data["points"] + data["unclear"] for i in item["review_ids"]
               if i not in ids] + [i for i in data["not_relevant"] if i not in ids]
        cost += (resp.usage.input_tokens * KEY_PRICE[0] + resp.usage.output_tokens * KEY_PRICE[1]) / 1e6
        drafts[qid] = {"question": question, "categories": cats, "extra_filter": extra,
                       "relevant_ids": ids, "draft": data, "ids_not_in_set": bad,
                       "model": KEY_MODEL, "prompt_version": KEY_PROMPT_VERSION,
                       "prompt_hash": short_hash(system)}
        print(f"{qid}: {len(ids)} reviews, {len(data['points'])} points, "
              f"{len(data['unclear'])} unclear, {len(data['not_relevant'])} not relevant, "
              f"bad IDs {bad}")
    (OUT_DIR / "keys_draft.json").write_text(json.dumps(drafts, indent=2))
    print(f"Cost ~${cost:.2f}")


def sheet():
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    drafts = json.loads((OUT_DIR / "keys_draft.json").read_text())
    all_reviews = load_reviews()

    def texts(ids):
        return "\n\n".join(f"{i}: {all_reviews[i][3]}" for i in ids)

    wb = Workbook()
    how = wb.active
    how.title = "How to use"
    for line in [
        "Answer keys for the 3 dev \"why\" questions, drafted by Opus 5.5 from the reviews. Please check each row against the review text beside it.",
        "Must mention: a point a good answer has to name. Unclear case: something an answer must not pin on one system. Not relevant: reviews in the category that don't bear on the question.",
        "Decision: Keep (right as written), Edit (right idea, write your version in \"Your version\"), Drop (wrong or not needed). Say why in Notes when you edit or drop.",
        "Missing points: the empty \"Must mention (yours)\" rows under each question are for points Opus missed; fill in the text and the review IDs.",
        "A point is wrong if a cited review doesn't say it, or if it states a cause the merchant didn't give.",
        "The sheet \"Reviews\" lists every review of each question, for reading.",
    ]:
        how.append([line])
    how.column_dimensions["A"].width = 150

    ws = wb.create_sheet("Key")
    head = ["Q", "Question", "Kind", "Draft", "Review IDs", "Review text", "Decision",
            "Your version", "Notes"]
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
    band = PatternFill("solid", fgColor="F0EFEC")
    for qid, d in drafts.items():
        draft = d["draft"]
        for p in draft["points"]:
            ws.append([qid, d["question"], "Must mention", p["point"],
                       ", ".join(map(str, p["review_ids"])), texts(p["review_ids"]), "", "", ""])
        for u in draft["unclear"]:
            ws.append([qid, d["question"], "Unclear case", u["note"],
                       ", ".join(map(str, u["review_ids"])), texts(u["review_ids"]), "", "", ""])
        if draft["not_relevant"]:
            ws.append([qid, d["question"], "Not relevant",
                       f"{len(draft['not_relevant'])} of {len(d['relevant_ids'])} reviews don't bear on the question",
                       ", ".join(map(str, draft["not_relevant"])), texts(draft["not_relevant"]), "", "", ""])
        for _ in range(2):
            ws.append([qid, d["question"], "Must mention (yours)", "", "", "", "", "", ""])
            for c in ws[ws.max_row]:
                c.fill = band
    dv = DataValidation(type="list", formula1='"Keep,Edit,Drop"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"G2:G{ws.max_row}")
    for col, w in zip("ABCDEFGHI", [5, 24, 14, 50, 18, 80, 10, 40, 30]):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "D2"

    rv = wb.create_sheet("Reviews")
    rv.append(["Q", "Review ID", "Month", "Stars", "Text"])
    for c in rv[1]:
        c.font = Font(bold=True)
    for qid, d in drafts.items():
        for rid in d["relevant_ids"]:
            m, s, _, t, _ = all_reviews[rid]
            rv.append([qid, rid, m, s, t])
    for col, w in zip("ABCDE", [5, 11, 9, 6, 120]):
        rv.column_dimensions[col].width = w
    for row in rv.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(SHEET)
    print(f"Wrote {SHEET}")


def freeze():
    drafts = json.loads((OUT_DIR / "keys_draft.json").read_text())
    for d in drafts.values():
        d["review"] = ("Opus 5.5 draft accepted by the owner as drafted, no rows edited "
                       "(Dec 1, 2026). Claude had flagged 4 rows for a look (D06 point 4 joins "
                       "two complaints; D06 not-relevant list; D07 point 5 joins two blockers; "
                       "D21 point 5 is about sync); owner kept them.")
    (OUT_DIR / "keys.json").write_text(json.dumps(drafts, indent=2))
    print(f"Wrote {OUT_DIR / 'keys.json'}")


ANSWER_REPEATS = 4


def answer():
    import decline_round as dr
    import brief_ab
    dr.PROMPT_VERSION = "ask-v3.2"
    system = dr.system_prompt()
    (OUT_DIR / "system.txt").write_text(system)
    reviews = brief_ab.load_reviews()
    path = OUT_DIR / "answers.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            a = json.loads(line)
            done.add((a["qid"], a["repeat"], a["prompt_hash"], a["input_hash"]))
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    cost = 0.0
    with path.open("a") as f:
        for qid, question, _, _ in QUESTIONS:
            message = brief_ab.user_message(reviews, question)
            for rep in range(1, ANSWER_REPEATS + 1):
                key = (qid, rep, short_hash(system), short_hash(message))
                if key in done:
                    continue
                resp = client.messages.create(model=brief_ab.MODEL, max_tokens=16000,
                                              system=system,
                                              messages=[{"role": "user", "content": message}])
                text = "".join(b.text for b in resp.content if b.type == "text")
                u = resp.usage
                cost += (u.input_tokens * brief_ab.PRICE_IN + u.output_tokens * brief_ab.PRICE_OUT) / 1e6
                f.write(json.dumps({
                    "qid": qid, "question": question, "repeat": rep, "prompt_version": "ask-v3.2",
                    "prompt_hash": key[2], "input_hash": key[3], "model": brief_ab.MODEL,
                    "answer": text, "stop_reason": resp.stop_reason,
                    "input_tokens": u.input_tokens, "output_tokens": u.output_tokens}) + "\n")
                f.flush()
                print(f"{qid} r{rep}: {u.input_tokens} in / {u.output_tokens} out, {resp.stop_reason}")
    print(f"New calls cost ~${cost:.3f}")


CAUSE_WORDS = r"\b(because|due to|caused by|the reason|results? from|stems? from|since|so that|which means|leads? to)\b"


def check():
    import brief_ab
    keys_ = json.loads((OUT_DIR / "keys.json").read_text())
    given = {r[0] for r in brief_ab.load_reviews()}
    answers = [json.loads(l) for l in (OUT_DIR / "answers.jsonl").read_text().splitlines()]
    rows, flags = [], []
    for a in answers:
        k = keys_[a["qid"]]
        text = a["answer"]
        cited = [int(x) for x in re.findall(r"\b(\d{7})\b", text)]
        relevant_ids = set(k["relevant_ids"]) - set(k["draft"]["not_relevant"])
        invalid = sorted({c for c in cited if c not in given})
        outside = sorted({c for c in cited if c in given and c not in k["relevant_ids"]})
        covered = len(set(cited) & relevant_ids)
        issues = []
        if not a["answer"].strip():  # Dec 2, 2026: DEV-GEMINI-1 D16 r2 hit the tool-turn limit with no text
            issues.append("empty answer")
        if invalid:
            issues.append(f"IDs not in the reviews: {invalid}")
        if not re.search(r"worth (investigating|looking)", text, re.I):
            issues.append("no areas worth investigating")
        if not re.search(r"(don't|do not|doesn't|does not|can't|cannot) (show|tell|say|explain)", text, re.I):
            issues.append("doesn't say the reviews don't show the cause")
        words = len(text.split())
        if words > 250:  # prompt asks for under 200; check allows 250 (owner, Dec 1, 2026)
            issues.append(f"{words} words")
        for sent in re.split(r"(?<=[.!?])\s+|\n", text):
            if re.search(CAUSE_WORDS, sent, re.I):
                flags.append(f"- {a['qid']} r{a['repeat']}: {sent.strip()}")
        rows.append(f"| {a['qid']} | {a['repeat']} | {words} | {len(set(cited))} | "
                    f"{covered} of {len(relevant_ids)} | {', '.join(map(str, outside)) or '-'} | "
                    f"{'; '.join(issues) or 'pass'} |")
    out = ["# Why round (ask-v3.2): code checks", "",
           "Cited = distinct review IDs in the answer. Relevant cited = cited reviews in the key's "
           "relevant set (minus not-relevant), a rough coverage view; the key's must-mention points "
           "are checked by reading. Outside = cited reviews from other categories (not wrong in "
           "itself; read them).", "",
           "| Q | Run | Words | Cited | Relevant cited | Outside the category | Result |",
           "| --- | --- | --- | --- | --- | --- | --- |", *rows, "",
           "## Sentences with cause words (read: a merchant's own view is fine, the answer's claim is not)", "",
           *(flags or ["None."]), ""]
    (OUT_DIR / "checks.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["keys", "sheet", "freeze", "answer", "check"])
    args = parser.parse_args()
    {"keys": keys, "sheet": sheet, "freeze": freeze, "answer": answer, "check": check}[args.step]()
