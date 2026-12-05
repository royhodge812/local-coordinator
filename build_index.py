#!/usr/bin/env python3
"""M3: build a lightweight FTS5 index over the backup's knowledge text.
Sources: /home/muse/m3/sources (seed memory, seed kit, checkpoint parts 01-03,
spaces MANIFEST). Chunked into ~500-word passages. Index only - no media.
"""
import os, re, sqlite3, sys, time

SRC = "/home/muse/m3/sources"
DB = "/home/muse/m3/index.db"
MAX_WORDS = 500

def chunks_for(path, text):
    """Split text into passages on blank lines/headings, cap ~MAX_WORDS each."""
    # Normalize: strip markdown images/links noise lightly, keep text.
    paras = re.split(r"\n\s*\n", text)
    out, cur, cur_words = [], [], 0
    for p in paras:
        p = p.strip()
        if not p:
            continue
        w = len(p.split())
        if cur and cur_words + w > MAX_WORDS:
            out.append("\n\n".join(cur))
            cur, cur_words = [], 0
        cur.append(p)
        cur_words += w
    if cur:
        out.append("\n\n".join(cur))
    return out

def main():
    t0 = time.time()
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    con.execute("CREATE VIRTUAL TABLE docs USING fts5(source, chunk_id, body, tokenize='unicode61 remove_diacritics 1')")
    con.execute("CREATE TABLE meta(k TEXT PRIMARY KEY, v TEXT)")
    nfiles = nchunks = 0
    for root, dirs, files in os.walk(SRC):
        dirs.sort()
        for fn in sorted(files):
            if not fn.lower().endswith((".md", ".txt")):
                continue
            path = os.path.join(root, fn)
            rel = os.path.relpath(path, SRC)
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            except OSError as e:
                print(f"SKIP {rel}: {e}", file=sys.stderr)
                continue
            if not text.strip():
                continue
            nfiles += 1
            for i, ch in enumerate(chunks_for(path, text)):
                con.execute("INSERT INTO docs(source, chunk_id, body) VALUES (?,?,?)",
                            (rel, i, ch))
                nchunks += 1
    con.execute("INSERT INTO meta VALUES ('built', ?)", (time.strftime("%Y-%m-%d %H:%M:%S %Z"),))
    con.execute("INSERT INTO meta VALUES ('files', ?)", (str(nfiles),))
    con.execute("INSERT INTO meta VALUES ('chunks', ?)", (str(nchunks),))
    con.commit()
    # Quick self-check: family facts must be findable.
    for q in ["Zeke", "Natasha", "Roy Albert Hodge"]:
        rows = con.execute(
            "SELECT source, substr(body,1,90) FROM docs WHERE docs MATCH ? ORDER BY rank LIMIT 3",
            (q,)).fetchall()
        print(f"-- {q}: {len(rows)} hits")
        for s, b in rows:
            print(f"   [{s}] {b!r}")
    con.execute("INSERT INTO meta VALUES ('db_bytes', ?)", (str(os.path.getsize(DB)),))
    con.commit()
    con.close()
    print(f"INDEXED files={nfiles} chunks={nchunks} db={os.path.getsize(DB)} bytes in {time.time()-t0:.1f}s")

if __name__ == "__main__":
    main()
