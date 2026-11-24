"""Is average precision biased upwards when the evaluation set has few positives? Scores customers with the TRUE probability p(x), so no model error
enters: any difference between the sample value and the population value comes from the sample alone. Prints markdown, writes paper/figures/fig_apbias.pdf."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from config import CFG  # noqa: E402

DESCRIPTION = "Small-sample bias of average precision: true-probability score, evaluation sets of 60/150/300 customers (args: draws, default 1000)"
SIZES = [60, 150, 300]  # a 30% hold-out of n = 200, 500, 1000
BINS = [(1, 2), (3, 4), (5, 9), (10, 19), (20, 49), (50, 99), (100, 10_000)]


def population_score(p, score):
    """AP and AUC of `score` on a population with exact label probabilities p (soft labels: every customer twice, weights p and 1 - p)."""
    y, w, s = np.r_[np.ones(len(p)), np.zeros(len(p))], np.r_[p, 1 - p], np.r_[score, score]
    return average_precision_score(y, s, sample_weight=w), roc_auc_score(y, s, sample_weight=w)


def scores(p, target_auc=0.78):
    """The true probability, and a degraded score logit(p) + N(0, sigma^2) with sigma chosen so that its population AUC is about target_auc,
    like a fitted model (true AUC 0.75 to 0.83 in the study); the noise is drawn once per customer."""
    z = np.log(p / (1 - p))
    eps = np.random.default_rng(1).standard_normal(len(p))
    lo, hi = 0.0, 6.0
    for _ in range(14):
        sig = (lo + hi) / 2
        if population_score(p, z + sig * eps)[1] > target_auc:
            lo = sig
        else:
            hi = sig
    return {"true p": p, "degraded": z + (lo + hi) / 2 * eps}


def simulate(draws=1000):
    import importlib.util  # src/2_simulation/sim.py by path: scripts/sim.py is another module of the same name
    spec = importlib.util.spec_from_file_location("simulation_sim", Path(__file__).parents[1] / "src/2_simulation/sim.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(Path(__file__).parents[1] / "src/1_preprocessing"))
    spec.loader.exec_module(mod)
    Generator = mod.Generator
    rows = []
    for boundary in CFG.design.boundary:
        for rate in CFG.design.rate:
            gen = Generator(boundary, rate)
            p = gen.p(gen.X.iloc[gen.train_idx])
            p = np.asarray(p)
            for name, score in scores(p).items():
                ap0, auc0 = population_score(p, score)
                rng = np.random.default_rng(0)
                for m in SIZES:
                    for _ in range(draws):
                        i = rng.choice(len(p), m, replace=False)
                        y = (rng.random(m) < p[i]).astype(int)
                        if y.sum() == 0 or y.sum() == m:
                            continue
                        rows.append((name, boundary, rate, m, int(y.sum()), average_precision_score(y, score[i]) - ap0, roc_auc_score(y, score[i]) - auc0, ap0, auc0))
    return pd.DataFrame(rows, columns=["score", "boundary", "rate", "m", "positives", "ap_bias", "auc_bias", "ap_pop", "auc_pop"])


def binned(df, score="true p"):
    df = df[df.score == score]
    df = df.assign(bin=pd.cut(df.positives, [lo - 0.5 for lo, _ in BINS] + [10_000.5], labels=[f"{lo}-{hi}" if hi < 10_000 else f"{lo}+" for lo, hi in BINS]))
    g = df.groupby("bin", observed=True)
    return pd.DataFrame({"evaluation sets": g.size(), "mean positives": g.positives.mean().round(1),
                         "AP bias": g.ap_bias.mean(), "SE (AP)": g.ap_bias.sem(), "AUC bias": g.auc_bias.mean(), "SE (AUC)": g.auc_bias.sem()})


def figure(df, path):
    import matplotlib
    matplotlib.use("pdf")
    import matplotlib.pyplot as plt
    from scripts.figures import F, style
    style()
    fig, axes = plt.subplots(1, 2, figsize=(F.width, F.heights["tuning"]), sharey=True)
    for ax, (score, title) in zip(axes, [("true p", "true probability as score"), ("degraded", "degraded score (AUC about 0.78)")]):
        b = binned(df, score)
        x = np.arange(len(b))
        ax.errorbar(x - 0.05, b["AP bias"], yerr=1.96 * b["SE (AP)"], color=F.color["wrong"], marker="o", ms=F.marker_size, lw=F.line_width, capsize=1.5, elinewidth=0.6, label="average precision")
        ax.errorbar(x + 0.05, b["AUC bias"], yerr=1.96 * b["SE (AUC)"], color=F.color["naive_cv"], marker="s", ms=F.marker_size, lw=F.line_width, capsize=1.5, elinewidth=0.6, label="ROC-AUC")
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_xticks(x, [k.replace("100+", "100+") for k in b.index], fontsize=5.5, rotation=45)
        ax.set_title(title, fontsize=F.title_size - 1)
        ax.set_xlabel("positives in the set")
    axes[0].set_ylabel("sample minus population")
    axes[0].legend(frameon=False, fontsize=6)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def run(args):
    draws = int(args[0]) if args else 1000
    df = simulate(draws)
    print("# Small-sample bias of average precision\n")
    print("The score is the true probability p(x), so the model has no error. Evaluation sets of 60, 150 and 300 customers (a 30% hold-out of n = 200, 500, 1000) are drawn without replacement from the training pool, with labels drawn from p; "
          f"{draws} draws per rule (3), positive rate (3) and size. The population value is the AP (or AUC) of the same score on the whole pool with soft labels. Bias = sample minus population, binned by the number of positives in the set. Mean (SE).\n")
    for score in ("true p", "degraded"):
        b = binned(df, score)
        d = df[df.score == score]
        print(f"## Score: {score} (population AUC {d.auc_pop.mean():.3f}, population AP {d.ap_pop.mean():.3f}, mean over rules and rates)\n")
        rows = ["| positives | sets | mean positives | AP bias | AUC bias |", "|---|---|---|---|---|"]
        rows += [f"| {k} | {int(r['evaluation sets'])} | {r['mean positives']} | {r['AP bias']:+.4f} ({r['SE (AP)']:.4f}) | {r['AUC bias']:+.4f} ({r['SE (AUC)']:.4f}) |" for k, r in b.iterrows()]
        print("\n".join(rows) + "\n")
    out = Path(__file__).parents[1] / "paper/figures"
    out.mkdir(exist_ok=True)
    figure(df, out / "fig_apbias.pdf")


if __name__ == "__main__":
    run(sys.argv[1:])
