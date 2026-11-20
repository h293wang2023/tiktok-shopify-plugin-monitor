"""Cut the fetched help center pages into passages and embed them (Ask AI RAG).

Reads `help_pages` (from `src/fetch_help_pages.py`), removes page furniture
(breadcrumbs, "Updated at", "Previous / Next", sign-up boxes), cuts the pages into
passages by section (each passage starts with "Page › Section › Subsection"; short
neighbouring sections share a passage, long ones are split), and embeds each passage with a small local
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
MAX_WORDS = 300
SHORT_WORDS = 80  # a section shorter than this may share a passage with its neighbour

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
HEADING_RE = re.compile(r"^(#{1,6}) +(.*)$")
DROP_EXACT = {"Show more", "Show less", "Is the content above helpful?", "Updated at:",
              "Sign up", "Or", "Sign up with TikTok"}
DROP_PREFIX = ("Updated at", "Last updated", "Subscribe to emails")
SEP = " › "
# sections that are page navigation or sign-up boxes, not help content
SKIP_SECTIONS = {"In this section", "On this page", "Get started today", "Create your account",
                 "Related content"}


def clean_lines(text):
    """Drop page furniture: breadcrumb, dates, "Previous / Next" links, sign-up boxes."""
    lines = text.splitlines()
    out, skip_next = [], False
    for i, line in enumerate(lines):
        if skip_next:
            skip_next = False
            continue
        if i == 0 and ("›" in line or line.lstrip("- ").startswith("Advertisers /")):
            continue  # breadcrumb
        if line in ("Previous", "Next"):
            skip_next = True  # the following line is the linked page's title
            continue
        if line.startswith(DROP_PREFIX) or DATE_RE.match(line) or line in DROP_EXACT:
            continue
        if out and out[-1] == "-":
            out[-1] = f"- {line}"  # a list mark the browser put on its own line
            continue
        out.append(line)
    return out


# TikTok for Business guides put their main sections in h3, below an h2 intro box ("TikTok Shopify
# ad terms"), so h3 would wrongly sit under that box. On those pages h3 counts as h2, h4-h5 as h3.
LEVEL_MAP = {"ads.tiktok.com/business": {3: 2, 4: 3, 5: 3}}


def sections(lines, page_title, url=""):
    """Split a page at its headings. Returns [(path, body_lines)], path = headings above the body."""
    remap = next((m for k, m in LEVEL_MAP.items() if k in url), {})
    stack, out, body = [], [], []

    def flush():
        if body:
            out.append((tuple(h for _, h in stack), list(body)))
            body.clear()

    for line in lines:
        m = HEADING_RE.match(line)
        if not m:
            body.append(line)
            continue
        level, title = len(m.group(1)), m.group(2).strip()
        level = remap.get(level, level)
        if not title or title == page_title:
            continue  # empty heading, or the page title (already in front of every passage)
        flush()
        while stack and stack[-1][0] >= level:
            stack.pop()
        stack.append((level, title))
    flush()
    out = [(p, b) for p, b in out if not (p and p[-1] in SKIP_SECTIONS)]
    # a short intro ("Choose the path that works best:") goes with the subsection that follows it
    merged = []
    for path, body in out:
        if merged:
            prev_path, prev_body = merged[-1]
            if words(prev_body) < 40 and path[:len(prev_path)] == prev_path and len(path) > len(prev_path):
                merged[-1] = (path, prev_body + body)
                continue
        merged.append((path, body))
    return merged


def words(lines):
    return sum(len(l.split()) for l in lines)


def split_long(lines):
    """A section over MAX_WORDS -> parts of about TARGET_WORDS, cut between lines."""
    parts, cur = [], []
    for line in lines:
        if cur and (words(cur) >= TARGET_WORDS or words(cur) + len(line.split()) > MAX_WORDS):
            parts.append(cur)
            cur = []
        cur.append(line)
    if cur:
        if parts and words(cur) < 40:
            parts[-1].extend(cur)
        else:
            parts.append(cur)
    return parts


def pack(page_title, secs):
    """Sections -> passages, each a (header, body) pair. The header "Page › Section › Subsection"
    goes in front of the passage so it reads on its own. Short neighbouring sections under the same
    parent heading share a passage (header = the parent; each keeps its own heading as a line, so a
    FAQ question stays with its answer). A section over MAX_WORDS is split into parts that repeat
    its header."""
    groups = []  # {"parent": path or None, "items": [(path, body)], "header": str or None}
    for path, body in secs:
        if words(body) > MAX_WORDS:
            parts = split_long(body)
            for n, part in enumerate(parts, 1):
                head = SEP.join((page_title, *path)) + f" (part {n} of {len(parts)})"
                groups.append({"parent": None, "items": [(path, part)], "header": head})
            continue
        parent = path[:-1] if path else None
        last = groups[-1] if groups else None
        if (last and path and last["parent"] == parent
                and words(last["items"][-1][1]) < SHORT_WORDS and words(body) < SHORT_WORDS
                and sum(words(b) for _, b in last["items"]) + words(body) <= TARGET_WORDS):
            last["items"].append((path, body))
            continue
        groups.append({"parent": parent, "items": [(path, body)], "header": None})
    passages = []
    for g in groups:
        if g["header"]:
            header, body = g["header"], g["items"][0][1]
        elif len(g["items"]) == 1:
            path, body = g["items"][0]
            header = SEP.join((page_title, *path))
        else:
            header = SEP.join((page_title, *g["parent"]))
            body = [line for path, b in g["items"] for line in (path[-1], *b)]
        passages.append((header, "\n".join(body)))
    return passages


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
        secs = sections(clean_lines(text), title, url)
        for seq, (header, body) in enumerate(pack(title, secs), 1):
            records.append((f"{row_id}-{seq}", row_id, seq, title, url, f"{header}\n\n{body}"))
    model = load_model()
    # the passage starts with its heading path, so the page and section context is embedded too
    vecs = model.encode([r[5] for r in records],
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
