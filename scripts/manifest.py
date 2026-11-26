"""Provenance manifest of the result files: hash, coverage, column check, config and environment. Writes data/results/MANIFEST.md."""
import csv
import hashlib
import platform
import subprocess
from datetime import datetime
from importlib import metadata
from pathlib import Path

import pandas as pd

DESCRIPTION = "Write data/results/MANIFEST.md (hashes, coverage, header check, config, environment)"
ROOT = Path(__file__).parents[1]
RES = ROOT / "data/results"
BASE = ["model", "estimator", "metric", "value", "n", "n_noise", "seed", "boundary", "rate", "seconds"]
REAL = ["model", "estimator", "metric", "value", "n", "seed", "seconds"]  # real_*.csv: the real-data check has no rule, rate or noise columns
KEY = ["boundary", "rate", "n", "n_noise", "seed"]
PACKAGES = ["scikit-learn", "xgboost", "tabpfn", "torch", "numpy", "pandas", "scipy"]
# who ran each file cannot be read from the file: it is kept by hand in data/results/provenance.csv (columns file, produced_on, note)
PROVENANCE = {}
if (RES / "provenance.csv").exists():
    PROVENANCE = {r["file"]: r["produced_on"] + (f" ({r['note']})" if r["note"] else "") for r in csv.DictReader(open(RES / "provenance.csv"))}


def sh(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, check=True).stdout.strip()
    except Exception:
        return "?"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def describe(path):
    """One manifest row; the header is checked before the file is read as a table, so a damaged header is reported, not parsed."""
    with open(path) as f:
        header = next(csv.reader(f))
    real = header == REAL
    ok = real or header in (BASE, BASE + ["variant"])
    row = {"file": str(path.relative_to(RES)), "MB": f"{path.stat().st_size / 1e6:.1f}", "sha256": sha256(path)[:12],
           "header": "ok" if ok else "DAMAGED: " + ",".join(header[:4]) + ",..."}
    if real:
        d = pd.read_csv(path, usecols=["model", "n", "seed"])
        row.update({"models": "+".join(sorted(d.model.unique())), "replications": d.groupby(["n", "seed"]).ngroups,
                    "conditions": d.n.nunique(), "seeds": f"{d.seed.min()}-{d.seed.max()}", "n": ",".join(map(str, sorted(d.n.unique()))),
                    "rules": "-", "variant": "-"})
    elif ok:
        d = pd.read_csv(path, usecols=["model", "n", "n_noise", "seed", "boundary", "rate"] + (["variant"] if "variant" in header else []))
        row.update({"models": "+".join(sorted(d.model.unique())), "replications": d.groupby(KEY).ngroups,
                    "conditions": d[KEY[:-1]].drop_duplicates().shape[0], "seeds": f"{d.seed.min()}-{d.seed.max()}",
                    "n": ",".join(map(str, sorted(d.n.unique()))), "rules": ",".join(sorted(d.boundary.unique())),
                    "variant": d.variant.iloc[0] if "variant" in d else "-"})
    row["last commit"] = sh("git", "log", "-1", "--format=%h %cs", "--", str(path)) or "not committed"
    row["file date"] = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")
    row["produced on"] = PROVENANCE.get(row["file"], "unknown (add to provenance.csv)")
    return row


def main():
    files = [p for p in sorted(RES.glob("*.csv")) if p.name != "provenance.csv"] + sorted(RES.glob("archive/*.csv"))
    rows = [describe(p) for p in files]
    cols = ["file", "MB", "sha256", "header", "models", "replications", "conditions", "seeds", "n", "rules", "variant", "last commit", "file date", "produced on"]
    table = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(str(r.get(c, "-")) for c in cols) + " |" for r in rows]
    versions = []
    for p in PACKAGES:
        try:
            versions.append(f"{p} {metadata.version(p)}")
        except metadata.PackageNotFoundError:
            versions.append(f"{p} (not installed)")
    config = ROOT / "config.toml"
    lock = ROOT / "uv.lock"
    out = ["# Results manifest\n",
           f"*Generated {datetime.now():%Y-%m-%d %H:%M} by `uv run manage.py manifest`. Regenerate it whenever a result file changes.*\n",
           "Which file belongs to which design is described in `archive/README.md` (older designs) and in `doc/results/main_results/results_review_*.md`, "
           "`doc/results/side_checks/sensitivity_*.md` (current design and its variants). `header` is checked against the expected column names, so a damaged header is reported here.\n",
           "## Files\n", *table, "",
           "`sha256` is the first 12 hex characters of the file's SHA-256 (verify with `shasum -a 256 <file>`). "
           "`produced on` is not recorded in the files: it comes from the hand-kept `provenance.csv` in this folder (edit it there, not here).\n",
           "## Environment when this manifest was generated\n",
           "This is the environment now, which may differ from the one that produced older files.\n",
           f"- Code version: `{sh('git', 'rev-parse', '--short', 'HEAD')}` (branch `{sh('git', 'branch', '--show-current')}`)",
           f"- Machine: {platform.platform()}, {sh('sysctl', '-n', 'machdep.cpu.brand_string')}",
           f"- Python {platform.python_version()}; " + ", ".join(versions),
           f"- `uv.lock` SHA-256: `{sha256(lock)[:12] if lock.exists() else '?'}`\n",
           "## Local `config.toml` (gitignored; the design values at the time of generation)\n",
           "```toml", config.read_text().rstrip() if config.exists() else "(config.toml not found)", "```", ""]
    (RES / "MANIFEST.md").write_text("\n".join(out))
    print(f"wrote {RES / 'MANIFEST.md'} ({len(rows)} files)")
    bad = [r["file"] for r in rows if r["header"] != "ok"]
    if bad:
        print("WARNING: damaged header in", ", ".join(bad))


def run(args):
    main()
