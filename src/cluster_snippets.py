"""Embed problem snippets locally and group similar ones into clusters.

Embeddings come from a small multilingual sentence-transformers model run on this
machine. Two methods are compared:
  - k-means for a range of k, scored by silhouette (how well separated the groups are)
  - HDBSCAN, which picks the number of groups itself and leaves outliers unassigned

Usage:
  python src/cluster_snippets.py --compare           # print scores for both methods
  python src/cluster_snippets.py --method kmeans --k 12   # save one clustering
  python src/cluster_snippets.py --method hdbscan --min-size 4
  python src/cluster_snippets.py --area tiktok_shop --compare   # one product area only
  python src/cluster_snippets.py --area tiktok_shop --method kmeans --k 8
"""

import argparse
import json
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import hdbscan
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
EMBED_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
SNIPPET_PROMPT_VERSION = "snippets-v2"
AREA_PROMPT_VERSION = "areas-v2"
SEED = 42

SCHEMA = """
CREATE TABLE IF NOT EXISTS clusters (
    run_id      TEXT NOT NULL,     -- e.g. "kmeans-k12"; one row per snippet per run
    review_id   INTEGER NOT NULL,
    snippet_idx INTEGER NOT NULL,  -- position of the snippet within its review
    snippet     TEXT NOT NULL,
    cluster     INTEGER NOT NULL,  -- -1 = HDBSCAN outlier
    created_at  TEXT NOT NULL,
    PRIMARY KEY (run_id, review_id, snippet_idx)
);
"""


def load_snippets(conn, area: str | None = None) -> list[tuple[int, int, str]]:
    if area:
        return conn.execute(
            "SELECT review_id, snippet_idx, snippet FROM snippet_areas "
            "WHERE prompt_version = ? AND area = ? ORDER BY review_id, snippet_idx",
            (AREA_PROMPT_VERSION, area),
        ).fetchall()
    rows = conn.execute(
        "SELECT review_id, problems_json FROM snippet_runs WHERE prompt_version = ? "
        "ORDER BY review_id",
        (SNIPPET_PROMPT_VERSION,),
    ).fetchall()
    return [(rid, i, s) for rid, pj in rows for i, s in enumerate(json.loads(pj))]


def embed(texts: list[str]) -> np.ndarray:
    model = SentenceTransformer(EMBED_MODEL)
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=False)


def kmeans_labels(vectors, k):
    return KMeans(n_clusters=k, random_state=SEED, n_init=10).fit_predict(vectors)


def hdbscan_labels(vectors, min_size):
    # Vectors are normalized, so euclidean distance ranks pairs like cosine distance.
    return hdbscan.HDBSCAN(min_cluster_size=min_size, metric="euclidean").fit_predict(vectors)


def compare(vectors):
    print("k-means (silhouette: higher = better separated, range -1 to 1)")
    n = len(vectors)
    ks = range(6, 19, 2) if n >= 150 else range(2, max(3, min(12, n // 5)) + 1)
    for k in ks:
        labels = kmeans_labels(vectors, k)
        sizes = sorted(Counter(labels).values(), reverse=True)
        print(f"  k={k:2d}  silhouette={silhouette_score(vectors, labels):.3f}  sizes={sizes}")
    print("HDBSCAN")
    for min_size in (3, 4, 5, 6):
        labels = hdbscan_labels(vectors, min_size)
        n = len(set(labels) - {-1})
        outliers = int((labels == -1).sum())
        clustered = labels != -1
        score = (silhouette_score(vectors[clustered], labels[clustered])
                 if n > 1 else float("nan"))
        sizes = sorted(Counter(labels[clustered]).values(), reverse=True)
        print(f"  min_size={min_size}  groups={n}  outliers={outliers}/{len(labels)}  "
              f"silhouette(clustered only)={score:.3f}  sizes={sizes}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--method", choices=["kmeans", "hdbscan"])
    parser.add_argument("--k", type=int, default=12)
    parser.add_argument("--min-size", type=int, default=4)
    parser.add_argument("--area", help="cluster only snippets assigned to this product area")
    args = parser.parse_args()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    snippets = load_snippets(conn, args.area)
    vectors = embed([s for _, _, s in snippets])
    print(f"{len(snippets)} snippets embedded with {EMBED_MODEL}")

    if args.compare or not args.method:
        compare(vectors)
        return

    if args.method == "kmeans":
        run_id, labels = f"kmeans-k{args.k}", kmeans_labels(vectors, args.k)
    else:
        run_id, labels = f"hdbscan-m{args.min_size}", hdbscan_labels(vectors, args.min_size)
    if args.area:
        run_id = f"{args.area}-{run_id}"

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn.execute("DELETE FROM clusters WHERE run_id = ?", (run_id,))
    conn.executemany(
        "INSERT INTO clusters VALUES (?, ?, ?, ?, ?, ?)",
        [(run_id, rid, idx, s, int(c), now) for (rid, idx, s), c in zip(snippets, labels)],
    )
    conn.commit()
    print(f"Saved run {run_id}: {len(set(labels) - {-1})} clusters")


if __name__ == "__main__":
    main()
