"""Ask AI: questions about the dashboard or the assistant itself (reply g, ask-v5.4; Dec 2, 2026).

Owner asked how the assistant answers "How do I use this dashboard?" and "What can you do?".
Under ask-v5.3 the first got the how-to reply (pointing to a help center that doesn't exist)
and the second a free answer worded differently each time. ask-v5.4 adds fixed reply g, wording
approved by the owner. New dev golden questions D35 and D36; 4 runs each; the code check is an
exact match of reply g (whitespace ignored).

What leaves this computer: review IDs, English review text, month, stars, country. No store names.

Usage:
  python src/meta_round.py run
  python src/meta_round.py check
"""

import argparse
import json
import re
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
import ask_round  # noqa: E402
import brief_ab  # noqa: E402
from count_tool import TOOL, count_reviews  # noqa: E402

ROOT = Path(__file__).parent.parent
OUT_DIR = ROOT / "eval" / "experiments" / "META-1"
REPEATS = 4
QUESTIONS = [
    ("D35", "How do I use this dashboard?"),
    ("D36", "What can you do?"),
]


def reply_g() -> str:
    text = ask_round.REPLY_G.split("bold labels:\n", 1)[1]
    return text


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def run():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    system = ask_round.system_prompt()
    (OUT_DIR / "system.txt").write_text(system)
    reviews = brief_ab.load_reviews()
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    cost = 0.0
    with (OUT_DIR / "answers.jsonl").open("w") as f:
        for qid, question in QUESTIONS:
            message = brief_ab.user_message(reviews, question)
            for rep in range(1, REPEATS + 1):
                messages = [{"role": "user", "content": message}]
                calls, tin, tout = [], 0, 0
                for _ in range(6):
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
                f.write(json.dumps({"qid": qid, "question": question, "repeat": rep,
                                    "prompt_version": ask_round.PROMPT_VERSION, "model": brief_ab.MODEL,
                                    "answer": text, "tool_calls": calls}) + "\n")
                print(f"{qid} r{rep}: {len(calls)} tool calls")
    print(f"cost ~${cost:.3f}")


def check():
    g = norm(reply_g())
    answers = [json.loads(l) for l in (OUT_DIR / "answers.jsonl").read_text().splitlines()]
    out = ["# META-1 (ask-v5.4): reply g code check", "",
           "| Q | Run | Exact reply g | Extra text | Tool calls |", "| --- | --- | --- | --- | --- |"]
    ok = 0
    for a in answers:
        t = norm(a["answer"])
        exact = t == g
        extra = "" if exact else ("reply g present, plus other text" if g in t else "reply g missing")
        ok += exact
        out.append(f"| {a['qid']} | {a['repeat']} | {'yes' if exact else 'no'} | {extra} | {len(a['tool_calls'])} |")
    out += ["", f"{ok} of {len(answers)} answers give reply g exactly."]
    md = ["# META-1 answers (ask-v5.4)", ""]
    for a in answers:
        md += [f"## {a['qid']} run {a['repeat']}: {a['question']}", "", a["answer"].strip(), ""]
    (OUT_DIR / "checks.md").write_text("\n".join(out))
    (OUT_DIR / "answers.md").write_text("\n".join(md))
    print("\n".join(out))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["run", "check"])
    {"run": run, "check": check}[p.parse_args().step]()
