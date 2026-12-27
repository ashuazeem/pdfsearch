# pdfsearch

[![CI](https://github.com/ashuazeem/pdfsearch/actions/workflows/ci.yml/badge.svg)](https://github.com/ashuazeem/pdfsearch/actions/workflows/ci.yml)

**Search inside hundreds of PDF files in a second, privately, on your own computer.**

Have you ever known a word, a number or a name was in *one of your PDFs*, but not which one?
`pdfsearch` reads all your PDFs once, then lets you type a word and shows you every file and
page where it appears, with the surrounding text.

- **Private.** Everything stays on your computer. No account, no cloud, no internet needed
  after installing.
- **Works with scanned documents too**, if you install the optional OCR add-on (OCR means the
  computer "reads" a picture of text).
- **Runs on Linux, macOS and Windows.**
- **Free and open source** (MIT license).

> It is a command-line tool: you use it by typing short commands in a terminal window. If you
> have never done that, the steps below walk you through it.

## Examples

```text
$ pdfsearch add ~/Documents/Invoices
[1] invoice-jan.pdf: 2 pages (0 OCR'd)
done: 1 added, 0 skipped, 0 failed

$ pdfsearch search "INV-2026-0042"
[1] invoice-jan.pdf p.1
    Invoice number
    Date : 12 Jan 2026
  > Reference : >>INV-2026-0042<<
    Client : Example Traders
    Amount : 1200 EUR
```

A search prints each match **together with the lines around it**, so you see the whole entry,
not just the word. Each result shows the document number in brackets, the file name and the
page number. The line containing your word is marked with `>`, and the word itself between
`>>` and `<<`.

## Before you start

You need:

1. **Python 3.10 or newer.** Check by typing `python3 --version` (on Windows: `py --version`)
   in a terminal. If it is missing, install it from [python.org](https://www.python.org/downloads/).
   On Windows, tick **"Add Python to PATH"** in the installer.
2. **git**, from [git-scm.com](https://git-scm.com/downloads). The tool is installed straight
   from GitHub.

## Install

Pick the line for your system and run it in the terminal (it installs `pipx`, a helper that
installs command-line tools cleanly):

| System | Command |
|---|---|
| Windows (PowerShell) | `py -m pip install --user pipx` then `py -m pipx ensurepath` |
| macOS (Homebrew) | `brew install pipx` then `pipx ensurepath` |
| Ubuntu / Debian | `sudo apt install pipx` then `pipx ensurepath` |
| Other Linux | `python3 -m pip install --user pipx` then `python3 -m pipx ensurepath` |

**Close the terminal and open a new one**, then:

```bash
pipx install "pdfsearch[ocr] @ git+https://github.com/ashuazeem/pdfsearch"
```

Check that it worked:

```bash
pdfsearch --version
```

You should see `pdfsearch 0.2.0` (or a newer number). If you get "command not found", see
[Troubleshooting](#troubleshooting).

*Smaller install:* if your PDFs already contain selectable text (see
[Scanned PDFs](#scanned-pdfs-and-languages)), use `pdfsearch @ git+https://...` without
`[ocr]`.

## Use it in three steps

### 1. Tell it which PDFs to use

`pdfsearch add` takes the location of your PDFs: one or more **files** and/or **folders**. A
folder is searched including all its subfolders, and only `.pdf` files are used.

```bash
pdfsearch add statement.pdf                    # one file
pdfsearch add jan.pdf feb.pdf mar.pdf          # several files
pdfsearch add ~/Documents/Contracts            # a whole folder (and its subfolders)
pdfsearch add "My Files/Tax Returns"           # put quotes around paths that contain spaces
```

On **Windows** use normal Windows paths:

```powershell
pdfsearch add C:\Users\you\Downloads\statement.pdf
pdfsearch add "C:\Users\you\My Documents\Scans"
```

(Using Linux inside WSL? Windows drives are under `/mnt/c/`, for example
`pdfsearch add /mnt/c/Users/you/Downloads`.)

Good to know:
- Your original files are **copied** into the tool's archive. They are never changed or moved.
- The tool only reads what you point it at. It does not scan your computer or watch folders;
  run `pdfsearch add` again when you have new files. Files it already has are skipped, so
  re-running on the same folder is safe.
- Password-protected PDFs are skipped.

### 2. Search

```bash
pdfsearch search contract
```

You get each matching page with the lines around your word, as in the example above. Choose how
much to print:

| Option | Effect |
|---|---|
| *(none)* | The match plus 4 lines either side: usually the whole entry (a record, an address block, a table row) |
| `-C 8` | 8 lines either side, for longer entries (`-C 0` = only the matching line) |
| `--full` | The entire page for every match |
| `--short` | One compact line per match |

Only the 20 best matches are shown; add `-n 100` to see more.

### 3. Look at the result

```bash
pdfsearch show 1 --page 2     # print the text of document 1, page 2
pdfsearch open 1              # print where document 1's PDF file is stored
```

`pdfsearch open` only prints the file's location; open that file in your usual PDF viewer.

## All commands

| Command | What it does |
|---|---|
| `pdfsearch add FILES_OR_FOLDERS` | Read PDFs and add them to the searchable archive |
| `pdfsearch search WORDS` | Find pages containing the words |
| `pdfsearch list` | List all documents and their numbers |
| `pdfsearch show NUMBER [--page N]` | Print the extracted text of a document (or one page) |
| `pdfsearch open NUMBER` | Print where the stored copy of the PDF is |
| `pdfsearch export NUMBER --output FILE.txt` | Save a document's text to a text file |
| `pdfsearch rm NUMBER` | Remove a document from the archive |

`pdfsearch --help` and `pdfsearch COMMAND --help` show every option.

## Search tips

By default a search matches **whole words**: `consult` will not find `consulting`.

| You want | Type |
|---|---|
| Whole word | `pdfsearch search contract` |
| Beginning of a word | `pdfsearch search --prefix consult` or `pdfsearch search "consult*"` |
| An exact phrase | `pdfsearch search '"annual report"'` |
| A code with dashes or punctuation | `pdfsearch search '"INV-2026-0042"'` (**quotes are needed**) |
| Both words on the same page | `pdfsearch search "invoice AND pune"` |
| Either word | `pdfsearch search "colour OR color"` (handy for spelling variants) |
| Exclude a word | `pdfsearch search "invoice NOT draft"` |

Upper and lower case are treated the same. Accents are ignored in Latin text (`cafe` finds
`café`).

> **Quoting.** Single quotes around the whole query with double quotes inside, like
> `'"annual report"'`, work in PowerShell, macOS and Linux terminals.

## Scanned PDFs and languages

There are two kinds of PDF:

- **PDFs with selectable text** (made from Word, downloaded from a bank, a website or a form).
  The text is stored in the file, and the tool reads it directly. This is fast and accurate.
- **Scanned PDFs** (from a scanner or a phone camera). Each page is just a picture, so there
  is no text to read. The tool uses **OCR** to read the picture. This needs the optional OCR
  add-on (`[ocr]` in the install command), runs on your computer, and is slower and less
  accurate.

If you installed without `[ocr]` and add a scanned PDF, the tool warns you and those pages
will not be searchable.

| What | Supported |
|---|---|
| Searching text in PDFs that have selectable text | Languages that put spaces between words: English and other Latin scripts, Cyrillic, Greek, Arabic, Hebrew, Hindi (Devanagari), Tamil, Bengali and similar |
| Not supported for searching | Chinese, Japanese, Thai (no spaces between words) |
| OCR of scanned pages | English / Latin-script text and Chinese only |

For other scripts (for example scanned Hindi or Arabic) only PDFs with selectable text will
work. Search in the same script as the document: a Hindi PDF needs a Hindi search word. In
Russian, `е` and `ё` count as different letters.

## Where your data is stored

Everything is in one folder, `.pdfsearch`, inside your home folder (Windows:
`C:\Users\<you>\.pdfsearch`). You can choose another place by setting the `PDFSEARCH_HOME`
environment variable. The folder holds the search index (including all the extracted text) and a
copy of every PDF you added, so each document takes up disk space twice.

- Remove one document: `pdfsearch rm NUMBER`
- **Delete everything:** delete that folder (`rm -r ~/.pdfsearch` on Linux/macOS;
  `Remove-Item -Recurse $HOME\.pdfsearch` in PowerShell)

## Privacy and responsible use

The tool makes no network connections and sends nothing anywhere. This repository contains
only the program, never any documents.

Documents such as registers, statements and forms can contain personal information about real
people. Use the tool only on documents you are entitled to have, follow the law that applies to
you (for example GDPR in the EU or the DPDP Act in India), and do not use it to harass, profile
or target anyone.

The archive is **not encrypted**, only protected by your user account. If your documents are
sensitive, keep the folder on an encrypted disk. More in [SECURITY.md](SECURITY.md).

## Troubleshooting

| Problem | What to do |
|---|---|
| `pdfsearch: command not found` (or "not recognized") | Close the terminal and open a new one. If it still fails, run `python3 -m pipx ensurepath` (Windows: `py -m pipx ensurepath`), open a new terminal and try again. |
| `no matches`, but you know the word is there | Search matches whole words: try `--prefix`. Check the spelling. Make sure the PDF was added (`pdfsearch list`). The PDF may be a scan: see [Scanned PDFs](#scanned-pdfs-and-languages). |
| `bad query` | Put quotes around words containing `-` or other punctuation: `'"INV-2026-0042"'`. |
| `warning: ... OCR is not installed` | Reinstall with the add-on: `pipx install --force "pdfsearch[ocr] @ git+https://github.com/ashuazeem/pdfsearch"`. |
| A PDF was skipped as password protected | Remove the password (open it in a PDF viewer and save an unprotected copy), then add it again. |
| Windows shows garbled non-English text | Use Windows Terminal, or run `chcp 65001` first. |

## Limitations

- Keyword search only: it does not understand meaning or fix typos.
- OCR depends on scan quality; handwriting is not supported.
- Results are per page, not per record or table field.

## How it works (for the curious)

For every page the tool takes the text stored in the PDF, or runs OCR if the page has almost
none, and saves it in a local SQLite full-text index next to a copy of the PDF. Searches query
that index, which is why they are instant and why results point to a page number.

## Contributing

Bug reports and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Please never
attach real documents or personal data to an issue. Release notes are in the
[CHANGELOG](CHANGELOG.md). Licensed under the MIT license.

```bash
git clone https://github.com/ashuazeem/pdfsearch && cd pdfsearch
pip install -e ".[dev]"
pytest && ruff check .
```
