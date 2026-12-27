"""Local OCR for scanned pages (RapidOCR / ONNX Runtime). Nothing is sent over the network.

OCR is an optional extra: ``pip install "pdfsearch[ocr]"``. Without it, pages that have no
text layer are indexed as empty and a one-time warning is printed.
"""
import sys

_engine = None
_warned = False


def ocr_page(page) -> str:
    """Return the OCR text of a PyMuPDF page in reading order ('' if OCR is unavailable)."""
    global _engine, _warned
    if _engine is None:
        try:
            from rapidocr_onnxruntime import RapidOCR
        except ImportError:
            if not _warned:
                print("warning: scanned page found but OCR is not installed; "
                      'run: pip install "pdfsearch[ocr]"', file=sys.stderr)
                _warned = True
            return ""
        _engine = RapidOCR()
    result, _ = _engine(page.get_pixmap(dpi=200).tobytes("png"))
    if not result:
        return ""
    # reading order: top-to-bottom (15px line buckets), then left-to-right
    result.sort(key=lambda r: (round(r[0][0][1] / 15), r[0][0][0]))
    return "\n".join(r[1] for r in result)
