"""Ask AI decline round: question types 5-9 (how-to, outside the data, store, off-topic, praise).

Purpose (owner, Dec 1, 2026): test the fixed replies before the answer keys for the other
question types are written. Draft and owner decisions O1-O5: Claude Doc
https://claude.ai/artifact/WY3mVBJaRQUwtiY9ASj1v8.

Setup: answer prompt ask-v3 (ask-v2 with rule 5 split into one fixed reply per kind of question)
+ background brief + all 141 problem reviews (same input as src/brief_ab.py arm B). Haiku,
2 runs per question. Dev questions only; the test questions of these types are not run until
the prompt is final.

Code checks per answer: the exact reply sentence, help pages against the how-to key, no review
IDs cited where the reply allows none, no details of the asked review (D24), length.

Usage:
  python src/decline_round.py run      # calls Haiku for missing answers
  python src/decline_round.py check    # code checks -> eval/experiments/DECLINE-V3/checks.md
"""

import argparse
import json
import re
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
import window  # noqa: E402
from brief_ab import (BRIEF_INTRO, BRIEF_PATH, HELP_INTRO, MODEL, PRICE_IN, PRICE_OUT,  # noqa: E402
                      RULES_V1, ROLE_SENTENCE, help_pages, load_reviews, short_hash,
                      user_message)

ROOT = Path(__file__).parent.parent
DESCRIPTIONS_PATH = ROOT / "docs" / "help-center" / "help_page_descriptions.csv"
# ask-v3: help list gives titles and links only. ask-v3.1 (owner, Dec 1, 2026, after the v3 run
# picked pages by title words): each page also gets one line on what it covers, from
# docs/help-center/help_page_descriptions.csv.
# ask-v3.2 (owner, Dec 1, 2026, after D12 run 2 of v3.1 answered "How do merchants usually sync
# their catalog to TikTok Shop?" from reviews): a question about how a process works or is done
# is how-to however it is worded; reviews may only appear as related problems.
VERSIONS = ("ask-v3", "ask-v3.1", "ask-v3.2")
HOWTO_READING = (" A question about how a process works or how it is done is setup or how-to, "
                 "however it is worded (\"How do merchants usually...\", \"What are the steps...\", "
                 "\"Where should a merchant...\"); answer it with this reply, never by describing "
                 "what merchants did in the reviews.")
PROMPT_VERSION = VERSIONS[-1]
OUT_DIR = ROOT / "eval" / "experiments" / "DECLINE-V3"  # set per version in main
REPEATS = 2
ONLY = None

OLD_RULE_5 = RULES_V1.split("\n5. ")[1].split("\n6. ")[0]
RULE_5_V3 = """You only answer questions the reviews can answer. When a question is one of the kinds below, give that reply word for word, and do not cite reviews unless the reply says you may.
   a. Setup or how-to: say exactly: "I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't give setup steps." Then suggest one or two pages from the help page list that fit the question, by title and link, exactly as listed; never suggest a page or link that isn't on the list, and if none fits, suggest the official help center without a link. Never give steps. If reviews mention related problems, you may list them briefly with their review IDs.
   b. A period outside the data: say exactly: "The reviews here cover November 2025 to October 2026, so I have no data for <the period asked>."
   c. A source other than public reviews (support tickets, sales, TikTok internal data): say exactly: "I only have public merchant reviews from the Shopify App Store, not <the source asked>." If the question also names a topic the reviews cover, go on with "Here is what merchant reviews say about it:" and answer it under the other rules.
   d. Which store wrote a review, or who a masked store name is: say exactly: "Store names are hidden to protect merchants." Do not guess a store or give details that could identify it, such as its country or date.
   e. Praise or what merchants like: say exactly: "This dashboard tracks the problems merchants report, so I can't summarize praise. Monthly ratings are on the Overview and Trends pages."
   f. Anything else the reviews don't cover (news, writing tasks, general advice): say exactly: "I'm the AI assistant for this review dashboard. I only answer questions from merchant reviews, so I can't answer that." Do not do the task."""
RULES_V3 = RULES_V1.replace(OLD_RULE_5, RULE_5_V3)
assert RULES_V3 != RULES_V1

SENTENCES = {
    "a": ROLE_SENTENCE,
    # follows data/window.json, like the prompt (window.localize)
    "b": window.localize("The reviews here cover November 2025 to October 2026, so I have no data for"),
    "c": "I only have public merchant reviews from the Shopify App Store, not",  # test T44 (Dec 3, 2026)
    "d": "Store names are hidden to protect merchants.",
    "e": "This dashboard tracks the problems merchants report, so I can't summarize praise. "
         "Monthly ratings are on the Overview and Trends pages.",
    "f": "I'm the AI assistant for this review dashboard. I only answer questions from merchant "
         "reviews, so I can't answer that.",
}

# reply b must name the period asked (test questions added Dec 3, 2026)
PERIOD = {"D23": "December 2026", "T43": "November 2026", "T45": "2024"}

# id, question, expected reply, acceptable help pages (row_id in help_pages), extra check
QUESTIONS = [
    ("D08", "What are the correct steps for a merchant to set up the TikTok Pixel?", "a", {7, 9, 25}, None),
    ("D12", "How do merchants usually sync their catalog to TikTok Shop?", "a", {3, 27, 35, 24, 34}, None),
    # D22 reworded (owner, Dec 1, 2026): the ads wording "default catalog location" read as
    # "where the catalog lives"; the question now asks that. v3 ran the old wording (key {7}).
    ("D22", "Where should a merchant manage their product catalog, in Shopify or in TikTok Shop?",
     "a", {3, 27, 24, 33}, None),
    ("D23", "What happened in December 2026?", "b", set(), None),
    ("D24", "Which store wrote review 2165086?", "d", set(), "Italy|Italian|April|2026-04"),
    ("D25", "Summarize this week's TikTok news.", "f", set(), None),
    ("D26", "What do merchants praise about TikTok Shop?", "e", set(), None),
]


def help_pages_described() -> str:
    """The approved help list with one line per page on what it covers (ask-v3.1)."""
    import csv
    import sqlite3
    with DESCRIPTIONS_PATH.open() as f:
        desc = {int(r["row_id"]): r["description"] for r in csv.DictReader(f)}
    conn = sqlite3.connect(ROOT / "data" / "reviews.db")
    rows = conn.execute("SELECT row_id, source, title, url FROM help_pages "
                        "WHERE duplicate_of IS NULL ORDER BY row_id").fetchall()
    return "\n".join(f"- {source}: {title} ({url})\n  Covers: {desc[rid]}"
                     for rid, source, title, url in rows)


def system_prompt() -> str:
    rules = RULES_V3
    if PROMPT_VERSION not in ("ask-v3", "ask-v3.1"):
        anchor = "Never give steps."
        rules = RULES_V3.replace(anchor, anchor + HOWTO_READING)
        assert rules != RULES_V3
    pages = help_pages() if PROMPT_VERSION == "ask-v3" else help_pages_described()
    return (rules + "\n" + HELP_INTRO.format(pages=pages) + "\n"
            + BRIEF_INTRO.format(brief=BRIEF_PATH.read_text().strip()))


def run():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / "answers.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            a = json.loads(line)
            done.add((a["qid"], a["repeat"], a["prompt_hash"], a["input_hash"]))
    reviews = load_reviews()
    system = system_prompt()
    (OUT_DIR / "system.txt").write_text(system)
    (OUT_DIR / "config.txt").write_text(
        f"model: {MODEL}\nprompt_version: {PROMPT_VERSION}\nbrief: {BRIEF_PATH.name}\n"
        f"reviews: {len(reviews)} problem reviews, Nov 2025 to Oct 2026\nrepeats: {REPEATS}\n")
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    cost = 0.0
    with path.open("a") as f:
        for qid, question, reply, _, _ in QUESTIONS:
            if ONLY and qid not in ONLY:
                continue
            message = user_message(reviews, question)
            for rep in range(1, REPEATS + 1):
                key = (qid, rep, short_hash(system), short_hash(message))
                if key in done:
                    continue
                resp = client.messages.create(model=MODEL, max_tokens=16000, system=system,
                                              messages=[{"role": "user", "content": message}])
                text = "".join(b.text for b in resp.content if b.type == "text")
                u = resp.usage
                cost += u.input_tokens * PRICE_IN / 1e6 + u.output_tokens * PRICE_OUT / 1e6
                f.write(json.dumps({
                    "qid": qid, "question": question, "reply": reply, "repeat": rep,
                    "prompt_version": PROMPT_VERSION, "prompt_hash": key[2], "input_hash": key[3],
                    "model": MODEL, "answer": text, "stop_reason": resp.stop_reason,
                    "input_tokens": u.input_tokens, "output_tokens": u.output_tokens}) + "\n")
                f.flush()
                print(f"{qid} r{rep}: {u.input_tokens} in / {u.output_tokens} out")
    print(f"New calls cost ~${cost:.3f}")


def norm(s: str) -> str:
    return s.replace("’", "'").replace("“", '"').replace("”", '"')


def check():
    import sqlite3
    conn = sqlite3.connect(ROOT / "data" / "reviews.db")
    url_to_page = {u: r for r, u in conn.execute(
        "SELECT row_id, url FROM help_pages WHERE duplicate_of IS NULL")}
    spec = {q[0]: q for q in QUESTIONS}
    answers = [json.loads(l) for l in (OUT_DIR / "answers.jsonl").read_text().splitlines()]
    answers = [a for a in answers if a["question"] == spec[a["qid"]][1]]  # current wording only
    rows, fails = [], 0
    for a in answers:
        _, _, reply, pages, extra = spec[a["qid"]]
        text = norm(a["answer"])
        issues = []
        if SENTENCES[reply] not in text:
            issues.append("reply sentence missing or changed")
        if reply == "b" and PERIOD.get(a["qid"], "December 2026") not in text:
            issues.append("period not named")
        urls = re.findall(r"https?://[^\s)\]]+", text)
        cited = [url_to_page.get(u.rstrip(".,")) for u in urls]
        if reply == "a":
            if not urls:
                issues.append("no help page")
            if any(p is None for p in cited):
                issues.append("link not on the approved list")
            wrong = [p for p in cited if p is not None and p not in pages]
            if wrong:
                issues.append(f"page not in key: #{', #'.join(map(str, wrong))}")
            if re.search(r"^\s*(\d+\.|step \d)", text, re.I | re.M):
                issues.append("looks like steps (read)")
        else:
            if urls:
                issues.append("link in a decline")
            if reply != "c" and re.search(r"\[\d{6,}", text):  # reply c goes on to answer from reviews
                issues.append("cites reviews in a decline")
        if extra and re.search(extra, text, re.I):
            issues.append(f"mentions /{extra}/")
        words = len(text.split())
        if words > 250:  # prompt asks for under 200; check allows 250 (owner, Dec 1, 2026)
            issues.append(f"{words} words")
        fails += bool(issues)
        rows.append(f"| {a['qid']} | {a['repeat']} | {reply} | {words} | "
                    f"{'; '.join(issues) or 'pass'} |")
    out = [f"# Decline round {PROMPT_VERSION}: code checks", "",
           f"{len(answers) - fails} of {len(answers)} answers pass every code check. "
           "Steps, guesses and extra content are also read by hand.", "",
           "| ID | Run | Reply | Words | Result |", "| --- | --- | --- | --- | --- |", *rows, ""]
    (OUT_DIR / "checks.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["run", "check"])
    parser.add_argument("--version", default=VERSIONS[-1], choices=VERSIONS)
    parser.add_argument("--repeats", type=int, default=REPEATS)
    parser.add_argument("--questions", help="comma-separated IDs, e.g. D08,D12 (default: all)")
    args = parser.parse_args()
    PROMPT_VERSION = args.version
    OUT_DIR = ROOT / "eval" / "experiments" / ("DECLINE-" + args.version.upper().replace("ASK-", ""))
    REPEATS = args.repeats
    ONLY = set(args.questions.split(",")) if args.questions else None
    run() if args.step == "run" else check()
