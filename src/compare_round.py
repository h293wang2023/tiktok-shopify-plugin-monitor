"""Ask AI compare round: change-over-time questions with count tool v4 (prompt ask-v5).

Purpose (owner, Dec 1, 2026): the tool computes each month's count and the trend verdict by
the owner's rule; the model quotes them and says what merchants reported. Dev questions D10,
D11, D17, D18 (owner kept D10, "new problems", knowing its key is the least certain).

Keys: counts and verdicts by code (count tool). Content points for D17 (what merchants reported
in September and October) and D10 (problems in Aug-Oct 2026 that no earlier review describes)
drafted by Opus 5.5 (prompt keydraft-compare-v1), reviewed by the owner in
eval/compare_key_review_dev.xlsx.

Usage:
  python src/compare_round.py keys     # Opus drafts content points
  python src/compare_round.py sheet    # owner review sheet
  python src/compare_round.py freeze   # after the owner's review
  python src/compare_round.py run      # 4 runs per question
  python src/compare_round.py check
"""

import argparse
import json
import re
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
import brief_ab  # noqa: E402
import count_round  # noqa: E402
from count_tool import AREAS, TOOL, count_reviews  # noqa: E402
from why_round import BRIEF_PATH, KEY_MODEL, KEY_PRICE, load_reviews  # noqa: E402

ROOT = Path(__file__).parent.parent
# ask-v5.1 (owner, Dec 1, 2026, after COMPARE-1): trend verdicts only for the months the question
# asks about (D10 reported a 12-month "rise"); no definitions in the answer text, since the page
# shows them on hover (owner chose option A); count tool v5 (no 100% share when unfiltered).
# ask-v5.2 (owner, Dec 1, 2026, after COMPARE-2 D11 wrote 'The tool's verdict is "too few to
# conclude"'): rule 7 no longer says "the tool's verdict"; answers never mention the tool or how
# numbers were counted; count tool v6 gives the trend in plain words.
OUT_DIR = ROOT / "eval" / "experiments" / "COMPARE-3"
SHEET = ROOT / "eval" / "compare_key_review_dev.xlsx"
PROMPT_VERSION = "ask-v5.2"
KEY_PROMPT_VERSION = "keydraft-compare-v1"
REPEATS = 4

TREND_RULE = (
    "7. For a question about change over time, call count_reviews grouped by month (or "
    "category_by_month / area_by_month), list every month's count, and give the trend the result "
    "states: say rising or falling only when it says so; otherwise say the monthly counts are too "
    "small to tell whether it is rising or falling. Report a high or low month in between as a count, not "
    "as a trend. Then say briefly what merchants reported in those months, citing reviews from the "
    "IDs the tool returned for those months. Never explain why the numbers changed. Give a trend "
    "only for the months the question asks about: if you look at other months (for example to "
    "check whether a problem appeared before), use them only for that and never report a rise or "
    "fall for them. Write as the dashboard's assistant reporting the numbers: never mention the "
    "tool, a verdict, or how the numbers were counted or grouped (no \"the tool gives\", "
    "\"verdict\", \"breakdown\"), and never quote the tool's wording in quotation marks.")

DEFINITIONS = (" The first time an answer uses either total, define it once in parentheses, word for "
               f"word: ({count_round.DEF_ALL}) and ({count_round.DEF_PROBLEM}).")
NO_DEFINITIONS = (' Write the totals exactly as "all reviews" and "reviews reporting a problem"; the '
                  "page explains both terms, so don't define them.")

# id, question, expected tool conditions, verdict words that must appear, numbers that must appear
QUESTIONS = [
    ("D17", "How did general app problems change between September and October 2026?",
     {"from_month": "2026-09", "to_month": "2026-10", "area": "General App Issue", "group_by": "month|area_by_month"},
     ["fell|fall|decreas|dropped|down"], ["7", "2"]),
    ("D18", "How has the number of reviews reporting problems changed over the last 6 months?",
     {"from_month": "2026-05", "to_month": "2026-10", "group_by": "month"},
     ["fell|fall|decreas|dropped|down"], ["16", "20", "13", "12", "7"]),
    ("D11", "In the last three months, which problems are increasing?",
     {"from_month": "2026-08", "to_month": "2026-10", "group_by": "category_by_month"},
     ["too few|too small|not enough|no .*(meets|clear)|none"], []),
    ("D10", "In the last three months, which problems appeared that hadn't appeared before?",
     {"to_month": "2026-10"}, [], []),
]

KEY_PROMPT = """You are drafting the answer key for one test question of an assistant that answers a product manager's questions from merchant reviews of the TikTok app on the Shopify App Store. The assistant reports what merchants said and never explains why numbers changed. The key is used to score answers, so it must be exact and come only from the reviews given. Background on the product follows; use it only to read the reviews correctly, never as a source of points.

<background>
{brief}
</background>

{task}

Return JSON only, shaped {{"points": [{{"point": "...", "review_ids": [123]}}], "unclear": [{{"note": "...", "review_ids": [123]}}], "not_relevant": [123]}}. "unclear": cases where a review doesn't show which system or step failed, so an answer must not pick one; empty list if none. Never state why something happens unless the merchant says so, and then as the merchant's view; every ID must be one of the reviews given."""

TASKS = {
    "D17": ("Question: How did general app problems change between September and October 2026? "
            "The reviews below are every review reporting a general app problem in those two months, "
            "with their month. List 3 to 5 \"points\": what merchants reported, naming the month for each "
            "point. \"not_relevant\" stays empty."),
    "D10": ("Question: In the last three months, which problems appeared that hadn't appeared before? "
            "The reviews below are every review reporting a problem from November 2025 to October 2026, "
            "each with its month. The last three months are August to October 2026. List as \"points\" "
            "the specific problems described in August to October 2026 that no review from November 2025 "
            "to July 2026 describes (each point cites only the recent reviews; up to 5 points; an empty "
            "list if there are none). Be strict: a problem counts as new only if no earlier review "
            "describes the same specific problem. \"not_relevant\": IDs of recent reviews whose problem "
            "already appeared earlier."),
}


def key_reviews(qid, all_reviews):
    if qid == "D17":
        return sorted(r for r, v in all_reviews.items() if v[0] in ("2026-09", "2026-10")
                      and any(AREAS[c[0]] == "General App Issue" for c in v[4]))
    return sorted(all_reviews)


def keys():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_reviews = load_reviews()
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    drafts, cost = {}, 0.0
    for qid, task in TASKS.items():
        ids = key_reviews(qid, all_reviews)
        system = KEY_PROMPT.format(brief=BRIEF_PATH.read_text().strip(), task=task)
        lines = ["<reviews>"] + [
            f'<review id="{r}" month="{all_reviews[r][0]}">{all_reviews[r][3]}</review>' for r in ids]
        resp = client.messages.create(model=KEY_MODEL, max_tokens=16000, system=system,
                                      messages=[{"role": "user", "content": "\n".join(lines + ["</reviews>"])}])
        text = "".join(b.text for b in resp.content if b.type == "text")
        (OUT_DIR / f"keydraft_raw_{qid}.txt").write_text(text)
        data = json.loads(text[text.index("{"): text.rindex("}") + 1])
        cost += (resp.usage.input_tokens * KEY_PRICE[0] + resp.usage.output_tokens * KEY_PRICE[1]) / 1e6
        bad = [i for it in data["points"] + data["unclear"] for i in it["review_ids"] if i not in ids]
        drafts[qid] = {"question": next(q[1] for q in QUESTIONS if q[0] == qid), "relevant_ids": ids,
                       "draft": data, "ids_not_in_set": bad, "model": KEY_MODEL,
                       "prompt_version": KEY_PROMPT_VERSION}
        print(f"{qid}: {len(ids)} reviews, {len(data['points'])} points, bad IDs {bad}")
    (OUT_DIR / "keys_draft.json").write_text(json.dumps(drafts, indent=2))
    print(f"Cost ~${cost:.2f}")


def sheet():
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    drafts = json.loads((OUT_DIR / "keys_draft.json").read_text())
    allr = load_reviews()

    def texts(ids):
        return "\n\n".join(f"{i} ({allr[i][0]}): {allr[i][3]}" for i in ids)

    wb = Workbook()
    how = wb.active
    how.title = "How to use"
    for line in [
        "Content keys for 2 dev change-over-time questions, drafted by Opus 5.5. Counts and the rise / fall verdict come from the database, not from this sheet.",
        "D17: what merchants reported about general app problems in September and October 2026.",
        "D10: problems in August-October 2026 that no earlier review (November 2025-July 2026) describes. Opus was asked to be strict; check each point is really new.",
        "Decision: Keep, Edit (write your version), Drop. Missing points go in the gray rows.",
    ]:
        how.append([line])
    how.column_dimensions["A"].width = 150
    ws = wb.create_sheet("Key")
    ws.append(["Q", "Question", "Kind", "Draft", "Review IDs", "Review text", "Decision", "Your version", "Notes"])
    for c in ws[1]:
        c.font = Font(bold=True)
    band = PatternFill("solid", fgColor="F0EFEC")
    for qid, d in drafts.items():
        for p in d["draft"]["points"]:
            ws.append([qid, d["question"], "Must mention", p["point"], ", ".join(map(str, p["review_ids"])),
                       texts(p["review_ids"]), "", "", ""])
        for u in d["draft"]["unclear"]:
            ws.append([qid, d["question"], "Unclear case", u["note"], ", ".join(map(str, u["review_ids"])),
                       texts(u["review_ids"]), "", "", ""])
        if d["draft"]["not_relevant"] and qid == "D10":
            ws.append([qid, d["question"], "Appeared before",
                       f"{len(d['draft']['not_relevant'])} recent reviews describe problems already seen earlier",
                       ", ".join(map(str, d["draft"]["not_relevant"])), texts(d["draft"]["not_relevant"]), "", "", ""])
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
    wb.save(SHEET)
    print(f"Wrote {SHEET}")


def freeze(review_note: str):
    drafts = json.loads((OUT_DIR / "keys_draft.json").read_text())
    for d in drafts.values():
        d["review"] = review_note
    (OUT_DIR / "keys.json").write_text(json.dumps(drafts, indent=2))
    print(f"Wrote {OUT_DIR / 'keys.json'}")


def system_prompt() -> str:
    base = count_round.system_prompt()
    assert DEFINITIONS in base
    base = base.replace(DEFINITIONS, NO_DEFINITIONS)
    anchor = "\n\nOfficial help pages"
    i = base.index(anchor) if anchor in base else base.index("\nOfficial help pages")
    return base[:i] + "\n" + TREND_RULE + base[i:]


def run():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    system = system_prompt()
    (OUT_DIR / "system.txt").write_text(system)
    (OUT_DIR / "tool.json").write_text(json.dumps(TOOL, indent=2))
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
    tool_hash = brief_ab.short_hash(json.dumps(TOOL, sort_keys=True))
    with path.open("a") as f:
        for qid, question, *_ in QUESTIONS:
            message = brief_ab.user_message(reviews, question)
            for rep in range(1, REPEATS + 1):
                key = (qid, rep, brief_ab.short_hash(system + tool_hash), brief_ab.short_hash(message))
                if key in done:
                    continue
                messages = [{"role": "user", "content": message}]
                calls, tin, tout = [], 0, 0
                for _ in range(count_round.MAX_TURNS):
                    resp = client.messages.create(model=brief_ab.MODEL, max_tokens=16000,
                                                  system=system, tools=[TOOL], messages=messages)
                    tin += resp.usage.input_tokens
                    tout += resp.usage.output_tokens
                    if resp.stop_reason != "tool_use":
                        break
                    messages.append({"role": "assistant", "content": resp.content})
                    results = []
                    for b in resp.content:
                        if b.type == "tool_use":
                            out = count_reviews(**b.input)
                            calls.append({"input": b.input, "output": out})
                            results.append({"type": "tool_result", "tool_use_id": b.id,
                                            "content": json.dumps(out)})
                    messages.append({"role": "user", "content": results})
                text = "".join(b.text for b in resp.content if b.type == "text")
                cost += (tin * brief_ab.PRICE_IN + tout * brief_ab.PRICE_OUT) / 1e6
                f.write(json.dumps({
                    "qid": qid, "question": question, "repeat": rep, "prompt_version": PROMPT_VERSION,
                    "prompt_hash": key[2], "input_hash": key[3], "model": brief_ab.MODEL,
                    "answer": text, "tool_calls": calls, "stop_reason": resp.stop_reason,
                    "input_tokens": tin, "output_tokens": tout}) + "\n")
                f.flush()
                print(f"{qid} r{rep}: {len(calls)} tool calls, {tin} in / {tout} out, {resp.stop_reason}")
    print(f"New calls cost ~${cost:.3f}")


def check():
    spec = {q[0]: q for q in QUESTIONS}
    answers = [json.loads(l) for l in (OUT_DIR / "answers.jsonl").read_text().splitlines()]
    rows, fails = [], 0
    for a in answers:
        _, _, want, verdict_words, nums = spec[a["qid"]]
        text = a["answer"]
        issues = []
        if not a["answer"].strip():  # Dec 2, 2026: DEV-GEMINI-1 D16 r2 hit the tool-turn limit with no text
            issues.append("empty answer")
        if not a["tool_calls"]:
            issues.append("no tool call")
        elif not any(all(c["input"].get(k) == v or (isinstance(v, str) and "|" in v
                             and c["input"].get(k) in v.split("|")) for k, v in want.items())
                     for c in a["tool_calls"]):
            issues.append("conditions differ: " + "; ".join(json.dumps(c["input"]) for c in a["tool_calls"]))
        for w in verdict_words:
            if not re.search(w, text, re.I):
                issues.append(f"verdict missing /{w}/")
        if re.search(r"\b(ris(e|ing)|increas)", text, re.I) and a["qid"] in ("D11",):
            issues.append("mentions rising/increasing (read: allowed only as 'none is rising')")
        miss = [n for n in nums if not re.search(rf"\b{n}\b", text)]
        if miss:
            issues.append(f"missing counts {miss}")
        counted = set()
        for c in a["tool_calls"]:
            o = c["output"]
            counted |= set(o.get("counted_review_ids", []))
            for blk in [o.get("by_month", {})] + list(o.get("groups", {}).values()):
                for v in blk.get("review_ids_by_month", {}).values():
                    counted |= set(v)
                counted |= set(blk.get("review_ids", []))
        cited = {int(x) for x in re.findall(r"\b(\d{7})\b", text)}
        if cited - counted:
            issues.append(f"cites reviews the tool didn't return: {sorted(cited - counted)}")
        if a["qid"] == "D10" and re.search(r"\b(ris(e|es|ing)|increas\w*|fell|fall(ing)?|declin\w*)\b", text, re.I):
            issues.append("trend word in a 'new problems' answer (read)")
        jargon = re.findall(r"\b(tool|verdict|breakdown|category_by_month|area_by_month|count_reviews|"
                            r"group_by|too few to conclude)\b", text, re.I)
        if jargon:
            issues.append(f"internal wording: {sorted(set(j.lower() for j in jargon))}")
        if "100.0%" in text:
            issues.append("100.0% share")
        if "as this dashboard defines" in text or "including star ratings without text" in text:
            issues.append("definition written in the text")
        if re.search(r"\b[SMAG][1-8]\b", text):
            issues.append("internal category code")
        if re.search(r"problem reviews", text, re.I):
            issues.append('says "problem reviews"')
        if re.search(r"\b(because|due to|caused by|as a result of)\b", text, re.I):
            issues.append("cause word (read)")
        words = len(text.split())
        if words > 250:
            issues.append(f"{words} words")
        fails += bool(issues)
        rows.append(f"| {a['qid']} | {a['repeat']} | {len(a['tool_calls'])} | {words} | "
                    f"{'; '.join(issues) or 'pass'} |")
    out = [f"# Compare round {PROMPT_VERSION}: code checks", "",
           f"{len(answers) - fails} of {len(answers)} answers pass every code check. Content points are read by hand.", "",
           "| Q | Run | Tool calls | Words | Result |", "| --- | --- | --- | --- | --- |", *rows, ""]
    (OUT_DIR / "checks.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["keys", "sheet", "freeze", "run", "check"])
    parser.add_argument("--note", default="")
    args = parser.parse_args()
    if args.step == "freeze":
        freeze(args.note)
    else:
        {"keys": keys, "sheet": sheet, "run": run, "check": check}[args.step]()
