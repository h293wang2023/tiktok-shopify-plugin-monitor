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
  # DEV-FAITH-1 (Dec 2, 2026): ask-v5.5 on the open-answer types only, 2 runs
  python src/dev_full_run.py run --out DEV-FAITH-1 --prompt ask-v5.5 --repeats 2 --types why counts compares ask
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
import meta_round  # noqa: E402
import why_round  # noqa: E402
from count_tool import TOOL, count_reviews  # noqa: E402

ROOT = Path(__file__).parent.parent
OUT_DIR = ROOT / "eval" / "experiments" / "DEV-FULL-1"
PROMPT_VERSION = "ask-v5.3"  # what DEV-FULL-1 ran
ONLY_TYPES = ["declines", "why", "counts", "compares", "ask"]  # DEV-FULL-1 had no meta questions
REPEATS = 4
MAX_TURNS = 6

TYPES = {  # folder: (module, [(qid, question)])
    "declines": (decline_round, [(q[0], q[1]) for q in decline_round.QUESTIONS]),
    "why": (why_round, [(q[0], q[1]) for q in why_round.QUESTIONS]),
    "counts": (count_round, [(q[0], q[1]) for q in count_round.QUESTIONS]),
    "compares": (compare_round, [(q[0], q[1]) for q in compare_round.QUESTIONS]),
    "ask": (ask_round, [(q[0], q[1]) for q in ask_round.QUESTIONS] + [ask_round.D27]),
    "meta": (meta_round, list(meta_round.QUESTIONS)),  # D35, D36 (reply g, ask-v5.4 on)
}


PROMPTS = {"ask-v5.4": ask_round.system_prompt,  # = DEV-FULL-1 (ask-v5.3) plus reply g for D35/D36
           "ask-v5.5": ask_round.system_prompt_v55}


def run():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    system = PROMPTS[PROMPT_VERSION]()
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
        if folder not in ONLY_TYPES:
            continue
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
        if folder not in ONLY_TYPES:
            continue
        module.OUT_DIR = OUT_DIR / folder
        print(f"\n===== {folder}")
        module.check()
    out = [f"# {OUT_DIR.name} answers ({PROMPT_VERSION})", ""]
    for folder in [t for t in TYPES if t in ONLY_TYPES]:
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
    p.add_argument("--out", default="DEV-FULL-1")
    p.add_argument("--prompt", default="ask-v5.4", choices=list(PROMPTS))
    p.add_argument("--repeats", type=int, default=4)
    p.add_argument("--types", nargs="*", default=list(TYPES))
    args = p.parse_args()
    OUT_DIR = ROOT / "eval" / "experiments" / args.out
    PROMPT_VERSION, REPEATS, ONLY_TYPES = args.prompt, args.repeats, args.types
    {"run": run, "check": check}[args.step]()
