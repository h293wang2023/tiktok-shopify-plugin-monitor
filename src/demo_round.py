"""Ask AI demo answers (plan 4.2; Dec 3, 2026).

Owner picked 6 demo questions (Dec 3, 2026): D36 reworded as the opening question, D34, D14, T29,
T35, D05. Each gets 5 pre-generated answers; the page shows one at random per click.

D36 (owner): asked as "Hi! What can you help me with?"; its reply is generated (5 answers, not one
fixed text) in a livelier voice. So the demo prompt `ask-v5.6-demo` is ask-v5.5 with reply g turned
from fixed wording into a list of facts plus a style brief, and the suggested questions it ends with
are the demo questions, quoted exactly so a visitor can click them.

What leaves this computer: review IDs, English review text, month, stars, country. No store names.

Usage:
  python src/demo_round.py intro      # 5 answers to the opening question
"""

import argparse
import json
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
import ask_round  # noqa: E402
import brief_ab  # noqa: E402
from count_tool import TOOL, count_reviews  # noqa: E402

ROOT = Path(__file__).parent.parent
OUT_DIR = ROOT / "eval" / "experiments" / "DEMO-1"
PROMPT_VERSION = "ask-v5.6-demo-b"
REPEATS = 5
MAX_TURNS = 6

INTRO = ("D36", "Hi! What can you help me with?")
DEMO_QUESTIONS = [  # the order they appear under "Try asking", after the opening question
    ("D34", "Which problem was reported most often in the last 6 months?"),
    ("D14", "What did merchants complain about in 1- and 2-star reviews from August to October 2026?"),
    ("T29", "Which months had the most complaints, and which the fewest?"),
    ("T35", "Why do merchants have trouble connecting their TikTok account?"),
    ("D05", "What problems do advertisers report?"),
]

REPLY_G_DEMO = (
    "\n   g. This dashboard or this assistant (how to use it, what it can do, what data it covers): "
    "introduce yourself in a warm, lively voice, like a helpful colleague greeting someone on their "
    "first visit. Word it freshly each time, in your own words, rather than reusing the phrasing "
    "below. Keep it under 160 words. Use only these facts and add none:\n"
    "      - You are the AI assistant for this review dashboard.\n"
    "      - The dashboard tracks what merchants report in public reviews of the TikTok app on the "
    "Shopify App Store, from November 2025 to October 2026.\n"
    "      - It has four pages; name all four, one short bullet each with the page name in bold: "
    "Overview (one month at a time: ratings, a summary of the problems merchants reported, and the "
    "reviews behind each one); Trends (ratings, negative reviews and reviews reporting a problem, "
    "month by month); How it works (how reviews are collected, sorted into categories and "
    "summarized); Ask AI, this page, where you are.\n"
    "      - What Ask AI adds over the other pages: Overview and Trends show set views, while here "
    "you ask your own question, about any topic, month or range of months, country or star rating, "
    "or a mix of them. You describe what merchants report, count reviews and compare months, and "
    "every answer shows the reviews it comes from. Give this the most space.\n"
    "      - You can't give setup steps, explain why problems happen, identify stores, or use data "
    "beyond these reviews.\n"
    "      End by suggesting one of these questions, quoted exactly as written:\n"
    + "".join(f"      \"{q}\"\n" for _, q in DEMO_QUESTIONS) +
    "      Style: first person, short sentences, plain words a product manager uses. Lively means warm "
    "and energetic, not jokey: no emoji, no slang, at most one exclamation mark, no marketing words "
    "(\"powerful\", \"instantly\", \"seamless\"). Cite no reviews and call no tool for this reply.")


def system_prompt() -> str:
    base = ask_round.system_prompt_v55()
    assert base.count(ask_round.REPLY_G) == 1
    return base.replace(ask_round.REPLY_G, REPLY_G_DEMO)


def ask(client, system, message):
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
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(out)})
        messages.append({"role": "user", "content": results})
    text = "".join(b.text for b in resp.content if b.type == "text")
    cost = (tin * brief_ab.PRICE_IN + tout * brief_ab.PRICE_OUT) / 1e6
    return text, calls, cost


def intro():
    out = OUT_DIR / ("intro-" + (PROMPT_VERSION.rsplit("-", 1)[1] if PROMPT_VERSION.count("-") > 2 else "a"))
    out.mkdir(parents=True, exist_ok=True)
    system = system_prompt()
    (out / "system.txt").write_text(system)
    reviews = brief_ab.load_reviews()
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    qid, question = INTRO
    message = brief_ab.user_message(reviews, question)
    total, rows = 0.0, []
    for rep in range(1, REPEATS + 1):
        text, calls, cost = ask(client, system, message)
        total += cost
        rows.append({"qid": qid, "question": question, "repeat": rep, "prompt_version": PROMPT_VERSION,
                     "model": brief_ab.MODEL, "answer": text, "tool_calls": calls})
        print(f"{qid} r{rep}: {len(text.split())} words, {len(calls)} tool calls")
    (out / "answers.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    md = [f"# DEMO-1 opening question ({PROMPT_VERSION})", "", f"Question: {question}", ""]
    for r in rows:
        md += [f"## Run {r['repeat']} ({len(r['answer'].split())} words)", "", r["answer"].strip(), ""]
    (out / "answers.md").write_text("\n".join(md))
    print(f"cost ~${total:.3f}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["intro"])
    {"intro": intro}[p.parse_args().step]()
