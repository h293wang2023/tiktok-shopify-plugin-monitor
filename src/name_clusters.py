"""Draft a name, definition and examples for each snippet cluster (Sonnet).

Takes one clustering run per product area. All clusters go into one call, so the model
can also point out clusters that overlap or snippets that seem to sit in the wrong
area. The drafts are suggestions for the owner, who sets the final category list.

Usage:
  python src/name_clusters.py --runs tiktok_shop-kmeans-k7 app_setup-kmeans-k4 \
      marketing-kmeans-k2 general-kmeans-k2
"""

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
MODEL = "claude-sonnet-5-5"
PROMPT_VERSION = "names-v2"

AREA_NAMES = {
    "marketing": "Marketing",
    "tiktok_shop": "TikTok Shop",
    "app_setup": "App & account setup",
    "general": "General",
}

SYSTEM_PROMPT = """You help a product manager design an issue taxonomy for the TikTok app \
on the Shopify App Store, which connects a merchant's store to TikTok to run ads and \
sell on TikTok Shop.

Problems from merchant reviews are sorted into product areas:
- Marketing: TikTok ads through the app (pixel and events, catalog for ads, campaign \
creation, ad spend, ad results).
- TikTok Shop: selling on TikTok Shop (shop creation, verification, listings, product \
and order sync, shipping, payouts, promotions, policy enforcement).
- App & account setup: the app itself and linking Shopify to TikTok accounts, which \
affects both ads and shop (install, errors, interface, setup steps, account connection).
- General: problems with no context to tell the area (e.g. support with no topic).

Within each area, an automatic step grouped similar problem snippets. Each snippet \
carries the ID of its review. For every group, draft:
- name: 2-5 words, plain product language (e.g. "Catalog sync failures")
- definition: one sentence saying which problems belong in the group
- example_review_ids: 2-3 review IDs from this group whose snippets best show the definition
- note: one sentence on anything the product manager should check, such as snippets that \
seem to belong to another area or group (name it), a group that mixes unrelated \
problems and could be split, or a group that overlaps another and could be merged. \
Empty string if nothing stands out.

Describe only what the snippets say. Do not guess at causes."""


class GroupDraft(BaseModel):
    group: str
    name: str
    definition: str
    example_review_ids: list[int]
    note: str


class Drafts(BaseModel):
    groups: list[GroupDraft]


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


def area_of(run_id: str) -> str:
    return next(a for a in AREA_NAMES if run_id.startswith(f"{a}-"))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", nargs="+", required=True, help="one clustering run per area")
    args = parser.parse_args()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)

    # Group keys look like "tiktok_shop/3" so they stay unique across areas.
    members: dict[str, set[int]] = {}
    lines = []
    for run_id in args.runs:
        area = area_of(run_id)
        lines.append(f"\n# Area: {AREA_NAMES[area]}")
        rows = conn.execute(
            "SELECT cluster, review_id, snippet FROM clusters WHERE run_id = ? "
            "ORDER BY cluster, review_id, snippet_idx",
            (run_id,),
        ).fetchall()
        if not rows:
            raise SystemExit(f"No clustering run named {run_id}")
        for cluster, review_id, snippet in rows:
            key = f"{area}/{cluster}"
            if key not in members:
                lines.append(f"\n## Group {key}")
                members[key] = set()
            members[key].add(review_id)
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

    drafts = response.parsed_output.groups
    # Keep only example IDs that really belong to the group.
    for d in drafts:
        bad = [i for i in d.example_review_ids if i not in members.get(d.group, set())]
        if bad:
            print(f"  {d.group}: dropped example IDs not in the group: {bad}")
        d.example_review_ids = [i for i in d.example_review_ids if i not in bad]
    missing = set(members) - {d.group for d in drafts}
    if missing:
        print(f"  warning: no draft for groups {sorted(missing)}")

    run_set = "+".join(args.runs)
    conn.execute(
        "INSERT OR REPLACE INTO cluster_drafts VALUES (?, ?, ?, ?, ?)",
        (run_set, response.model, PROMPT_VERSION,
         json.dumps([d.model_dump() for d in drafts]),
         datetime.now(timezone.utc).isoformat(timespec="seconds")),
    )
    conn.commit()
    usage = response.usage
    cost = usage.input_tokens * 2 / 1e6 + usage.output_tokens * 10 / 1e6
    print(f"Drafted {len(drafts)} groups with {response.model}. Tokens in/out: "
          f"{usage.input_tokens}/{usage.output_tokens} (~${cost:.3f} at Sonnet 5.5 list price)")
    for d in drafts:
        print(f"\n[{d.group}] {d.name}\n    {d.definition}\n    examples: {d.example_review_ids}"
              + (f"\n    note: {d.note}" if d.note else ""))


if __name__ == "__main__":
    main()
