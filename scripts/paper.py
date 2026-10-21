"""Join paper/sections/*.md in the order of paper/structure.md into paper/build/paper.tex, then compile it to PDF."""
import subprocess
from pathlib import Path

DESCRIPTION = "Build the paper: join markdown sections -> paper/build/paper.tex -> paper/build/paper.pdf"
ROOT = Path(__file__).parents[1]
PAPER = ROOT / "paper"
BUILD = PAPER / "build"


def run(args):
    _, front, body = (PAPER / "structure.md").read_text().split("---\n", 2)  # front matter = title/author, bullets = section files
    files = [PAPER / line[2:].strip() for line in body.splitlines() if line.startswith("- ")]
    BUILD.mkdir(exist_ok=True)
    cmd = ["pandoc", "-s", "-f", "markdown", "-t", "latex", "--resource-path", str(PAPER), "-o", str(BUILD / "paper.tex")]
    if (PAPER / "references.bib").exists():
        cmd += ["--citeproc", "--bibliography", str(PAPER / "references.bib")]
    # a blank-line separator keeps the last line of one file from gluing onto the next heading
    joined = f"---\n{front}---\n\n" + "\n\n".join(f.read_text() for f in files)
    subprocess.run(cmd, input=joined, text=True, check=True)
    print(f"wrote {BUILD / 'paper.tex'} from {len(files)} files")
    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", f"-outdir={BUILD}", str(BUILD / "paper.tex")], check=True)
    print(f"wrote {BUILD / 'paper.pdf'}")
