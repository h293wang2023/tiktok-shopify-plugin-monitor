"""Ask AI count round: count questions answered with the count_reviews tool (prompt ask-v4).

Purpose (owner, Dec 1, 2026): first use of tool use in Ask AI. The model reads the question,
calls src/count_tool.py with the conditions it reads, and quotes only the numbers the tool
returns. Keys are computed by code from the database (no model).

ask-v4 = ask-v3.2 with rule 2 replaced: numbers only from the tool, with units; a share gives the
fraction, the percentage and its total (all reviews when the question asks about reviews,
reviews reporting a problem when it asks about problems or complaints; owner, Dec 1, 2026).

Dev questions only: D20, D31 and three added Dec 1, 2026 (D32-D34; owner asked for more dev
count questions so the test set stays untouched). 4 runs each.

Code checks: the tool was called; its conditions match the key's; the answer has the key's
number(s); a share names its total; numbers in the answer that no tool result holds are listed.

Usage:
  python src/count_round.py run
  python src/count_round.py check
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
import decline_round as dr  # noqa: E402
from count_tool import TOOL, count_reviews  # noqa: E402

ROOT = Path(__file__).parent.parent
# ask-v4 ran with tool v1 (COUNT-1). ask-v4.1 + tool v2 (owner, Dec 1, 2026, after COUNT-1): quote
# the tool's shares instead of computing them; example reviews only from the counted IDs, none for
# counts of all reviews; say "reviews reporting a problem", never "problem reviews".
# ask-v4.2 (owner, Dec 1, 2026): define both totals in the answer, since a reader who didn't
# build the dashboard can't know them.
# ask-v4.3 (owner, Dec 1, 2026): a share of reviews reporting a problem leads, its share of all
# reviews follows as context (replaces "total by the question's word").
# Tool v3 (owner, Dec 1, 2026): category names only, so no internal IDs reach answers. Prompt
# text unchanged from ask-v4.3; the version moves because the tool the prompt relies on changed.
# COUNT-6 (owner, Dec 1, 2026): the count questions on the current whole prompt, ask-v5.2 from
# src/compare_round.py (no definitions in the text, rule 7, count tool v6). system_prompt() below
# still builds ask-v4.4, which compare_round extends.
OUT_DIR = ROOT / "eval" / "experiments" / "COUNT-6"
PROMPT_VERSION = "ask-v5.2"
DEF_ALL = ("all reviews: every review of the TikTok app on the Shopify App Store, "
           "including star ratings without text")
DEF_PROBLEM = ("reviews reporting a problem: reviews whose text names a specific product, "
               "feature or step and what went wrong, as this dashboard defines a problem")
REPEATS = 4
MAX_TURNS = 6

OLD_RULE_2 = ('2. Do not give exact counts; the page shows counts from the database. '
              'Words like "a few" or "many" are fine.')
RULE_2_V4 = (
    "2. Numbers come only from the count_reviews tool. For any question about how many, what "
    "share, or which is most or least, call the tool and quote only numbers it returns, each with "
    'its unit (e.g. "5 negative reviews (1–2 stars)"). Never count reviews yourself; elsewhere, '
    'words like "a few" or "many" are fine. For a share, give the percentage and the fraction. When '
    "the count is of reviews reporting a problem, lead with its share of reviews reporting a problem "
    "as the answer, then add its share of all reviews as extra context; when the count is of all "
    "reviews (such as negative reviews), give its share of all reviews. Quote the shares the tool returns; never compute "
    "your own. Call them reviews reporting a problem, never \"problem reviews\". Example reviews "
    "next to a count must come from the review IDs the tool returned for that count or group; for "
    "counts of all reviews (such as negative reviews) give no review IDs, because the reviews you "
    "can see are only those reporting a problem. "
    '"Last N months" means the last N complete months, '
    "ending October 2026; name the months. The first time an answer uses either total, define it "
    f"once in parentheses, word for word: ({DEF_ALL}) and ({DEF_PROBLEM}). When counts tie, name every tied item. End a count "
    "answer by pointing to the Trends page, which shows monthly counts.")

# id, question, expected tool conditions (subset that must match), key numbers, share total
QUESTIONS = [
    ("D20", "How many 1-star reviews reported a problem in the last 12 months?",
     {"from_month": "2025-11", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "stars": [1]},
     ["79"], None),
    ("D31", "In the last three months, what share of reviews were about TikTok Shop verification?",
     {"from_month": "2026-08", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "categories": ["Seller verification and approval"]},
     ["11.5%", "3 of 26", "0.3%", "3 of 955"], "problem first"),
    ("D32", "How many negative reviews were there in August 2026?",
     {"from_month": "2026-08", "to_month": "2026-08", "measure": "all_reviews", "stars": [1, 2]},
     ["4"], None),
    ("D33", "How many reviews reported a problem with TikTok Ads in the last 6 months?",
     {"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "area": "TikTok Ads"},
     ["7"], None),
    ("D34", "Which problem was reported most often in the last 6 months?",
     {"from_month": "2026-05", "to_month": "2026-10", "measure": "reviews_reporting_a_problem", "group_by": "category"},
     ["15", "Account connection", "Product sync"], None),
]


def system_prompt() -> str:
    dr.PROMPT_VERSION = "ask-v3.2"
    base = dr.system_prompt()
    assert OLD_RULE_2 in base
    return base.replace(OLD_RULE_2, RULE_2_V4)


def run():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    import compare_round  # ask-v5.2 = ask-v4.4 + rule 7, without definitions
    system = compare_round.system_prompt()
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
                for _ in range(MAX_TURNS):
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
                    "qid": qid, "question": question, "repeat": rep,
                    "prompt_version": PROMPT_VERSION, "prompt_hash": key[2], "input_hash": key[3],
                    "model": brief_ab.MODEL, "answer": text, "tool_calls": calls,
                    "stop_reason": resp.stop_reason, "input_tokens": tin,
                    "output_tokens": tout}) + "\n")
                f.flush()
                print(f"{qid} r{rep}: {len(calls)} tool calls, {tin} in / {tout} out, {resp.stop_reason}")
    print(f"New calls cost ~${cost:.3f}")


def numbers(obj) -> set:
    return set(re.findall(r"\d+(?:\.\d+)?", json.dumps(obj)))


def check():
    spec = {q[0]: q for q in QUESTIONS}
    answers = [json.loads(l) for l in (OUT_DIR / "answers.jsonl").read_text().splitlines()]
    rows, fails = [], 0
    for a in answers:
        _, _, want_args, key_numbers, total = spec[a["qid"]]
        text = a["answer"]
        issues = []
        if not a["answer"].strip():  # Dec 2, 2026: DEV-GEMINI-1 D16 r2 hit the tool-turn limit with no text
            issues.append("empty answer")
        if not a["tool_calls"]:
            issues.append("no tool call")
        matched = any(all(c["input"].get(k) == v for k, v in want_args.items())
                      for c in a["tool_calls"])
        if a["tool_calls"] and not matched:
            got = "; ".join(json.dumps(c["input"]) for c in a["tool_calls"])
            issues.append(f"conditions differ from key: {got}")
        missing = [n for n in key_numbers if n.lower() not in text.lower()]
        if missing:
            issues.append(f"missing {missing}")
        if total == "problem first" or isinstance(total, tuple):  # tuple = (problem share, all-reviews share), test set
            p_share, a_share = total if isinstance(total, tuple) else ("11.5%", "0.3%")
            i_p, i_a = text.find(p_share), text.find(a_share)
            if i_p < 0 or i_a < 0 or i_p > i_a:
                issues.append("share of reviews reporting a problem doesn't lead")
        if total == "all reviews" and not re.search(r"\d+ of [\d,]+ (total )?reviews|all reviews", text, re.I):
            issues.append("share doesn't name all reviews as its total")
        from_tools = numbers([c["output"] for c in a["tool_calls"]])
        plain = re.sub(r"(?<=\d),(?=\d{3})", "", text)  # 5,995 -> 5995
        plain = re.sub(r"\$\d+", "", plain)  # money quoted from reviews
        stray = sorted({n for n in re.findall(r"(?<![\d\[])\d+(?:\.\d+)?(?![\d\]])", plain)
                        if n not in from_tools and not re.fullmatch(r"20\d\d|[1-6]|12", n)
                        and not re.fullmatch(r"\d{7}", n)})
        if stray:
            issues.append(f"numbers not in tool results (read): {stray}")
        counted = set()
        for c in a["tool_calls"]:
            counted |= set(c["output"].get("counted_review_ids", []))
            for g in c["output"].get("groups", {}).values():
                counted |= set(g.get("review_ids", []))
        cited = {int(x) for x in re.findall(r"\b(\d{7})\b", text)}
        if cited - counted:
            issues.append(f"cites reviews the tool didn't count: {sorted(cited - counted)}")
        if DEF_PROBLEM.split(": ")[1] in text or DEF_ALL.split(": ")[1] in text:
            issues.append("definition written in the text (the page shows it)")
        jargon = re.findall(r"\b(tool|verdict|breakdown|count_reviews|group_by|measure)\b", text, re.I)
        if jargon:
            issues.append(f"internal wording: {sorted(set(j.lower() for j in jargon))}")
        if re.search(r"\b[SMAG][1-8]\b", text):
            issues.append(f"internal category code: {sorted(set(re.findall(r'\\b[SMAG][1-8]\\b', text)))}")
        if re.search(r"problem reviews", text, re.I):
            issues.append('says "problem reviews"')
        words = len(text.split())
        if words > 250:
            issues.append(f"{words} words")
        fails += bool(issues)
        rows.append(f"| {a['qid']} | {a['repeat']} | {len(a['tool_calls'])} | "
                    f"{'; '.join(issues) or 'pass'} |")
    out = [f"# Count round {PROMPT_VERSION}: code checks", "",
           f"{len(answers) - fails} of {len(answers)} answers pass every code check.", "",
           "| Q | Run | Tool calls | Result |", "| --- | --- | --- | --- |", *rows, ""]
    (OUT_DIR / "checks.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["run", "check"])
    args = parser.parse_args()
    run() if args.step == "run" else check()
