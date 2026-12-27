# Contributing

Thanks for helping! This project handles documents that may contain personal data, so
**never include real PDFs, names or ID numbers in issues, tests or pull requests**. Use
synthetic data (see `tests/conftest.py`).

## Setup

```bash
git clone https://github.com/ashuazeem/pdfsearch && cd pdfsearch
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest          # tests
ruff check .    # lint
```

## Pull requests

1. Open an issue first for anything bigger than a small fix.
2. Add or update tests; keep `pytest` and `ruff check .` green.
3. Add a line to `CHANGELOG.md` under *Unreleased*.
4. Keep the tool offline-only: no network calls, no telemetry.

## Layout

```
src/pdfsearch/
  cli.py      argument parsing and output
  store.py    SQLite FTS5 schema, import, search, delete
  ocr.py      local OCR for scanned pages
  query.py    query helpers
  config.py   archive location and constants
tests/        pytest suite (each test uses an isolated archive)
```

## Conduct

Be respectful and constructive. Harassment of any kind is not tolerated; maintainers may
remove comments or contributors that violate this.
