"""AUC gap (observed minus true) by sample size and positive rate, for each model and estimator; prints markdown, redirect with > to save."""
import sys

from scripts.analyze import EST, MODELS, load, md, seed_sem

DESCRIPTION = "AUC gap by condition: n x positive rate (args: current | v2; redirect > file.md to save)"


def main(design="current", metric="auc"):
    _, w = load(design)
    g = w[w.metric == metric].copy()
    g["n"] = g["n"].astype(int)
    g["rate"] = (g["rate"] * 100).round().astype(int)
    cells = g.groupby(["n", "rate", "model"])[[e + "_gap" for e in EST]].mean()
    se = g.groupby(["n", "rate", "model"])[[e + "_gap" for e in EST]].agg(lambda s: seed_sem(s, g.seed))
    count = g.groupby(["n", "rate", "model"]).size()
    wide = cells.unstack("model")
    wide.columns = [f"{m} {e.replace('_gap', '')}" for e, m in wide.columns]
    wide = wide[[f"{m} {e}" for m in MODELS for e in EST]].sort_index(level=[0, 1], ascending=[True, False])
    wide.index = [f"{n}, {r}%" for n, r in wide.index]
    wide.index.name = "n, rate"
    print(f"# AUC gap by condition: design '{design}', metric '{metric}'\n")
    print("Mean gap (observed minus true), pooled over the noise columns and rules, by n and positive rate.\n")
    print(md(wide, "{:+.3f}"))
    print(f"Replications per cell and model: {count.min()} to {count.max()}. Standard error of a cell: {se.min().min():.4f} to {se.max().max():.4f}.\n")


def run(args):
    main(*args[:1])


if __name__ == "__main__":
    run(sys.argv[1:])
