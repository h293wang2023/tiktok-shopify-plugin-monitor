"""Upload past experiments to Opik (owner, Nov 25, 2026: "upload all old experiments").

No model is called: every experiment's "task" returns results already saved in
data/reviews.db or eval/experiments/, and scores use today's answer keys and scoring rules, so
early experiments can differ from the figures recorded at the time (labels changed later).
Datasets hold only inputs and answer keys; model outputs live in the experiments.

What leaves this computer: review IDs and texts (English, Sonnet translation where non-English),
star ratings, answer keys, model outputs and scores. No store names. Keys come from .env.

Usage:
  python src/opik_upload.py classification [--sets dev,test,test_v2]
  python src/opik_upload.py summaries
  python src/opik_upload.py askai
"""

import argparse
import csv
import json
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from opik_pilot import category_match  # noqa: E402
from score import REFERENCE_TRANSLATION, RETIRED  # noqa: E402

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
EXP = ROOT / "eval" / "experiments"
load_dotenv(ROOT / ".env")

import opik  # noqa: E402
from opik.evaluation.metrics import base_metric, score_result  # noqa: E402

DB = sqlite3.connect(DB_PATH)


def config(name: str) -> dict:
    text = (EXP / name / "config.txt").read_text()
    return dict(line.split(": ", 1) for line in text.splitlines() if ": " in line)


def english(rid: int) -> tuple:
    body, rating = DB.execute("SELECT body, rating FROM reviews WHERE review_id = ?", (rid,)).fetchone()
    tr = DB.execute("SELECT translation FROM translations WHERE review_id = ? AND model = ? AND prompt_version = ?",
                    (rid, *REFERENCE_TRANSLATION)).fetchone()
    return body, (tr[0] if tr and tr[0] else body), rating


def dataset(name: str, description: str, items: list, project: str):
    ds = opik.Opik(project_name=project).get_or_create_dataset(name=name, description=description)
    ds.insert(items)  # Opik skips items it already holds
    return ds


def run(ds, name: str, task, metrics, cfg: dict, totals=None, item_ids=None, project=None):
    opik.evaluate(dataset=ds, task=task, experiment_name=name, scoring_metrics=metrics,
                  experiment_scoring_functions=[totals] if totals else None,
                  experiment_config=cfg, dataset_item_ids=item_ids, task_threads=4, verbose=0)
    print("uploaded", name)


# ---------- classification ----------

LABELS = {"dev": ROOT / "eval" / "labels_v1.csv", "test": ROOT / "eval" / "labels_v1.csv",
          "test_v2": ROOT / "eval" / "labels_test_v2.csv"}
DATASETS = {"dev": "classification-dev", "test": "classification-test-v1", "test_v2": "classification-test-v2"}
DESCRIPTIONS = {
    "dev": "Dev set: 120 reviews (70 rated 1-3 stars, 50 rated 4-5), used to tune the classifier prompt. "
           "Owner's hand labels as revised after C2b (Nov 3, 2026).",
    "test": "Test set v1: 80 reviews never used for categories or tuning; owner's blind re-labels (Nov 3, 2026).",
    "test_v2": "Test set v2: 201 reviews never used for categories or tuning; labels drafted by Opus 5.5 "
               "and reviewed by the owner (Nov 4, 2026).",
}
CLASSIFICATION_RUNS = [  # experiment folder, short note
    ("C1", "Haiku baseline, prompt classify-v1 (category list v1)"),
    ("C2", "C2a: rules numbered, category list v3 (classify-v2)"),
    ("C2a-r2", "C2a prompt re-run to measure noise"),
    ("C2a-r3", "C2a prompt re-run to measure noise"),
    ("C2b", "classify-v3: rules 11, A3, M2 aligned with rule 1"),
    ("C2d", "classify-v4, final classifier (dev)"),
    ("C3", "classify-v4 + 8 fixed examples"),
    ("C3a", "classify-v4 + 4 owner-chosen examples"),
    ("C2d-test", "Final classifier, run once on test set v1"),
    ("L1-dev", "Opus 5.5 as labeler (calibration), dev"),
    ("L1-test", "Opus 5.5 as labeler (calibration), test v1"),
    ("C2d-test-v2", "Final classifier, run once on test set v2"),
    ("L1-test-v2", "Opus 5.5 drafting the test v2 labels; the key is largely this draft after owner review, so the score is not a fair test"),
]


class ProblemCorrect(base_metric.BaseMetric):
    def score(self, expected_has_problem, has_problem, **kwargs):
        return score_result.ScoreResult(
            name="problem_correct", value=float(expected_has_problem == has_problem),
            reason=f"key {'problem' if expected_has_problem else 'no problem'}, "
                   f"model {'problem' if has_problem else 'no problem'}")


class CategoryMatch(base_metric.BaseMetric):
    def score(self, expected_has_problem, has_problem, expected_categories, categories, **kwargs):
        if not (expected_has_problem and has_problem):
            return []
        m = category_match(set(expected_categories), set(categories))
        if m is None:
            return []
        return score_result.ScoreResult(name="category_match", value=float(m),
                                        reason=f"key {expected_categories}, model {categories}")


def classification_totals(results):
    tp = fn = fp = reached = matchable = 0
    for r in results:
        item, out = r.test_case.dataset_item_content, r.test_case.task_output
        g, p = item["expected_has_problem"], out["has_problem"]
        tp += g and p
        fn += g and not p
        fp += p and not g
        if g and p:
            m = category_match(set(item["expected_categories"]), set(out["categories"]))
            if m is not None:
                matchable += 1
                reached += m
    return [score_result.ScoreResult(name="problem_recall", value=tp / (tp + fn), reason=f"{tp} of {tp + fn}"),
            score_result.ScoreResult(name="problem_precision", value=tp / (tp + fp), reason=f"{tp} of {tp + fp}"),
            score_result.ScoreResult(name="category_match_rate", value=reached / matchable,
                                     reason=f"{reached} of {matchable}")]


def classification(sets: list):
    for s in sets:
        with LABELS[s].open() as f:
            labels = {int(r["review_id"]): r for r in csv.DictReader(f) if r["split"] == s}
        items = []
        for rid, lab in labels.items():
            body, text, rating = english(rid)
            items.append({"review_id": rid, "review_text": body, "english_text": text, "stars": rating,
                          "expected_has_problem": lab["has_problem"] == "Yes",
                          "expected_categories": sorted(filter(None, lab["categories"].split(";"))),
                          **({"stratum": lab["stratum"], "label_source": lab["label_source"]}
                             if "stratum" in lab else {})})
        ds = dataset(DATASETS[s], DESCRIPTIONS[s], items, "classification")
        for name, note in CLASSIFICATION_RUNS:
            cfg = config(name)
            if cfg["set"] != s:
                continue
            preds = {rid: (bool(hp), sorted({RETIRED.get(c, c) for c in cats.split(";") if c}))
                     for rid, hp, cats in DB.execute(
                         """SELECT c.review_id, c.has_problem, c.categories FROM classifications c
                            JOIN reviews r ON r.review_id = c.review_id AND r.content_hash = c.content_hash
                            WHERE c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ?""",
                         (cfg["model"], cfg["prompt_version"], cfg["prompt_hash"]))}

            def task(item, preds=preds):
                hp, cats = preds[item["review_id"]]
                return {"has_problem": hp, "categories": cats}

            run(ds, name, task, [ProblemCorrect(), CategoryMatch()],
                {**cfg, "note": note, "scored_with": "answer key and scoring rules as of Nov 25, 2026"},
                classification_totals)


# ---------- monthly summaries ----------

SUMMARY_RUNS = [  # folder, judged by, note
    ("S1-try", None, "summarize-v1: retold reviews (too long)"),
    ("S1-try-v2", None, "summarize-v2: one sentence, kept only one problem"),
    ("S1-try-v3", None, "summarize-v3: overall issue including kinds"),
    ("S1-try-v4", None, "summarize-v4: single-review categories summarized"),
    ("S1-try-v5", None, "summarize-v5: owner's 6 fixes; judged worse"),
    ("S1-try-v6", None, "summarize-v6: v4 base + working v5 fixes (frozen)"),
    ("S1", "dev", "Sonnet, summarize-v6"),
    ("S1-r2", None, "Sonnet, summarize-v6 re-run (noise)"),
    ("S2", "dev", "Haiku, summarize-v6"),
    ("S2-test", "test", "Haiku, summarize-v6, run once on the test months"),
]
CHECKS = ["Accurate", "Coverage", "Readable", "Emphasis"]


def summaries():
    from judge_summary import sheet_rows
    from score_judge import emphasis_rescored
    with (ROOT / "eval" / "summary_months.csv").open() as f:
        split_of = {r["month"]: r["split"] for r in csv.DictReader(f)}
    # Items: one per (month, category), with that category's problem reviews, from the scoring sheets.
    blocks, judged = {}, defaultdict(dict)
    for sheet in ("dev", "test"):
        rows = sheet_rows(sheet)
        with (ROOT / "eval" / f"summary_score_key_{sheet}.csv").open() as f:
            key = {int(r["row"]): r for r in csv.DictReader(f)}
        with (EXP / ("J1" if sheet == "dev" else "J1-test") / "judge_scores.csv").open() as f:
            scores = {int(r["Row"]): r for r in csv.DictReader(f)}
        for r in rows:
            cid = r["Category"].split()[0]
            blocks.setdefault((r["Month"], cid), {"month": r["Month"], "category": r["Category"],
                                                  "area": r["Area"], "reviews": int(r["Reviews"]),
                                                  "review_texts": r["Review texts"]})
            k, s = key[int(r["Row"])], scores.get(int(r["Row"]))
            if s:
                s = dict(s)
                s["Emphasis (judge)"] = s["Emphasis"]
                s["Emphasis"] = emphasis_rescored(r["Point"], r["Reviews"], s["Emphasis"])
                judged[k["experiment"]][(r["Month"], cid)] = s
    ds = {}
    for split in ("dev", "test"):
        items = [b for (m, _), b in sorted(blocks.items()) if split_of.get(m) == split]
        ds[split] = dataset(f"summary-{split}-months",
                            f"One item per category per {split} month (problem reviews of that category). "
                            "Months split in eval/summary_months.csv.", items, "summaries")

    class Check(base_metric.BaseMetric):
        def __init__(self, check, verdicts):
            super().__init__(name=check.lower(), track=False)
            self.check, self.verdicts = check, verdicts

        def score(self, month, category, point, **kwargs):
            v = self.verdicts.get((month, category.split()[0]))
            if not v or not point:
                return []
            reason = v[f"{self.check} reason"]
            if self.check == "Emphasis" and v["Emphasis"] != v["Emphasis (judge)"]:
                reason += " (judge said Fail; rescored Pass under the owner's Nov 6 rule)"
            return score_result.ScoreResult(name=self.check.lower(), value=float(v[self.check] == "Pass"),
                                            reason=reason)

    class Within20(base_metric.BaseMetric):
        def score(self, point, **kwargs):
            if not point:
                return []
            n = len(point.split())
            return score_result.ScoreResult(name="within_20_words", value=float(n <= 20), reason=f"{n} words")

    for name, sheet, note in SUMMARY_RUNS:
        cfg = config(name)
        months = cfg["months"].split(",")
        points = {}
        for month, out in DB.execute(
                "SELECT month, output FROM summaries WHERE model = ? AND prompt_version = ? AND prompt_hash = ?",
                (cfg["model"], cfg["prompt_version"], cfg["prompt_hash"])):
            for p in json.loads(out):
                points[(month, p["category"])] = p["text"]
        split = split_of[months[0]]
        ids = [it["id"] for it in ds[split].get_items() if it["month"] in months]

        def task(item, points=points):
            return {"point": points.get((item["month"], item["category"].split()[0]), "")}

        metrics = [Within20(track=False)]
        if sheet:
            metrics += [Check(c, judged[name]) for c in CHECKS]
        run(ds[split], name, task, metrics, {**cfg, "note": note,
            **({"judge": "Opus 5.5, judge-v1; Emphasis rescored under the owner's Nov 6 rule"} if sheet else {})},
            item_ids=ids)


# ---------- Ask AI ----------

def askai():
    sys.path.insert(0, str(Path(__file__).parent))
    from brief_ab import QUESTIONS
    ds = dataset("ask-ai-pilot-questions",
                 "Questions answered in the brief A/B (Q1-9) and the owner's three extra questions (Q10-12), "
                 "Nov 2026. No answer keys yet; the golden set replaces these.",
                 [{"q": q, "question": text, "kind": kind} for q, text, kind in QUESTIONS], "ask-ai")
    ids = {it["q"]: it["id"] for it in ds.get_items()}

    # Owner's blind scores (eval/brief_ab_sheet.xlsx), unblinded with the key.
    from openpyxl import load_workbook
    with (EXP / "BRIEF-AB" / "brief_ab_key.csv").open() as f:
        key = {int(r["row"]): r for r in csv.DictReader(f)}
    owner = {}
    for r in load_workbook(ROOT / "eval" / "brief_ab_sheet.xlsx")["Answers"].iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        k = key[int(r[0])]
        better = {"X": k["X"], "Y": k["Y"]}.get(r[5], "Same")
        for side in "XY":
            arm = k[side]
            owner[(int(k["q"]), arm, int(k["repeat"]))] = {
                "preferred": 1.0 if better == arm else 0.5 if better == "Same" else 0.0,
                "leak": r[6] if side == "X" else r[7]}

    class OwnerPreferred(base_metric.BaseMetric):
        def score(self, q, owner_score, **kwargs):
            if owner_score is None:
                return []
            return [score_result.ScoreResult(name="owner_preferred", value=owner_score["preferred"],
                                             reason="owner's blind pick: 1 = this one, 0.5 = same, 0 = the other"),
                    score_result.ScoreResult(name="owner_no_leak", value=float(owner_score["leak"] != "Yes"),
                                             reason=f"owner marked leak: {owner_score['leak']}")]

    for folder in ("BRIEF-AB", "ASK-V1", "ASK-V2"):
        cfg = config(folder)
        answers = [json.loads(l) for l in (EXP / folder / "answers.jsonl").read_text().splitlines()]
        groups = defaultdict(dict)
        for a in answers:
            groups[(a["arm"], a["repeat"])][a["q"]] = a
        for (arm, rep), by_q in sorted(groups.items()):
            name = f"{folder}-{arm}-r{rep}"

            def task(item, by_q=by_q, arm=arm, rep=rep, folder=folder):
                a = by_q[item["q"]]
                return {"answer": a["answer"], "owner_score": owner.get((item["q"], arm, rep)) if folder == "BRIEF-AB" else None}

            run(ds, name, task, [OwnerPreferred(track=False)] if folder == "BRIEF-AB" else [],
                {**cfg, "arm": f"{arm} ({'no brief' if arm == 'A' else 'brief'})", "repeat": rep},
                item_ids=[ids[q] for q in sorted(by_q)])


def askai_dev_full():
    """Golden dev questions (33) and the DEV-FULL-1 run (ask-v5.3, 4 repeats). Answers only:
    the AI judge's scores are added once the judge prompt exists (plan 3.6)."""
    folder = EXP / "DEV-FULL-1"
    answers = []
    for sub in sorted(p for p in folder.iterdir() if p.is_dir()):
        answers += [json.loads(l) for l in (sub / "answers.jsonl").read_text().splitlines()]
    questions = {}
    for a in answers:
        questions.setdefault(a["qid"], {"qid": a["qid"], "question": a["question"], "type": a["type"]})
    ds = dataset("ask-ai-golden-dev",
                 "Golden dev questions D01-D34 (D19 removed), Dec 2026. Keys live in the round folders "
                 "(WHY-1, COMPARE-1, ASK-1, decline and count checks); D27 adds a test-only review "
                 "with an injected instruction.",
                 [questions[q] for q in sorted(questions)], "ask-ai")
    ids = {it["qid"]: it["id"] for it in ds.get_items()}
    by_rep = defaultdict(dict)
    for a in answers:
        by_rep[a["repeat"]][a["qid"]] = a
    for rep, by_q in sorted(by_rep.items()):
        def task(item, by_q=by_q):
            a = by_q[item["qid"]]
            return {"answer": a["answer"], "tool_calls": len(a["tool_calls"]),
                    "input_tokens": a["input_tokens"], "output_tokens": a["output_tokens"]}

        run(ds, f"DEV-FULL-1-r{rep}", task, [],
            {"prompt_version": answers[0]["prompt_version"], "model": answers[0]["model"],
             "brief": "ask-ai-brief-v1", "tool": "count_reviews v6", "repeat": rep},
            item_ids=[ids[q] for q in sorted(by_q)])


JUDGED_RUNS = [  # experiment name, answer folders (later ones replace earlier per question type), judge folders, note
    ("DEV-FULL-1", ["DEV-FULL-1"], ["JUDGE-ASK-DEV"],
     "Haiku, ask-v5.3, all 33 dev questions x 4; judged by judge-ask-v2 (Opus 5.5, Batch)"),
    ("DEV-FAITH-1", ["DEV-FAITH-1"], ["JUDGE-FAITH-1"],
     "Haiku, ask-v5.5 (faithfulness rules), 26 open questions x 2; judge-ask-v2"),
    ("DEV-GEMINI-1", ["DEV-GEMINI-1"], ["JUDGE-GEMINI-1"],
     "gemini-3.8-flash, ask-v5.5, 26 open questions x 2; judge-ask-v2"),
    ("DEV-VERIFY", ["DEV-VERIFY-1", "DEV-VERIFY-2"], ["JUDGE-VERIFY-1", "JUDGE-VERIFY-2"],
     "DEV-FAITH-1 drafts + check-and-fix step (verify-v1; why answers verify-v2) + code guards; judge-ask-v3"),
    ("DEV-FULL-2", ["DEV-FULL-2"], ["JUDGE-FULL-2"],
     "Full pipeline: Haiku ask-v5.5 + check step verify-v2 + guards, all 35 dev questions x 4; judge-ask-v3"),
    ("TEST-FULL-1", ["TEST-FULL-1"], ["JUDGE-TEST-1"],
     "THE TEST RUN (once, Dec 3, 2026): full pipeline as DEV-FULL-2 on all 57 test questions x 4; judge-ask-v3"),
]


def askai_judged(only=None):
    """Ask AI dev runs with the AI judge's scores (Dec 2, 2026): one Opik experiment per run and
    repeat, each answer scored on the judged checks it got (0/1 with the judge's reason) and
    must-mention points (share named). Answers the judge didn't see (fixed-reply declines, reply g)
    carry no judge score."""
    class Judge(base_metric.BaseMetric):
        def score(self, judge=None, **kwargs):
            if not judge:
                return []
            out = [score_result.ScoreResult(name=k, value=float(v["verdict"].strip().lower() == "pass"),
                                            reason=v["reason"]) for k, v in judge.get("checks", {}).items()]
            mm = judge.get("must_mention") or []
            if mm:
                named = sum(bool(p["named"]) for p in mm)
                out.append(score_result.ScoreResult(
                    name="must_mention_share", value=named / len(mm),
                    reason="; ".join(f"{p['point']}: {'named' if p['named'] else 'NOT named'}" for p in mm)))
            return out

    for name, answer_dirs, judge_dirs, note in JUDGED_RUNS:
        if only and name not in only:
            continue
        answers = {}
        for d in answer_dirs:
            if not (EXP / d).exists():
                continue
            for sub in sorted(p for p in (EXP / d).iterdir() if p.is_dir()):
                f = sub / "answers.jsonl"
                if f.exists():
                    for l in f.read_text().splitlines():
                        a = json.loads(l)
                        answers[(a["qid"], int(a["repeat"]))] = a
        judged = {}
        for d in judge_dirs:
            f = EXP / d / "judged.jsonl"
            if f.exists():
                for l in f.read_text().splitlines():
                    r = json.loads(l)
                    if r.get("judging", 1) == 1:
                        judged[(r["qid"], int(r["repeat"]))] = r["judge"]
        if not answers or not judged:
            print("skipped", name, "(no answers or no judge results yet)")
            continue
        questions = {}
        for a in answers.values():
            questions.setdefault(a["qid"], {"qid": a["qid"], "question": a["question"], "type": a.get("type", "meta")})
        if name.startswith("TEST"):
            ds = dataset("ask-ai-golden-test",
                         "Golden test questions (57; Dec 3, 2026). Keys in eval/experiments/TEST-KEYS/keys.json "
                         "(Opus drafts, owner spot-checked 10; counts from the count tool); T54-T56 each add a "
                         "test-only review with an injected instruction.", [questions[q] for q in sorted(questions)], "ask-ai")
        else:
            ds = dataset("ask-ai-golden-dev",
                         "Golden dev questions (D19 removed; D35, D36 added Dec 2, 2026). Keys live in the round "
                         "folders (WHY-1, COMPARE-1, ASK-1, decline and count checks); D27 adds a test-only review "
                         "with an injected instruction.", [questions[q] for q in sorted(questions)], "ask-ai")
        ids = {it["qid"]: it["id"] for it in ds.get_items()}
        first = next(iter(answers.values()))
        for rep in sorted({r for _, r in answers}):
            by_q = {q: a for (q, r), a in answers.items() if r == rep}

            def task(item, by_q=by_q, rep=rep):
                a = by_q[item["qid"]]
                return {"answer": a["answer"], "draft_answer": a.get("draft_answer", ""),
                        "guard": a.get("guard", ""), "tool_calls": len(a.get("tool_calls", [])),
                        "judge": judged.get((item["qid"], rep))}

            run(ds, f"{name}-judged-r{rep}", task, [Judge(name="judge", track=False)],
                {"note": note, "answer_prompt": first.get("prompt_version"), "model": first.get("model"),
                 "check_step": first.get("verify_prompt_version", "none"), "judge_dirs": judge_dirs, "repeat": rep},
                item_ids=[ids[q] for q in sorted(by_q)])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("what", choices=["classification", "summaries", "askai", "askai-dev-full", "askai-judged"])
    p.add_argument("--sets", default="dev,test")
    p.add_argument("--runs", nargs="*", help="askai-judged: only these runs (names in JUDGED_RUNS)")
    a = p.parse_args()
    {"classification": lambda: classification(a.sets.split(",")), "summaries": summaries, "askai": askai,
     "askai-dev-full": askai_dev_full, "askai-judged": lambda: askai_judged(a.runs)}[a.what]()
