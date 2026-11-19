"""Cut the fetched help center pages into passages and embed them (Ask AI RAG).

Reads `help_pages` (from `src/fetch_help_pages.py`), removes page furniture
(breadcrumbs, "Updated at", "Previous / Next"), packs consecutive lines into
passages of about TARGET_WORDS words, and embeds each passage with a small local
English embedding model. Stores everything in `help_chunks` in `data/reviews.db`.

Why this embedding model and not the clustering one: the clustering model
(paraphrase-multilingual-MiniLM-L12-v2) reads at most 128 tokens and cuts off the
rest, too short for a passage. Help center pages and Ask AI questions are English
only (owner decision D6), so an English model that reads 512 tokens fits better.

Usage:
  python src/help_chunks.py                       # build passages and embeddings
  python src/help_chunks.py --search "question"   # show the top passages for a question
"""

import argparse
import re
import sqlite3
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "data" / "reviews.db"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "  # bge convention
TARGET_WORDS = 180
MAX_WORDS = 260

SCHEMA = """
CREATE TABLE IF NOT EXISTS help_chunks (
    chunk_id    TEXT PRIMARY KEY,   -- '<row_id>-<seq>'
    row_id      INTEGER NOT NULL,   -- help_pages.row_id
    seq         INTEGER NOT NULL,
    page_title  TEXT,
    url         TEXT,
    words       INTEGER,
    text        TEXT,
    embed_model TEXT,
    embedding   BLOB                -- float32, normalized
)
"""

DATE_RE = re.compile(r"^\d{1,2}/\d{1,2}/\d{4}$")
DROP_EXACT = {"Show more", "Show less", "Is the content above helpful?", "AI Summary", "Overview"}


def clean_lines(text, page_title):
    lines = text.splitlines()
    out, skip_next = [], False
    for i, line in enumerate(lines):
        if skip_next:
            skip_next = False
            continue
        if i == 0 and ("›" in line or line.startswith("Advertisers /")):
            continue  # breadcrumb
        if line in ("Previous", "Next"):
            skip_next = True  # the following line is the linked page's title
            continue
        if line.startswith(("Updated at", "Last updated")) or DATE_RE.match(line):
            continue
        if line in DROP_EXACT or line == page_title:
            continue
        out.append(line)
    return out


def pack(lines):
    """Consecutive lines -> passages of about TARGET_WORDS words (a long line stays whole)."""
    chunks, cur, n = [], [], 0
    for line in lines:
        w = len(line.split())
        if cur and (n >= TARGET_WORDS or n + w > MAX_WORDS):
            chunks.append(cur)
            cur, n = [], 0
        cur.append(line)
        n += w
    if cur:
        if chunks and n < 40:  # fold a tiny tail into the previous passage
            chunks[-1].extend(cur)
        else:
            chunks.append(cur)
    return ["\n".join(c) for c in chunks]


def load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBED_MODEL)


def build(con):
    con.execute("DROP TABLE IF EXISTS help_chunks")
    con.execute(SCHEMA)
    rows = con.execute(
        "SELECT row_id, page_title, final_url, text FROM help_pages "
        "WHERE duplicate_of IS NULL ORDER BY row_id").fetchall()
    records = []
    for row_id, title, url, text in rows:
        for seq, passage in enumerate(pack(clean_lines(text, title)), 1):
            records.append((f"{row_id}-{seq}", row_id, seq, title, url, passage))
    model = load_model()
    # the page title goes in front so a passage keeps its context
    vecs = model.encode([f"{r[3]}\n{r[5]}" for r in records],
                        normalize_embeddings=True, batch_size=16, show_progress_bar=False)
    for r, v in zip(records, vecs):
        con.execute("INSERT INTO help_chunks VALUES (?,?,?,?,?,?,?,?,?)",
                    (*r[:5], len(r[5].split()), r[5], EMBED_MODEL, v.astype(np.float32).tobytes()))
    con.commit()
    words = [len(r[5].split()) for r in records]
    print(f"{len(records)} passages from {len(rows)} pages; words per passage: "
          f"median {int(np.median(words))}, min {min(words)}, max {max(words)}")


def search(con, question, k=5, model=None):
    """Top-k passages for a question: list of (score, chunk_id, page_title, url, text)."""
    model = model or load_model()
    q = model.encode([QUERY_PREFIX + question], normalize_embeddings=True)[0]
    rows = con.execute("SELECT chunk_id, page_title, url, text, embedding FROM help_chunks").fetchall()
    mat = np.stack([np.frombuffer(r[4], dtype=np.float32) for r in rows])
    scores = mat @ q  # cosine similarity (vectors are normalized)
    top = np.argsort(-scores)[:k]
    return [(float(scores[i]), *rows[i][:4]) for i in top]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--search")
    ap.add_argument("-k", type=int, default=5)
    args = ap.parse_args()
    con = sqlite3.connect(DB_PATH)
    if args.search:
        for score, cid, title, _url, text in search(con, args.search, args.k):
            print(f"\n[{score:.3f}] {cid}  {title}\n{text[:400]}")
    else:
        build(con)


if __name__ == "__main__":
    main()
