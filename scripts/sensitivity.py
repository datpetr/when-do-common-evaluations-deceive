"""Sensitivity check tables (doc/results/side_checks/sensitivity_*.md): the main design against three variants of the churn rule, on 24 conditions and seeds 0-39."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import analyze  # noqa: E402

DESCRIPTION = "Sensitivity-check tables (args: [old]; 'old' = skip rule in the n=200, 5% cell; redirect > file.md to save)"
RES = analyze.RES
KEY, EST, MODELS = analyze.KEY, analyze.EST, analyze.MODELS
VARIANTS = ["equal", "reversed", "sparse"]
GRID = dict(rate=(0.05, 0.25), n=(200, 1000), n_noise=(0, 50))
MAXSEED = 40
CELL = (200, 0.05)


def read(files):
    return pd.concat([pd.read_csv(f) for f in files])


def subset(d):
    return d[d.rate.isin(GRID["rate"]) & d.n.isin(GRID["n"]) & d.n_noise.isin(GRID["n_noise"]) & (d.seed < MAXSEED)]


def wide(d):
    assert not d.duplicated(KEY + ["model", "estimator", "metric"]).any(), "duplicate rows"
    assert d["value"].notna().all(), "missing values"
    w = d.pivot_table(index=KEY + ["model", "metric"], columns="estimator", values="value").reset_index()
    for e in EST:
        w[e + "_gap"] = w[e] - w["true"]
    return w


def load(name, rerun=True):
    """name = 'base' or a variant. rerun: the n=200, 5% cell comes from the fixed-count re-run (else from the original skip-rule runs)."""
    if name == "base":
        d = analyze.load("current")[0] if rerun else read(analyze.FILES["current"])
    else:
        d = read([RES / f"sensitivity_{name}_{s}.csv" for s in ("lrxgb", "tabpfn")])
        if rerun and name in VARIANTS:  # the weak-signal run was made with the fixed count from the start
            new = read([RES / f"sensitivity_{name}_n200_r5_{s}.csv" for s in ("lrxgb", "tabpfn")])
            assert ((new.n == CELL[0]) & (new.rate == CELL[1])).all(), "the replacement files must contain only the re-run cell"
            d = pd.concat([d[~((d.n == CELL[0]) & (d.rate == CELL[1]))], new])
    return wide(subset(d))


def table(rows, cols, fmt="{:+.4f}"):
    out = ["| | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    out += ["| " + k + " | " + " | ".join(fmt.format(x) if isinstance(x, (float, np.floating)) else str(x) for x in v) + " |" for k, v in rows.items()]
    return "\n".join(out) + "\n"


def wrong(w, e):
    a = w[w.metric == "auc"].pivot_table(index=KEY, columns="model", values=["true", e])
    best = a["true"][MODELS].idxmax(axis=1)
    top = a[e][MODELS].eq(a[e][MODELS].max(axis=1), axis=0)
    right = np.array([top.at[i, b] for i, b in best.items()]) / top.sum(axis=1).values
    return (1 - right).mean() * 100


def main(mode="new"):
    rerun = mode != "old"
    ws = {k: load(k, rerun) for k in ["base", *VARIANTS]}
    cols = list(ws)
    auc = {k: w[w.metric == "auc"] for k, w in ws.items()}
    pr = {k: w[w.metric == "prauc"] for k, w in ws.items()}
    out = [f"# Sensitivity check tables ({'n=200, 5% cell re-run with a fixed count of 10 positives' if rerun else 'skip rule in the n=200, 5% cell'})\n",
           "Gap = observed minus true. 24 conditions (3 rules x rates 5%, 25% x n 200, 1000 x noise 0, 50), seeds 0-39.\n",
           "Replications per model: " + ", ".join(f"{k} {len(auc[k]) // 3}" for k in cols) + "\n"]
    out += ["## True AUC\n", table({m: [auc[k][auc[k].model == m]["true"].mean() for k in cols] for m in MODELS}, cols, "{:.4f}")]
    share = {}
    for k in cols:
        p = auc[k].pivot_table(index=KEY, columns="model", values="true")[MODELS]
        s = p.idxmax(axis=1).value_counts(normalize=True) * 100
        for m in MODELS:
            share.setdefault(m, []).append(f"{s.get(m, 0):.1f}%")
    out += ["## Share of replications where the model is truly best\n", table(share, cols)]
    rows = {}
    for m, lab in [("LR", "LR"), ("XGB", "XGBoost")]:
        for e, el in zip(EST, ["naive CV", "nested CV", "hold-out"]):
            rows[f"{lab}, {el}"] = [auc[k][auc[k].model == m][e + "_gap"].mean() for k in cols]
    for e, el in [("naive_cv", "naive = nested CV"), ("holdout", "hold-out")]:
        rows[f"TabPFN, {el}"] = [auc[k][auc[k].model == "TabPFN"][e + "_gap"].mean() for k in cols]
    out += ["## AUC gap, mean\n", table(rows, cols)]
    sh = {f"{m}, {e}": [(auc[k][auc[k].model == m][e + "_gap"] < 0).mean() * 100 for k in cols] for m in MODELS for e in EST}
    out += ["## Share of replications that underestimate AUC (%)\n", table(sh, cols, "{:.0f}")]
    rows = {}
    for metric, d in [("AUC", auc), ("PR-AUC", pr)]:
        for m, lab in [("LR", "LR"), ("XGB", "XGBoost")]:
            rows[f"{metric}, {lab}"] = [(d[k][d[k].model == m].naive_cv - d[k][d[k].model == m].nested_cv).mean() for k in cols]
    out += ["## Selection optimism (naive CV minus nested CV)\n", table(rows, cols)]
    out += ["## Best of three is not the true best (%)\n", table({e: [wrong(ws[k], e) for k in cols] for e in EST}, cols, "{:.1f}")]
    sel = {"all conditions": lambda d: d, "5% positives": lambda d: d[d.rate == 0.05], "25% positives": lambda d: d[d.rate == 0.25],
           "5% positives, n = 200": lambda d: d[(d.rate == 0.05) & (d.n == 200)], "5% positives, n = 1000": lambda d: d[(d.rate == 0.05) & (d.n == 1000)]}
    out += ["## PR-AUC gap, hold-out (all models)\n", table({n: [f(pr[k]).holdout_gap.mean() for k in cols] for n, f in sel.items()}, cols)]
    out += ["## Hold-out AUC gap in the n = 200, 5% cell by model\n",
            table({m: [auc[k][(auc[k].model == m) & (auc[k].n == 200) & (auc[k].rate == 0.05)].holdout_gap.mean() for k in cols] for m in MODELS}, cols)]
    print("\n".join(out))


def run(args):
    main(*args[:1])


if __name__ == "__main__":
    run(sys.argv[1:])
