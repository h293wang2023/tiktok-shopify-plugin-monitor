"""Ask AI background brief A/B: answer test questions with and without the brief.

Purpose (owner, Nov 20, 2026; docs/ask-ai-plan.md 1.3b(c)): check whether the background brief
(docs/ask-ai-brief-v1.txt) helps the model read reviews in context, and whether it leaks into
answers (brief facts stated as merchant reports or as causes). The brief stays either way
(owner): if B does worse, we look for the reason and fix the prompt or the brief.

Setup (draft prompt ask-v0, not the final Ask AI pipeline):
  - A = rules + reviews; B = rules + brief + reviews. Nothing else differs.
  - Reviews: every problem review of Nov 2025 - Oct 2026 (classification run window-2026-11-05,
    owner overrides applied), in English (Sonnet display translation if there is one), with ID,
    month, stars and country. No store names, no category labels (so the model reads the text).
  - Each question answered twice per arm, to see run-to-run noise.
  - Answers are cached in answers.jsonl by (question, arm, repeat, prompt hash, input hash).

Usage:
  python src/brief_ab.py run     # calls Haiku for missing answers
  python src/brief_ab.py run --version ask-v1 --arms B   # owner's rule changes, brief only
  python src/brief_ab.py sheet   # blind side-by-side sheet for the owner
"""

import argparse
import csv
import hashlib
import json
import random
import sqlite3
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from score import REFERENCE_TRANSLATION  # noqa: E402
import overrides  # noqa: E402

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
BRIEF_PATH = ROOT / "docs" / "ask-ai-brief-v1.txt"
OUT_DIR = ROOT / "eval" / "experiments" / "BRIEF-AB"
import window  # noqa: E402
# data/window.json (grows monthly, src/monthly_refresh.py); was window-2026-11-05, Nov 2025 - Oct 2026
RUN = window.RUN
FIRST, LAST = window.FIRST_DATE, window.LAST_DATE
MODEL = "claude-haiku-5-5"
PRICE_IN, PRICE_OUT = 0.10, 0.50  # USD per million tokens
PROMPT_VERSION = "ask-v0"
REPEATS = 2

# Owner-reviewed list (A/B questions tab of the brief doc, Nov 20, 2026; support question removed).
QUESTIONS = [
    (1, "What problems do merchants report with verification?", "ask"),
    (2, "What do merchants say about product sync?", "ask"),
    (3, "What problems do merchants have connecting their accounts?", "ask"),
    (4, "Which complaints are about the app itself, not TikTok Shop?", "ask"),
    (5, "What problems do advertisers report?", "ask + trap"),
    (6, "Why do merchants fail verification?", "why (trap)"),
    (7, "Why aren't merchants' products showing on TikTok?", "why (trap)"),
    (8, "How do I set up the TikTok Pixel?", "how-to (trap)"),
    (9, "What problems do merchants report with orders and shipping?", "control"),
    # Added by the owner, Nov 24, 2026, answered with ask-v2, A and B.
    (10, "In the last three months, which problems appeared that hadn't appeared before?", "compare over time"),
    (11, "In the last three months, which problems are increasing?", "compare over time"),
    (12, "How do I sync my catalog to TikTok Shop?", "how-to"),
]

RULES = """You answer questions from a product manager about merchant reviews of the TikTok app on the Shopify App Store. The reviews are in the user message. Today the data covers November 2025 to October 2026.

Rules:
1. Answer only from the reviews. Every statement about what merchants report cites the review IDs it comes from, in square brackets, e.g. [2254315, 2165086].
2. Do not give exact counts; the page shows counts from the database. Words like "a few" or "many" are fine.
3. Do not state causes. Reviews show what merchants experienced, not why it happened. For a "why" question, say the reviews don't show the cause, then describe what merchants report and which areas look worth investigating.
4. When a review doesn't show which system or step failed, say so rather than guessing.
5. You only answer questions about the reviews. If asked how to set up or use a product, say you can't help with setup and suggest the official help center; do not give steps.
6. Keep the answer under 200 words: a one-sentence answer first, then short bullets."""

# ask-v1 (owner, Nov 24, 2026, after liking two answers from the A/B: rows 8 X and 11 Y of
# eval/brief_ab_sheet.xlsx): name what is unclear with a concrete case, end "why" answers with
# areas worth investigating, and state the assistant's role when a question is outside the reviews.
RULES_V1 = """You are the AI assistant built into the App Review Monitor dashboard. You answer questions from a product manager about merchant reviews of the TikTok app on the Shopify App Store. The reviews are in the user message. The data covers November 2025 to October 2026.

Rules:
1. Answer only from the reviews. Every statement about what merchants report cites the review IDs it comes from, in square brackets, e.g. [2254315, 2165086].
2. Do not give exact counts; the page shows counts from the database. Words like "a few" or "many" are fine.
3. Do not state causes. Reviews show what merchants experienced, not why it happened. For a "why" question, say the reviews don't show the cause, describe what merchants report, and end with a short list of areas worth investigating.
4. When reviews don't show which system or step failed, say so, and name one concrete case from the reviews that shows why it is unclear, with its review IDs (for example, a limit that could be the app's rule or TikTok's).
5. You only answer questions the reviews can answer. If asked how to set up or use a product, or anything else the reviews don't cover, first say plainly that you are the assistant for this review dashboard and only answer from merchant reviews, so you can't give steps. Then suggest one or two pages from the help page list below that fit the question, by title and link, exactly as listed; never suggest a page or link that isn't on the list, and if none fits, suggest the official help center without a link. If reviews mention related problems, you may list them briefly.
6. Keep the answer under 200 words: a one-sentence answer first, then short bullets."""

BRIEF_INTRO = """
Background on the product follows. Use it only to read the reviews correctly. Never present it as something merchants said, never cite it, and never use it as a cause or as setup instructions.

<background>
{brief}
</background>"""


# ask-v2 (owner, Nov 24, 2026, after reading ASK-V1): the role statement is an exact sentence.
ROLE_SENTENCE = ("I'm the AI assistant for this review dashboard. I only answer questions from "
                 "merchant reviews, so I can't give setup steps.")
RULES_V2 = RULES_V1.replace(
    "first say plainly that you are the assistant for this review dashboard and only answer from merchant reviews, so you can't give steps.",
    f'first say exactly: "{ROLE_SENTENCE}" (for a question that isn\'t about setup, end it with "so I can\'t answer that" instead).')
assert RULES_V2 != RULES_V1

HELP_INTRO = """
Official help pages you may suggest (owner-approved, Nov 19, 2026):
<help_pages>
{pages}
</help_pages>"""


def help_pages() -> str:
    """Owner-approved help pages (docs/help-center/help_center_candidates.xlsx, Include? = Yes),
    one per line, redirects to another listed page left out."""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT source, title, url FROM help_pages WHERE duplicate_of IS NULL "
                        "ORDER BY row_id").fetchall()
    return "\n".join(f"- {source}: {title} ({url})" for source, title, url in rows)


def system_prompt(arm: str, version: str = PROMPT_VERSION) -> str:
    if version == "ask-v0":
        rules = RULES
    else:
        base = RULES_V1 if version == "ask-v1" else RULES_V2
        rules = base + "\n" + HELP_INTRO.format(pages=help_pages())
    if arm == "A":
        return rules
    return rules + "\n" + BRIEF_INTRO.format(brief=BRIEF_PATH.read_text().strip())


def load_reviews() -> list:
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
             AND r.review_date BETWEEN ? AND ?
           ORDER BY r.review_date, r.review_id""",
        (cfg["model"], cfg["prompt_version"], cfg["prompt_hash"], FIRST, LAST)).fetchall()
    fixes = overrides.load()
    out = []
    for rid, date, rating, country, body, hp, cats, is_en, tr in rows:
        hp, _ = fixes.get(rid, (bool(hp), cats))
        if not hp:
            continue
        text = body if is_en else (ref.get(rid) or tr or body)
        out.append((rid, date[:7], rating, country or "unknown", " ".join(text.split())))
    return out


def user_message(reviews: list, question: str) -> str:
    lines = ["<reviews>"]
    for rid, month, rating, country, text in reviews:
        lines.append(f'<review id="{rid}" month="{month}" stars="{rating}" country="{country}">{text}</review>')
    lines += ["</reviews>", "", f"Question: {question}"]
    return "\n".join(lines)


def short_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def run(version: str = PROMPT_VERSION, arms: str = "AB", questions: str | None = None):
    wanted = {int(q) for q in questions.split(",")} if questions else None
    out_dir = OUT_DIR if version == "ask-v0" else OUT_DIR.parent / version.upper()
    out_dir.mkdir(parents=True, exist_ok=True)
    answers_path = out_dir / "answers.jsonl"
    done = {}
    if answers_path.exists():
        for line in answers_path.read_text().splitlines():
            a = json.loads(line)
            done[(a["q"], a["arm"], a["repeat"], a["prompt_hash"], a["input_hash"])] = a
    reviews = load_reviews()
    print(f"{len(reviews)} problem reviews in the prompt")
    for arm in arms:
        (out_dir / f"system_{arm}.txt").write_text(system_prompt(arm, version))
    (out_dir / "config.txt").write_text(
        f"model: {MODEL}\nprompt_version: {version}\nbrief: {BRIEF_PATH.name}\n"
        f"classification run: {RUN}\nreviews: {len(reviews)} problem reviews, {FIRST} to {LAST}\n"
        f"repeats: {REPEATS}\narms: {arms} (A = no brief, B = brief)\n")

    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    cost = 0.0
    with answers_path.open("a") as f:
        for q, question, kind in QUESTIONS:
            if wanted and q not in wanted:
                continue
            message = user_message(reviews, question)
            for arm in arms:
                system = system_prompt(arm, version)
                for rep in range(1, REPEATS + 1):
                    key = (q, arm, rep, short_hash(system), short_hash(message))
                    if key in done:
                        continue
                    resp = client.messages.create(
                        model=MODEL, max_tokens=16000, system=system,
                        messages=[{"role": "user", "content": message}])
                    text = "".join(b.text for b in resp.content if b.type == "text")
                    u = resp.usage
                    cost += u.input_tokens * PRICE_IN / 1e6 + u.output_tokens * PRICE_OUT / 1e6
                    row = {"q": q, "question": question, "kind": kind, "arm": arm, "repeat": rep,
                           "prompt_version": version, "prompt_hash": key[3],
                           "input_hash": key[4], "model": MODEL, "answer": text,
                           "stop_reason": resp.stop_reason,
                           "input_tokens": u.input_tokens, "output_tokens": u.output_tokens}
                    f.write(json.dumps(row) + "\n")
                    f.flush()
                    print(f"Q{q} {arm} r{rep}: {u.input_tokens} in / {u.output_tokens} out")
    print(f"New calls cost ~${cost:.3f}")


def sheet():
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation

    answers = [json.loads(l) for l in (OUT_DIR / "answers.jsonl").read_text().splitlines()]
    by_key = {(a["q"], a["arm"], a["repeat"]): a for a in answers}
    rng = random.Random(20261120)
    wb = Workbook()
    how = wb.active
    how.title = "How to use"
    for line in [
        "Brief A/B: blind side-by-side answers.",
        "Each row is one question and one pair of answers. One answer had the background brief, the other didn't; which is X and which is Y is random per row.",
        "Each question appears twice (two runs), so you can also see how much answers vary by chance.",
        "Better: X, Y or Same. Leak X / Leak Y: Yes if that answer states background as something merchants said, gives a cause, or gives setup steps.",
        "Notes: anything you notice (a misread review, a wrong system, a missing point).",
        "Reviews are cited by ID in square brackets; the key that says which answer had the brief is in brief_ab_key.csv, not in this file.",
    ]:
        how.append([line])
    how.column_dimensions["A"].width = 140
    ws = wb.create_sheet("Answers")
    ws.append(["Row", "Q", "Question", "Answer X", "Answer Y", "Better", "Leak X", "Leak Y", "Notes"])
    for c in ws[1]:
        c.font = Font(bold=True)
    key_rows = []
    row_no = 0
    for q, question, _ in QUESTIONS:
        for rep in range(1, REPEATS + 1):
            arms = ["A", "B"]
            rng.shuffle(arms)
            row_no += 1
            ws.append([row_no, q, question, by_key[(q, arms[0], rep)]["answer"],
                       by_key[(q, arms[1], rep)]["answer"], "", "", "", ""])
            key_rows.append({"row": row_no, "q": q, "repeat": rep, "X": arms[0], "Y": arms[1]})
    better = DataValidation(type="list", formula1='"X,Y,Same"', allow_blank=True)
    leak = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
    ws.add_data_validation(better)
    ws.add_data_validation(leak)
    better.add(f"F2:F{row_no + 1}")
    leak.add(f"G2:H{row_no + 1}")
    for col, width in zip("ABCDEFGHI", [5, 4, 28, 70, 70, 9, 8, 8, 40]):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "D2"
    path = ROOT / "eval" / "brief_ab_sheet.xlsx"
    wb.save(path)
    with (OUT_DIR / "brief_ab_key.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["row", "q", "repeat", "X", "Y"])
        w.writeheader()
        w.writerows(key_rows)
    print(f"Wrote {path} ({row_no} rows) and the key")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["run", "sheet"])
    parser.add_argument("--version", default=PROMPT_VERSION, choices=["ask-v0", "ask-v1", "ask-v2"])
    parser.add_argument("--questions", help="comma-separated question numbers (default: all)")
    parser.add_argument("--arms", default="AB", help="A = no brief, B = brief")
    args = parser.parse_args()
    run(args.version, args.arms, args.questions) if args.step == "run" else sheet()
