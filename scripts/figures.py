"""Figures for the paper (vector PDF in paper/figures/): AUC gap by n, share of large misses, spread of single estimates, wrong model choice, tuning inflation, and the real-data check."""
import numpy as np
import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt

from config import CFG
from scripts.analyze import EST, MODELS, load

DESCRIPTION = "Draw the paper figures into paper/figures/ (args: current | v2)"
F = CFG.figures  # every setting of the figures lives in config.toml, section [figures]
COLOR = {e: F.color[e] for e in EST}
MARK = {e: F.marker[e] for e in EST}
LABEL = {e: F.label[e] for e in EST}
NS = F.n_levels
DODGE = {"naive_cv": -F.dodge, "nested_cv": 0.0, "holdout": F.dodge}


def style():
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": F.font_size,
                         "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5, "axes.spines.top": False,
                         "axes.spines.right": False, "pdf.fonttype": 42})


def legend(fig, y=-0.04):
    handles = [plt.Line2D([], [], color=COLOR[e], marker=MARK[e], ms=F.marker_size + 0.5, lw=1, label=LABEL[e]) for e in EST]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=6.5, bbox_to_anchor=(0.5, y))


def gap_by_n(w, path):
    auc = w[w.metric == "auc"]
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["gap"]), sharey=True)
    for ax, m in zip(axes, MODELS):
        x = auc[auc.model == m]
        for e in EST:
            g = x.groupby("n")[e + "_gap"]
            mean, se = g.mean().reindex(NS), (g.std() / np.sqrt(g.count())).reindex(NS)
            # small horizontal offsets: for TabPFN naive and nested CV are identical and would otherwise hide each other
            ax.errorbar(np.arange(3) + DODGE[e], mean, yerr=1.96 * se, color=COLOR[e], marker=MARK[e], ms=F.marker_size, lw=F.line_width, capsize=1.5, elinewidth=0.6)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(m, fontsize=F.title_size)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("mean AUC gap (observed $-$ true)")
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.6)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def misses_by_n_rate(w, path, cut=F.cut):
    auc = w[w.metric == "auc"]
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["misses"]), sharey=True)
    for ax, rate in zip(axes, F.rates):
        x = auc[auc.rate == rate]
        for e in EST:
            share = x.groupby("n")[e + "_gap"].agg(lambda s: (s.abs() > cut).mean() * 100).reindex(NS)
            ax.plot(range(3), share, color=COLOR[e], marker=MARK[e], ms=F.marker_size, lw=F.line_width)
        ax.set_title(f"{int(rate * 100)}% positives", fontsize=F.title_size)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
        ax.set_ylim(*F.ylim_misses)
    axes[0].set_ylabel(f"% of estimates off by > {cut}")
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.6)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def spread_n200(w, path, n=F.spread_n, cut=F.cut):
    """Gap of every single replication at one n: the mean is small, single estimates scatter far beyond +-cut."""
    auc = w[(w.metric == "auc") & (w.n == n)]
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["spread"]), sharey=True)
    rng = np.random.default_rng(0)
    for ax, m in zip(axes, MODELS):
        x = auc[auc.model == m]
        ax.axhspan(-cut, cut, color="0.9", lw=0)
        for i, e in enumerate(EST):
            v = x[e + "_gap"].values
            ax.scatter(i + rng.uniform(-0.3, 0.3, len(v)), v, s=0.8, color=COLOR[e], alpha=0.25, lw=0, rasterized=True)
            q = np.percentile(v, [10, 90])
            ax.plot([i, i], q, color="black", lw=1.0)
            ax.plot([i - 0.28, i + 0.28], [v.mean()] * 2, color="black", lw=1.6)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(m, fontsize=F.title_size)
        ax.set_xticks(range(3), ["naive\nCV", "nested\nCV", "hold-\nout"], fontsize=6)
        ax.set_xlim(-0.6, 2.6)
    axes[0].set_ylabel(f"AUC gap of one estimate ($n={n}$)")
    fig.text(0.5, 0.01, f"thick bar: mean, thin line: 10th to 90th percentile, grey band: $\\pm${cut}", ha="center", fontsize=6)
    fig.tight_layout(rect=(0, 0.05, 1, 1), w_pad=0.6)
    fig.savefig(path)
    plt.close(fig)


def wrong_choice(w, path, a="TabPFN", b="LR"):
    """True AUC difference against the difference an estimator observes; points in the off-diagonal quadrants pick the wrong model."""
    auc = w[w.metric == "auc"]
    key = ["boundary", "n", "n_noise", "rate", "seed"]
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["choice"]), sharex=True, sharey=True)
    for ax, e in zip(axes, EST):
        t = auc.pivot_table(index=key, columns="model", values="true")
        o = auc.pivot_table(index=key, columns="model", values=e)
        dt, do = (t[a] - t[b]).values, (o[a] - o[b]).values
        wrong = (dt > 0) != (do > 0)
        ax.scatter(dt[~wrong], do[~wrong], s=0.6, color="0.65", alpha=0.3, lw=0, rasterized=True)
        ax.scatter(dt[wrong], do[wrong], s=0.9, color=F.color["wrong"], alpha=0.45, lw=0, rasterized=True)
        ax.axhline(0, color="0.3", lw=0.5)
        ax.axvline(0, color="0.3", lw=0.5)
        ax.set_title(LABEL[e], fontsize=F.title_size)
        ax.text(0.97, 0.05, f"{wrong.mean() * 100:.0f}% wrong", transform=ax.transAxes, ha="right", fontsize=6.5, color=F.color["wrong"])
        ax.set_xlabel(f"true {a} $-$ {b}", fontsize=6.5)
        ax.set_xlim(*F.xlim_choice)
        ax.set_ylim(*F.ylim_choice)
    axes[0].set_ylabel(f"observed {a} $-$ {b}", fontsize=6.5)
    fig.tight_layout(w_pad=0.6)
    fig.savefig(path)
    plt.close(fig)


def tuning_inflation(w, path):
    """Naive minus nested AUC: the optimism from tuning and scoring on the same folds, by n and by positive rate. TabPFN is not tuned."""
    auc = w[w.metric == "auc"].assign(sel=lambda x: x.naive_cv - x.nested_cv)
    fig, axes = plt.subplots(1, 2, figsize=(F.width, F.heights["tuning"]), sharey=True)
    col = {m: F.color[m] for m in MODELS}
    for ax, by, levels, lab in [(axes[0], "n", NS, "$n$"), (axes[1], "rate", F.rates, "positive rate")]:
        for m in MODELS:
            g = auc[auc.model == m].groupby(by).sel
            mean, se = g.mean().reindex(levels), (g.std() / np.sqrt(g.count())).reindex(levels)
            ax.errorbar(range(3), mean, yerr=1.96 * se, color=col[m], marker="o", ms=F.marker_size, lw=F.line_width, capsize=1.5, elinewidth=0.6, label=m)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_xticks(range(3), [f"{int(l * 100)}%" if by == "rate" else l for l in levels])
        ax.set_xlabel(lab)
    axes[0].set_ylabel("naive $-$ nested AUC")
    axes[0].legend(frameon=False, fontsize=6.5)
    fig.tight_layout(w_pad=0.6)
    fig.savefig(path)
    plt.close(fig)


DATA = {k: (F.label[k], F.color[k]) for k in ("sim", "credit", "telco")}  # label and colour of the three data sources


def real_frames():
    """AUC rows of the simulation (current design) and of the two real datasets, with the columns n, seed, model, estimators, true and gaps."""
    from scripts.real import load_real
    frames = {"sim": load("current")[1], "credit": load_real("credit"), "telco": load_real("telco")}
    return {k: v[v.metric == "auc"] for k, v in frames.items()}


def ref_se(auc, dataset):
    """Hanley-McNeil standard error of the reference AUC (mean over models and n)."""
    nP, nN = F.reference_rows[dataset]
    A = auc["true"].mean()
    q1, q2 = A / (2 - A), 2 * A * A / (1 + A)
    return float(np.sqrt((A * (1 - A) + (nP - 1) * (q1 - A * A) + (nN - 1) * (q2 - A * A)) / (nP * nN)))


def real_gap(frames, path):
    """Mean AUC gap by n and estimator (all models pooled) in the simulation and on the two real datasets; the band is the noise of the reference score."""
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["real_gap"]), sharey=True)
    for ax, (k, auc) in zip(axes, frames.items()):
        if k != "sim":
            se = ref_se(auc, k)
            ax.axhspan(-1.96 * se, 1.96 * se, color="0.88", lw=0, zorder=0)
        for e in EST:
            g = auc.groupby("n")[e + "_gap"]
            mean, sem = g.mean().reindex(NS), (g.std() / np.sqrt(g.count())).reindex(NS)
            ax.errorbar(np.arange(3) + DODGE[e], mean, yerr=1.96 * sem, color=COLOR[e], marker=MARK[e], ms=F.marker_size, lw=F.line_width, capsize=1.5, elinewidth=0.6)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(DATA[k][0], fontsize=7)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("mean AUC gap")
    fig.tight_layout(rect=(0, 0.1, 1, 1), w_pad=0.6)
    legend(fig, y=-0.02)
    fig.savefig(path)
    plt.close(fig)


def real_tuning(frames, path):
    """Naive minus nested AUC for LR and XGBoost by n: the tuning optimism in the simulation and on the two real datasets."""
    fig, axes = plt.subplots(1, 2, figsize=(F.width, F.heights["real_tuning"]), sharey=True)
    for ax, m in zip(axes, ["LR", "XGB"]):
        for k, auc in frames.items():
            x = auc[auc.model == m].assign(sel=lambda d: d.naive_cv - d.nested_cv).groupby("n").sel
            mean, sem = x.mean().reindex(NS), (x.std() / np.sqrt(x.count())).reindex(NS)
            ax.errorbar(range(3), mean, yerr=1.96 * sem, color=DATA[k][1], marker="o", ms=F.marker_size, lw=F.line_width, capsize=1.5, elinewidth=0.6, label=DATA[k][0])
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title({"LR": "LR", "XGB": "XGBoost"}[m], fontsize=F.title_size)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("naive $-$ nested AUC")
    axes[0].legend(frameon=False, fontsize=6)
    fig.tight_layout(w_pad=0.6)
    fig.savefig(path)
    plt.close(fig)


def wrong_rate(auc, e):
    """Percent of replications where the observed best of the three models is not the best by the truth; ties are broken at random."""
    key = [c for c in ["boundary", "n", "n_noise", "rate", "seed"] if c in auc.columns]
    a = auc.pivot_table(index=key, columns="model", values=["true", e])
    best = a["true"][MODELS].idxmax(axis=1)
    top = a[e][MODELS].eq(a[e][MODELS].max(axis=1), axis=0)
    right = np.array([top.at[i, b] for i, b in best.items()]) / top.sum(axis=1).values
    return (1 - right).mean() * 100


def real_spread_choice(frames, path, cut=0.05):
    """Left: share of AUC estimates more than 0.05 off at n = 200. Right: share of wrong best-of-three choices (all n)."""
    fig, axes = plt.subplots(1, 2, figsize=(F.width, F.heights["real_spread"]))
    xs, w = np.arange(3), 0.26
    for ax, title in zip(axes, ["off by $>0.05$ ($n=200$)", "wrong best of three (all $n$)"]):
        for j, e in enumerate(EST):
            if title.startswith("off"):
                vals = [(a[a.n == 200][e + "_gap"].abs() > cut).mean() * 100 for a in frames.values()]
            else:
                vals = [wrong_rate(a, e) for a in frames.values()]
            bars = ax.bar(xs + (j - 1) * w, vals, w, color=COLOR[e], label=LABEL[e])
            for x, v in zip(xs + (j - 1) * w, vals):
                ax.text(x, v + 1, f"{v:.0f}", ha="center", fontsize=5)
        ax.set_xticks(xs, [F.label[k + "_short"] for k in frames])
        ax.set_title(title, fontsize=7)
    axes[0].set_ylabel("%")
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.8)
    legend(fig, y=-0.02)
    fig.savefig(path)
    plt.close(fig)


def run(args):
    from pathlib import Path
    out = Path(__file__).parents[1] / "paper/figures"
    out.mkdir(exist_ok=True)
    style()
    _, w = load(args[0] if args else "current")
    gap_by_n(w, out / "fig_gap.pdf")
    misses_by_n_rate(w, out / "fig_misses.pdf")
    spread_n200(w, out / "fig_spread.pdf")
    wrong_choice(w, out / "fig_choice.pdf")
    tuning_inflation(w, out / "fig_tuning.pdf")
    frames = real_frames()
    real_gap(frames, out / "fig_real_gap.pdf")
    real_tuning(frames, out / "fig_real_tuning.pdf")
    real_spread_choice(frames, out / "fig_real_spread.pdf")
    print(f"wrote 8 figures to {out}")
