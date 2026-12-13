"""Splits each gap into a training-size part and an estimator-error part, from the --same-size result files."""
import sys
from pathlib import Path

import pandas as pd

DESCRIPTION = "Training-size and estimator-error parts of the gap (args: result files; default data/results/same_size_full_*.csv, else the older same_size_*.csv)"
RES = Path(__file__).parents[1] / "data/results"
KEY = ["boundary", "rate", "n", "n_noise", "seed"]
PAIRS = {"naive_cv": "true_naive_folds", "nested_cv": "true_nested_folds", "holdout": "true_holdout_model"}
MODELS = ["LR", "XGB", "TabPFN"]
# A cell re-run under a later sampling rule (n=200 at 5%, fixed count of 10 positives, doc/results/main_results/fixed_count_2026-11-22.md): the rows of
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


def cell(s, seed):
    from scripts.analyze import seed_sem
    return f"{s.mean():+.4f} ({seed_sem(s, seed):.4f})" if len(s) > 1 else f"{s.mean():+.4f}"


def table(w, metric, by="model", models=None):
    x = w[w.metric == metric]
    if models:
        x = x[x.model.isin(models)]
    rows = [["model" if by == "model" else by, "estimator", "total gap", "training-size effect", "estimator error"]]
    for key, g in x.groupby(by):
        for e in PAIRS:
            if by == "model" and key not in MODELS:
                continue
            rows.append([str(key), e, *[cell(g[f"{e} {part}"], x.seed) for part in ("total", "size", "error")]])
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


def default_files():
    """The whole-grid files (same_size_full_*.csv) when they exist; otherwise the older 8-condition files with the n=200, 5% re-run."""
    return sorted(RES.glob("same_size_full_*.csv")) or sorted(RES.glob("same_size_*.csv"))


def by_factor(w, metric):
    """Tables by sample size, rate, noise level and rule. LR and XGBoost cover every seed; TabPFN only the seeds it was run on (see the replications line)."""
    out = ""
    for label, models in [("LR and XGBoost", ["LR", "XGB"]), ("TabPFN", ["TabPFN"])]:
        if not w.model.isin(models).any():
            continue
        for by, name in [("n", "sample size"), ("rate", "positive rate"), ("n_noise", "noise columns"), ("boundary", "rule")]:
            if w[by].nunique() > 1:
                out += f"### {label}, by {name}\n\n" + table(w, metric, by, models) + "\n"
    return out


def run(args):
    files = [Path(a) for a in args] or default_files()
    w = load(files)
    reps = w.groupby("model").apply(lambda g: len(g.drop_duplicates(KEY)), include_groups=False).to_dict()
    print(f"# Training-size effect and estimator error\n\nReplications: {reps}. Gap = observed minus true of the final model; "
          "training-size effect = true performance of the models the estimator trained minus true performance of the final model; "
          "estimator error = observed minus true performance of the models the estimator trained. Mean (SE).\n")
    print("## ROC-AUC\n\n" + table(w, "auc"))
    print("## ROC-AUC by sample size\n\n" + table(w, "auc", "n"))
    if w.n_noise.nunique() > 2 or w.rate.nunique() > 2:  # the whole grid: also by rate, noise and rule, per model group
        print("## ROC-AUC by design factor\n\n" + by_factor(w, "auc"))
    print("## PR-AUC\n\n" + table(w, "prauc"))
    print("## Observed values against the main results (ROC-AUC, same replications)\n\n" + compare_with_main(w))


if __name__ == "__main__":
    run(sys.argv[1:])
