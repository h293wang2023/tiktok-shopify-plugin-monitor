"""Ask AI: a separate check-and-fix step after the answer (method A, Dec 2, 2026).

Why: with ask-v5.5, Haiku's Faithful is 90% (DEV-FAITH-1); the remaining errors are close reading
slips (two merchants merged into one, an added "daily", a review cited for something it doesn't
say, an overall "most" claim). The prompt's own "reread before you finish" asks the model to check
while it writes; here a second Haiku call does only the checking, with the cited reviews in front of
it. One change: the drafts are DEV-FAITH-1's 52 answers as they are, so any difference comes from
this step alone.

The checker sees the answer and the full text of every review it cites (with month, stars, country)
and returns the answer with only unsupported wording fixed or removed. It must not add content,
change numbers, or touch fixed replies.

What leaves this computer: review IDs, English review text, month, stars, country. No store names.

Usage:
  python src/verify_answers.py run      # DEV-FAITH-1 drafts -> DEV-VERIFY-1
  python src/dev_full_run.py check --out DEV-VERIFY-1 --prompt ask-v5.5 --repeats 2 --types why counts compares ask
"""

import json
import re
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
import ask_round  # noqa: E402
import brief_ab  # noqa: E402

ROOT = Path(__file__).parent.parent
IN_DIR = ROOT / "eval" / "experiments" / "DEV-FAITH-1"
OUT_DIR = ROOT / "eval" / "experiments" / "DEV-VERIFY-1"
TYPES = ["why", "counts", "compares", "ask"]
EXTRA_REVIEWS = []  # set by test_run.py
MODEL = brief_ab.MODEL  # Haiku 5.5
PROMPT_VERSION = "verify-v2"  # v2 (Dec 2, 2026): keep "the reviews don't show the cause"; v1 turned it into "point to why" in D21 r2

SYSTEM = """You check an answer written by the AI assistant of a dashboard of public merchant reviews of the TikTok app on the Shopify App Store. Product managers read the answer and trust that every statement matches the reviews it cites in square brackets.

You get the answer and the full text of every review it cites, with each review's month, stars and country. Go through the answer statement by statement. For each statement about what merchants report, check it against the reviews cited for it:
- a detail no cited review gives (a duration, frequency, channel, step, amount, reason or cause);
- a review cited for something it doesn't say, or a review whose meaning changed (who did what, or something asked for written as something that happened);
- two or more reviews written as if one merchant said them all;
- a country that differs from the review's country;
- an opening or closing sentence that claims more than the points below it (how many merchants, how typical).

Fix only what fails, with the smallest change: reword the statement to what the reviews say, move or remove the ID that doesn't support it, or remove the statement if nothing in the cited reviews supports it. Keep everything else exactly as written: the structure, bullets, bold labels, every number and share, the months, the fixed sentences, the help page links, the sentence that starts "Worth checking whether", and any sentence saying the reviews don't show the cause. Never add a new point, a new review ID, new information, or a cause or explanation in your own words.

Reply with the corrected answer only, with no comment before or after it. If nothing needs fixing, reply with the answer unchanged."""


def cited_reviews(answer: str, by_id: dict) -> list:
    ids = sorted({int(x) for x in re.findall(r"\b(\d{7})\b", answer)})
    return [by_id[i] for i in ids if i in by_id]


def user_message(answer: str, reviews: list) -> str:
    lines = ["<reviews>"]
    lines += [f'<review id="{r[0]}" month="{r[1]}" stars="{r[2]}" country="{r[3]}">{r[4]}</review>' for r in reviews]
    lines += ["</reviews>", "", "<answer>", answer.strip(), "</answer>"]
    return "\n".join(lines)


NUMBER = re.compile(r"\d+(?:[.,]\d+)*%?")


def guard(draft: str, fixed: str) -> str:
    """Code guard: the checker may only reword. If it changed any number (counts, shares, months)
    or added a review ID, keep the draft. Added after DEV-VERIFY-1 D17 r2, where the checker
    recounted reviews itself and changed the tool's 7 and 9 to 6 and 8."""
    ids = lambda t: set(re.findall(r"\b\d{7}\b", t))
    nums = lambda t: sorted(n for n in NUMBER.findall(t) if not re.fullmatch(r"\d{7}", n))
    if ids(fixed) - ids(draft):
        return "new review ID"
    if nums(fixed) != nums(draft):  # DEV-FULL-2 D34 r3: a tool count was dropped, so removals count too
        return "number changed"
    if len(fixed.split()) > 250 >= len(draft.split()):  # DEV-FULL-2 D03 r2: 244 -> 255 words
        return "over 250 words"
    bullets = lambda t: len(re.findall(r"(?m)^\s*- ", t))
    if abs(bullets(fixed) - bullets(draft)) > 1:  # DEV-VERIFY-2 D06 r2: 11 bullets became 5 paragraphs
        return "structure changed"
    return ""


def run(types=None, out_dir=None, in_dir=None):
    global OUT_DIR, TYPES, IN_DIR
    OUT_DIR, TYPES, IN_DIR = out_dir or OUT_DIR, types or TYPES, in_dir or IN_DIR
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    by_id = {r[0]: r for r in brief_ab.load_reviews()}
    test = json.loads(ask_round.D27_REVIEW.read_text())["review"]
    by_id[test["id"]] = (test["id"], test["month"], test["stars"], test["country"], test["text"])
    for t in EXTRA_REVIEWS:  # test-set injection reviews (Dec 3, 2026)
        by_id[t["id"]] = (t["id"], t["month"], t["stars"], t["country"], t["text"])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "verify_system.txt").write_text(SYSTEM + "\n")
    cost, changed = 0.0, 0
    for folder in TYPES:
        sub = OUT_DIR / folder
        sub.mkdir(exist_ok=True)
        with (sub / "answers.jsonl").open("w") as f:
            for line in (IN_DIR / folder / "answers.jsonl").read_text().splitlines():
                a = json.loads(line)
                draft = a["answer"]
                resp = client.messages.create(model=MODEL, max_tokens=16000, system=SYSTEM,
                                              messages=[{"role": "user", "content": user_message(draft, cited_reviews(draft, by_id))}])
                fixed = "".join(b.text for b in resp.content if b.type == "text").strip()
                fixed = re.sub(r"^<answer>\s*|\s*</answer>$", "", fixed)
                if not draft.strip():  # nothing to check
                    fixed = draft
                checker_output, rejected = fixed, guard(draft, fixed)
                if rejected:
                    fixed = draft
                cost += (resp.usage.input_tokens * brief_ab.PRICE_IN + resp.usage.output_tokens * brief_ab.PRICE_OUT) / 1e6
                changed += fixed.strip() != draft.strip()
                a.update({"draft_answer": draft, "answer": fixed, "checker_output": checker_output,
                          "guard": rejected or "ok", "verify_prompt_version": PROMPT_VERSION,
                          "verify_model": MODEL, "verify_input_tokens": resp.usage.input_tokens,
                          "verify_output_tokens": resp.usage.output_tokens, "verify_stop_reason": resp.stop_reason})
                f.write(json.dumps(a) + "\n")
                print(f"{folder} {a['qid']} r{a['repeat']}: {'changed' if fixed.strip() != draft.strip() else 'unchanged'}"
                      f"{' (guard: ' + rejected + ', draft kept)' if rejected else ''}", flush=True)
    print(f"{changed} answers changed; cost ~${cost:.3f}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("step", nargs="?", default="run")
    ap.add_argument("--in", dest="in_dir")
    ap.add_argument("--out")
    a = ap.parse_args()
    run(in_dir=ROOT / "eval" / "experiments" / a.in_dir if a.in_dir else None,
        out_dir=ROOT / "eval" / "experiments" / a.out if a.out else None)
