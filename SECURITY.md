# Security and privacy

pdfsearch is an offline tool: it makes no network requests (OCR models ship inside the
`rapidocr-onnxruntime` package) and has no telemetry.

**Please keep the following in mind**

- The archive in `~/.pdfsearch` (index database **and** a copy of every PDF) is stored
  **unencrypted**, readable only by your user (modes 700/600). Use full-disk encryption, or
  point `PDFSEARCH_HOME` at an encrypted volume, for sensitive documents.
- Never commit PDFs, `index.db` or exported text to a public repository, and never paste
  documents containing personal data into issues. `.gitignore` blocks `*.pdf` and `*.db`.

**Reporting a vulnerability**

Open a private report via GitHub: *Security -> Report a vulnerability* on this repository.
Please do not file public issues for security problems. Include steps to reproduce; do not
attach real personal data.
