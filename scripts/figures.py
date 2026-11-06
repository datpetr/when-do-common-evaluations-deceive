"""Figures for the paper (vector PDF in paper/figures/): AUC gap by n, and share of large misses by n and positive rate."""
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


def run(args):
    from pathlib import Path
    out = Path(__file__).parents[1] / "paper/figures"
    out.mkdir(exist_ok=True)
    style()
    _, w = load(args[0] if args else "current")
    gap_by_n(w, out / "fig_gap.pdf")
    misses_by_n_rate(w, out / "fig_misses.pdf")
    print(f"wrote {out / 'fig_gap.pdf'} and {out / 'fig_misses.pdf'}")
