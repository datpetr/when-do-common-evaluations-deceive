"""One replication: observed (5-fold CV, hold-out) vs exact true performance (see doc/simulation_plan.md, 2.4)."""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, brier_score_loss, f1_score, log_loss, roc_auc_score
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from xgboost import XGBClassifier

sys.path.append(str(Path(__file__).parents[1] / "1_preprocessing"))
sys.path.append(str(Path(__file__).parent))
from features import lr_preprocessor  # noqa: E402
from sim import Generator  # noqa: E402

N_TRUTH, MIN_POS = int(os.environ.get("N_TRUTH", 50_000)), 10  # n=200 at 5% gives ~10 positives, ~2 per CV fold


def metrics(y, p, w=None, thr=0.5):
    """w = soft-label weights. Truth passes y=[1..,0..], w=[p, 1-p], so every metric is the exact expectation under p(x)."""
    pred = p > thr
    return {"auc": roc_auc_score(y, p, sample_weight=w), "prauc": average_precision_score(y, p, sample_weight=w),
            "brier": brier_score_loss(y, p, sample_weight=w), "logloss": log_loss(y, p, sample_weight=w, labels=[0, 1]),
            "f1": f1_score(y, pred, sample_weight=w, zero_division=0), "acc": accuracy_score(y, pred, sample_weight=w)}


def models(seed):
    lr = GridSearchCV(make_pipeline(lr_preprocessor(), LogisticRegression(max_iter=2000)),
                      {"logisticregression__C": CFG["lr"]["C"]}, scoring="roc_auc", cv=folds(seed))
    xgb = RandomizedSearchCV(XGBClassifier(n_jobs=1, random_state=seed), {k: v for k, v in CFG["xgb"].items() if k != "n_iter"},
                             n_iter=CFG["xgb"]["n_iter"], scoring="roc_auc", cv=folds(seed), random_state=seed)
    out = {"LR": lr, "XGB": xgb}
    if os.environ.get("TABPFN_TOKEN"):  # weights need a one-time license acceptance, see TabPFNLicenseError
        from tabpfn import TabPFNClassifier  # no hyperparameters to tune
        out["TabPFN"] = TabPFNClassifier(random_state=seed)
    return out


def truth_set(gen, n_noise, seed):
    """Shared by all replications of a condition."""
    X, _, p = gen.draw(N_TRUTH, n_noise, rng=np.random.default_rng(10_000 + seed))
    return X, np.r_[np.ones(N_TRUTH), np.zeros(N_TRUTH)], np.r_[p, 1 - p]


def run_one(gen, n, n_noise, seed, truth, names=None):
    """Returns one row per (model, estimator, metric) with the value; None if too few positives."""
    rng = np.random.default_rng(seed)
    X, y, _ = gen.draw(n, n_noise, rng=rng, replace=False)
    if y.sum() < MIN_POS:
        return None
    thr = y.mean()  # ponytail: fixed threshold = training prevalence for F1/acc; tune in the inner CV if F1 matters
    Xt, yt, wt = truth
    outer = StratifiedKFold(5, shuffle=True, random_state=seed)
    Xa, Xb, ya, yb = train_test_split(X, y, test_size=0.3, stratify=y, random_state=seed)
    rows = []
    for name, est in models(seed).items():
        if names and name not in names:
            continue
        est.fit(X, y)  # final model on all n rows
        pt = est.predict_proba(Xt)[:, 1]
        res = {"true": metrics(yt, np.r_[pt, pt], wt, thr)}
        # CV as usually reported: the selected config scored on the very folds that selected it; untuned models have no selection, so it is plain CV
        res["naive_cv"] = metrics(y, cross_val_predict(getattr(est, "best_estimator_", est), X, y, cv=cv, method="predict_proba")[:, 1], thr=thr)
        res["holdout"] = metrics(yb, est.fit(Xa, ya).predict_proba(Xb)[:, 1], thr=thr)
        rows += [{"model": name, "estimator": e, "metric": m, "value": v} for e, d in res.items() for m, v in d.items()]
    return pd.DataFrame(rows).assign(n=n, n_noise=n_noise, seed=seed)


if __name__ == "__main__":  # one cheap condition end to end; checks shape, truth and no leakage into the pipeline
    gen = Generator("linear", 0.25)
    truth = truth_set(gen, 10, 0)
    out = run_one(gen, 500, 10, 0, truth, names=None)
    wide = out.pivot_table(index=["model", "metric"], columns="estimator", values="value")
    wide["cv-true"] = wide["naive_cv"] - wide["true"]
    print(wide.round(3).to_string())
    auc = wide.xs("auc", level="metric")
    assert (auc[["true", "naive_cv", "holdout"]].stack().between(0.5, 1)).all(), "AUC out of range"
    assert abs(auc.loc["LR", "true"] - 0.85) < 0.06, "LR true AUC should be near the generator's AUC"
    print("ok")
