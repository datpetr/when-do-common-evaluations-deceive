"""One replication: observed (CV tuned on its own folds, nested CV, hold-out) vs exact true performance (see doc/planning/simulation_plan.md, 2.4)."""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, brier_score_loss, f1_score, log_loss, roc_auc_score
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from xgboost import XGBClassifier

sys.path.append(str(Path(__file__).parents[1] / "1_preprocessing"))
sys.path.append(str(Path(__file__).parent))
sys.path.append(str(Path(__file__).parents[2]))
from config import CFG  # noqa: E402
from features import lr_preprocessor  # noqa: E402
from sim import Generator  # noqa: E402

MIN_POS = CFG.design.min_pos  # n=200 at 5% gives ~10 positives, ~2 per CV fold


def metrics(y, p, w=None, thr=0.5):
    """w = soft-label weights. Truth passes y=[1..,0..], w=[p, 1-p], so every metric is the exact expectation under p(x)."""
    pred = p > thr
    return {"auc": roc_auc_score(y, p, sample_weight=w), "prauc": average_precision_score(y, p, sample_weight=w),
            "brier": brier_score_loss(y, p, sample_weight=w), "logloss": log_loss(y, p, sample_weight=w, labels=[0, 1]),
            "f1": f1_score(y, pred, sample_weight=w, zero_division=0), "acc": accuracy_score(y, pred, sample_weight=w)}


def folds(seed):
    return StratifiedKFold(CFG.evaluation.cv_folds, shuffle=True, random_state=seed)


def models(seed, lr_pre=None):
    """lr_pre: the unfitted LR preprocessing (default: the simulation's, features.lr_preprocessor)."""
    lr = GridSearchCV(make_pipeline(lr_pre or lr_preprocessor(), LogisticRegression(max_iter=2000)),
                      {"logisticregression__C": CFG.lr.C}, scoring="roc_auc", cv=folds(seed))
    xgb = RandomizedSearchCV(XGBClassifier(n_jobs=1, random_state=seed, device=os.environ.get("XGB_DEVICE", "cpu")), CFG.xgb.grid(),
                             n_iter=CFG.xgb.n_iter, scoring="roc_auc", cv=folds(seed), random_state=seed)
    out = {"LR": lr, "XGB": xgb}
    if os.environ.get("TABPFN_TOKEN"):  # weights need a one-time license acceptance, see TabPFNLicenseError
        from tabpfn import TabPFNClassifier  # no hyperparameters to tune
        out["TabPFN"] = TabPFNClassifier(random_state=seed)
    return out


def truth_set(gen, n_noise, seed):
    """Shared by all replications of a condition: the held-out customers, each as a positive (weight p) and a negative (weight 1-p)."""
    X, p = gen.truth(n_noise, np.random.default_rng(10_000 + seed))
    return X, np.r_[np.ones(len(p)), np.zeros(len(p))], np.r_[p, 1 - p]


def cv_with_truth(est, X, y, Xt, seed):
    oof, on_truth = np.zeros(len(y)), []
    for tr, te in folds(seed).split(X, y):
        m = clone(est).fit(X.iloc[tr], y[tr])
        oof[te] = m.predict_proba(X.iloc[te])[:, 1]
        on_truth.append(m.predict_proba(Xt)[:, 1])
    return oof, on_truth


def mean_true(on_truth, truth, thr):
    _, yt, wt = truth
    ms = [metrics(yt, np.r_[p, p], wt, thr) for p in on_truth]
    return {k: float(np.mean([m[k] for m in ms])) for k in ms[0]}


def run_one(gen, n, n_noise, seed, truth, names=None, same_size=False):
    """Returns one row per (model, estimator, metric) with the value; None if too few positives. same_size also scores the models each estimator trained.

    The number of positives is random, except where a random draw would often fall below MIN_POS (n=200 at 5%): there it is fixed at its
    expected value (gen.fixed_count), so no draw is skipped and the average sample rate stays on target."""
    rng = np.random.default_rng(seed)
    k = gen.fixed_count(n, MIN_POS, CFG.design.max_skip)
    X, y, _ = gen.draw(n, n_noise, rng=rng, replace=False, n_pos=k)
    if y.sum() < MIN_POS:
        return None
    return evaluate(X, y, truth, seed, names, same_size).assign(n=n, n_noise=n_noise, seed=seed)


def evaluate(X, y, truth, seed, names=None, same_size=False, lr_pre=None):
    """Observed (naive CV, nested CV, hold-out) and reference performance of every model for one training sample (X, y).

    truth = (Xt, yt, wt): the simulation passes every held-out customer twice with soft-label weights wt; a real-data reference set has
    wt = None and its own labels yt (src/2_simulation/real.py). Returns one row per (model, estimator, metric)."""
    thr = y.mean()  # ponytail: fixed threshold = training prevalence for F1/acc; tune in the inner CV if F1 matters
    Xt, yt, wt = truth
    Xa, Xb, ya, yb = train_test_split(X, y, test_size=CFG.evaluation.holdout_test_size, stratify=y, random_state=seed)
    rows = []
    for name, est in models(seed, lr_pre).items():
        if names and name not in names:
            continue
        est.fit(X, y)  # final model on all n rows
        pt = est.predict_proba(Xt)[:, 1]
        res = {"true": metrics(yt, pt if wt is None else np.r_[pt, pt], wt, thr)}
        tuned = hasattr(est, "best_estimator_")
        if same_size:
            oof, on_truth = cv_with_truth(est.best_estimator_ if tuned else est, X, y, Xt, seed)
            res["naive_cv"], res["true_naive_folds"] = metrics(y, oof, thr=thr), mean_true(on_truth, truth, thr)
            if tuned:
                oof, on_truth = cv_with_truth(est, X, y, Xt, seed)
                res["nested_cv"], res["true_nested_folds"] = metrics(y, oof, thr=thr), mean_true(on_truth, truth, thr)
            else:
                res["nested_cv"], res["true_nested_folds"] = res["naive_cv"], res["true_naive_folds"]
            hold = est.fit(Xa, ya)
            res["holdout"], res["true_holdout_model"] = metrics(yb, hold.predict_proba(Xb)[:, 1], thr=thr), mean_true([hold.predict_proba(Xt)[:, 1]], truth, thr)
        else:
            # naive CV = the selected config scored on the very folds that selected it; untuned models have no selection, so it is plain CV
            res["naive_cv"] = metrics(y, cross_val_predict(est.best_estimator_ if tuned else est, X, y, cv=folds(seed), method="predict_proba")[:, 1], thr=thr)
            # nested CV = the whole tuning step repeated inside every outer training part; identical to naive CV when nothing is tuned
            res["nested_cv"] = metrics(y, cross_val_predict(est, X, y, cv=folds(seed), method="predict_proba")[:, 1], thr=thr) if tuned else res["naive_cv"]
            res["holdout"] = metrics(yb, est.fit(Xa, ya).predict_proba(Xb)[:, 1], thr=thr)
        rows += [{"model": name, "estimator": e, "metric": m, "value": v} for e, d in res.items() for m, v in d.items()]
    return pd.DataFrame(rows)


if __name__ == "__main__":  # one cheap condition end to end; checks shape, truth and no leakage into the pipeline
    gen = Generator(CFG.design.boundary[0], 0.25)
    assert not set(gen.train_idx) & set(gen.truth_idx), "training and truth pools overlap"
    truth = truth_set(gen, 10, 0)
    out = run_one(gen, 500, 10, 0, truth, names=None)
    wide = out.pivot_table(index=["model", "metric"], columns="estimator", values="value")
    wide["naive-true"] = wide["naive_cv"] - wide["true"]
    wide["nested-true"] = wide["nested_cv"] - wide["true"]
    print(wide.round(3).to_string())
    auc = wide.xs("auc", level="metric")
    assert (auc[["true", "naive_cv", "nested_cv", "holdout"]].stack().between(0.5, 1)).all(), "AUC out of range"
    assert 0.7 < auc.loc["LR", "true"] < CFG.truth.ceiling_auc + 0.01, "LR true AUC should be below, and not far from, the generator's ceiling AUC"
    print("ok")
