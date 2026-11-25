"""Opik pilot: upload test set v2 and the C2d classifier's saved results as an Opik experiment.

Superseded (Nov 25, 2026): the pilot kept C2d outputs inside the dataset items; it was deleted
from Opik and re-uploaded cleanly by src/opik_upload.py. Kept for category_match(), which
opik_upload.py imports. Don't run main() again.

Purpose (docs/ask-ai-plan.md step 0.2): see how a past experiment looks in Opik before Ask AI
experiments are logged there. No model is called: the "task" returns the C2d results already
saved in data/reviews.db, and the metrics apply the same scoring rules as src/score.py
(either-or pairs, support group, A3 not scored), so the totals should match the official
C2d-test-v2 figures (problem recall 93%, precision 99%, category match 91.4%).

What leaves this computer: review ID, review text (English; Sonnet reference translation for
non-English reviews), star rating, the answer key and the C2d result. No store names.
Keys are read from .env (OPIK_API_KEY, OPIK_WORKSPACE) and never printed.

Usage:
  python src/opik_pilot.py
"""

import csv
import sqlite3
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from score import (AREAS, EITHER_OR_PAIRS, NOT_SCORED, REFERENCE_TRANSLATION,  # noqa: E402
                   RETIRED, SUPPORT_GROUP)

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
LABELS_PATH = ROOT / "eval" / "labels_test_v2.csv"
RUN = {"model": "claude-haiku-5-5", "prompt_version": "classify-v4", "prompt_hash": "b9063f8c3dba"}
PROJECT = "classification"
DATASET = "classification-test-v2"
EXPERIMENT = "C2d-test-v2"


def load_items() -> list:
    conn = sqlite3.connect(DB_PATH)
    with LABELS_PATH.open() as f:
        labels = {int(r["review_id"]): r for r in csv.DictReader(f) if r["split"] == "test_v2"}
    items = []
    for rid, label in labels.items():
        body, rating = conn.execute(
            "SELECT body, rating FROM reviews WHERE review_id = ?", (rid,)).fetchone()
        tr = conn.execute(
            "SELECT translation FROM translations WHERE review_id = ? AND model = ? AND prompt_version = ?",
            (rid, *REFERENCE_TRANSLATION)).fetchone()
        pred = conn.execute(
            """SELECT c.has_problem, c.categories FROM classifications c JOIN reviews r
                 ON r.review_id = c.review_id AND r.content_hash = c.content_hash
               WHERE c.review_id = ? AND c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ?""",
            (rid, RUN["model"], RUN["prompt_version"], RUN["prompt_hash"])).fetchone()
        items.append({
            "review_id": rid,
            "review_text": body,
            "english_text": tr[0] if tr and tr[0] else body,
            "stars": rating,
            "stratum": label["stratum"],
            "label_source": label["label_source"],
            "expected_has_problem": label["has_problem"] == "Yes",
            "expected_categories": sorted(filter(None, label["categories"].split(";"))),
            # Saved C2d result, returned by the task below (not shown as part of the key).
            "_c2d_has_problem": bool(pred[0]),
            "_c2d_categories": sorted({RETIRED.get(c, c) for c in pred[1].split(";") if c}),
        })
    return items


def category_match(gold: set, pred: set):
    """Same rule as src/score.py: every area in the key gets at least one model category.
    Returns None when the review has no scored category in the key."""
    for pair in EITHER_OR_PAIRS:
        given = pair & pred
        if pair <= gold and len(given) == 1:
            gold = gold - (pair - given)
    g_sup, p_sup = gold & SUPPORT_GROUP, pred & SUPPORT_GROUP
    if g_sup and p_sup and g_sup != p_sup:
        gold = (gold - SUPPORT_GROUP) | p_sup
    gold, pred = gold - NOT_SCORED, pred - NOT_SCORED
    if not gold:
        return None
    return {AREAS[c[0]] for c in gold} <= {AREAS[c[0]] for c in pred}


def main():
    load_dotenv(ROOT / ".env")
    import opik
    from opik.evaluation.metrics import base_metric, score_result

    class ProblemCorrect(base_metric.BaseMetric):
        def score(self, expected_has_problem, has_problem, **kwargs):
            ok = expected_has_problem == has_problem
            return score_result.ScoreResult(
                name="problem_correct", value=float(ok),
                reason=f"key {'problem' if expected_has_problem else 'no problem'}, "
                       f"model {'problem' if has_problem else 'no problem'}")

    class CategoryMatch(base_metric.BaseMetric):
        def score(self, expected_has_problem, has_problem, expected_categories, categories, **kwargs):
            if not (expected_has_problem and has_problem):
                return []  # only scored when both call it a problem
            m = category_match(set(expected_categories), set(categories))
            if m is None:
                return []
            return score_result.ScoreResult(
                name="category_match", value=float(m),
                reason=f"key {expected_categories}, model {categories}")

    def totals(results):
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
        return [
            score_result.ScoreResult(name="problem_recall", value=tp / (tp + fn),
                                     reason=f"{tp} of {tp + fn}"),
            score_result.ScoreResult(name="problem_precision", value=tp / (tp + fp),
                                     reason=f"{tp} of {tp + fp}"),
            score_result.ScoreResult(name="category_match_rate", value=reached / matchable,
                                     reason=f"{reached} of {matchable}"),
        ]

    client = opik.Opik(project_name=PROJECT)
    items = load_items()
    dataset = client.get_or_create_dataset(
        name=DATASET,
        description="Test set v2: 201 reviews never used for categories or prompt tuning; "
                    "labels drafted by Opus 5.5 and reviewed by the owner (Nov 4, 2026).")
    dataset.insert(items)  # Opik skips items it already holds

    def task(item):
        return {"has_problem": item["_c2d_has_problem"], "categories": item["_c2d_categories"]}

    result = opik.evaluate(
        dataset=dataset, task=task, project_name=PROJECT, experiment_name=EXPERIMENT,
        scoring_metrics=[ProblemCorrect(), CategoryMatch()],
        experiment_scoring_functions=[totals],
        experiment_config={"model": RUN["model"], "prompt_version": RUN["prompt_version"],
                           "prompt_hash": RUN["prompt_hash"],
                           "note": "saved results from Nov 4, 2026; no model called"},
        task_threads=4, verbose=1)
    print("experiment:", result.experiment_name)


if __name__ == "__main__":
    main()
