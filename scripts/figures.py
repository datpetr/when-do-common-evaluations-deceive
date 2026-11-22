"""Figures for the paper (vector PDF in paper/figures/): AUC gap by n, share of large misses, spread of single estimates, wrong model choice, tuning inflation."""
import numpy as np
import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt

from scripts.analyze import EST, MODELS, load

DESCRIPTION = "Draw the paper figures into paper/figures/ (args: current | v2)"
OUT = None
COLOR = {"naive_cv": "#1f6fb4", "nested_cv": "#c8372d", "holdout": "#3a8f4b"}
MARK = {"naive_cv": "o", "nested_cv": "s", "holdout": "^"}
LABEL = {"naive_cv": "naive CV", "nested_cv": "nested CV", "holdout": "hold-out"}
NS = [200, 500, 1000]
DODGE = {"naive_cv": -0.09, "nested_cv": 0.0, "holdout": 0.09}


def style():
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 7,
                         "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5, "axes.spines.top": False,
                         "axes.spines.right": False, "pdf.fonttype": 42})


def legend(fig, y=-0.04):
    handles = [plt.Line2D([], [], color=COLOR[e], marker=MARK[e], ms=3.5, lw=1, label=LABEL[e]) for e in EST]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=6.5, bbox_to_anchor=(0.5, y))


def gap_by_n(w, path):
    auc = w[w.metric == "auc"]
    fig, axes = plt.subplots(1, 3, figsize=(3.45, 1.85), sharey=True)
    for ax, m in zip(axes, MODELS):
        x = auc[auc.model == m]
        for e in EST:
            g = x.groupby("n")[e + "_gap"]
            mean, se = g.mean().reindex(NS), (g.std() / np.sqrt(g.count())).reindex(NS)
            # small horizontal offsets: for TabPFN naive and nested CV are identical and would otherwise hide each other
            ax.errorbar(np.arange(3) + DODGE[e], mean, yerr=1.96 * se, color=COLOR[e], marker=MARK[e], ms=3, lw=0.9, capsize=1.5, elinewidth=0.6)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(m, fontsize=7.5)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("mean AUC gap (observed $-$ true)")
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.6)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def misses_by_n_rate(w, path, cut=0.05):
    auc = w[w.metric == "auc"]
    fig, axes = plt.subplots(1, 3, figsize=(3.45, 1.85), sharey=True)
    for ax, rate in zip(axes, [0.05, 0.25, 0.5]):
        x = auc[auc.rate == rate]
        for e in EST:
            share = x.groupby("n")[e + "_gap"].agg(lambda s: (s.abs() > cut).mean() * 100).reindex(NS)
            ax.plot(range(3), share, color=COLOR[e], marker=MARK[e], ms=3, lw=0.9)
        ax.set_title(f"{int(rate * 100)}% positives", fontsize=7.5)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
        ax.set_ylim(0, 80)
    axes[0].set_ylabel(f"% of estimates off by > {cut}")
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.6)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def spread_n200(w, path, n=200, cut=0.05):
    """Gap of every single replication at one n: the mean is small, single estimates scatter far beyond +-cut."""
    auc = w[(w.metric == "auc") & (w.n == n)]
    fig, axes = plt.subplots(1, 3, figsize=(3.45, 2.0), sharey=True)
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
        ax.set_title(m, fontsize=7.5)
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
    fig, axes = plt.subplots(1, 3, figsize=(3.45, 1.75), sharex=True, sharey=True)
    for ax, e in zip(axes, EST):
        t = auc.pivot_table(index=key, columns="model", values="true")
        o = auc.pivot_table(index=key, columns="model", values=e)
        dt, do = (t[a] - t[b]).values, (o[a] - o[b]).values
        wrong = (dt > 0) != (do > 0)
        ax.scatter(dt[~wrong], do[~wrong], s=0.6, color="0.65", alpha=0.3, lw=0, rasterized=True)
        ax.scatter(dt[wrong], do[wrong], s=0.9, color="#c8372d", alpha=0.45, lw=0, rasterized=True)
        ax.axhline(0, color="0.3", lw=0.5)
        ax.axvline(0, color="0.3", lw=0.5)
        ax.set_title(LABEL[e], fontsize=7.5)
        ax.text(0.97, 0.05, f"{wrong.mean() * 100:.0f}% wrong", transform=ax.transAxes, ha="right", fontsize=6.5, color="#c8372d")
        ax.set_xlabel(f"true {a} $-$ {b}", fontsize=6.5)
        ax.set_xlim(-0.12, 0.25)
        ax.set_ylim(-0.4, 0.4)
    axes[0].set_ylabel(f"observed {a} $-$ {b}", fontsize=6.5)
    fig.tight_layout(w_pad=0.6)
    fig.savefig(path)
    plt.close(fig)


def tuning_inflation(w, path):
    """Naive minus nested AUC: the optimism from tuning and scoring on the same folds, by n and by positive rate. TabPFN is not tuned."""
    auc = w[w.metric == "auc"].assign(sel=lambda x: x.naive_cv - x.nested_cv)
    fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.75), sharey=True)
    col = {"LR": "#1f6fb4", "XGB": "#c8372d", "TabPFN": "0.4"}
    for ax, by, levels, lab in [(axes[0], "n", NS, "$n$"), (axes[1], "rate", [0.05, 0.25, 0.5], "positive rate")]:
        for m in MODELS:
            g = auc[auc.model == m].groupby(by).sel
            mean, se = g.mean().reindex(levels), (g.std() / np.sqrt(g.count())).reindex(levels)
            ax.errorbar(range(3), mean, yerr=1.96 * se, color=col[m], marker="o", ms=3, lw=0.9, capsize=1.5, elinewidth=0.6, label=m)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_xticks(range(3), [f"{int(l * 100)}%" if by == "rate" else l for l in levels])
        ax.set_xlabel(lab)
    axes[0].set_ylabel("naive $-$ nested AUC")
    axes[0].legend(frameon=False, fontsize=6.5)
    fig.tight_layout(w_pad=0.6)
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
    print(f"wrote 5 figures to {out}")
