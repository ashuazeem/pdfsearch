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


def test_add_folder_recurses(make_pdf, tmp_path):
    make_pdf("one.pdf", "alpha content in the first file")
    assert "one.pdf" in run("add", str(tmp_path))[1]


def test_bad_query_exits_with_help():
    code, out = run("search", "INV-2026-0042")
    assert code != 0 and "bad query" in out


def test_rm_unknown_id_fails():
    assert run("rm", "99")[0] != 0
