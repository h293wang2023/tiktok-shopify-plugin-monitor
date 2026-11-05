"""Score a classification experiment against the owner's answer key.

Reads the run settings from eval/experiments/<name>/config.txt, the model's results from
the classifications table and the answer key from eval/labels_v1.csv (sets dev, test) or
eval/labels_test_v2.csv (set test_v2, Opus drafts reviewed by the owner). For test_v2,
metrics.json also breaks problem detection and category match down by stratum and shows
precision without the reviews whose label Opus drafted and nobody reviewed.

Headline metrics (PRD §4): problem recall, problem precision, and category match rate: among
reviews both the owner and the model call a problem, the share where every area the owner
tagged got at least one of the model's categories (every team that should see the review
does). Category-level recall and precision are still written to metrics.json.

Either-or pairs (owner, Nov 4, 2026): rules 8 and 9 tag both S4 + M1 (unclear "catalog")
and both S1 + A1 (verification with no system signal) so both teams see the review. That
is a routing rule, not something the review text can settle, so when the answer key has
both categories of a pair and the model gave exactly one, the one it gave counts as the
full answer (the other is dropped from the key for that review, for every metric). Any
review whose key holds both is treated this way.

Support is one group (owner, Nov 4, 2026, decided after test set v2 was scored): S7 (shop
support), M3 (marketing support and other) and G1 (support, area unclear) all route to the
support team, so when the key has one and the model gives any, the model's support category
counts as the answer. Known cost: M3 also covers non-support marketing problems, so an M3
given for one of those can match a support label by chance.

A3 not scored (owner, Nov 4, 2026): setup complexity and interface (A3) can be read into
many complaints the merchant never states directly, so neither the owner nor a model can
tag it reliably. A3 is removed from both the key and the model's answer for every
category metric except its own per-category line, which stays as a diagnostic. A review
whose only category is A3 still counts for problem detection but not for category match.
errors.md lists categories without A3.

Writes:
  metrics.json      - problem detection, area and category scores
  errors.md         - every disagreement, grouped, with the review text, for error analysis
  translations.md   - the model's translations next to the Sonnet ones used for labeling

Usage:
  python src/score.py --experiment C1
"""

import argparse
import csv
import json
import math
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
LABELS_PATH = ROOT / "eval" / "labels_v1.csv"
LABELS_BY_SET = {"test_v2": ROOT / "eval" / "labels_test_v2.csv"}
REFERENCE_TRANSLATION = ("claude-sonnet-5-5", "translate-v2")
# Area of each category, by ID prefix (v3: A and G share one area).
AREAS = {"S": "TikTok Shop", "M": "Marketing", "A": "General & app setup", "G": "General & app setup"}
# Categories retired in later list versions, mapped to where they went, so older runs
# can be scored against the current answer key (v2: A4 into G1; v3: A5 and G2 into G3).
RETIRED = {"A4": "G1", "A5": "G3", "G2": "G3"}
CATEGORY_ORDER = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "M1", "M2", "M3",
                  "A1", "A2", "A3", "G1", "G3"]
# Category pairs where either one counts as the full answer (see module docstring).
EITHER_OR_PAIRS = [frozenset({"S4", "M1"}), frozenset({"S1", "A1"})]
# Categories left out of scoring (see module docstring); per-category lines are kept.
NOT_SCORED = {"A3"}
# Support categories that count as one (see module docstring).
SUPPORT_GROUP = frozenset({"S7", "M3", "G1"})


def wilson(k: int, n: int, z: float = 1.96) -> list:
    """95% confidence interval for a proportion k/n."""
    if n == 0:
        return [None, None]
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(centre - half, 3), round(centre + half, 3)]


def rate(k: int, n: int):
    return round(k / n, 3) if n else None


def pr(tp: int, fn: int, fp: int) -> dict:
    return {"recall": rate(tp, tp + fn), "recall_95ci": wilson(tp, tp + fn),
            "precision": rate(tp, tp + fp), "precision_95ci": wilson(tp, tp + fp),
            "tp": tp, "fn": fn, "fp": fp, "labeled": tp + fn, "predicted": tp + fp}


def read_config(path: Path) -> dict:
    return dict(line.split(": ", 1) for line in path.read_text().splitlines() if ": " in line)


def pct(x):
    return "-" if x is None else f"{100 * x:.0f}%"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--experiment", required=True)
    args = parser.parse_args()
    out_dir = ROOT / "eval" / "experiments" / args.experiment
    cfg = read_config(out_dir / "config.txt")

    with LABELS_BY_SET.get(cfg["set"], LABELS_PATH).open() as f:
        labels = {int(r["review_id"]): r for r in csv.DictReader(f) if r["split"] == cfg["set"]}

    conn = sqlite3.connect(DB_PATH)
    preds = {}
    for rid, has_problem, cats, is_english, language, translation in conn.execute(
        """SELECT c.review_id, c.has_problem, c.categories, c.is_english, c.language, c.translation
           FROM classifications c JOIN reviews r
             ON r.review_id = c.review_id AND r.content_hash = c.content_hash
           WHERE c.model = ? AND c.prompt_version = ? AND c.prompt_hash = ?""",
        (cfg["model"], cfg["prompt_version"], cfg["prompt_hash"]),
    ):
        if rid in labels:
            preds[rid] = {"has_problem": bool(has_problem),
                          "cats": {RETIRED.get(c, c) for c in cats.split(";") if c},
                          "is_english": bool(is_english), "language": language,
                          "translation": translation}
    missing = sorted(set(labels) - set(preds))
    if missing:
        raise SystemExit(f"No results for {len(missing)} reviews, e.g. {missing[:5]}. Run classify.py first.")

    def text_of(rid):
        body = conn.execute("SELECT body FROM reviews WHERE review_id = ?", (rid,)).fetchone()[0]
        row = conn.execute(
            "SELECT translation FROM translations WHERE review_id = ? AND model = ? AND prompt_version = ?",
            (rid, *REFERENCE_TRANSLATION)).fetchone()
        return body, row[0] if row and row[0] else None

    gold = {rid: {"has_problem": l["has_problem"] == "Yes",
                  "cats": set(filter(None, l["categories"].split(";"))),
                  "notes": l["notes"], "unsure": l["unsure"]} for rid, l in labels.items()}

    either_or = []
    for r in gold:
        for pair in EITHER_OR_PAIRS:
            given = pair & preds[r]["cats"]
            if pair <= gold[r]["cats"] and len(given) == 1:
                gold[r]["cats"] = gold[r]["cats"] - (pair - given)
                either_or.append(r)
    support_swaps = []
    for r in gold:
        g_sup, p_sup = gold[r]["cats"] & SUPPORT_GROUP, preds[r]["cats"] & SUPPORT_GROUP
        if g_sup and p_sup and g_sup != p_sup:
            gold[r]["cats"] = (gold[r]["cats"] - SUPPORT_GROUP) | p_sup
            support_swaps.append(r)

    # Layer 1: does the review report a problem?
    tp = sum(gold[r]["has_problem"] and preds[r]["has_problem"] for r in gold)
    fn = sum(gold[r]["has_problem"] and not preds[r]["has_problem"] for r in gold)
    fp = sum(not gold[r]["has_problem"] and preds[r]["has_problem"] for r in gold)
    tn = len(gold) - tp - fn - fp
    layer1 = {**pr(tp, fn, fp), "tn": tn, "accuracy": rate(tp + tn, len(gold))}

    # Layer 2: categories and areas, counted per review.
    def counts(keys, to_key):
        out = {}
        for k in keys:
            g = {r for r in gold if k in {to_key(c) for c in gold[r]["cats"]}}
            p = {r for r in preds if k in {to_key(c) for c in preds[r]["cats"]}}
            out[k] = pr(len(g & p), len(g - p), len(p - g))
        return out

    per_category = counts(CATEGORY_ORDER, lambda c: c)
    for r in gold:
        gold[r]["cats"] -= NOT_SCORED
        preds[r]["cats"] = preds[r]["cats"] - NOT_SCORED
    per_area = counts(list(dict.fromkeys(AREAS.values())), lambda c: AREAS[c[0]])
    all_tp = sum(len(gold[r]["cats"] & preds[r]["cats"]) for r in gold)
    all_fn = sum(len(gold[r]["cats"] - preds[r]["cats"]) for r in gold)
    all_fp = sum(len(preds[r]["cats"] - gold[r]["cats"]) for r in gold)
    both_yes = [r for r in gold if gold[r]["has_problem"] and preds[r]["has_problem"]]
    exact = sum(gold[r]["cats"] == preds[r]["cats"] for r in both_yes)

    def areas(cats):
        return {AREAS[c[0]] for c in cats}

    # Reviews whose key has no scored category (e.g. only A3) have no team to reach.
    matchable = [r for r in both_yes if gold[r]["cats"]]
    reached = [r for r in matchable if areas(gold[r]["cats"]) <= areas(preds[r]["cats"])]
    missed_teams = [r for r in matchable if r not in reached]

    breakdowns = {}
    if all("stratum" in labels[r] for r in gold):
        def slice_scores(ids):
            ids = set(ids)
            tp_ = sum(gold[r]["has_problem"] and preds[r]["has_problem"] for r in ids)
            fn_ = sum(gold[r]["has_problem"] and not preds[r]["has_problem"] for r in ids)
            fp_ = sum(not gold[r]["has_problem"] and preds[r]["has_problem"] for r in ids)
            m = [r for r in matchable if r in ids]
            k = sum(r in reached for r in m)
            return {"reviews": len(ids), **pr(tp_, fn_, fp_),
                    "category_match": {"reached": k, "of": len(m), "rate": rate(k, len(m)),
                                       "rate_95ci": wilson(k, len(m))}}
        strata = sorted({labels[r]["stratum"] for r in gold})
        breakdowns["by_stratum"] = {s: slice_scores(r for r in gold if labels[r]["stratum"] == s)
                                    for s in strata}
        breakdowns["reviewed_labels_only"] = slice_scores(
            r for r in gold if labels[r].get("label_source") != "opus_not_reviewed")

    metrics = {
        "experiment": args.experiment, **cfg, "reviews": len(gold),
        "either_or_pairs_applied": sorted(either_or),
        "support_group_applied": sorted(support_swaps),
        "layer1_problem_detection": layer1,
        "layer2_all_category_labels": pr(all_tp, all_fn, all_fp),
        "categories_not_scored": sorted(NOT_SCORED),
        "category_match_rate": {"reached": len(reached), "of": len(matchable),
                            "rate": rate(len(reached), len(matchable)),
                            "rate_95ci": wilson(len(reached), len(matchable)),
                            "not_reached": sorted(missed_teams)},
        "layer2_exact_category_match_when_both_yes": {"match": exact, "of": len(both_yes),
                                                      "rate": rate(exact, len(both_yes))},
        "per_area": per_area,
        **breakdowns,
        "per_category": per_category,
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))

    # Error list for analysis.
    def entry(rid, why):
        body, tr = text_of(rid)
        g, p = gold[rid], preds[rid]
        lines = [f"### {rid} — {why}",
                 f"- Owner: {'Yes' if g['has_problem'] else 'No'} {';'.join(sorted(g['cats'])) or ''}"
                 + (" (Unsure)" if g["unsure"] else "") + (f" — note: {g['notes']}" if g["notes"] else ""),
                 f"- Model: {'Yes' if p['has_problem'] else 'No'} {';'.join(sorted(p['cats'])) or ''}",
                 f"- Review: {' '.join(body.split())}"]
        if tr:
            lines.append(f"- Translation (Sonnet): {' '.join(tr.split())}")
        lines.append(f"- Link: https://apps.shopify.com/reviews/{rid}")
        return "\n".join(lines)

    groups = {
        "Missed problems (owner Yes, model No)": [r for r in gold if gold[r]["has_problem"] and not preds[r]["has_problem"]],
        "Extra problems (owner No, model Yes)": [r for r in gold if not gold[r]["has_problem"] and preds[r]["has_problem"]],
        "Different categories (both Yes)": [r for r in both_yes if gold[r]["cats"] != preds[r]["cats"]],
    }
    md = [f"# {args.experiment} errors ({cfg['set']} set, {cfg['model']}, {cfg['prompt_version']} / {cfg['prompt_hash']})", ""]
    for title, rids in groups.items():
        md += [f"## {title}: {len(rids)}", ""]
        for rid in sorted(rids):
            g, p = gold[rid]["cats"], preds[rid]["cats"]
            why = ""
            if title.startswith("Different"):
                parts = []
                if g - p:
                    parts.append("missing " + ";".join(sorted(g - p)))
                if p - g:
                    parts.append("extra " + ";".join(sorted(p - g)))
                why = ", ".join(parts)
            md += [entry(rid, why or title.split(" (")[0].lower()), ""]
    (out_dir / "errors.md").write_text("\n".join(md))

    # Translations: model vs the Sonnet reference used on the label sheet.
    tr_md = [f"# {args.experiment} translations vs Sonnet reference", ""]
    for rid in sorted(gold):
        body, ref = text_of(rid)
        p = preds[rid]
        if ref or not p["is_english"]:
            tr_md += [f"### {rid} ({p['language'] or 'English per model'})",
                      f"- Original: {' '.join(body.split())}",
                      f"- Sonnet: {' '.join((ref or '(treated as English)').split())}",
                      f"- {cfg['model']}: {' '.join((p['translation'] or '(treated as English)').split())}", ""]
    (out_dir / "translations.md").write_text("\n".join(tr_md))

    # Console summary
    l1 = layer1
    print(f"{args.experiment} on {cfg['set']} ({len(gold)} reviews)")
    print(f"  Problem detection: recall {pct(l1['recall'])} (95% CI {pct(l1['recall_95ci'][0])}-{pct(l1['recall_95ci'][1])}), "
          f"precision {pct(l1['precision'])} (95% CI {pct(l1['precision_95ci'][0])}-{pct(l1['precision_95ci'][1])}); "
          f"TP {tp} FN {fn} FP {fp} TN {tn}")
    a = metrics["layer2_all_category_labels"]
    t = metrics["category_match_rate"]
    print(f"  Category match rate: {pct(t['rate'])} ({t['reached']}/{t['of']}, 95% CI "
          f"{pct(t['rate_95ci'][0])}-{pct(t['rate_95ci'][1])}); not reached: {t['not_reached']}")
    print(f"  All category labels: recall {pct(a['recall'])}, precision {pct(a['precision'])}; "
          f"exact match when both Yes: {exact}/{len(both_yes)}")
    print("  Per area:      " + " | ".join(f"{k} R {pct(v['recall'])} P {pct(v['precision'])} (n={v['labeled']})"
                                         for k, v in per_area.items()))
    print("  Per category (owner count / model count / both):")
    for k, v in per_category.items():
        if v["labeled"] or v["predicted"]:
            print(f"    {k}: {v['labeled']:2d} / {v['predicted']:2d} / {v['tp']:2d}   R {pct(v['recall'])}  P {pct(v['precision'])}")
    print(f"  Wrote metrics.json, errors.md, translations.md to {out_dir}")


if __name__ == "__main__":
    main()
