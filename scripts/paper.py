"""Join paper/sections/*.md in the order of paper/structure.md into paper/build/paper.tex (two-column template), then compile it to PDF."""
import subprocess
import textwrap
from pathlib import Path

DESCRIPTION = "Build the paper: join markdown sections -> paper/build/paper.tex -> paper/build/paper.pdf"
ROOT = Path(__file__).parents[1]
PAPER = ROOT / "paper"
BUILD = PAPER / "build"


def run(args):
    _, front, body = (PAPER / "structure.md").read_text().split("---\n", 2)  # front matter = title, authors, header text; bullets = section files
    files = [PAPER / line[2:].strip() for line in body.splitlines() if line.startswith("- ")]
    BUILD.mkdir(exist_ok=True)
    abstract, parts = "", []
    for f in files:
        text = f.read_text()
        if f.name == "abstract.md":  # the abstract goes into the title block, not into the body
            abstract = "\n".join(l for l in text.splitlines() if not l.startswith("#")).strip()
        else:
            parts.append(text)
    meta = front.rstrip("\n") + ("\nabstract: |\n" + textwrap.indent(abstract, "  ") if abstract else "")
    # a blank-line separator keeps the last line of one file from gluing onto the next heading
    joined = f"---\n{meta}\n---\n\n" + "\n\n".join(parts)
    (BUILD / "paper.md").write_text(joined)
    cmd = ["pandoc", "-s", "-N", "-f", "markdown", "-t", "latex", "--resource-path", str(PAPER),
           "--template", str(PAPER / "template.latex"), "-V", f"graphicspath={PAPER}/", "--lua-filter", str(PAPER / "filters/tables.lua"), "-o", str(BUILD / "paper.tex")]
    subprocess.run(cmd, input=joined, text=True, check=True)
    print(f"wrote {BUILD / 'paper.tex'} from {len(files)} files")
    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", f"-outdir={BUILD}", str(BUILD / "paper.tex")], check=True)
    print(f"wrote {BUILD / 'paper.pdf'}")
