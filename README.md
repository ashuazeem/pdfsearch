# pdfsearch

[![CI](https://github.com/ashuazeem/pdfsearch/actions/workflows/ci.yml/badge.svg)](https://github.com/ashuazeem/pdfsearch/actions/workflows/ci.yml)

A local, offline command-line tool that turns folders of PDFs into a fast, full-text
searchable archive. Works on **Linux, macOS and Windows**.

- Reads each PDF's text layer directly; **OCRs scanned pages locally** (optional extra)
- Unicode-aware search for space-separated scripts (Latin, Devanagari, Arabic, Greek, ...); see [Languages](#languages)
- SQLite FTS5 index: fast on thousands of pages, no server, no cloud
- Results show the document, page number and a highlighted snippet
- **Nothing leaves your machine**: no network calls, no telemetry

## Install

Requires **Python 3.10+** and **git**. There is no PyPI release yet, so install from GitHub.

```bash
# 1. install pipx once (an installer that keeps command-line tools isolated)
python3 -m pip install --user pipx && python3 -m pipx ensurepath     # Windows: py -m pip install --user pipx

# 2. install pdfsearch (open a new terminal first so the PATH change applies)
pipx install "pdfsearch[ocr] @ git+https://github.com/ashuazeem/pdfsearch"
```

Prefer plain pip? `python3 -m pip install "pdfsearch[ocr] @ git+https://github.com/ashuazeem/pdfsearch"`
(Windows: `py -m pip install ...`).

Drop `[ocr]` for a much smaller install if your PDFs already contain text. Pages without a
text layer are then skipped, with a warning. Check it worked with `pdfsearch --version`.

| Platform | Notes |
|---|---|
| Linux / macOS | Works with the system or Homebrew Python. |
| Windows | Use Python from python.org or the Microsoft Store and run commands in PowerShell. Quote queries like `'"exact phrase"'` (single quotes outside, double quotes inside). Use `py -m ...` if `python3` is not found. |

## Adding your PDFs

`pdfsearch add` takes the location of your PDFs. Give it one or more **files** and/or
**folders**. A folder is searched recursively, including subfolders, for `.pdf` files (any
letter case). Other file types are ignored.

```bash
pdfsearch add statement.pdf                       # one file
pdfsearch add jan.pdf feb.pdf mar.pdf             # several files
pdfsearch add ~/Documents/contracts               # a whole folder, including subfolders
pdfsearch add ~/Downloads/*.pdf ~/Scans           # shell wildcards work (Linux, macOS)
pdfsearch add "My Files/Tax Returns"              # quote paths that contain spaces
```

On **Windows** (PowerShell) use normal Windows paths. Quote them if they contain spaces:

```powershell
pdfsearch add C:\Users\you\Downloads\statement.pdf
pdfsearch add "C:\Users\you\My Documents\Scans"
```

Running Linux inside WSL? Windows drives are under `/mnt/c/`, for example
`pdfsearch add /mnt/c/Users/you/Downloads`.

What to expect:
- Your original files are **copied** into the archive and are never modified or moved.
- The tool only reads what you point it at; it does not scan your disk or watch folders. Run
  `pdfsearch add` again whenever you have new files. Files already added are skipped
  (matched by content, not by name), so re-running on the same folder is safe.
- Password-protected PDFs are skipped. When it finishes it prints a summary such as
  `done: 12 added, 3 skipped, 0 failed`.
- Scanned pages are OCR'd automatically if the `[ocr]` extra is installed (the first scan
  takes a few seconds longer while the OCR engine starts).

## Quick start

```bash
pdfsearch add invoices.pdf reports/          # files and/or folders (see "Adding your PDFs")
pdfsearch search "contract"                  # whole-word search
pdfsearch search --prefix consult            # also matches consulting, consultant...
pdfsearch search '"INV-2026-0042"'           # codes containing '-' need quotes
pdfsearch search '"annual report" AND 2026'  # phrases, AND / OR / NOT
pdfsearch list
pdfsearch show 3 --page 2                    # extracted text of document 3, page 2
pdfsearch open 3                             # prints the path of the stored PDF (does not launch a viewer)
pdfsearch export 3 --output out.txt
pdfsearch rm 3
```

A search prints one line per matching page, with the match highlighted between `>>` and `<<`:

```
$ pdfsearch search '"INV-2026-0042"'
[1] invoices.pdf p.1
    Invoice >>INV-2026-0042<< for consulting services
```

`[1]` is the document id (use it with `show`, `open`, `export`, `rm`), then the file name and
page number. Only the 20 best matches are shown; use `-n 100` for more.

Run `pdfsearch --help` for all options. Set `PDFSEARCH_HOME` to keep the archive elsewhere
(default: `~/.pdfsearch`).

## Search syntax

Search matches **whole words**. Use `*` (or `--prefix`) for word beginnings. Wrap phrases and
codes that contain punctuation in double quotes. Combine terms with `AND`, `OR`, `NOT` and
parentheses. Text in other scripts must be searched in that script. Spelling variants
(common with transliterated text) can be combined: `'colour OR color'`.

## Languages

| Feature | Supported |
|---|---|
| Search in PDFs with a text layer | Scripts that separate words with spaces: Latin (accents ignored), Cyrillic, Greek, Arabic, Hebrew, Devanagari, Tamil, Bengali and similar |
| Not supported for search | Chinese, Japanese and Thai (no spaces between words) |
| OCR of scanned pages (`[ocr]` extra) | English / Latin-script text and Chinese only |

Cyrillic letters must match exactly (`е` and `ё` are different). Scanned pages in other
scripts, such as Hindi or Arabic, cannot be read by the bundled OCR models, so only PDFs that
already contain real text are searchable for those languages.

## How it works

```
 PDF --> text layer --(too little text?)--> local OCR --> SQLite FTS5 index
                                                           + stored copy of the PDF
```

Each page is indexed separately, which is why results point to a page number. Importing the
same file twice is skipped (content hash). Password-protected PDFs are skipped.

## Where your data is stored

Everything lives in one folder: `~/.pdfsearch` (Windows: `C:\Users\<you>\.pdfsearch`), or the folder
named by `PDFSEARCH_HOME`. It holds `index.db` (the search index and extracted text) and a copy
of every PDF you added, so each document takes up disk space twice (your original plus the
copy). `pdfsearch rm ID` removes one document. **To delete everything**, remove that folder
(`rm -r ~/.pdfsearch`; PowerShell: `Remove-Item -Recurse $HOME\.pdfsearch`).

## Privacy and responsible use

This repository contains only the tool: **no documents and no index**. PDFs and `*.db` files
are git-ignored; never commit them.

Documents such as registers, statements or forms can contain personal data about real people.
Use this tool only on documents you are entitled to hold, comply with the law that applies to
you (for example GDPR or India's DPDP Act), and do not use it to harass, profile or target
individuals. The archive is **not encrypted**; see [SECURITY.md](SECURITY.md).

## Limitations

- Keyword search only (no fuzzy or semantic matching).
- OCR quality depends on scan quality; handwriting is not supported.
- Results are per page, not per record or field.

## Development

```bash
pip install -e ".[dev]"
pytest && ruff check .
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [CHANGELOG](CHANGELOG.md). Licensed under MIT.
