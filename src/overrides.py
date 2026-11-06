"""Owner corrections to production classification results.

The classifier's own results stay untouched in the database; these corrections are applied
on top when building reports, summaries and the dashboard. Each row records who decided and
why. File: data/label_overrides.csv (review_id, has_problem, categories, reason, decided_by,
date); categories are separated by ";".
"""

import csv
from pathlib import Path

PATH = Path(__file__).parent.parent / "data" / "label_overrides.csv"


def load() -> dict:
    """review_id -> (has_problem, [categories])."""
    if not PATH.exists():
        return {}
    with PATH.open() as f:
        return {int(r["review_id"]): (r["has_problem"] == "1",
                                      [c for c in r["categories"].split(";") if c])
                for r in csv.DictReader(f)}
