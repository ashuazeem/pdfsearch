import os
import subprocess
import sys

from pdfsearch import __version__


def run(*args):
    env = {**os.environ, "PYTHONUTF8": "1"}
    r = subprocess.run([sys.executable, "-m", "pdfsearch", *args], capture_output=True,
                       text=True, encoding="utf-8", env=env)
    return r.returncode, r.stdout + r.stderr


def test_version():
    assert __version__ in run("--version")[1]


def test_full_workflow(make_pdf, tmp_path):
    pdf = make_pdf("report.pdf", "Invoice INV-2026-0042 for consulting services",
                   "page two mentions the Pune office")
    assert "2 pages" in run("add", str(pdf))[1]
    assert "already indexed" in run("add", str(pdf))[1]
    assert "report.pdf" in run("list")[1]

    assert "INV-2026-0042" in run("search", '"INV-2026-0042"')[1]
    assert "no matches" in run("search", "consult")[1]
    assert "consulting" in run("search", "--prefix", "consult")[1]
    assert "p.2" in run("search", "Pune")[1]

    assert "page 2" in run("show", "1", "-p", "2")[1]
    assert "Pune" not in run("show", "1", "-p", "1")[1]
    assert run("open", "1")[1].strip().endswith(".pdf")

    out = tmp_path / "out.txt"
    run("export", "1", "-o", str(out))
    assert "consulting" in out.read_text(encoding="utf-8")

    assert "deleted" in run("rm", "1")[1]
    assert "no matches" in run("search", "consulting")[1]


def test_add_folder_recurses_and_ignores_case(make_pdf, tmp_path):
    make_pdf("one.pdf", "alpha content in the first file")
    make_pdf("TWO.PDF", "bravo content in the second file")
    (tmp_path / "sub").mkdir()
    make_pdf("sub/three.pdf", "charlie content in the third file")
    (tmp_path / "notes.txt").write_text("not a pdf")
    out = run("add", str(tmp_path))[1]
    assert "one.pdf" in out and "TWO.PDF" in out and "three.pdf" in out
    assert "notes.txt" not in out
    assert "3 added" in out


def test_add_empty_folder_warns(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    assert "no PDF files found" in run("add", str(empty))[1]


def test_add_missing_file_fails_clearly(tmp_path):
    code, out = run("add", str(tmp_path / "nope.pdf"))
    assert code != 0 and "nope.pdf" in out


def test_bad_query_exits_with_help():
    code, out = run("search", "INV-2026-0042")
    assert code != 0 and "bad query" in out


def test_rm_unknown_id_fails():
    assert run("rm", "99")[0] != 0


def test_search_prints_surrounding_lines_and_options(make_pdf):
    text = "\n".join(["Entry 7", "Ref A-100", "Name : Alpha", "Owner : Beta", "City : Pune",
                     "Entry 8", "Ref A-200", "Name : Gamma", "Owner : Delta", "City : Oslo"])
    run("add", str(make_pdf("list.pdf", text)))

    default = run("search", "Gamma")[1]               # whole entry around the match
    assert "Ref A-200" in default and "Owner : Delta" in default and "> Name : >>Gamma<<" in default
    narrow = run("search", "Gamma", "-C", "0")[1]
    assert "Name : >>Gamma<<" in narrow and "Owner : Delta" not in narrow
    assert "Entry 7" in run("search", "Gamma", "--full")[1]
    short = run("search", "Gamma", "--short")[1]
    assert "Name : Gamma" in short.replace(">>", "").replace("<<", "") and "\n    >" not in short
