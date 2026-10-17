"""Do the spikes at the extremes hurt LR? Compare current treatment vs clipping vs rank-gaussianizing (train 70%, paired CV)."""
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, QuantileTransformer, StandardScaler
from telco import load_telco

NUM = ["tenure", "MonthlyCharges", "TotalCharges"]


class Clip(BaseEstimator, TransformerMixin):
    """Winsorize to the [lo, hi] percentiles learned on the training fold."""
    def __init__(self, lo=5, hi=95): self.lo, self.hi = lo, hi
    def fit(self, X, y=None): self.b_ = np.percentile(X, [self.lo, self.hi], axis=0); return self
    def transform(self, X): return np.clip(X, *self.b_)


cbrt = FunctionTransformer(np.cbrt)
tot_cbrt = lambda: make_pipeline(cbrt, StandardScaler())
variants = {
    "current (cbrt Total + z)":   [("a", StandardScaler(), ["tenure", "MonthlyCharges"]), ("b", tot_cbrt(), ["TotalCharges"])],
    "clip 5-95% + z":             [("a", make_pipeline(Clip(), StandardScaler()), NUM)],
    "rank -> normal (quantile)":  [("a", QuantileTransformer(n_quantiles=200, output_distribution="normal"), NUM)],
}

X, y = load_telco()
Xtr, _, ytr, _ = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=0)
res = {}
for k, s in variants.items():
    p = Pipeline([("t", ColumnTransformer(s, remainder="passthrough")), ("lr", LogisticRegression(max_iter=3000))])
    r = cross_validate(p, Xtr, ytr, cv=cv, scoring=["roc_auc", "neg_log_loss"])
    res[k] = (r["test_roc_auc"], -r["test_neg_log_loss"])
b_auc, b_ll = res["current (cbrt Total + z)"]
print(f"{'variant':28s} {'AUC':>7s} {'dAUC':>8s} {'logloss':>8s} {'dLL':>8s}")
for k, (a, l) in res.items():
    print(f"{k:28s} {a.mean():.4f} {np.mean(a-b_auc):+.4f} {l.mean():.4f} {np.mean(l-b_ll):+.4f}")
