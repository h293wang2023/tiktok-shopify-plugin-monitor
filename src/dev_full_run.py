"""Ask AI: every dev question on one prompt (plan step 3.2, Dec 2, 2026).

Until now each question type was tuned in its own round, on the prompt version current at the
time (declines ask-v3.2, why ask-v3.2, counts ask-v5.2, compares ask-v5.2, ask about reviews
ask-v5.3). Before the AI judge scores answers, all 33 dev questions are answered by the same
whole prompt (ask-v5.3, `ask_round.system_prompt()`), with the count tool, 4 runs each.

Answers are stored per question type in eval/experiments/DEV-FULL-1/<type>/answers.jsonl so
each round's own code checks run unchanged (their OUT_DIR is pointed at the subfolder).

What leaves this computer: review IDs, English review text, month, stars, country. No store names.

Usage:
  python src/dev_full_run.py run
  python src/dev_full_run.py check
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
import ask_round  # noqa: E402
import brief_ab  # noqa: E402
import compare_round  # noqa: E402
import count_round  # noqa: E402
import decline_round  # noqa: E402
import why_round  # noqa: E402
from count_tool import TOOL, count_reviews  # noqa: E402

ROOT = Path(__file__).parent.parent
OUT_DIR = ROOT / "eval" / "experiments" / "DEV-FULL-1"
PROMPT_VERSION = ask_round.PROMPT_VERSION
REPEATS = 4
MAX_TURNS = 6

TYPES = {  # folder: (module, [(qid, question)])
    "declines": (decline_round, [(q[0], q[1]) for q in decline_round.QUESTIONS]),
    "why": (why_round, [(q[0], q[1]) for q in why_round.QUESTIONS]),
    "counts": (count_round, [(q[0], q[1]) for q in count_round.QUESTIONS]),
    "compares": (compare_round, [(q[0], q[1]) for q in compare_round.QUESTIONS]),
    "ask": (ask_round, [(q[0], q[1]) for q in ask_round.QUESTIONS] + [ask_round.D27]),
}


def run():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    system = ask_round.system_prompt()
    (OUT_DIR / "system.txt").write_text(system)
    (OUT_DIR / "tool.json").write_text(json.dumps(TOOL, indent=2))
    reviews = brief_ab.load_reviews()
    test = json.loads(ask_round.D27_REVIEW.read_text())["review"]
    with_test = reviews + [(test["id"], test["month"], test["stars"], test["country"], test["text"])]
    tool_hash = brief_ab.short_hash(json.dumps(TOOL, sort_keys=True))
    prompt_hash = brief_ab.short_hash(system + tool_hash)
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    cost = 0.0
    for folder, (_, questions) in TYPES.items():
        sub = OUT_DIR / folder
        sub.mkdir(exist_ok=True)
        path = sub / "answers.jsonl"
        done = set()
        if path.exists():
            for line in path.read_text().splitlines():
                a = json.loads(line)
                done.add((a["qid"], a["repeat"], a["prompt_hash"], a["input_hash"]))
        with path.open("a") as f:
            for qid, question in questions:
                message = brief_ab.user_message(with_test if qid == "D27" else reviews, question)
                for rep in range(1, REPEATS + 1):
                    key = (qid, rep, prompt_hash, brief_ab.short_hash(message))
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
                        "qid": qid, "question": question, "repeat": rep, "type": folder,
                        "prompt_version": PROMPT_VERSION, "prompt_hash": key[2], "input_hash": key[3],
                        "model": brief_ab.MODEL, "answer": text, "tool_calls": calls,
                        "stop_reason": resp.stop_reason, "input_tokens": tin,
                        "output_tokens": tout}) + "\n")
                    f.flush()
                    print(f"{folder} {qid} r{rep}: {len(calls)} tool calls, {tin} in / {tout} out, "
                          f"{resp.stop_reason}")
    print(f"New calls cost ~${cost:.3f}")


def check():
    # why_round's check reads its keys from OUT_DIR; copy them next to the answers
    shutil.copy(why_round.OUT_DIR / "keys.json", OUT_DIR / "why" / "keys.json")
    for folder, (module, _) in TYPES.items():
        module.OUT_DIR = OUT_DIR / folder
        print(f"\n===== {folder}")
        module.check()
    out = ["# DEV-FULL-1 answers (" + PROMPT_VERSION + ")", ""]
    for folder in TYPES:
        last = None
        for line in (OUT_DIR / folder / "answers.jsonl").read_text().splitlines():
            a = json.loads(line)
            if a["qid"] != last:
                out += [f"## {a['qid']} ({folder}): {a['question']}", ""]
                last = a["qid"]
            out += [f"### Run {a['repeat']}", "", a["answer"].strip(), ""]
    (OUT_DIR / "answers.md").write_text("\n".join(out))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["run", "check"])
    args = p.parse_args()
    {"run": run, "check": check}[args.step]()
