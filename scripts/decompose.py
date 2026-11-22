"""Splits each gap into a training-size part and an estimator-error part, from the --same-size result files."""
import sys
from pathlib import Path

import pandas as pd

DESCRIPTION = "Training-size and estimator-error parts of the gap (args: result files; default data/results/same_size_*.csv)"
RES = Path(__file__).parents[1] / "data/results"
KEY = ["boundary", "rate", "n", "n_noise", "seed"]
PAIRS = {"naive_cv": "true_naive_folds", "nested_cv": "true_nested_folds", "holdout": "true_holdout_model"}
MODELS = ["LR", "XGB", "TabPFN"]
# A cell re-run under a later sampling rule (n=200 at 5%, fixed count of 10 positives, doc/fixed_count_2026-11-22.md): the rows of
# same_size_n200_r5_*.csv replace the rows of that cell in the other files, as RERUN does in analyze.py.
RERUN_PREFIX, RERUN_CELL = "same_size_n200_r5_", (200, 0.05)


def load(files):
    parts = [(Path(f).name.startswith(RERUN_PREFIX), pd.read_csv(f)) for f in files]
    if any(r for r, _ in parts):
        n, rate = RERUN_CELL
        parts = [(r, d if r else d[~((d.n == n) & (d.rate == rate))]) for r, d in parts]
    d = pd.concat([d for _, d in parts])
    assert not d.duplicated(KEY + ["model", "estimator", "metric"]).any(), "duplicate rows (overlapping result files)"
    w = d.pivot_table(index=KEY + ["model", "metric"], columns="estimator", values="value").reset_index()
    for e, t in PAIRS.items():
        w[e + " total"] = w[e] - w["true"]
        w[e + " size"] = w[t] - w["true"]
        w[e + " error"] = w[e] - w[t]
    return w


def cell(s):
    return f"{s.mean():+.4f} ({s.sem():.4f})" if len(s) > 1 else f"{s.mean():+.4f}"


def table(w, metric, by="model"):
    x = w[w.metric == metric]
    rows = [["model" if by == "model" else by, "estimator", "total gap", "training-size effect", "estimator error"]]
    for key, g in x.groupby(by):
        for e in PAIRS:
            if by == "model" and key not in MODELS:
                continue
            rows.append([str(key), e, cell(g[e + " total"]), cell(g[e + " size"]), cell(g[e + " error"])])
    return "\n".join(["| " + " | ".join(r) + " |" for r in rows[:1]] + ["|" + "---|" * 5] + ["| " + " | ".join(r) + " |" for r in rows[1:]]) + "\n"


def compare_with_main(w):
    from scripts.analyze import load as load_main  # the main results with the n=200, 5% cell re-run (fixed count), like the same-size files
    main, _ = load_main("current")
    m = main[main.metric == "auc"].pivot_table(index=KEY + ["model"], columns="estimator", values="value").add_suffix(" (main)")
    x = w[w.metric == "auc"].set_index(KEY + ["model"]).join(m, how="inner")
    rows = ["| model | replications | estimator | mean difference | max abs difference |", "|---|---|---|---|---|"]
    for model, g in x.groupby("model"):
        for e in ["true", *PAIRS]:
            d = g[e] - g[e + " (main)"]
            rows.append(f"| {model} | {len(g)} | {e} | {d.mean():+.4f} | {d.abs().max():.4f} |")
    return "\n".join(rows) + "\n"


def run(args):
    files = [Path(a) for a in args] or sorted(RES.glob("same_size_*.csv"))
    w = load(files)
    reps = w.groupby("model").apply(lambda g: len(g.drop_duplicates(KEY)), include_groups=False).to_dict()
    print(f"# Training-size effect and estimator error\n\nReplications: {reps}. Gap = observed minus true of the final model; "
          "training-size effect = true performance of the models the estimator trained minus true performance of the final model; "
          "estimator error = observed minus true performance of the models the estimator trained. Mean (SE).\n")
    print("## ROC-AUC\n\n" + table(w, "auc"))
    print("## ROC-AUC by sample size\n\n" + table(w, "auc", "n"))
    print("## PR-AUC\n\n" + table(w, "prauc"))
    print("## Observed values against the main results (ROC-AUC, same replications)\n\n" + compare_with_main(w))


if __name__ == "__main__":
    run(sys.argv[1:])
