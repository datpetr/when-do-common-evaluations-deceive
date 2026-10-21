"""Semi-synthetic Telco generator (see doc/simulation_plan.md, section 2)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

sys.path.append(str(Path(__file__).parents[1] / "1_preprocessing"))
sys.path.append(str(Path(__file__).parents[2]))
from config import CFG  # noqa: E402
from telco import load_telco  # noqa: E402


class Generator:
    """True logit = L2-LR fit on Telco, linear in cube-root TotalCharges (+ curved terms), intercept shifted to a target positive rate.

    The customers are split once into a training pool (draw() samples from it) and a truth pool (truth() scores on it),
    so true performance is performance on customers the model has never seen."""

    def __init__(self, boundary="linear", rate=None, curve=CFG.design.curve, seed=0):
        self.X, y = load_telco()
        self.cols = list(self.X.columns)
        self.train_idx, self.truth_idx = train_test_split(
            np.arange(len(self.X)), test_size=CFG.design.truth_frac, stratify=y, random_state=CFG.design.pool_seed)
        Z = self._z(self.X, fit=True)
        lr = LogisticRegression(C=CFG.design.truth_C, max_iter=2000).fit(Z, y)
        self.beta, self.b0 = lr.coef_[0], lr.intercept_[0]
        self.boundary, self.curve = boundary, curve
        self.shift = 0.0
        self.rng = np.random.default_rng(seed)
        if rate is not None:  # bisection on the Telco pool
            eta = self._eta(self.X)
            lo, hi = -15.0, 15.0
            for _ in range(60):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if expit(eta + mid).mean() < rate else (lo, mid)
            self.shift = (lo + hi) / 2

    def _z(self, X, fit=False):
        """Truth-scale features: cube-root TotalCharges (as the LR pipeline), then z-score."""
        X = X[self.cols].assign(TotalCharges=lambda d: np.cbrt(d.TotalCharges))
        if fit:
            self.mu, self.sd = X.mean(), X.std()
        return (X - self.mu) / self.sd

    def _eta(self, X):
        Z = self._z(X)
        eta = self.b0 + Z.to_numpy() @ self.beta
        if self.boundary == "curved":  # tenure^2 and Contract x MonthlyCharges
            c = self.curve
            eta = eta + c * (Z["tenure"] ** 2 - 1) + c * Z["MonthlyCharges"] * Z["Contract_Two year"]
        return np.asarray(eta)

    @staticmethod
    def _noise(X, n_noise, rng):
        if not n_noise:
            return X
        noise = pd.DataFrame(rng.standard_normal((len(X), n_noise)), columns=[f"noise{i}" for i in range(n_noise)])
        return pd.concat([X, noise], axis=1)

    def draw(self, n, n_noise=0, rng=None, replace=True):
        """Training sample: X (Telco cols + noise cols), y, true p(x), from the training pool. replace=False gives distinct customers."""
        rng = rng or self.rng
        X = self.X.iloc[rng.choice(self.train_idx, n, replace=replace)].reset_index(drop=True)
        p = expit(self._eta(X) + self.shift)
        y = (rng.random(n) < p).astype(int)
        return self._noise(X, n_noise, rng), y, p

    def truth(self, n_noise=0, rng=None):
        """Every held-out customer once: X (+ noise cols) and the exact p(x)."""
        rng = rng or np.random.default_rng(10_000)
        X = self.X.iloc[self.truth_idx].reset_index(drop=True)
        return self._noise(X, n_noise, rng), expit(self._eta(X) + self.shift)


if __name__ == "__main__":  # smoke test: rates and true AUC per boundary
    from sklearn.metrics import roc_auc_score
    for b in ["linear", "curved"]:
        for r in [0.5, 0.25, 0.05]:
            g = Generator(b, r)
            X, y, p = g.draw(50_000, n_noise=10, rng=np.random.default_rng(1))
            print(f"{b:7s} target={r:.2f} pos={y.mean():.3f} cols={X.shape[1]} trueAUC={roc_auc_score(y, p):.3f}")
