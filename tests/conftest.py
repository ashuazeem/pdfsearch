import pymupdf
import pytest


@pytest.fixture(autouse=True)
def archive(tmp_path, monkeypatch):
    """Every test gets its own empty archive; the real ~/.pdfsearch is never touched."""
    monkeypatch.setenv("PDFSEARCH_HOME", str(tmp_path / "archive"))
    return tmp_path / "archive"


@pytest.fixture
def make_pdf(tmp_path):
    def _make(name, *pages):
        d = pymupdf.open()
        for text in pages:
            d.new_page().insert_text((72, 100), text, fontsize=12)
        path = tmp_path / name
        d.save(path)
        return path
    return _make


@pytest.fixture
def make_scanned_pdf(tmp_path):
    """A PDF whose only content is an image, so it has no text layer."""
    def _make(name):
        src = pymupdf.open()
        src.new_page().insert_text((72, 100), "scanned page", fontsize=20)
        pix = src[0].get_pixmap(dpi=100)
        d = pymupdf.open()
        page = d.new_page(width=src[0].rect.width, height=src[0].rect.height)
        page.insert_image(page.rect, pixmap=pix)
        path = tmp_path / name
        d.save(path)
        return path
    return _make


@pytest.fixture
def con():
    """Open archive connection, closed at teardown (Windows cannot delete open files)."""
    from pdfsearch import store
    with store.open_archive() as connection:
        yield connection
