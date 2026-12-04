"""Ask AI demo answers (plan 4.2; Dec 3, 2026).

Owner picked 6 demo questions (Dec 3, 2026): D36 reworded as the opening question, D34, D14, T29,
T35, D05. Each gets 5 pre-generated answers; the page shows one at random per click.

D36 (owner): asked as "Hi! What can you help me with?"; its reply is generated (5 answers, not one
fixed text) in a livelier voice. So the demo prompt `ask-v5.6-demo` is ask-v5.5 with reply g turned
from fixed wording into a list of facts plus a style brief, and the suggested questions it ends with
are the demo questions, quoted exactly so a visitor can click them.

What leaves this computer: review IDs, English review text, month, stars, country. No store names.

Owner, Dec 3, 2026 (version c): demo questions name fixed periods so their answers don't change when
new months are loaded: D34 "in Q3 2026" (July-September), T29 and D05 "in 2026" (answered through
October 2026; regenerated together once November and December 2026 are loaded), D14 already fixed,
T35 unchanged and not regenerated. The opening reply says nothing about the data's dates. The 5
accepted b answers to the opening question are carried into c by editing (date clause removed,
suggested question updated to the new wording), not regenerated.

Usage:
  python src/demo_round.py intro      # 5 answers to the opening question (trial a / b)
  python src/demo_round.py intro_c    # carry the accepted b answers into c by editing
  python src/demo_round.py answer     # 5 drafts each for the other demo questions
  python src/demo_round.py verify     # check-and-fix step (verify-v2) + code guards
  python src/demo_round.py check      # code checks
  python src/demo_round.py judge      # Opus judge (judge-ask-v3), one call per answer
  python src/demo_round.py report     # reading file for the owner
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
PROMPT_VERSION = "ask-v5.6-demo-c"
REPEATS = 5
MAX_TURNS = 6

INTRO = ("D36", "Hi! What can you help me with?")
DEMO_QUESTIONS = [  # the order they appear under "Try asking", after the opening question
    ("D34", "Which problem was reported most often in Q3 2026?"),
    ("D14", "What did merchants complain about in 1- and 2-star reviews from August to October 2026?"),
    # T29 "Which months in 2026 had the most complaints, and which the fewest?" removed by the owner
    # (doc comment, Dec 3, 2026: three months tie for the fewest); its runs stay in final/compares/.
    ("T35", "Why do merchants have trouble connecting their TikTok account?"),
    ("D05", "What problems did merchants report with TikTok advertising in 2026?"),  # reworded by the owner Dec 3, 2026 (was "advertisers report"); answers generated with the old wording
]

REPLY_G_DEMO = (
    "\n   g. This dashboard or this assistant (how to use it, what it can do, what data it covers): "
    "introduce yourself in a warm, lively voice, like a helpful colleague greeting someone on their "
    "first visit. Word it freshly each time, in your own words, rather than reusing the phrasing "
    "below. Keep it under 160 words. Use only these facts and add none:\n"
    "      - You are the AI assistant for this review dashboard.\n"
    "      - The dashboard tracks what merchants report in public reviews of the TikTok app on the "
    "Shopify App Store. Say nothing about which months or dates the data covers.\n"
    "      - It has four pages; name all four, one short bullet each with the page name in bold: "
    "Overview (one month at a time: ratings, a summary of the problems merchants reported, and the "
    "reviews behind each one); Trends (ratings, negative reviews and reviews reporting a problem, "
    "month by month); How it works (how reviews are collected, sorted into categories and "
    "summarized, plus the design choices and experiments behind the project); Ask AI, this page, where you are.\n"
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



# ---- version c: the other demo questions (Dec 3, 2026) ----

TYPES = {"D34": "counts", "D14": "ask", "T29": "compares", "T35": "why", "D05": "ask"}
DRAFT_DIR, FINAL_DIR = OUT_DIR / "draft", OUT_DIR / "final"
DEMO_FILE = OUT_DIR / "demo_answers.json"
OLD_SUGGESTIONS = {
    "Which problem was reported most often in the last 6 months?": DEMO_QUESTIONS[0][1],
    "Which months had the most complaints, and which the fewest?": DEMO_QUESTIONS[2][1],
}


def intro_c():
    """Carry the 5 accepted b answers into c: drop the date clause, update the suggested question."""
    demo = json.loads(DEMO_FILE.read_text())
    for a in demo["D36"]["answers"]:
        text = a.get("answer_b", a["answer"])
        a["answer_b"] = text
        new = text.replace(", from November 2025 to October 2026.", ".")
        assert new != text, a["repeat"]
        hits = [old for old in OLD_SUGGESTIONS if old in new]
        assert len(hits) == 1, (a["repeat"], hits)
        new = new.replace(hits[0], OLD_SUGGESTIONS[hits[0]])
        a.update(answer=new, words=len(new.split()), prompt_version=PROMPT_VERSION,
                 source=a["source"] + "; carried into c by editing (owner, Dec 3, 2026): date clause "
                        "removed, suggested question reworded")
    DEMO_FILE.write_text(json.dumps(demo, indent=1, ensure_ascii=False))
    for a in demo["D36"]["answers"]:
        print(f"--- run {a['repeat']} ({a['words']} words)\n{a['answer']}\n")


def answer():
    system = system_prompt()
    DRAFT_DIR.mkdir(parents=True, exist_ok=True)
    (DRAFT_DIR / "system.txt").write_text(system)
    (DRAFT_DIR / "tool.json").write_text(json.dumps(TOOL, indent=2))
    prompt_hash = brief_ab.short_hash(system + brief_ab.short_hash(json.dumps(TOOL, sort_keys=True)))
    reviews = brief_ab.load_reviews()
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    total = 0.0
    for qid, question in DEMO_QUESTIONS:
        folder = TYPES[qid]
        sub = DRAFT_DIR / folder
        sub.mkdir(exist_ok=True)
        path = sub / "answers.jsonl"
        done = {(a["qid"], a["repeat"]) for a in map(json.loads, path.read_text().splitlines())} \
            if path.exists() else set()
        message = brief_ab.user_message(reviews, question)
        with path.open("a") as f:
            for rep in range(1, REPEATS + 1):
                if (qid, rep) in done:
                    continue
                text, calls, cost = ask(client, system, message)
                total += cost
                f.write(json.dumps({"qid": qid, "question": question, "repeat": rep, "type": folder,
                                    "prompt_version": PROMPT_VERSION, "prompt_hash": prompt_hash,
                                    "model": brief_ab.MODEL, "answer": text, "tool_calls": calls}) + "\n")
                f.flush()
                print(f"{qid} r{rep}: {len(text.split())} words, {len(calls)} tool calls", flush=True)
    print(f"cost ~${total:.3f}")


def verify():
    import shutil
    import verify_answers
    verify_answers.run(types=sorted(set(TYPES.values())), out_dir=FINAL_DIR, in_dir=DRAFT_DIR)
    for f in ["system.txt", "tool.json"]:
        shutil.copy(DRAFT_DIR / f, FINAL_DIR / f)


def final_answers() -> list:
    out = []
    for folder in sorted(set(TYPES.values())):
        out += [json.loads(l) for l in (FINAL_DIR / folder / "answers.jsonl").read_text().splitlines()]
    order = [q for q, _ in DEMO_QUESTIONS]
    return sorted(out, key=lambda a: (order.index(a["qid"]), a["repeat"]))


# What each question's answer must contain or keep to, from count tool v6 on the frozen data.
KEY_NUMBERS = {"D34": [r"\b8\b", r"(?i)product sync"],              # Jul-Sep 2026: product sync 8 of 32
               "T29": [r"(?i)june", r"\b20\b", r"\b7\b"]}           # Jan-Oct 2026: June 20; Mar, Sep, Oct 7
TOOL_MONTHS = {"D34": ("2026-07", "2026-09"), "T29": ("2026-01", "2026-10")}


def cited_ok(qid, rid, r, q3_ids) -> str:
    month, stars, cats = r[0], r[1], r[4]
    if qid == "D34" and rid not in q3_ids:
        return "not a Q3 2026 review reporting a problem"
    if qid == "D14" and not (stars <= 2 and "2026-08" <= month <= "2026-10"):
        return "not a 1-2 star review from Aug-Oct 2026"
    if qid in ("T29", "D05") and not month.startswith("2026"):
        return "not from 2026"
    if qid == "D05" and not any(c.startswith("M") for c in cats):
        return "not in the TikTok Ads area (read)"
    return ""


def check():
    import re
    import why_round
    allr = why_round.load_reviews()
    q3_ids = set(count_reviews("2026-07", "2026-09", "reviews_reporting_a_problem")["counted_review_ids"])
    rows = []
    for a in final_answers():
        qid, text, issues = a["qid"], a["answer"], []
        if not text.strip():
            issues.append("empty answer")
        cited = sorted({int(x) for x in re.findall(r"\b(\d{7})\b", text)})
        unknown = [c for c in cited if c not in allr]
        if unknown:
            issues.append(f"cites IDs that don't exist: {unknown}")
        # The page turns only bracketed IDs into citations (design review 4.3, Dec 4, 2026).
        bare = re.findall(r"\d{7}", re.sub(r"\[\d{7}(?:,\s*\d{7})*\]", "", text))
        if bare:
            issues.append(f"review IDs outside brackets: {sorted(set(bare))}")
        for c in cited:
            if c in allr and (why := cited_ok(qid, c, allr[c], q3_ids)):
                issues.append(f"cites {c}: {why}")
        if qid in TOOL_MONTHS:
            want = TOOL_MONTHS[qid]
            if not any((c["input"].get("from_month"), c["input"].get("to_month")) == want for c in a["tool_calls"]):
                issues.append(f"no tool call for {want[0]} to {want[1]}: "
                              f"{[(c['input'].get('from_month'), c['input'].get('to_month')) for c in a['tool_calls']]}")
        for pat in KEY_NUMBERS.get(qid, []):
            if not re.search(pat, text):
                issues.append(f"missing key fact {pat}")
        if qid in ("D34", "T29", "D05") and re.search(r"2025", text):
            issues.append("mentions 2025")
        jargon = re.findall(r"\b(tool|verdict|breakdown|count_reviews|group_by)\b", text, re.I)
        if jargon:
            issues.append(f"internal wording: {sorted(set(j.lower() for j in jargon))}")
        if re.search(r"\b[SMAG][1-8]\b", text):
            issues.append("internal category code")
        if re.search(r"problem reviews", text, re.I):
            issues.append('says "problem reviews"')
        if len(text.split()) > 250:
            issues.append(f"{len(text.split())} words")
        sys_lines = re.findall(r"[^.\n]*(?:worth checking|which system)[^.\n]*", text, re.I)
        if len(sys_lines) > 1:
            issues.append(f"system comment {len(sys_lines)} times (rule: once)")
        rows.append({"qid": qid, "repeat": a["repeat"], "words": len(text.split()), "guard": a.get("guard"),
                     "changed_by_checker": a["answer"].strip() != a["draft_answer"].strip(), "issues": issues})
    (FINAL_DIR / "checks.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(f"{r['qid']} r{r['repeat']}: {r['words']} words, checker {'changed' if r['changed_by_checker'] else 'kept'}"
              f"{' (guard: ' + r['guard'] + ')' if r['guard'] not in (None, 'ok') else ''}; "
              f"{'; '.join(r['issues']) or 'pass'}")
    print(f"{sum(not r['issues'] for r in rows)} of {len(rows)} pass the code checks")


def judge_inputs(a, allr) -> tuple:
    import judge_ask
    qid = a["qid"]
    ask_keys = json.loads((ROOT / "eval" / "experiments" / "ASK-1" / "keys.json").read_text())
    test_keys = json.loads((ROOT / "eval" / "experiments" / "TEST-KEYS" / "keys.json").read_text())
    month = lambda i: allr[i][0] if i in allr else ""
    if qid == "D34":
        qtype, cond, points, relevant = "count", "Reviews reporting a problem in Q3 2026 (July to September 2026), by category", [], []
    elif qid == "D14":
        k = ask_keys["D14"]
        qtype, cond, relevant = "ask", k["relevant_by"], k["relevant_ids"]
        points = [p["point"] for p in k["draft"]["points"]]
    elif qid == "T29":
        qtype, cond, points, relevant = "compare", ("Reviews reporting a problem in 2026, by month; the data "
                                                    "ends in October 2026, so January to October 2026"), [], []
    elif qid == "T35":
        k = test_keys["T35"]
        qtype, cond, relevant = "why", k.get("relevant_by", ""), k["relevant_ids"]
        points = [p["point"] for p in k["draft"]["points"]]
    else:  # D05 in 2026: the dev key's points whose reviews are all from 2026
        k = ask_keys["D05"]
        relevant = [i for i in k["relevant_ids"] if month(i).startswith("2026")]
        points = [p["point"] for p in k["draft"]["points"]
                  if all(month(i).startswith("2026") for i in p["review_ids"])]
        qtype, cond = "ask", ("TikTok Ads area, 2026; the data ends in October 2026, so January to "
                              "October 2026")
    cited = {int(x) for x in __import__("re").findall(r"\b(\d{7})\b", a["answer"])}
    shown = [(i, *allr[i][:4]) for i in sorted(cited | set(relevant)) if i in allr]
    return qtype, judge_ask.system_prompt(qtype), judge_ask.user_message(
        qtype, a["question"], shown, cond, points, "", a["answer"])


def judge():
    import judge_ask
    import why_round
    allr = why_round.load_reviews()
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    path = FINAL_DIR / "judged.jsonl"
    done = {(j["qid"], j["repeat"]) for j in map(json.loads, path.read_text().splitlines())} if path.exists() else set()
    cost = 0.0
    with path.open("a") as f:
        for a in final_answers():
            if (a["qid"], a["repeat"]) in done:
                continue
            qtype, system, msg = judge_inputs(a, allr)
            resp = client.messages.create(model=judge_ask.MODEL, max_tokens=16000, system=system,
                                          messages=[{"role": "user", "content": msg}])
            text = "".join(b.text for b in resp.content if b.type == "text")
            cost += (resp.usage.input_tokens * judge_ask.PRICE_IN + resp.usage.output_tokens * judge_ask.PRICE_OUT) / 1e6
            try:
                judged = judge_ask.parse(text)
            except Exception:
                judged = None
            f.write(json.dumps({"qid": a["qid"], "repeat": a["repeat"], "type": qtype, "judge": judged,
                                "judge_raw": text, "judge_input": msg, "model": judge_ask.MODEL,
                                "prompt_version": judge_ask.PROMPT_VERSION}) + "\n")
            f.flush()
            v = {k: c["verdict"] for k, c in (judged or {}).get("checks", {}).items()}
            mm = (judged or {}).get("must_mention", [])
            print(f"{a['qid']} r{a['repeat']}: {v} must-mention {sum(p['named'] for p in mm)}/{len(mm)}", flush=True)
    print(f"cost ~${cost:.2f}")


# Runs the owner rejected after reading (doc comment, Dec 3, 2026: D34 answer 5, a flat list without labels).
OWNER_REJECTED = {("D34", 5)}


def good_runs() -> dict:
    """qid -> repeats that pass every code check and the judge's Faithful check (the publish bar),
    minus runs the owner rejected."""
    checks = {(r["qid"], r["repeat"]): r for r in json.loads((FINAL_DIR / "checks.json").read_text())}
    judged = {(j["qid"], j["repeat"]): j["judge"] for j in
              map(json.loads, (FINAL_DIR / "judged.jsonl").read_text().splitlines())}
    out = {q: [] for q, _ in DEMO_QUESTIONS}
    for (qid, rep), c in sorted(checks.items()):
        j = judged.get((qid, rep)) or {}
        faithful = [v for k, v in j.get("checks", {}).items() if k.startswith("faithful")]
        if qid not in out or (qid, rep) in OWNER_REJECTED:
            continue
        if not c["issues"] and faithful and all(v["verdict"] == "Pass" for v in faithful):
            out[qid].append(rep)
    return out


def extra(max_tries: int = 4):
    """Replace answers that miss the publish bar: new runs (r6, r7, ...) through the same draft,
    check-and-fix, guards, code checks and judge, until each question has 5 good answers."""
    import verify_answers
    # Replacements use the saved prompt the other runs were made with; reply g's How it works
    # line changed after the run (opening answers only), so it can differ from system_prompt().
    system = (DRAFT_DIR / "system.txt").read_text()
    prompt_hash = brief_ab.short_hash(system + brief_ab.short_hash(json.dumps(TOOL, sort_keys=True)))
    reviews = brief_ab.load_reviews()
    by_id = {r[0]: r for r in reviews}
    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    cost = 0.0
    for qid, question in DEMO_QUESTIONS:
        folder, tries = TYPES[qid], 0
        while len(good_runs()[qid]) < REPEATS and tries < max_tries:
            tries += 1
            reps = [a["repeat"] for a in final_answers() if a["qid"] == qid]
            rep = max(reps) + 1
            text, calls, c = ask(client, system, brief_ab.user_message(reviews, question))
            cost += c
            row = {"qid": qid, "question": question, "repeat": rep, "type": folder,
                   "prompt_version": PROMPT_VERSION, "prompt_hash": prompt_hash, "model": brief_ab.MODEL,
                   "answer": text, "tool_calls": calls, "replacement": True}
            with (DRAFT_DIR / folder / "answers.jsonl").open("a") as f:
                f.write(json.dumps(row) + "\n")
            resp = client.messages.create(model=verify_answers.MODEL, max_tokens=16000, system=verify_answers.SYSTEM,
                messages=[{"role": "user", "content": verify_answers.user_message(text, verify_answers.cited_reviews(text, by_id))}])
            fixed = "".join(b.text for b in resp.content if b.type == "text").strip()
            fixed = __import__("re").sub(r"^<answer>\s*|\s*</answer>$", "", fixed)
            cost += (resp.usage.input_tokens * brief_ab.PRICE_IN + resp.usage.output_tokens * brief_ab.PRICE_OUT) / 1e6
            checker_output, rejected = fixed, verify_answers.guard(text, fixed)
            if rejected:
                fixed = text
            row.update({"draft_answer": text, "answer": fixed, "checker_output": checker_output,
                        "guard": rejected or "ok", "verify_prompt_version": verify_answers.PROMPT_VERSION,
                        "verify_model": verify_answers.MODEL})
            with (FINAL_DIR / folder / "answers.jsonl").open("a") as f:
                f.write(json.dumps(row) + "\n")
            print(f"== {qid} r{rep} (replacement)", flush=True)
            check()
            judge()
        print(f"{qid}: good runs {good_runs()[qid]}", flush=True)
    print(f"answer + checker cost ~${cost:.3f} (judge cost printed above)")


def report():
    """Reading file for the owner: every demo answer with its code checks and judge verdicts."""
    checks = {(r["qid"], r["repeat"]): r for r in json.loads((FINAL_DIR / "checks.json").read_text())}
    judged = {(j["qid"], j["repeat"]): j["judge"] or {} for j in
              map(json.loads, (FINAL_DIR / "judged.jsonl").read_text().splitlines())}
    demo = json.loads(DEMO_FILE.read_text())
    out = [f"# Ask AI demo answers ({PROMPT_VERSION})", "",
           "Every demo answer, for the owner to read (plan 4.2). Opening question: the 5 accepted answers. "
           "Other questions: Haiku 5.5 + background brief + count tool v6, then the check-and-fix step "
           "(verify-v2) and code guards; code checks and the Opus judge (judge-ask-v3) on each. "
           "A demo answer is published only if it passes every code check and the judge's Faithful check.", ""]
    q = demo["D36"]
    out += [f"## D36: {q['question']}", ""]
    for a in q["answers"]:
        out += [f"### Run {a['repeat']} ({a['words']} words)", "", a["answer"], ""]
    good = good_runs()
    for qid, question in DEMO_QUESTIONS:
        runs = [a for a in final_answers() if a["qid"] == qid]
        chosen = good[qid][:REPEATS]
        out += [f"## {qid}: {question}", "", "| Run | Words | Code checks | Judge | Must-mention | Demo |",
                "|---|---|---|---|---|---|"]
        for a in runs:
            c, j = checks[(qid, a["repeat"])], judged.get((qid, a["repeat"]), {})
            verdicts = ", ".join(f"{k} {v['verdict']}" for k, v in j.get("checks", {}).items()) or "judge output unreadable"
            mm = j.get("must_mention", [])
            named = f"{sum(p['named'] for p in mm)}/{len(mm)}" if mm else "–"
            out.append(f"| {a['repeat']} | {c['words']} | {'; '.join(c['issues']) or 'pass'} | {verdicts} | {named} | "
                       f"{'used' if a['repeat'] in chosen else 'dropped'} |")
        out.append("")
        edited = {e["repeat"]: e for e in demo.get(qid, {}).get("answers", []) if "answer_generated" in e}
        for a in runs:
            if a["repeat"] not in chosen:
                continue
            j = judged.get((qid, a["repeat"]), {})
            if a["repeat"] in edited:  # corrected by hand: show the corrected text and say so
                out += [f"### Run {a['repeat']} (corrected by hand)", "", edited[a["repeat"]]["answer"], "",
                        f"*{edited[a['repeat']]['source']}*", ""]
                continue
            out += [f"### Run {a['repeat']}", "", a["answer"].strip(), ""]
            missed = [p for p in j.get("must_mention", []) if not p["named"]]
            if missed:
                out += ["*Key points not named (judge): " + " ".join(f"({p['point']}) {p['reason']}" for p in missed) + "*", ""]
        for a in runs:
            if a["repeat"] in chosen:
                continue
            j, c = judged.get((qid, a["repeat"]), {}), checks[(qid, a["repeat"])]
            why = c["issues"] + [f"judge {k}: {v['reason']}" for k, v in j.get("checks", {}).items() if v["verdict"] != "Pass"]
            out += [f"<details><summary>Dropped run {a['repeat']}: {'; '.join(why)[:200]}</summary>", "", a["answer"].strip(), "", "</details>", ""]
        status = demo.get(qid, {}).get("status", "awaiting owner read")
        demo[qid] = {"question": question, "status": status,
                     "answers": [{"repeat": a["repeat"], "answer": a["answer"].strip(), "words": len(a["answer"].split()),
                                  "model": a["model"], "prompt_version": a["prompt_version"],
                                  "verify_prompt_version": a.get("verify_prompt_version"),
                                  "source": "generated" + (" (replacement)" if a.get("replacement") else "")}
                                 for a in runs if a["repeat"] in chosen]}
        for i, e in enumerate(demo[qid]["answers"]):  # keep hand corrections
            if e["repeat"] in edited:
                demo[qid]["answers"][i] = edited[e["repeat"]]
    DEMO_FILE.write_text(json.dumps(demo, indent=1, ensure_ascii=False))
    (OUT_DIR / "answers.md").write_text("\n".join(out))
    print(f"Wrote {OUT_DIR / 'answers.md'}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["intro", "intro_c", "answer", "verify", "check", "judge", "extra", "report"])
    {"intro": intro, "intro_c": intro_c, "answer": answer, "verify": verify, "check": check,
     "judge": judge, "extra": extra, "report": report}[p.parse_args().step]()
