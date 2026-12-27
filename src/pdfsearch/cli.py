"""Command-line interface."""
import argparse
import os
import sqlite3
import sys
import warnings
from pathlib import Path

from . import __version__, store
from .query import prefix_query

warnings.filterwarnings("ignore")  # silence third-party deprecation noise

DESCRIPTION = """Private, local, searchable PDF archive. Text is kept verbatim.
Data lives in ~/.pdfsearch (override with PDFSEARCH_HOME). Nothing leaves this machine."""


def cmd_add(a):
    with store.open_archive() as con:
        for p in map(Path, a.paths):
            for f in (sorted(p.rglob("*.pdf")) if p.is_dir() else [p]):
                try:
                    status, did, pages, ocr = store.add_pdf(con, f)
                except Exception as e:  # keep going on a bad file
                    print(f"error: {f}: {e}", file=sys.stderr)
                    continue
                if status == "duplicate":
                    print(f"skip (already indexed): {f}")
                elif status == "encrypted":
                    print(f"skip (password protected): {f}")
                else:
                    print(f"[{did}] {f.name}: {pages} pages ({ocr} OCR'd)")


def cmd_search(a):
    query = prefix_query(a.query) if a.prefix else a.query
    try:
        with store.open_archive() as con:
            rows = store.search(con, query, a.n)
    except sqlite3.OperationalError as e:
        sys.exit(f"bad query ({e}). Quote phrases and codes containing '-', "
                 "e.g. '\"INV-2026-0042\"'")
    for did, name, page, snip in rows:
        print(f"[{did}] {name} p.{page}\n    {snip.replace(chr(10), ' ')}")
    if not rows:
        print("no matches")


def cmd_list(a):
    with store.open_archive() as con:
        rows = store.list_docs(con)
    for did, name, pages, added in rows:
        print(f"[{did}] {name}  ({pages} pp, added {added})")


def cmd_show(a):
    with store.open_archive() as con:
        rows = store.pages_of(con, a.id, a.page)
    for page, text in rows:
        print(f"--- page {page} ---\n{text}\n")


def cmd_open(a):
    with store.open_archive() as con:
        print(store.stored_path(con, a.id) or "not found")


def cmd_rm(a):
    with store.open_archive() as con:
        removed = store.remove(con, a.id)
    if not removed:
        sys.exit("not found")
    print("deleted")


def cmd_export(a):
    with store.open_archive() as con:
        rows = store.pages_of(con, a.id)
    out = "\n\n".join(f"--- page {p} ---\n{t}" for p, t in rows)
    if a.output:
        Path(a.output).write_text(out, encoding="utf-8")
        os.chmod(a.output, 0o600)
    else:
        print(out)


def build_parser():
    ap = argparse.ArgumentParser(prog="pdfsearch", description=DESCRIPTION)
    ap.add_argument("--version", action="version", version=f"pdfsearch {__version__}")
    sp = ap.add_subparsers(dest="cmd", required=True, metavar="command")

    s = sp.add_parser("add", help="import PDFs (files or folders)")
    s.add_argument("paths", nargs="+")
    s.set_defaults(func=cmd_add)

    s = sp.add_parser("search", help='full-text search ("phrase", a AND b, pre*)')
    s.add_argument("query")
    s.add_argument("-n", type=int, default=20, help="max results (default 20)")
    s.add_argument("--prefix", action="store_true",
                   help="match every word as a prefix (consult -> consulting)")
    s.set_defaults(func=cmd_search)

    s = sp.add_parser("list", help="list documents")
    s.set_defaults(func=cmd_list)

    s = sp.add_parser("show", help="print extracted text of a document")
    s.add_argument("id", type=int)
    s.add_argument("-p", "--page", type=int)
    s.set_defaults(func=cmd_show)

    s = sp.add_parser("open", help="print the path of the stored original PDF (does not open it)")
    s.add_argument("id", type=int)
    s.set_defaults(func=cmd_open)

    s = sp.add_parser("rm", help="delete a document and its stored copy")
    s.add_argument("id", type=int)
    s.set_defaults(func=cmd_rm)

    s = sp.add_parser("export", help="write extracted text to a .txt file or stdout")
    s.add_argument("id", type=int)
    s.add_argument("-o", "--output")
    s.set_defaults(func=cmd_export)
    return ap


def main(argv=None):
    # Windows consoles default to a legacy codepage; never crash on non-Latin text.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
