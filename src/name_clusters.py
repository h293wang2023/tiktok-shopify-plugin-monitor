"""Draft a name, definition and examples for each snippet cluster (Sonnet).

All clusters go into one call, so the model can also point out clusters that overlap
or mix unrelated problems. The drafts are suggestions for the owner, who sets the
final category list by hand.

Usage:
  python src/name_clusters.py --run kmeans-k12
"""

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
MODEL = "claude-sonnet-5-5"
PROMPT_VERSION = "names-v1"

SYSTEM_PROMPT = """You help a product manager design an issue taxonomy for the TikTok app \
on the Shopify App Store, which lets merchants connect their store to TikTok to run ads \
and sell on TikTok Shop.

You get problem snippets extracted from merchant reviews, already grouped by an automatic \
clustering step. Each snippet carries the ID of its review. For every group, draft:
- name: 2-5 words, plain product language (e.g. "Catalog sync failures")
- definition: one sentence saying which problems belong in the group
- scope: "plugin" if the problems are failures in the integration itself (installation, \
account connection, catalog sync, pixel and event tracking, order sync, shop creation, the \
app's own UI); "non-plugin" if they are TikTok platform policy or operations (account or \
business review, category approval, payouts, refunds, support response, email volume, ad \
costs or results); "mixed" if the group holds both
- example_review_ids: 2-3 review IDs from this group whose snippets best show the definition
- note: one sentence on anything the product manager should check, such as snippets that \
do not fit, a group that mixes unrelated problems, or overlap with another group (name its \
cluster number). Empty string if nothing stands out.

Describe only what the snippets say. Do not guess at causes."""


class ClusterDraft(BaseModel):
    cluster: int
    name: str
    definition: str
    scope: Literal["plugin", "non-plugin", "mixed"]
    example_review_ids: list[int]
    note: str


class Drafts(BaseModel):
    clusters: list[ClusterDraft]


SCHEMA = """
CREATE TABLE IF NOT EXISTS cluster_drafts (
    run_id         TEXT NOT NULL,
    model          TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    drafts_json    TEXT NOT NULL,
    created_at     TEXT NOT NULL,
    PRIMARY KEY (run_id, model, prompt_version)
);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", default="kmeans-k12", help="clustering run to name")
    args = parser.parse_args()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    rows = conn.execute(
        "SELECT cluster, review_id, snippet FROM clusters WHERE run_id = ? "
        "ORDER BY cluster, review_id, snippet_idx",
        (args.run,),
    ).fetchall()
    if not rows:
        raise SystemExit(f"No clustering run named {args.run}")

    members: dict[int, set[int]] = {}
    lines = []
    for cluster, review_id, snippet in rows:
        if cluster not in members:
            lines.append(f"\n## Cluster {cluster}")
            members[cluster] = set()
        members[cluster].add(review_id)
        lines.append(f"- [{review_id}] {snippet}")

    load_dotenv(ROOT / ".env")
    client = anthropic.Anthropic()
    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": "\n".join(lines).strip()}],
        output_format=Drafts,
    )
    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise SystemExit(f"No drafts returned (stop_reason={response.stop_reason})")

    drafts = response.parsed_output.clusters
    # Keep only example IDs that really belong to the cluster.
    for d in drafts:
        bad = [i for i in d.example_review_ids if i not in members.get(d.cluster, set())]
        if bad:
            print(f"  cluster {d.cluster}: dropped example IDs not in the cluster: {bad}")
        d.example_review_ids = [i for i in d.example_review_ids if i not in bad]
    missing = set(members) - {d.cluster for d in drafts}
    if missing:
        print(f"  warning: no draft for clusters {sorted(missing)}")

    conn.execute(
        "INSERT OR REPLACE INTO cluster_drafts VALUES (?, ?, ?, ?, ?)",
        (args.run, response.model, PROMPT_VERSION,
         json.dumps([d.model_dump() for d in drafts]),
         datetime.now(timezone.utc).isoformat(timespec="seconds")),
    )
    conn.commit()
    usage = response.usage
    cost = usage.input_tokens * 2 / 1e6 + usage.output_tokens * 10 / 1e6
    print(f"Drafted {len(drafts)} clusters with {response.model}. Tokens in/out: "
          f"{usage.input_tokens}/{usage.output_tokens} (~${cost:.3f} at Sonnet 5.5 list price)")
    for d in sorted(drafts, key=lambda d: d.cluster):
        print(f"\n[{d.cluster}] {d.name} ({d.scope})\n    {d.definition}"
              f"\n    examples: {d.example_review_ids}" + (f"\n    note: {d.note}" if d.note else ""))


if __name__ == "__main__":
    main()
