"""Build an editable Word version of the paper. Numbers of sections, tables and figures are taken from the LaTeX build."""
import io
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

DESCRIPTION = "Build the Word version of the paper: paper/build/paper.docx"
ROOT = Path(__file__).parents[1]
PAPER = ROOT / "paper"
BUILD = PAPER / "build"
PAGE_BREAK = '```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```'


def markdown(figs):
    """paper.md with the LaTeX-only parts replaced by plain text."""
    num = dict(re.findall(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", (BUILD / "paper.aux").read_text()))
    text = (BUILD / "paper.md").read_text()
    for cmd, word in (("sref", "Section "), ("tref", "Table "), ("fref", "Figure "), ("ref", "")):
        text = re.sub(rf"\\{cmd}\{{([^}}]+)\}}", lambda m: word + num[m[1]], text)
    # table and figure numbers in front of the captions
    text = re.sub(r"(?m)^: (.*\{#(tbl:[\w-]+))", lambda m: f": Table {num[m[2]]}: {m[1]}", text)
    text = re.sub(r"(?m)^!\[(.*\{#(fig:[\w-]+))", lambda m: f"![Figure {num[m[2]]}: {m[1]}", text)
    text = text.replace(r"\left(", "(").replace(r"\right)", ")")  # Word conversion fails on these in one formula
    text = text.replace("](figures/", f"]({figs}/").replace(".pdf){", ".png){")
    # keywords are in the title block of the PDF only, so they are added to the abstract
    keywords = re.search(r"(?m)^keywords: \[(.*)\]", text)[1].replace("'", "").replace(",", ";")
    text = re.sub(r"(?m)^(abstract: \|\n(?:(?:  .*)?\n)+?)(---)$", rf"\1\n  **Keywords:** {keywords}\n\2", text, count=1)
    # raw LaTeX blocks: the one before the appendix becomes a page break, the others are dropped
    return re.sub(r"```\{=latex\}\n(.*?)```", lambda m: PAGE_BREAK if "clearpage" in m[1] else "", text, flags=re.S)


def reference_doc(path):
    """Pandoc's default Word styles, changed to Times New Roman, black headings and ruled tables."""
    default = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], capture_output=True, check=True).stdout
    with zipfile.ZipFile(io.BytesIO(default)) as src, zipfile.ZipFile(path, "w") as dst:
        for name in src.namelist():
            data = src.read(name)
            if name == "word/styles.xml":
                s = data.decode()
                s = re.sub(r"<w:rFonts [^>]*/>", '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>', s)
                s = re.sub(r"<w:color [^>]*/>", '<w:color w:val="000000"/>', s)
                borders = "".join(f'<w:{side} w:val="single" w:sz="4" w:color="808080"/>' for side in ("top", "left", "bottom", "right", "insideH", "insideV"))
                s = re.sub(r'(w:styleId="Table".*?<w:tblPr>)', rf"\1<w:tblBorders>{borders}</w:tblBorders>", s, count=1, flags=re.S)
                data = s.encode()
            dst.writestr(name, data)


def run(args):
    subprocess.run(["uv", "run", "manage.py", "paper"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    with tempfile.TemporaryDirectory() as tmp:
        for f in PAPER.glob("figures/*.pdf"):
            subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=png16m", "-r300", "-dTextAlphaBits=4",
                            "-dGraphicsAlphaBits=4", f"-sOutputFile={Path(tmp) / (f.stem + '.png')}", str(f)], check=True)
        reference_doc(Path(tmp) / "reference.docx")
        cmd = ["pandoc", "-f", "markdown", "-N", "--reference-doc", str(Path(tmp) / "reference.docx"),
               "-M", "author=Petr Datsenko", "-M", "date=Middle East Technical University · December 2026",
               "-o", str(BUILD / "paper.docx")]
        subprocess.run(cmd, input=markdown(tmp), text=True, check=True)
    print(f"wrote {BUILD / 'paper.docx'}")
