"""Summarize the fetched reviews: volume and low-star share per period, and languages.

Writes docs/data-stats.md and prints the same report.

Usage:
  python src/stats.py
"""

import sqlite3
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from lingua import LanguageDetectorBuilder

sys.path.insert(0, str(Path(__file__).parent))
from periods import CLUSTER_PERIODS, MVP_PERIODS, complete_periods, period_end  # noqa: E402

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
REPORT_PATH = ROOT / "docs" / "data-stats.md"
MIN_WORDS = 5


def pct(part: int, whole: int) -> str:
    return f"{100 * part / whole:.0f}%" if whole else "-"


def fmt(d: date) -> str:
    return d.strftime("%b %-d")


def main():
    conn = sqlite3.connect(DB_PATH)
    mvp = complete_periods(MVP_PERIODS)
    mvp_from, mvp_to = mvp[0], period_end(mvp[-1])
    cluster_from = complete_periods(CLUSTER_PERIODS)[0]

    lines = [
        "# Review data stats",
        "",
        f"Generated {date.today()} from `data/reviews.db`. "
        f"MVP window: {mvp_from} to {mvp_to} ({MVP_PERIODS} two-week periods). "
        "Reviews from the current, unfinished period are stored but not counted.",
        "",
        "## Reviews per period (all ratings)",
        "",
        "| Period | Reviews | With text | 1-2★ | 1-2★ share | 1-3★ | Avg rating |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    totals = Counter()
    for start in mvp:
        end = period_end(start)
        n, with_text, neg, low3, avg = conn.execute(
            """SELECT COUNT(*), SUM(body != ''), SUM(rating <= 2), SUM(rating <= 3),
                      AVG(rating)
               FROM reviews WHERE review_date BETWEEN ? AND ?""",
            (start.isoformat(), end.isoformat()),
        ).fetchone()
        totals.update(n=n, with_text=with_text or 0, neg=neg or 0, low3=low3 or 0)
        lines.append(
            f"| {fmt(start)} – {fmt(end)} | {n} | {with_text or 0} | {neg or 0} | "
            f"{pct(neg or 0, n)} | {low3 or 0} | {avg:.2f} |"
        )
    lines.append(
        f"| **Total** | **{totals['n']}** | **{totals['with_text']}** | **{totals['neg']}** | "
        f"**{pct(totals['neg'], totals['n'])}** | **{totals['low3']}** | |"
    )

    edited = conn.execute(
        "SELECT COUNT(*) FROM reviews WHERE is_edited AND review_date BETWEEN ? AND ?",
        (mvp_from.isoformat(), mvp_to.isoformat()),
    ).fetchone()[0]
    cluster_n, cluster_text = conn.execute(
        """SELECT COUNT(*), SUM(body != '') FROM reviews
           WHERE rating <= 3 AND review_date BETWEEN ? AND ?""",
        (cluster_from.isoformat(), mvp_to.isoformat()),
    ).fetchone()
    lines += [
        "",
        f"- Edited reviews in the MVP window: {edited}",
        f"- 1-3★ reviews for clustering ({cluster_from} to {mvp_to}): "
        f"{cluster_n}, of which {cluster_text} have text",
    ]

    # Language of each MVP-window review that has text. Reviews under MIN_WORDS words
    # ("good", "easy to set up") are too short to detect reliably and are counted apart.
    detector = LanguageDetectorBuilder.from_all_languages().build()
    rows = conn.execute(
        "SELECT body, rating FROM reviews WHERE body != '' AND review_date BETWEEN ? AND ?",
        (mvp_from.isoformat(), mvp_to.isoformat()),
    ).fetchall()
    langs, low_langs = Counter(), Counter()
    for body, rating in rows:
        if len(body.split()) < MIN_WORDS:
            name = f"Too short to tell (under {MIN_WORDS} words)"
        else:
            lang = detector.detect_language_of(body)
            name = lang.name.title() if lang else "Unknown"
        langs[name] += 1
        if rating <= 3:
            low_langs[name] += 1

    lines += [
        "",
        "## Languages (MVP window, reviews with text)",
        "",
        "Detected locally with `lingua`, a rough guide only: a few longer reviews are "
        "still misread (e.g. short English praise as Xhosa). The language shown on the "
        "dashboard will come from the classification call.",
        "",
        "| Language | Reviews | Share | Of which 1-3★ |",
        "| --- | ---: | ---: | ---: |",
    ]
    for name, n in langs.most_common():
        lines.append(f"| {name} | {n} | {pct(n, len(rows))} | {low_langs[name]} |")

    report = "\n".join(lines) + "\n"
    REPORT_PATH.write_text(report)
    print(report)
    print(f"Saved to {REPORT_PATH}")


if __name__ == "__main__":
    main()
