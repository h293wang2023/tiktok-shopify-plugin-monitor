"""The data window: which months the dashboard and Ask AI cover, and which stored results they read.

One file, data/window.json, written by src/monthly_refresh.py. Product code reads it instead
of hard-coded dates: the count tool, the Ask AI review loader and prompt, and the dashboard
data export. Evaluation records (golden questions, answer keys, experiment results, the Ask AI
judge prompt) stay on the 12-month snapshot they were made on (owner, Dec 3, 2026).

Window rule (owner, Dec 3, 2026): it starts at November 2025 and grows by one month each month.
"""

import calendar
import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WINDOW_PATH = ROOT / "data" / "window.json"

# The snapshot every evaluation ran on; prompt text written then names these months.
SNAPSHOT_FIRST, SNAPSHOT_LAST = "2025-11", "2026-10"


def load() -> dict:
    return json.loads(WINDOW_PATH.read_text())


_w = load()
FIRST_MONTH, LAST_MONTH = _w["first_month"], _w["last_month"]
RUN = _w["classification_run"]  # production classification run under data/runs/
SUMMARY_EXPERIMENT = _w["summary_experiment"]  # Haiku summarize-v6 config under eval/experiments/


def month_end(month: str) -> str:
    y, m = map(int, month.split("-"))
    return f"{month}-{calendar.monthrange(y, m)[1]:02d}"


FIRST_DATE, LAST_DATE = FIRST_MONTH + "-01", month_end(LAST_MONTH)


def label(month: str) -> str:
    """'2026-10' -> 'October 2026'."""
    d = datetime.date.fromisoformat(month + "-01")
    return f"{d.strftime('%B')} {d.year}"


def next_month(month: str) -> str:
    y, m = map(int, month.split("-"))
    return f"{y + 1}-01" if m == 12 else f"{y}-{m + 1:02d}"


def months(first: str = FIRST_MONTH, last: str = LAST_MONTH) -> list:
    out, m = [], first
    while m <= last:
        out.append(m)
        m = next_month(m)
    return out


def localize(text: str) -> str:
    """Rewrite the snapshot's date wording in product prompt text to the current window."""
    if (FIRST_MONTH, LAST_MONTH) == (SNAPSHOT_FIRST, SNAPSHOT_LAST):
        return text
    pairs = [
        (f"{label(SNAPSHOT_FIRST)} to {label(SNAPSHOT_LAST)}", f"{label(FIRST_MONTH)} to {label(LAST_MONTH)}"),
        (f"ending {label(SNAPSHOT_LAST)}", f"ending {label(LAST_MONTH)}"),
        (f"{SNAPSHOT_FIRST} to {SNAPSHOT_LAST}", f"{FIRST_MONTH} to {LAST_MONTH}"),
    ]
    for old, new in pairs:
        text = text.replace(old, new)
    return text
