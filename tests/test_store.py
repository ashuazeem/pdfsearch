import os
import sqlite3
import stat
import sys

import pymupdf
import pytest

from pdfsearch import store


def test_add_multipage_and_page_numbers(con, make_pdf):
    pdf = make_pdf("a.pdf", "first page about apples and pears", "second page about oranges")
    status, did, pages, ocr = store.add_pdf(con, pdf)
    assert (status, pages, ocr) == ("added", 2, 0)
    assert store.search(con, "oranges")[0][:3] == (did, "a.pdf", 2)
    assert store.search(con, "apples")[0][2] == 1


def test_duplicate_is_skipped(con, make_pdf):
    p = make_pdf("a.pdf", "some searchable content here")
    assert store.add_pdf(con, p)[0] == "added"
    assert store.add_pdf(con, p)[0] == "duplicate"
    assert len(store.list_docs(con)) == 1


def test_whole_word_matching_by_default(con, make_pdf):
    store.add_pdf(con, make_pdf("a.pdf", "Invoice INV-2026-0042 for consulting services"))
    assert store.search(con, "consult") == []          # whole words only
    assert store.search(con, "consult*")               # explicit prefix
    assert store.search(con, '"INV-2026-0042"')        # codes with '-' must be quoted


def test_unicode_indic_text_is_searchable(con):
    store.insert_document(con, "doc.pdf", "x" * 64, ["सूची नामावली भाग एक", "page two"], "/x")
    assert store.search(con, "नामावली")[0][2] == 1
    assert store.search(con, '"नामावली भाग"')


def test_scanned_page_falls_back_to_ocr(con, make_scanned_pdf, monkeypatch):
    monkeypatch.setattr(store, "ocr_page", lambda page: "OCR RECEIPT R-1001")
    status, _, pages, ocr = store.add_pdf(con, make_scanned_pdf("scan.pdf"))
    assert (status, pages, ocr) == ("added", 1, 1)
    assert store.search(con, '"R-1001"')


def test_text_pages_are_not_ocred(con, make_pdf, monkeypatch):
    def boom(page):
        raise AssertionError("OCR must not run on pages with a text layer")
    monkeypatch.setattr(store, "ocr_page", boom)
    store.add_pdf(con, make_pdf("a.pdf", "plenty of real text on this page"))


def test_missing_ocr_extra_degrades_gracefully(con, make_scanned_pdf, monkeypatch, capsys):
    import builtins

    from pdfsearch import ocr
    monkeypatch.setattr(ocr, "_engine", None)
    monkeypatch.setattr(ocr, "_warned", False)
    real_import = builtins.__import__

    def no_rapidocr(name, *a, **k):
        if name.startswith("rapidocr"):
            raise ImportError(name)
        return real_import(name, *a, **k)
    monkeypatch.setattr(builtins, "__import__", no_rapidocr)
    status, _, pages, _ = store.add_pdf(con, make_scanned_pdf("scan.pdf"))
    assert (status, pages) == ("added", 1)
    assert 'pip install "pdfsearch[ocr]"' in capsys.readouterr().err


def test_encrypted_pdf_is_skipped(con, tmp_path):
    d = pymupdf.open()
    d.new_page().insert_text((72, 100), "secret", fontsize=12)
    p = tmp_path / "enc.pdf"
    d.save(p, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="u", owner_pw="o")
    assert store.add_pdf(con, p)[0] == "encrypted"
    assert store.list_docs(con) == []


def test_remove_deletes_index_and_stored_copy(con, make_pdf):
    _, did, _, _ = store.add_pdf(con, make_pdf("a.pdf", "removable content in here"))
    stored = store.stored_path(con, did)
    assert os.path.exists(stored)
    assert store.remove(con, did) is True
    assert not os.path.exists(stored)
    assert store.search(con, "removable") == []
    assert store.remove(con, did) is False


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permission bits")
def test_archive_permissions_are_owner_only(con, archive, make_pdf):
    _, did, _, _ = store.add_pdf(con, make_pdf("a.pdf", "permission check text here"))

    def mode(p):
        return stat.S_IMODE(os.stat(p).st_mode)
    assert mode(archive) == 0o700
    assert mode(archive / "index.db") == 0o600
    assert mode(store.stored_path(con, did)) == 0o600


def test_bad_fts_syntax_raises(con):
    with pytest.raises(sqlite3.OperationalError):
        store.search(con, "INV-2026-0042")  # unquoted: '-' is an FTS operator
