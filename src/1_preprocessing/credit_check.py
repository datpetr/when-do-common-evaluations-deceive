"""Credit: which transform for the money columns? Skew per Tukey rung + fitted lambdas (train 70% only) + LR 5-fold CV AUC.
Same protocol as power_check.py (Telco). Every transform lives inside the pipeline, so it is refit on each training fold."""
import numpy as np
from scipy.stats import skew
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PowerTransformer
from credit import load_credit
from features import CREDIT_MONEY, credit_preprocessor

X, y = load_credit(encode=False)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)

print("skew of money columns on train (|skew| > 0.5 = worth transforming)")
rungs = {"raw": lambda a: a, "sqrt*": lambda a: np.sign(a) * np.sqrt(np.abs(a)), "cbrt": np.cbrt,
         "asinh": np.arcsinh, "Yeo-Johnson": lambda a: PowerTransformer("yeo-johnson").fit_transform(a[:, None])[:, 0]}
print(f"{'column':10s}" + "".join(f"{r:>13s}" for r in rungs) + "   YJ lambda")
for c in CREDIT_MONEY:
    a = Xtr[c].to_numpy(float)
    lam = PowerTransformer("yeo-johnson").fit(a[:, None]).lambdas_[0]
    print(f"{c:10s}" + "".join(f"{skew(f(a)):13.2f}" for f in rungs.values()) + f"{lam:12.2f}")
print("(* signed sqrt; lambda 1 = none, 0.5 = sqrt, 0 = log, <0 = reciprocal-like)")

print("\nLR 5-fold CV AUC on train (mean +- sd), C=1:")
for m in ("none", "cbrt", "yj", "boxcox", "mixed"):
    pipe = make_pipeline(credit_preprocessor(m), LogisticRegression(max_iter=3000))
    s = cross_val_score(pipe, Xtr, ytr, cv=5, scoring="roc_auc")
    print(f"  {m:8s} {s.mean():.4f} +- {s.std():.4f}")
