"""Real-data check (RQ5): gaps against a reference test set on the Taiwan credit default data; prints markdown, redirect with > to save."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DESCRIPTION = "Real-data check: gap against a held-out reference set (args: credit | telco; redirect > file.md to save)"
RES = Path(__file__).parents[1] / "data/results"
NAMES = {"credit": "Taiwan credit default", "telco": "Telco churn"}


def files(dataset):
    return [RES / f"real_{dataset}_lrxgb.csv", RES / f"real_{dataset}_tabpfn.csv"]
EST = ["naive_cv", "nested_cv", "holdout"]
MODELS = ["LR", "XGB", "TabPFN"]


def load_real(dataset):
    d = pd.concat([pd.read_csv(f) for f in files(dataset)])
    assert not d.duplicated(["n", "seed", "model", "estimator", "metric"]).any(), "duplicate rows"
    assert d["value"].notna().all(), "missing values"
    return wide(d, ["n", "seed"])


def wide(d, key):
    w = d.pivot_table(index=key + ["model", "metric"], columns="estimator", values="value").reset_index()
    for e in EST:
        w[e + "_gap"] = w[e] - w["true"]
    return w


def load_sim():
    from scripts.analyze import load  # the simulation, current design, with the re-run n=200, 5% cell
    return load("current")[1]


def ms(s):
    return f"{s.mean():+.4f} ({s.sem():.4f})"


def table(rows, cols):
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


def gap_table(w, metric, by):
    """Mean gap (SE) for every estimator, one row per group in `by`."""
    rows = [[*(k if isinstance(k, tuple) else (k,)), *[ms(g[e + "_gap"]) for e in EST]] for k, g in w[w.metric == metric].groupby(by)]
    return table(rows, [*by, *EST])


def spread(w, n):
    """SD of the AUC gap and share of replications off by more than 0.05, at sample size n."""
    g = w[(w.metric == "auc") & (w.n == n)]
    rows = [[e, f"{g[e + '_gap'].std():.4f}", f"{(g[e + '_gap'].abs() > 0.05).mean() * 100:.1f}"] for e in EST]
    return table(rows, ["estimator", "SD of the AUC gap", "% off by > 0.05"])


def wrong_choice(w, by):
    """% of replications where the best of the three models by the estimator is not the best by the reference. Ties broken at random, as analyze.py."""
    a = w[w.metric == "auc"]
    ids = [c for c in a.columns if c in ("boundary", "rate", "n", "n_noise", "seed")]
    p = a.pivot_table(index=ids, columns="model", values=["true", *EST])
    ms_ = [m for m in MODELS if m in p["true"].columns]
    best = p["true"][ms_].idxmax(axis=1)
    out = pd.DataFrame(index=p.index)
    for e in EST:
        top = p[e][ms_].eq(p[e][ms_].max(axis=1), axis=0)
        right = np.array([top.at[i, b] for i, b in best.items()]) / top.sum(axis=1).values
        out[e] = (1 - right) * 100
    out = out.reset_index()
    rows = [[*(k if isinstance(k, tuple) else (k,)), *[f"{g[e].mean():.1f}" for e in EST]] for k, g in out.groupby(by)] if by else [["all", *[f"{out[e].mean():.1f}" for e in EST]]]
    return table(rows, [*(by or ["sample size"]), *EST])


def optimism(w, by):
    a = w[(w.metric == "auc") & w.model.isin(["LR", "XGB"])].assign(sel=lambda d: d.naive_cv - d.nested_cv)
    return table([[*k, ms(g.sel)] for k, g in a.groupby(by)], [*by, "naive minus nested AUC"])


def ref_noise(w, dataset):
    """Standard error of the reference AUC: Hanley-McNeil from the mean reference AUC of each model and n, and a bootstrap for one fitted model."""
    sys.path.insert(0, str(Path(__file__).parents[1] / "src/2_simulation"))
    import os
    os.environ["REAL_DATASET"] = dataset
    import real as R  # lazy: pulls in the model code
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.pipeline import make_pipeline
    X, y, _, ref = R.data(dataset)
    yr, nP, nN = y[ref], int(y[ref].sum()), int(len(ref) - y[ref].sum())

    def hm(A):
        q1, q2 = A / (2 - A), 2 * A * A / (1 + A)
        return np.sqrt((A * (1 - A) + (nP - 1) * (q1 - A * A) + (nN - 1) * (q2 - A * A)) / (nP * nN))
    t = w[w.metric == "auc"].groupby(["model", "n"]).true.mean()
    rows = [[m, n, f"{a:.4f}", f"{hm(a):.4f}"] for (m, n), a in t.items()]
    Xs, ys = R.draw(1000, 0)
    pipe = make_pipeline(R.lr_pre(), LogisticRegression(max_iter=2000)).fit(Xs, ys)
    pr, rng = pipe.predict_proba(X.iloc[ref])[:, 1], np.random.default_rng(0)
    boot = [roc_auc_score(yr[i], pr[i]) for i in (rng.integers(0, len(yr), len(yr)) for _ in range(500))]
    head = (f"The reference set has {len(ref):,} rows ({nP:,} positives, {nN:,} negatives). The reference score is itself an estimate: "
            f"bootstrap SE of the AUC of one LR fitted on n = 1000 (seed 0): {np.std(boot):.4f}.\n\n")
    return head + table(rows, ["model", "n", "mean reference AUC", "SE of the reference AUC (Hanley-McNeil)"])


def main(dataset="credit"):
    r, s = load_real(dataset), load_sim()
    reps = r.groupby("model").apply(lambda g: len(g.drop_duplicates(["n", "seed"])), include_groups=False).to_dict()
    out = [f"# Real-data check: {NAMES[dataset]} (RQ5)\n",
           f"One real dataset, one reference split (seed 0, 30% of the rows, stratified), one reference score per final model. "
           "Training samples of n = 200 / 500 / 1000 are drawn at random from the other 70% (natural positive count; the three samples of a seed are disjoint). "
           "Gap = observed estimate minus the reference score of the final model (trained on all n rows). "
           "**The reference score is itself noisy** (section 8), and the same noise is shared by all replications of a model and n, "
           "so it shifts a mean gap but adds little to the spread across seeds. Mean (SE).\n",
           f"Replications per model: {reps}.\n",
           "## 1. AUC gap by model\n", gap_table(r, "auc", ["model"]),
           "## 2. AUC gap by model and n\n", gap_table(r, "auc", ["model", "n"]),
           "## 3. PR-AUC gap by n (all models) and by model\n", gap_table(r, "prauc", ["n"]), gap_table(r, "prauc", ["model", "n"]),
           "## 4. Spread of the AUC gap (all models pooled)\n", "### n = 200\n", spread(r, 200), "### n = 1000\n", spread(r, 1000),
           "## 5. Best of the three models is not the reference-best (%, by AUC)\n", wrong_choice(r, ["n"]), wrong_choice(r, []),
           "## 6. Selection optimism (naive minus nested AUC) for the tuned models\n", optimism(r, ["model", "n"]),
           "## 7. The simulation, for comparison (current design, all conditions; same statistics)\n",
           "### AUC gap by model\n", gap_table(s, "auc", ["model"]),
           "### AUC gap by n (all models)\n", gap_table(s, "auc", ["n"]),
           "### Spread of the AUC gap, n = 200\n", spread(s, 200),
           "### Best of the three is not the true best (%)\n", wrong_choice(s, ["n"]),
           "### Selection optimism (naive minus nested AUC)\n", optimism(s, ["model", "n"]),
           "## 8. Noise of the reference score\n", ref_noise(r, dataset)]
    print("\n".join(out))


def run(args):
    main(*args[:1])


if __name__ == "__main__":
    run(sys.argv[1:])
