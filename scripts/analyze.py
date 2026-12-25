"""Results review tables (doc/results/main_results/results_review_*.md) from the simulation CSVs; prints markdown, redirect with > to save."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DESCRIPTION = "Results review tables (args: current | v2; redirect > file.md to save)"
RES = Path(__file__).parents[1] / "data/results"
FILES = {"current": [RES / "results_new_lrxgb.csv", RES / "results_new_tabpfn.csv"],
         "v2": [RES / "archive/results_lrxgb_v2.csv", RES / "archive/results_tabpfn_v2.csv"]}
# A cell re-run under a later sampling rule: its rows in FILES[design] are replaced by the rows of these files.
# n=200 at 5%: the number of positives is fixed at its expected value (10) instead of skipping draws below 10 (doc/results/main_results/fixed_count_2026-11-22.md).
# "v2" (the alternative truth): the same cell re-run with the same rule (old v2 code plus the fixed count).
RERUN = {"current": ((200, 0.05), [RES / "fixedcount_n200_r5_lrxgb.csv", RES / "fixedcount_n200_r5_tabpfn.csv"]),
         "v2": ((200, 0.05), [RES / "archive/altruth_n200_r5_lrxgb_v2.csv", RES / "archive/altruth_n200_r5_tabpfn_v2.csv"])}
KEY = ["boundary", "n", "n_noise", "rate", "seed"]
EST = ["naive_cv", "nested_cv", "holdout"]
MODELS = ["LR", "XGB", "TabPFN"]


def load(design):
    d = pd.concat([pd.read_csv(f) for f in FILES[design]])
    if design in RERUN:
        (n, rate), files = RERUN[design]
        new = pd.concat([pd.read_csv(f) for f in files])
        assert ((new.n == n) & (new.rate == rate)).all(), "the replacement files must contain only the re-run cell"
        d = pd.concat([d[~((d.n == n) & (d.rate == rate))], new])
    missing = {"model", "estimator", "metric", "value", *KEY} - set(d.columns)
    assert not missing, f"damaged header: missing columns {sorted(missing)}"  # an earlier merge once dropped the first four names of some files
    assert not d.duplicated(KEY + ["model", "estimator", "metric"]).any(), "duplicate rows"
    assert d["value"].notna().all(), "missing values"
    w = d.pivot_table(index=KEY + ["model", "metric"], columns="estimator", values="value").reset_index()
    for e in EST:
        w[e + "_gap"] = w[e] - w["true"]
    return d, w


def md(df, fmt="{:+.4f}"):
    df = df.copy()
    df.index = df.index.map(lambda i: ", ".join(map(str, i)) if isinstance(i, tuple) else str(i))
    df.columns = df.columns.map(str)
    df = df.reset_index()
    cells = [[c if isinstance(c, str) else fmt.format(c) for c in r] for r in df.itertuples(index=False)]
    head = [str(c) for c in df.columns]
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in cells]) + "\n"


def gaps(w, metric, by=()):
    g = w[w.metric == metric].groupby(["model", *by])[[e + "_gap" for e in EST]].mean()
    return g.reindex(MODELS, level=0)


def seed_sem(s, seed):
    """Standard error of the mean, clustered by seed: runs of one seed share customers, so they are not independent."""
    u = (s - s.mean()).groupby(seed.loc[s.index]).sum()
    return np.sqrt((u ** 2).sum() * len(u) / (len(u) - 1)) / len(s) if len(u) > 1 else np.nan


def ols_clustered(y, X, groups):
    """OLS with cluster-robust (CR0) standard errors."""
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    u = y - X @ beta
    meat = sum(np.outer(s, s) for s in pd.DataFrame(X * u[:, None]).groupby(groups.values).sum().values)
    return beta, np.sqrt(np.diag(XtX_inv @ meat @ XtX_inv))


def main(design="current"):
    d, w = load(design)
    reps = d.drop_duplicates(KEY)
    per_model = d.groupby("model").apply(lambda g: len(g.drop_duplicates(KEY)), include_groups=False)
    out = [f"# Results review tables: design '{design}'\n",
           "Gap = observed minus true, per replication, averaged with equal weight per replication.\n",
           "## 1. Coverage\n",
           f"- Replications per model: {per_model.to_dict()}; rows: {d.groupby('model').size().to_dict()}",
           f"- Conditions with data: {reps.groupby(KEY[:-1]).ngroups}; seeds: {reps.seed.nunique()}",
           f"- Kept per condition (n=200, rate=0.05): {reps.query('n == 200 and rate == 0.05').groupby(KEY[:-1]).size().describe()[['min', 'mean', 'max']].round(1).to_dict()}\n"]

    auc = w[w.metric == "auc"]
    g = auc.groupby("model")[[e + "_gap" for e in EST]]
    mean, se = g.mean().reindex(MODELS), g.agg(lambda s: seed_sem(s, auc.seed)).reindex(MODELS)
    tab = pd.DataFrame({e: [f"{m:+.4f} ({s:.4f})" for m, s in zip(mean[e + "_gap"], se[e + "_gap"])] for e in EST}, index=mean.index)
    out += ["## 2. AUC gap by model (mean, SE clustered by seed)\n", md(tab)]
    for by in ["n", "rate", "n_noise", "boundary"]:
        out += [f"### AUC gap by {by}\n", md(gaps(w, "auc", [by]))]

    out += ["## 3. Decomposition (tuned models)\n"]
    tuned = auc[auc.model.isin(["LR", "XGB"])].assign(sel=lambda x: x.naive_cv - x.nested_cv)
    pr = w[(w.metric == "prauc") & w.model.isin(["LR", "XGB"])].assign(sel=lambda x: x.naive_cv - x.nested_cv)
    dec = pd.DataFrame({"training-size effect (nested gap)": tuned.groupby("model").nested_cv_gap.mean(),
                        "selection optimism AUC (naive - nested)": tuned.groupby("model").sel.mean(),
                        "SE": tuned.groupby("model").sel.agg(lambda s: seed_sem(s, tuned.seed)),
                        "selection optimism PR-AUC": pr.groupby("model").sel.mean()})
    out += [md(dec), "### Selection optimism (AUC) by n and by rate\n",
            md(pd.concat([tuned.pivot_table(index="model", columns="n", values="sel"),
                          tuned.pivot_table(index="model", columns="rate", values="sel")], axis=1))]

    out += ["## 4. RQ4: choosing the wrong model (by AUC)\n"]
    wide = auc.pivot_table(index=KEY, columns="model", values=["true", *EST])
    models = [m for m in MODELS if m in wide["true"].columns]
    best_true = wide["true"][models].idxmax(axis=1)

    def clustered(x):  # SE of a percentage of replications, clustered by seed
        x = pd.Series(np.asarray(x, float) * 100, index=wide.index)
        return seed_sem(x, pd.Series(wide.index.get_level_values("seed"), index=wide.index))

    def wrong(e):  # ties (e.g. AUC = 1 on a tiny hold-out) broken at random, so a k-way tie containing the true best is right with prob 1/k
        top = wide[e][models].eq(wide[e][models].max(axis=1), axis=0)
        right = np.array([top.at[i, b] for i, b in best_true.items()]) / top.sum(axis=1).values
        return [(1 - right).mean() * 100, clustered(1 - right), (top.sum(axis=1) > 1).sum()]
    out += [md(pd.DataFrame({e: wrong(e) for e in EST}, index=pd.Index(
        [f"observed best of {len(models)} is not the true best (%)", "SE, clustered by seed", "replications with a tied best (count)"], name="")), "{:.1f}")]
    rows = {}
    for a, b in [("TabPFN", "LR"), ("TabPFN", "XGB"), ("XGB", "LR")]:
        if a in models and b in models:
            t = wide["true"][a] > wide["true"][b]
            rows[f"{a} vs {b} ({a} truly better {t.mean() * 100:.1f}%)"] = [((wide[e][a] > wide[e][b]) != t).mean() * 100 for e in EST]
            rows[f"SE, {a} vs {b}"] = [clustered((wide[e][a] > wide[e][b]) != t) for e in EST]
    out += ["### Pairwise: % of replications where the estimator picks the truly worse model\n",
            md(pd.DataFrame(rows, index=EST).T.rename_axis("pair"), "{:.1f}")]

    out += ["## 5. PR-AUC gap\n", md(gaps(w, "prauc")), "### PR-AUC gap by n and rate\n", md(gaps(w, "prauc", ["n", "rate"]))]
    out += ["## 6. Other metrics (mean gaps; for Brier and log loss a positive gap is pessimistic)\n",
            md(w[w.metric.isin(["brier", "logloss", "f1", "acc"])].groupby(["metric", "model"])[[e + "_gap" for e in EST]].mean())]

    ref = "additive" if "additive" in set(auc.boundary) else "linear"
    rules = [ref] + sorted(set(auc.boundary) - {ref})

    def regression(d):
        X = pd.DataFrame({"Intercept": 1.0, "log(n/500)": np.log(d.n / 500), "noise/100": d.n_noise / 100,
                          "log(rate/0.25)": np.log(d.rate / 0.25)}, index=d.index)
        for m in models[1:]:
            X[f"{m} (vs LR)"] = (d.model == m).astype(float)
        for r in rules[1:]:
            X[f"rule: {r} (vs {ref})"] = (d.boundary == r).astype(float)
        reg = {}
        for e in EST:
            b, se = ols_clustered(d[e + "_gap"].values, X.values, d.seed)
            reg[e] = [f"{bi:+.4f} ({si:.4f})" for bi, si in zip(b, se)]
        return md(pd.DataFrame(reg, index=pd.Index(X.columns, name="term")))

    out += ["## 7. Regression of the AUC gap (OLS, SE clustered by seed)\n",
            "n as log(n/500), noise as columns/100, rate as log(rate/0.25); reference = LR and the first rule listed below.\n", regression(auc)]

    out += ["## 8. Regression of the PR-AUC, Brier and log-loss gaps (same model as section 7)\n",
            "Same terms and standard errors as section 7. Gap = observed minus true. For Brier score and log loss, lower is better, so a positive gap is pessimistic; for PR-AUC and AUC a positive gap is optimistic.\n"]
    for metric, title in [("prauc", "PR-AUC"), ("brier", "Brier score"), ("logloss", "Log loss")]:
        out += [f"### {title}\n", regression(w[w.metric == metric])]

    out += ["## 9. True AUC\n"]
    for by in ["n", "n_noise", "boundary", "rate"]:
        out += [md(auc.pivot_table(index=by, columns="model", values="true")[models], "{:.4f}")]
    print("\n".join(out))


def run(args):
    main(*args[:1])


if __name__ == "__main__":
    run(sys.argv[1:])
