"""Semi-synthetic Telco generator: real customers as covariates, churn simulated from a hand-written rule (see paper/sections/methods/generator.md)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.stats import binom
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

sys.path.append(str(Path(__file__).parents[1] / "1_preprocessing"))
sys.path.append(str(Path(__file__).parents[2]))
from config import CFG  # noqa: E402
from telco import load_telco  # noqa: E402


def bayes_auc(p):
    """AUC of the true probabilities themselves, the ceiling for any model: every customer is a positive with weight p and a negative with weight 1-p."""
    return roc_auc_score(np.r_[np.ones(len(p)), np.zeros(len(p))], np.r_[p, p], sample_weight=np.r_[p, 1 - p])


class Generator:
    """p(x) = expit(strength * score(x) + shift), score = hand-written points from five real columns.

    boundary: additive (points just add up) | interaction (additive plus two combined effects) | rules (a small if-then table).
    shift sets the positive rate over the Telco pool, strength sets how predictable churn is (best possible AUC = ceiling_auc).
    The customers are split once into a training pool (draw() samples from it) and a truth pool (truth() scores on it),
    so true performance is performance on customers the model has never seen."""

    def __init__(self, boundary="additive", rate=None, seed=0, truth=None):
        self.T = truth or CFG.truth  # rule weights; the sensitivity check passes a modified copy
        self.X, y = load_telco()
        self.train_idx, self.truth_idx = train_test_split(
            np.arange(len(self.X)), test_size=CFG.design.truth_frac, stratify=y, random_state=CFG.design.pool_seed)  # y is used only to stratify the split
        self.boundary = boundary
        self.charge_cut = self.X["MonthlyCharges"].median()
        self.rng = np.random.default_rng(seed)
        self.strength, self.shift = 1.0, 0.0
        if rate is not None:
            self._calibrate(rate)

    def _score(self, X):
        T = self.T
        m2m = (X["Contract_One year"] + X["Contract_Two year"] == 0).to_numpy()
        short = (X["tenure"] < T.short_tenure).to_numpy()
        fiber = (X["InternetService_Fiber optic"] == 1).to_numpy()
        nosup = (X["TechSupport_Yes"] == 0).to_numpy()
        high = (X["MonthlyCharges"] > self.charge_cut).to_numpy()
        if self.boundary == "rules":
            return np.select([m2m & short, m2m & (fiber | nosup), m2m, fiber & nosup], T.leaf_scores, default=0.0)
        score = T.w_contract * m2m + T.w_tenure * short + T.w_fiber * fiber + T.w_nosupport * nosup + T.w_charges * high
        if self.boundary == "interaction":
            score = score + T.w_interaction * ((m2m & short) + (fiber & high))
        return score.astype(float)

    def p(self, X):
        return expit(self.strength * self._score(X) + self.shift)

    def _calibrate(self, rate):
        """Two nested bisections on the whole Telco pool: the shift fixes the positive rate, the strength fixes the best possible AUC."""
        s = self._score(self.X)

        def shift_for(strength):
            lo, hi = -30.0, 30.0
            for _ in range(50):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if expit(strength * s + mid).mean() < rate else (lo, mid)
            return (lo + hi) / 2

        lo, hi = 0.01, 30.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if bayes_auc(expit(mid * s + shift_for(mid))) < CFG.truth.ceiling_auc else (lo, mid)
        self.strength = (lo + hi) / 2
        self.shift = shift_for(self.strength)
        q = self.p(self.X)  # a coarse rule (few distinct scores) can make the targets unreachable: fail instead of silently missing them
        assert abs(q.mean() - rate) < 1e-3 and abs(bayes_auc(q) - CFG.truth.ceiling_auc) < 1e-3, \
            f"{self.boundary}: cannot reach rate {rate} and ceiling AUC {CFG.truth.ceiling_auc} (got {q.mean():.3f}, {bayes_auc(q):.3f})"

    @staticmethod
    def _noise(X, n_noise, rng):
        if not n_noise:
            return X
        noise = pd.DataFrame(rng.standard_normal((len(X), n_noise)), columns=[f"noise{i}" for i in range(n_noise)])
        return pd.concat([X, noise], axis=1)

    def expected_positives(self, n):
        """Expected number of positives in a sample of n customers drawn from the training pool."""
        return n * self.p(self.X.iloc[self.train_idx]).mean()

    def fixed_count(self, n, min_pos, max_skip):
        """The number of positives to fix in every sample of n customers, or None when the count can stay random.

        A natural draw has a random count. If it would fall below min_pos (too few for the cross-validation) in more than max_skip of the draws,
        skipping them would push the average sample rate above the target, so the count is fixed at its expected value instead.
        The count is a sum of independent Bernoulli(p) terms; a binomial with the same mean is used for the probability of falling below min_pos."""
        mu = self.expected_positives(n)
        if binom.cdf(min_pos - 1, n, mu / n) <= max_skip:
            return None
        k = int(round(mu))
        assert k >= min_pos, f"expected count {mu:.1f} is below min_pos {min_pos}: no fixed count can meet the floor"
        return k

    def draw(self, n, n_noise=0, rng=None, replace=True, n_pos=None, max_tries=100_000):
        """Training sample: X (Telco cols + noise cols), y, true p(x), from the training pool. replace=False gives distinct customers.

        n_pos fixes the number of positives: the draw is repeated on the same random stream until y.sum() == n_pos. This samples the natural
        distribution given that count, with no rejection bias. The first attempt is the plain draw, so a seed whose plain draw already has
        n_pos positives returns exactly the sample it returned before this option existed."""
        rng = rng or self.rng
        for _ in range(1 if n_pos is None else max_tries):
            X = self.X.iloc[rng.choice(self.train_idx, n, replace=replace)].reset_index(drop=True)
            p = self.p(X)
            y = (rng.random(n) < p).astype(int)
            if n_pos is None or y.sum() == n_pos:
                return self._noise(X, n_noise, rng), y, p
        raise RuntimeError(f"no sample with exactly {n_pos} positives in {max_tries} draws (n={n}, mean count {self.expected_positives(n):.1f})")

    def truth(self, n_noise=0, rng=None):
        """Every held-out customer once: X (+ noise cols) and the exact p(x)."""
        rng = rng or np.random.default_rng(10_000)
        X = self.X.iloc[self.truth_idx].reset_index(drop=True)
        return self._noise(X, n_noise, rng), self.p(X)


if __name__ == "__main__":  # smoke test: rate, ceiling AUC and the spread of p per boundary and rate
    for b in CFG.design.boundary:
        for r in CFG.design.rate:
            g = Generator(b, r)
            X, y, p = g.draw(50_000, n_noise=10, rng=np.random.default_rng(1))
            print(f"{b:11s} target={r:.2f} pos={y.mean():.3f} mean_p={p.mean():.3f} cols={X.shape[1]} ceilingAUC={bayes_auc(p):.3f} "
                  f"strength={g.strength:.2f} shift={g.shift:+.2f} p95={np.quantile(p, .95):.2f}")
