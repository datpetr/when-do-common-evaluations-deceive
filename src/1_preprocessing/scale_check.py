"""Split first, fit z-score on train numerics only, plot before/after."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from telco import load_telco

NUM = ["tenure", "MonthlyCharges", "TotalCharges"]
X, y = load_telco()
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
sc = StandardScaler().fit(Xtr[NUM])  # train only
Ztr, Zte = sc.transform(Xtr[NUM]), sc.transform(Xte[NUM])

print("train mean/sd:", Ztr.mean(0).round(3), Ztr.std(0, ddof=0).round(3))
print("test  mean/sd:", Zte.mean(0).round(3), Zte.std(0, ddof=0).round(3))
print("train pos rate", ytr.mean().round(3), "test", yte.mean().round(3))

fig, ax = plt.subplots(2, 3, figsize=(12, 6))
for j, c in enumerate(NUM):
    ax[0, j].hist(Xtr[c], bins=30, alpha=.6, density=True, label="train")
    ax[0, j].hist(Xte[c], bins=30, alpha=.6, density=True, label="test")
    ax[0, j].set_title(f"{c} (raw)")
    ax[1, j].hist(Ztr[:, j], bins=30, alpha=.6, density=True, label="train")
    ax[1, j].hist(Zte[:, j], bins=30, alpha=.6, density=True, label="test")
    ax[1, j].set_title(f"{c} (z-scored, scaler fit on train)")
    ax[1, j].axvline(0, color="k", lw=.8)
ax[0, 0].legend()
plt.tight_layout()
plt.savefig("doc/figures/scaling_check.png", dpi=110)
