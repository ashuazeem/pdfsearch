# Changelog

All notable changes are documented here. Format: [Keep a Changelog](https://keepachangelog.com),
versioning: [SemVer](https://semver.org).

## [Unreleased]
### Added
- `search` now prints each match with the lines around it by default, so a whole entry is shown. Options: `-C N` (context lines), `--full` (whole page), `--short` (old one-line snippet).

### Changed
- `add` now finds `.PDF`/`.Pdf` files in folders (previously skipped on case-sensitive systems), warns on folders with no PDFs and prints a summary.
- README rewritten for first-time readers (plain-language intro, example session, per-OS install, troubleshooting).
- Documentation: how to point the tool at PDFs, install prerequisites, sample output, data location and deletion, Windows notes.

## [0.2.0] - 2026-12-27
### Added
- `--prefix` search option, `--version`, long option names (`--page`, `--output`).
- Test suite (query, storage, CLI), linting with ruff, CI on Linux, macOS and Windows; minimum Python is now 3.10.
- Windows and macOS support: UTF-8 console output, connections always closed, OS matrix in CI.
- `src/` package layout; contributing, security and issue templates.

### Changed
- OCR is now an optional extra: `pip install "pdfsearch[ocr]"`; without it, scanned pages are skipped with a warning.
- Split the single script into modules (`cli`, `store`, `ocr`, `query`, `config`).
- Archive location is read at call time, so tests and users can override `PDFSEARCH_HOME`.

## [0.1.0] - 2026-12-27
- Initial release: add / search / list / show / open / rm / export.
