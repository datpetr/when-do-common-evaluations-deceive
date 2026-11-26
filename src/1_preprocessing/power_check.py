"""Does a power transform help? Shape + LR CV AUC (train 70% only)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, PowerTransformer, StandardScaler
from telco import load_telco

NUM = ["tenure", "MonthlyCharges", "TotalCharges"]
X, y = load_telco()
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)

shift = FunctionTransformer(lambda a: a + 1)  # Box-Cox needs > 0; tenure and TotalCharges have zeros
tf = {
    "z-score": StandardScaler(),
    "Yeo-Johnson": PowerTransformer("yeo-johnson"),
    "Box-Cox (x+1)": make_pipeline(shift, PowerTransformer("box-cox")),
}

fig, ax = plt.subplots(3, 3, figsize=(11, 8))
for i, (name, t) in enumerate(tf.items()):
    Z = t.fit(Xtr[NUM]).transform(Xtr[NUM])
    sk = [float(np.round(((z - z.mean()) ** 3).mean() / z.std() ** 3, 2)) for z in Z.T]
    print(f"{name:14s} skew {sk}")
    for j, c in enumerate(NUM):
        ax[i, j].hist(Z[:, j], bins=30, density=True)
        ax[i, j].set_title(f"{c} | {name}", fontsize=9)
plt.tight_layout(); plt.savefig("doc/figures/power_check.png", dpi=100)

print("\nLR 5-fold CV AUC on train (mean +- sd), C=1:")
for name, t in tf.items():
    pipe = Pipeline([("t", ColumnTransformer([("n", t, NUM)], remainder="passthrough")),
                     ("lr", LogisticRegression(max_iter=3000))])
    s = cross_val_score(pipe, Xtr, ytr, cv=5, scoring="roc_auc")
    print(f"  {name:14s} {s.mean():.4f} +- {s.std():.4f}")
