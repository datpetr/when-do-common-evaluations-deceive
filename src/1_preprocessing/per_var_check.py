"""Per-variable transforms vs uniform z-score: paired repeated CV on LR (70% train)."""
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, PowerTransformer, StandardScaler
from telco import load_telco

X, y = load_telco()
Xtr, _, ytr, _ = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
Z, YJ = StandardScaler, lambda: PowerTransformer("yeo-johnson")
LOG = lambda: make_pipeline(FunctionTransformer(np.log1p), StandardScaler())
specs = {
    "all z-score":              [("a", Z(), ["tenure", "MonthlyCharges", "TotalCharges"])],
    "all Yeo-Johnson":          [("a", YJ(), ["tenure", "MonthlyCharges", "TotalCharges"])],
    "z + z + YJ(Total)":        [("a", Z(), ["tenure", "MonthlyCharges"]), ("b", YJ(), ["TotalCharges"])],
    "z + z + log1p(Total)":     [("a", Z(), ["tenure", "MonthlyCharges"]), ("b", LOG(), ["TotalCharges"])],
}
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=0)  # same folds for all
res = {}
for k, s in specs.items():
    p = Pipeline([("t", ColumnTransformer(s, remainder="passthrough")), ("lr", LogisticRegression(max_iter=3000))])
    res[k] = cross_val_score(p, Xtr, ytr, cv=cv, scoring="roc_auc")
base = res["all z-score"]
for k, v in res.items():
    d = v - base
    print(f"{k:22s} AUC {v.mean():.4f}  diff vs z {d.mean():+.4f} (se {d.std()/np.sqrt(len(d)):.4f})")
