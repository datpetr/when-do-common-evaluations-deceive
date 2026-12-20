"""Package the paper for submission: arXiv source bundle (two-column preprint) and a single-column manuscript for journals."""
import re
import shutil
import subprocess
import tarfile
from pathlib import Path

DESCRIPTION = "Build paper/submission/: arxiv.tar.gz (source bundle) and manuscript.pdf (single column, 12pt, line-numbered, for journals)"
ROOT = Path(__file__).parents[1]
PAPER = ROOT / "paper"
OUT = PAPER / "submission"


def pandoc(template, graphicspath, out):
    cmd = ["pandoc", "-s", "-N", "-f", "markdown", "-t", "latex", "--resource-path", str(PAPER), "--template", str(template),
           "-V", f"graphicspath={graphicspath}", "--lua-filter", str(PAPER / "filters/tables.lua"), "-o", str(out)]
    subprocess.run(cmd, input=(PAPER / "build/paper.md").read_text(), text=True, check=True)


def latex(directory, name):
    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", name], cwd=directory, check=True, stdout=subprocess.DEVNULL)


def manuscript_template():
    t = (PAPER / "template.latex").read_text()
    t = t.replace("[10pt,letterpaper,twocolumn]", "[12pt,a4paper]")
    t = re.sub(r"\\usepackage\[left=.*?\]\{geometry\}", r"\\usepackage[margin=1in]{geometry}\\usepackage{setspace,lineno}\\onehalfspacing\\linenumbers", t, count=1)
    t = t.replace("\\twocolumn[{%", "{%").replace("}]\n\\thispagestyle", "}\n\\thispagestyle")
    t = t.replace("\\fancyhead[R]{\\itshape\\small $running-right$}", "")  # no running header text: journals add their own
    t = t.replace("\\fancyhead[L]{\\itshape\\small $if(running-title)$$running-title$$else$$title$$endif$}", "")
    t = t.replace("\\def\\fps@figure{tp}", "\\def\\fps@figure{tbp}")
    return t


def run(args):
    subprocess.run(["uv", "run", "manage.py", "paper"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)  # refresh build/paper.md
    shutil.rmtree(OUT, ignore_errors=True)
    # arXiv: flat folder with main.tex, figures/ and relative paths only; arXiv compiles it itself
    src = OUT / "arxiv"
    (src / "figures").mkdir(parents=True)
    for f in PAPER.glob("figures/*.pdf"):
        shutil.copy(f, src / "figures")
    pandoc(PAPER / "template.latex", "figures/", src / "main.tex")
    latex(src, "main.tex")  # test compile; the aux files are removed again below
    shutil.copy(src / "main.pdf", OUT / "arxiv_preview.pdf")
    for f in src.glob("main.*"):
        if f.suffix != ".tex":
            f.unlink()
    with tarfile.open(OUT / "arxiv.tar.gz", "w:gz") as tar:
        tar.add(src, arcname=".")
    # journal manuscript
    ms = OUT / "manuscript"
    (ms / "figures").mkdir(parents=True)
    for f in PAPER.glob("figures/*.pdf"):
        shutil.copy(f, ms / "figures")
    (OUT / "template_manuscript.latex").write_text(manuscript_template())
    pandoc(OUT / "template_manuscript.latex", "figures/", ms / "manuscript.tex")
    latex(ms, "manuscript.tex")
    shutil.copy(ms / "manuscript.pdf", OUT / "manuscript.pdf")
    (OUT / "template_manuscript.latex").unlink()
    print(f"wrote {OUT}/arxiv.tar.gz, arxiv_preview.pdf, manuscript.pdf")
