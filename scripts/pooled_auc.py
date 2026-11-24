"""Does pooling the out-of-fold predictions of five fold models lower the AUC? Compares, for plain logistic regression (C = 1, no tuning) on simulated samples:
the pooled out-of-fold AUC (what the study reports), the mean of the five fold AUCs, and the true AUC of the five fold models. Prints markdown."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import CFG

DESCRIPTION = "Pooled versus fold-wise AUC of 5-fold CV for plain LR (args: seeds, default 40)"
CONDITIONS = [(n, rate) for n in (200, 500, 1000) for rate in (0.05, 0.25, 0.5)]


def generator():
    spec = importlib.util.spec_from_file_location("simulation_sim", Path(__file__).parents[1] / "src/2_simulation/sim.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(Path(__file__).parents[1] / "src/1_preprocessing"))
    spec.loader.exec_module(mod)
    return mod.Generator


def true_auc(model, Xt, pt):
    s = model.predict_proba(Xt)[:, 1]
    return roc_auc_score(np.r_[np.ones(len(pt)), np.zeros(len(pt))], np.r_[s, s], sample_weight=np.r_[pt, 1 - pt])


def simulate(seeds=40):
    Generator = generator()
    rows = []
    for boundary in CFG.design.boundary:
        for rate in (0.05, 0.25, 0.5):
            gen = Generator(boundary, rate)
            Xt, pt = gen.truth(0)
            for n in (200, 500, 1000):
                k = gen.fixed_count(n, CFG.design.min_pos, CFG.design.max_skip)
                for seed in range(seeds):
                    rng = np.random.default_rng(seed)
                    X, y, _ = gen.draw(n, 0, rng=rng, replace=False, n_pos=k)
                    if y.sum() < CFG.design.min_pos:
                        continue
                    oof, fold_auc, fold_true = np.zeros(n), [], []
                    for a, b in StratifiedKFold(CFG.evaluation.cv_folds, shuffle=True, random_state=seed).split(X, y):
                        m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000)).fit(X.iloc[a], y[a])
                        oof[b] = m.predict_proba(X.iloc[b])[:, 1]
                        fold_auc.append(roc_auc_score(y[b], oof[b]))
                        fold_true.append(true_auc(m, Xt, pt))
                    rows.append((boundary, rate, n, seed, roc_auc_score(y, oof), np.mean(fold_auc), np.mean(fold_true)))
    return pd.DataFrame(rows, columns=["boundary", "rate", "n", "seed", "pooled", "foldwise", "true_folds"])


def cell(s):
    return f"{s.mean():+.4f} ({s.sem():.4f})"


def run(args):
    d = simulate(int(args[0]) if args else 40)
    d = d.assign(pooling=d.pooled - d.foldwise, pooled_err=d.pooled - d.true_folds, foldwise_err=d.foldwise - d.true_folds)
    print("# Pooled against fold-wise AUC of 5-fold CV (plain LR, C = 1)\n")
    print(f"{len(d)} samples (3 rules x 3 rates x 3 sample sizes x seeds, no noise columns). 'pooling effect' = pooled out-of-fold AUC minus the mean of the five fold AUCs; "
          "'pooled error' and 'fold-wise error' = each estimate minus the mean true AUC of the five fold models. Mean (SE).\n")
    rows = ["| group | samples | pooling effect | pooled error | fold-wise error |", "|---|---|---|---|---|"]
    rows.append(f"| all | {len(d)} | {cell(d.pooling)} | {cell(d.pooled_err)} | {cell(d.foldwise_err)} |")
    for by in ("n", "rate"):
        for k, g in d.groupby(by):
            rows.append(f"| {by} = {k} | {len(g)} | {cell(g.pooling)} | {cell(g.pooled_err)} | {cell(g.foldwise_err)} |")
    print("\n".join(rows))


if __name__ == "__main__":
    run(sys.argv[1:])
