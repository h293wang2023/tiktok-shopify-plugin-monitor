"""Ask AI: the open-answer dev questions answered by Gemini instead of Haiku (Dec 2, 2026).

Owner's choice: test whether a stronger model fixes the remaining Faithful errors, using the
owner's own Gemini API key (free tier) rather than Sonnet. One change only: the model. Same prompt
(ask-v5.5, `ask_round.system_prompt_v55()`), same reviews and user message, same count tool (its
schema passed as a Gemini function declaration), same questions and 2 runs as DEV-FAITH-1. Model
defaults kept (thinking on, as Haiku's default). Answers are saved in DEV-FULL-1's layout so each
round's code checks and the Opus judge run unchanged.

Key: GEMINI_API_KEY in .env (never printed). What leaves this computer: the prompt, review IDs,
English review text, month, stars, country. No store names.

Usage:
  python src/gemini_run.py run
  python src/dev_full_run.py check --out DEV-GEMINI-1 --prompt ask-v5.5 --repeats 2 --types why counts compares ask
"""

import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
import ask_round  # noqa: E402
import brief_ab  # noqa: E402
import dev_full_run  # noqa: E402
from count_tool import TOOL, count_reviews  # noqa: E402

ROOT = Path(__file__).parent.parent
OUT_DIR = ROOT / "eval" / "experiments" / "DEV-GEMINI-1"
MODEL = "gemini-3.8-flash"  # owner, Dec 2, 2026: gemini-4-hydrogen returned 503 (high demand)
PROMPT_VERSION = "ask-v5.5"
REPEATS = 2
TYPES = ["why", "counts", "compares", "ask"]
MAX_TURNS = 6
SERVICE_TIER = "priority"  # owner, Dec 2, 2026: standard requests too slow; Priority PayGo (paid tier, costs more)


def generate(client, config, contents):
    from google.genai import errors
    for attempt in range(8):
        try:
            return client.models.generate_content(model=MODEL, contents=contents, config=config)
        except errors.APIError as e:
            if e.code in (429, 500, 503) and attempt < 7:
                wait = 20 * (attempt + 1)
                print(f"  {e.code}, waiting {wait}s", flush=True)
                time.sleep(wait)
                continue
            raise


def run():
    from google import genai
    from google.genai import types
    load_dotenv(ROOT / ".env")
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    system = ask_round.system_prompt_v55()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "system.txt").write_text(system)
    tool = types.Tool(function_declarations=[types.FunctionDeclaration(
        name=TOOL["name"], description=TOOL["description"], parameters_json_schema=TOOL["input_schema"])])
    config = types.GenerateContentConfig(
        system_instruction=system, tools=[tool], max_output_tokens=16000, service_tier=SERVICE_TIER,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))
    reviews = brief_ab.load_reviews()
    test = json.loads(ask_round.D27_REVIEW.read_text())["review"]
    with_test = reviews + [(test["id"], test["month"], test["stars"], test["country"], test["text"])]
    for folder in TYPES:
        _, questions = dev_full_run.TYPES[folder]
        sub = OUT_DIR / folder
        sub.mkdir(exist_ok=True)
        path = sub / "answers.jsonl"
        done = {(a["qid"], a["repeat"]) for a in map(json.loads, path.read_text().splitlines())} if path.exists() else set()
        with path.open("a") as f:
            for qid, question in questions:
                message = brief_ab.user_message(with_test if qid == "D27" else reviews, question)
                for rep in range(1, REPEATS + 1):
                    if (qid, rep) in done:
                        continue
                    contents = [types.Content(role="user", parts=[types.Part(text=message)])]
                    calls, tin, tout, tthink, tiers = [], 0, 0, 0, set()
                    for _ in range(MAX_TURNS):
                        resp = generate(client, config, contents)
                        u = resp.usage_metadata
                        tin += u.prompt_token_count or 0
                        tout += u.candidates_token_count or 0
                        tthink += u.thoughts_token_count or 0
                        tier = getattr(u, "service_tier", None) or getattr(resp, "service_tier", None)
                        tiers.add(str(tier) if tier else "unreported")
                        fcs = resp.function_calls or []
                        if not fcs:
                            break
                        contents.append(resp.candidates[0].content)
                        parts = []
                        for fc in fcs:
                            out = count_reviews(**dict(fc.args))
                            calls.append({"input": dict(fc.args), "output": out})
                            parts.append(types.Part.from_function_response(name=fc.name, response={"result": out}))
                        contents.append(types.Content(role="user", parts=parts))
                    text = resp.text or ""
                    finish = str(resp.candidates[0].finish_reason) if resp.candidates else "none"
                    f.write(json.dumps({
                        "qid": qid, "question": question, "repeat": rep, "type": folder,
                        "prompt_version": PROMPT_VERSION, "model": MODEL, "answer": text,
                        "tool_calls": calls, "stop_reason": finish, "input_tokens": tin,
                        "output_tokens": tout, "thinking_tokens": tthink, "service_tier": sorted(tiers)}) + "\n")
                    f.flush()
                    print(f"{folder} {qid} r{rep}: {len(calls)} tool calls, {tin} in / {tout} out "
                          f"/ {tthink} thinking, {finish}, tier {sorted(tiers)}", flush=True)


if __name__ == "__main__":
    run()
