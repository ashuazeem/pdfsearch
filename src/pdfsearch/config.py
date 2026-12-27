"""Where the archive lives. Resolved at call time so tests can override PDFSEARCH_HOME."""
import os
from pathlib import Path

# Pages whose text layer is shorter than this are treated as scanned and sent to OCR.
MIN_TEXT_CHARS = 25


def home() -> Path:
    return Path(os.environ.get("PDFSEARCH_HOME") or Path.home() / ".pdfsearch")


def files_dir() -> Path:
    return home() / "files"


def db_path() -> Path:
    return home() / "index.db"
