"""Is nested CV pessimistic because its pooled AUC mixes fold models with different selected settings? For LR and XGBoost, on the samples of the main grid,
compares the pooled out-of-fold AUC with the mean of the five fold AUCs, for naive CV (one setting) and nested CV (one setting per fold)."""
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.base import clone
from sklearn.metrics import roc_auc_score

from config import CFG

ROOT = Path(__file__).parents[1]
DESCRIPTION = "Pooled versus fold-wise AUC of naive and nested CV for LR and XGBoost (args: seeds, default 10 | tabpfn)"


def one(boundary, rate, n, n_noise, seed):
    sys.path[:0] = [str(ROOT / "src/2_simulation"), str(ROOT / "src/1_preprocessing")]  # the simulation's sim.py, not scripts/sim.py
    from run import folds, models
    from sim import Generator
    gen = Generator(boundary, rate)
    X, y, _ = gen.draw(n, n_noise, rng=np.random.default_rng(seed), replace=False, n_pos=gen.fixed_count(n, CFG.design.min_pos, CFG.design.max_skip))
    if y.sum() < CFG.design.min_pos:
        return []
    rows = []
    for name in ("LR", "XGB"):
        est = models(seed)[name]
        fixed = clone(est).fit(X, y).best_estimator_
        for estimator, model in (("naive_cv", fixed), ("nested_cv", est)):
            oof, fold_auc, chosen = np.zeros(n), [], set()
            for tr, te in folds(seed).split(X, y):
                m = clone(model).fit(X.iloc[tr], y[tr])
                oof[te] = m.predict_proba(X.iloc[te])[:, 1]
                fold_auc.append(roc_auc_score(y[te], oof[te]))
                chosen.add(str(getattr(m, "best_params_", "fixed")))
            rows.append((boundary, rate, n, n_noise, seed, name, estimator, roc_auc_score(y, oof), np.mean(fold_auc), len(chosen)))
    return rows


def tabpfn(seeds=10):
    """The same samples and folds for TabPFN, which has nothing to tune (naive CV = nested CV). One process (GPU); appends as it goes, so a rerun resumes."""
    sys.path[:0] = [str(ROOT / "src/2_simulation"), str(ROOT / "src/1_preprocessing")]
    from run import folds
    from sim import Generator
    from tabpfn import TabPFNClassifier
    out = ROOT / "data/results/mechanisms/pooled_nested_tabpfn.csv"
    cols = ["boundary", "rate", "n", "n_noise", "seed", "model", "estimator", "pooled", "foldwise", "settings"]
    done = set(map(tuple, pd.read_csv(out)[cols[:5]].values)) if out.exists() else set()
    d = CFG.design
    jobs = list(product(d.boundary, d.rate, d.n, d.n_noise, range(seeds)))
    gens = {}
    for i, job in enumerate(jobs, 1):
        boundary, rate, n, n_noise, seed = job
        if job in done:
            continue
        gen = gens.setdefault((boundary, rate), Generator(boundary, rate))
        X, y, _ = gen.draw(n, n_noise, rng=np.random.default_rng(seed), replace=False, n_pos=gen.fixed_count(n, d.min_pos, d.max_skip))
        if y.sum() >= d.min_pos:
            oof, fold_auc = np.zeros(n), []
            for tr, te in folds(seed).split(X, y):
                oof[te] = TabPFNClassifier(random_state=seed).fit(X.iloc[tr], y[tr]).predict_proba(X.iloc[te])[:, 1]
                fold_auc.append(roc_auc_score(y[te], oof[te]))
            row = [*job, "TabPFN", "naive_cv", roc_auc_score(y, oof), np.mean(fold_auc), 1]
            pd.DataFrame([row], columns=cols).to_csv(out, mode="a", header=not out.exists(), index=False)
        if i % 20 == 0:
            print(f"{i}/{len(jobs)}", flush=True)
    print("done", flush=True)


def run(args):
    if args[:1] == ["tabpfn"]:
        return tabpfn()
    seeds = int(args[0]) if args else 10
    d = CFG.design
    jobs = product(d.boundary, d.rate, d.n, d.n_noise, range(seeds))
    rows = sum(Parallel(n_jobs=-1)(delayed(one)(*j) for j in jobs), [])
    df = pd.DataFrame(rows, columns=["boundary", "rate", "n", "n_noise", "seed", "model", "estimator", "pooled", "foldwise", "settings"])
    out = ROOT / "data/results/mechanisms"
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "pooled_nested.csv", index=False)
    report(df)


def report(df):
    def cell(g, col):
        s = g.groupby("seed")[col].agg(["sum", "size"])
        mean, G = g[col].mean(), len(s)
        se = np.sqrt(G / (G - 1) * ((s["sum"] - mean * s["size"]) ** 2).sum()) / len(g)
        return f"{mean:+.4f} ({se:.4f})"

    df = df.assign(effect=df.pooled - df.foldwise)
    print("# Pooled against fold-wise AUC (LR and XGBoost)\n")
    print("'pooling effect' = pooled out-of-fold AUC minus the mean of the five fold AUCs. Mean (SE clustered by seed).\n")
    print("| model | group | samples | naive CV effect | nested CV effect | distinct settings (nested) |\n|---|---|---|---|---|---|")
    w = df.pivot_table(index=["model", "boundary", "rate", "n", "n_noise", "seed"], columns="estimator", values="effect").reset_index()
    for model in ("LR", "XGB"):
        m, nested = w[w.model == model], df[(df.model == model) & (df.estimator == "nested_cv")]
        groups = [("all", m, nested)] + [(f"{by} = {k}", m[m[by] == k], nested[nested[by] == k]) for by in ("n", "rate") for k in sorted(m[by].unique())]
        for label, g, h in groups:
            print(f"| {model} | {label} | {len(g)} | {cell(g, 'naive_cv')} | {cell(g, 'nested_cv')} | {h.settings.mean():.1f} |")


if __name__ == "__main__":
    run(sys.argv[1:])
