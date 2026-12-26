"""How far off is a single estimate? Spread of the gap (observed minus true) by estimator and n; prints markdown, redirect with > to save."""
import sys

import numpy as np
import pandas as pd

from scripts.analyze import EST, load, seed_sem

DESCRIPTION = "Spread of the gap: SD and share of large misses (args: current | v2; redirect > file.md to save)"
CELL = ["model", "boundary", "rate", "n", "n_noise"]


def block(w, metric, cuts, groups):
    """One row per (group, estimator): mean gap, SD over all replications, SD within a condition, % of replications off by more than each cut."""
    g = w[w.metric == metric]
    rows = []
    for key, sub in g.groupby(groups):
        key = key if isinstance(key, tuple) else (key,)
        for e in EST:
            x = sub[e + "_gap"]
            within = np.sqrt(sub.groupby(CELL)[e + "_gap"].var().mean())  # replication noise only: the condition's own mean is removed
            rows.append([*map(str, key), e, x.mean(), x.std(), within, *[(x.abs() > c).mean() * 100 for c in cuts]])
    return rows, [*groups, "estimator", "mean gap", "SD (all)", "SD (within a condition)", *[f"% off by > {c}" for c in cuts]]


def md(rows, cols, n_text):
    """Markdown table; the first n_text columns are text, then signed mean, two SDs, then percentages."""
    fmt = [str] * n_text + ["{:+.4f}", "{:.4f}", "{:.4f}"] + ["{:.1f}"] * (len(cols) - n_text - 3)
    head = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return "\n".join(head + ["| " + " | ".join(f.format(v) if f is not str else v for f, v in zip(fmt, r)) + " |" for r in rows]) + "\n"


def main(design="current"):
    _, w = load(design)
    out = [f"# Spread of the estimation error: design '{design}'\n",
           "Gap = observed minus true, per replication. The mean is the bias; the SD says how far a **single** estimate typically is from the truth, "
           "and \"% off by > c\" is the share of replications whose estimate misses by more than c (in either direction).\n",
           "*SD (all)* pools all conditions of the group, so it also contains differences in bias between conditions. "
           "*SD (within a condition)* removes each condition's own mean and measures replication noise only.\n"]

    rows, cols = block(w, "auc", (0.02, 0.05), ["n"])
    out += ["## 1. AUC, all models pooled, by n\n", md(rows, cols, 2)]
    rows, cols = block(w, "auc", (0.05,), ["model", "n"])
    out += ["## 2. AUC, by model and n\n", md(rows, cols, 3)]
    rows, cols = block(w[w.rate == 0.05], "auc", (0.05,), ["n"])
    out += ["## 3. AUC at a 5% positive rate, all models pooled, by n\n", md(rows, cols, 2)]
    rows, cols = block(w, "prauc", (0.05, 0.10), ["n"])
    out += ["## 4. PR-AUC, all models pooled, by n\n", md(rows, cols, 2)]

    rows, cols = block(w, "auc", (0.05,), ["n"])
    sd = pd.DataFrame(rows, columns=cols).pivot(index="n", columns="estimator", values="SD (all)")
    ratio = pd.DataFrame({f"{e} / naive_cv": sd[e] / sd["naive_cv"] for e in ("nested_cv", "holdout")}).sort_index(key=lambda i: i.astype(int))
    out += ["## 5. Spread relative to naive CV (AUC, SD (all), all models pooled)\n",
            "| n | nested_cv / naive_cv | holdout / naive_cv |", "|---|---|---|"]
    out += [f"| {n} | {r.iloc[0]:.2f} | {r.iloc[1]:.2f} |" for n, r in ratio.iterrows()]
    a = w[w.metric == "auc"]
    out += ["\n## 6. Standard error of the share off by > 0.05 (AUC, all models pooled), clustered by seed\n",
            "| n | estimator | % off by > 0.05 | SE |", "|---|---|---|---|"]
    for n, sub in a.groupby("n"):
        for e in EST:
            x = (sub[e + "_gap"].abs() > 0.05) * 100.0
            out += [f"| {n} | {e} | {x.mean():.1f} | {seed_sem(x, sub.seed):.1f} |"]
    for i, (metric, title) in enumerate([("auc", "AUC"), ("prauc", "PR-AUC")], start=7):
        rows, cols = block(w, metric, (0.05,), ["n", "rate"])
        out += [f"\n## {i}. {title}, all models pooled, by n and positive rate\n", md(rows, cols, 3)]
    print("\n".join(out))


def run(args):
    main(*args[:1])


if __name__ == "__main__":
    run(sys.argv[1:])
