"""SQLite (FTS5) archive: schema, import, search and delete."""
import contextlib
import hashlib
import os
import sqlite3
from pathlib import Path

from . import config
from .ocr import ocr_page

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs(
  id INTEGER PRIMARY KEY, name TEXT, sha256 TEXT UNIQUE, pages INTEGER,
  added TEXT DEFAULT CURRENT_TIMESTAMP, stored TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS page_fts USING fts5(
  text, doc UNINDEXED, page UNINDEXED, tokenize='unicode61 remove_diacritics 2');
"""


def connect() -> sqlite3.Connection:
    """Open the archive, creating it with owner-only permissions on first use."""
    config.home().mkdir(mode=0o700, parents=True, exist_ok=True)
    config.files_dir().mkdir(mode=0o700, exist_ok=True)
    os.chmod(config.home(), 0o700)
    is_new = not config.db_path().exists()
    con = sqlite3.connect(config.db_path())
    try:
        con.executescript(SCHEMA)
    except sqlite3.OperationalError as e:
        con.close()
        if "fts5" in str(e).lower():
            raise SystemExit("error: this Python's SQLite was built without FTS5. "
                             "Use the python.org / Homebrew / distro Python build.") from e
        raise
    if is_new:
        os.chmod(config.db_path(), 0o600)
    return con


@contextlib.contextmanager
def open_archive():
    """Context manager that always closes the connection (required for clean exit on Windows)."""
    con = connect()
    try:
        yield con
    finally:
        con.close()


def insert_document(con, name, sha, page_texts, stored) -> int:
    """Index already-extracted page texts. Returns the new document id."""
    cur = con.execute("INSERT INTO docs(name,sha256,pages,stored) VALUES(?,?,?,?)",
                      (name, sha, len(page_texts), str(stored)))
    for i, text in enumerate(page_texts, 1):
        con.execute("INSERT INTO page_fts(text,doc,page) VALUES(?,?,?)", (text, cur.lastrowid, i))
    con.commit()
    return cur.lastrowid


def add_pdf(con, path):
    """Import one PDF. Returns (status, doc_id, pages, ocr_pages); status is
    'added', 'duplicate' or 'encrypted'."""
    import pymupdf

    data = Path(path).read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if con.execute("SELECT 1 FROM docs WHERE sha256=?", (sha,)).fetchone():
        return "duplicate", None, 0, 0
    doc = pymupdf.open(stream=data, filetype="pdf")
    if doc.needs_pass:
        return "encrypted", None, 0, 0
    texts, ocr_count = [], 0
    for page in doc:
        text = page.get_text().strip()
        if len(text) < config.MIN_TEXT_CHARS:
            text = (text + "\n" + ocr_page(page)).strip()
            ocr_count += 1
        texts.append(text)
    stored = config.files_dir() / f"{sha}.pdf"
    stored.write_bytes(data)
    os.chmod(stored, 0o600)
    doc_id = insert_document(con, Path(path).name, sha, texts, stored)
    return "added", doc_id, len(texts), ocr_count


def search(con, query, limit=20):
    """Yield (doc_id, name, page, snippet). Raises sqlite3.OperationalError on bad syntax."""
    return con.execute(
        """SELECT d.id, d.name, p.page, snippet(page_fts,0,'>>','<<','…',14)
           FROM page_fts p JOIN docs d ON d.id=p.doc
           WHERE page_fts MATCH ? ORDER BY rank LIMIT ?""", (query, limit)).fetchall()


def search_pages(con, query, limit=20):
    """Like search(), but returns the whole page text with matches wrapped in >> <<."""
    return con.execute(
        """SELECT d.id, d.name, p.page, highlight(page_fts,0,'>>','<<')
           FROM page_fts p JOIN docs d ON d.id=p.doc
           WHERE page_fts MATCH ? ORDER BY rank LIMIT ?""", (query, limit)).fetchall()


def list_docs(con):
    return con.execute("SELECT id,name,pages,added FROM docs ORDER BY id").fetchall()


def pages_of(con, doc_id, page=None):
    q, args = "SELECT page,text FROM page_fts WHERE doc=?", [doc_id]
    if page is not None:
        q += " AND page=?"
        args.append(page)
    return con.execute(q + " ORDER BY page", args).fetchall()


def stored_path(con, doc_id):
    r = con.execute("SELECT stored FROM docs WHERE id=?", (doc_id,)).fetchone()
    return r[0] if r else None


def remove(con, doc_id) -> bool:
    stored = stored_path(con, doc_id)
    if stored is None:
        return False
    con.execute("DELETE FROM page_fts WHERE doc=?", (doc_id,))
    con.execute("DELETE FROM docs WHERE id=?", (doc_id,))
    con.commit()
    Path(stored).unlink(missing_ok=True)
    return True
