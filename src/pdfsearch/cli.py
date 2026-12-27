"""Command-line interface."""
import argparse
import os
import sqlite3
import sys
import warnings
from pathlib import Path

from . import __version__, store
from .query import prefix_query
from .render import format_hit

warnings.filterwarnings("ignore")  # silence third-party deprecation noise

DESCRIPTION = """Private, local, searchable PDF archive. Text is kept verbatim.
Data lives in ~/.pdfsearch (override with PDFSEARCH_HOME). Nothing leaves this machine."""


def find_pdfs(path: Path):
    """A file is used as given; a folder is searched recursively for *.pdf (any letter case)."""
    if path.is_dir():
        return sorted(f for f in path.rglob("*") if f.is_file() and f.suffix.lower() == ".pdf")
    return [path]


def cmd_add(a):
    added = skipped = failed = 0
    with store.open_archive() as con:
        for p in map(Path, a.paths):
            files = find_pdfs(p)
            if p.is_dir() and not files:
                print(f"warning: no PDF files found in folder: {p}", file=sys.stderr)
            for f in files:
                try:
                    status, did, pages, ocr = store.add_pdf(con, f)
                except Exception as e:  # keep going on a bad file
                    print(f"error: {f}: {e}", file=sys.stderr)
                    failed += 1
                    continue
                if status == "duplicate":
                    print(f"skip (already indexed): {f}")
                    skipped += 1
                elif status == "encrypted":
                    print(f"skip (password protected): {f}")
                    skipped += 1
                else:
                    print(f"[{did}] {f.name}: {pages} pages ({ocr} OCR'd)")
                    added += 1
    print(f"done: {added} added, {skipped} skipped, {failed} failed")
    if failed and not added:
        sys.exit(1)


def cmd_search(a):
    query = prefix_query(a.query) if a.prefix else a.query
    try:
        with store.open_archive() as con:
            rows = store.search(con, query, a.n) if a.short else store.search_pages(con, query, a.n)
    except sqlite3.OperationalError as e:
        sys.exit(f"bad query ({e}). Quote phrases and codes containing '-', "
                 "e.g. '\"INV-2026-0042\"'")
    if not rows:
        print("no matches")
    for did, name, page, text in rows:
        if a.short:
            print(f"[{did}] {name} p.{page}\n    {text.replace(chr(10), ' ')}")
        else:
            print(format_hit(did, name, page, text, context=a.context, full=a.full))
            print()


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

    s = sp.add_parser("add", help="import PDFs: file paths and/or folders (searched recursively)")
    s.add_argument("paths", nargs="+")
    s.set_defaults(func=cmd_add)

    s = sp.add_parser("search", help='full-text search ("phrase", a AND b, pre*)')
    s.add_argument("query")
    s.add_argument("-n", type=int, default=20, help="max results (default 20)")
    s.add_argument("--prefix", action="store_true",
                   help="match every word as a prefix (consult -> consulting)")
    s.add_argument("-C", "--context", type=int, default=4, metavar="LINES",
                   help="lines of surrounding text to print around each match (default 4)")
    s.add_argument("--full", action="store_true", help="print the whole page for each match")
    s.add_argument("--short", action="store_true", help="one short snippet per match")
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
