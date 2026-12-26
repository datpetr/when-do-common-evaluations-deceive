"""Figures for the paper (vector PDF in paper/figures/): AUC gap by n, share of large misses, spread of single estimates, wrong model choice, the tuning effect, and the real-data check."""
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
NAME = {"LR": "LR", "XGB": "XGBoost", "TabPFN": "TabPFN"}
DODGE = {"naive_cv": -F.dodge, "nested_cv": 0.0, "holdout": F.dodge}


def style():
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": F.font_size,
                         "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5, "axes.spines.top": False,
                         "axes.spines.right": False, "pdf.fonttype": 42, "mathtext.fontset": "stix",
                         "axes.grid": True, "axes.grid.axis": "y", "grid.color": "0.92", "grid.linewidth": 0.5, "axes.axisbelow": True,
                         "hatch.linewidth": 0.5, "xtick.labelsize": F.font_size - 1, "ytick.labelsize": F.font_size - 1, "legend.fontsize": F.font_size - 1})


def legend(fig, keys=EST, names=LABEL):
    handles = [plt.Line2D([], [], color=F.color[k], marker=F.marker[k], ms=F.marker_size + 0.5, lw=F.line_width, ls=F.linestyle[k], label=names[k]) for k in keys]
    fig.legend(handles=handles, loc="lower center", ncol=len(keys), frameon=False, handlelength=2.8)


def line(ax, x, mean, key, label=None):
    """One series in the colour and marker of its estimator or model. No interval bars: standard errors are in the tables."""
    ax.plot(x, mean, color=F.color[key], marker=F.marker[key], ms=F.marker_size, lw=F.line_width, ls=F.linestyle[key], label=label)


HATCH = {"naive_cv": "", "nested_cv": "///", "holdout": "..."}  # bars and boxes: a pattern besides the colour


def patches():
    """Legend handles of bar and box charts, with the same patterns as the marks."""
    return [plt.Rectangle((0, 0), 1, 1, facecolor=COLOR[e], edgecolor="black", lw=0.5, hatch=HATCH[e]) for e in EST]


def gap_by_n(w, path):
    auc = w[w.metric == "auc"]
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["gap"]), sharey=True)
    for ax, m in zip(axes, MODELS):
        x = auc[auc.model == m]
        for e in EST:
            g = x.groupby("n")[e + "_gap"]
            mean = g.mean().reindex(NS)
            # small horizontal offsets: for TabPFN naive and nested CV are identical and would otherwise hide each other
            line(ax, np.arange(3) + DODGE[e], mean, e)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(NAME[m], fontsize=F.title_size)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("observed $-$ true AUC")
    fig.tight_layout(rect=(0, 0.09, 1, 1), w_pad=0.6)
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
    fig.tight_layout(rect=(0, 0.09, 1, 1), w_pad=0.6)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def spread_n200(w, path, n=F.spread_n, cut=F.cut):
    """Box plot of the gap of single estimates at one n: the mean is small, single estimates scatter far beyond +-cut."""
    auc = w[(w.metric == "auc") & (w.n == n)]
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["spread"]), sharey=True)
    for ax, m in zip(axes, MODELS):
        x = auc[auc.model == m]
        ax.axhspan(-cut, cut, color="0.9", lw=0)
        ax.axhline(0, color="0.4", lw=0.5)
        boxes = ax.boxplot([x[e + "_gap"].values for e in EST], positions=range(3), widths=0.6, whis=(5, 95), showfliers=False,
                           showmeans=True, patch_artist=True, medianprops={"color": "black", "lw": 1.0},
                           meanprops={"marker": "o", "markerfacecolor": "white", "markeredgecolor": "black", "markersize": 3.5, "markeredgewidth": 0.6},
                           whiskerprops={"lw": 0.7}, capprops={"lw": 0.7}, boxprops={"lw": 0.5})["boxes"]
        for box, e in zip(boxes, EST):
            box.set_facecolor(COLOR[e])
            box.set_hatch(HATCH[e])
        ax.set_title(NAME[m], fontsize=F.title_size)
        ax.set_xticks([])
    axes[0].set_ylabel(f"observed $-$ true AUC ($n={n}$)")
    fig.legend(patches(), [LABEL[e] for e in EST], loc="lower center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0.09, 1, 1), w_pad=0.6)
    fig.savefig(path)
    plt.close(fig)


def wrong_choice(w, path):
    """Share of replications where the observed best of the three models is not the truly best one, by n and by positive rate."""
    auc = w[w.metric == "auc"]
    fig, axes = plt.subplots(1, 2, figsize=(F.width, F.heights["tuning"]), sharey=True)
    for ax, by, levels, lab in [(axes[0], "n", NS, "sample size $n$"), (axes[1], "rate", F.rates, "positive rate")]:
        for e in EST:
            line(ax, range(3), [wrong_rate(auc[auc[by] == v], e) for v in levels], e)
        ax.set_xticks(range(3), [f"{int(v * 100)}%" if by == "rate" else v for v in levels])
        ax.set_xlabel(lab)
    axes[0].set_ylim(0, 60)
    axes[0].set_ylabel("wrong winner picked (%)")
    fig.tight_layout(rect=(0, 0.11, 1, 1), w_pad=0.8)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def tuning_inflation(w, path):
    """Tuning effect (naive minus nested AUC) of the two tuned models, by n and by positive rate."""
    auc = w[w.metric == "auc"].assign(sel=lambda x: x.naive_cv - x.nested_cv)
    fig, axes = plt.subplots(1, 2, figsize=(F.width, F.heights["tuning"]), sharey=True)
    for ax, by, levels, lab in [(axes[0], "n", NS, "sample size $n$"), (axes[1], "rate", F.rates, "positive rate")]:
        for m in ["LR", "XGB"]:
            g = auc[auc.model == m].groupby(by).sel
            line(ax, range(3), g.mean().reindex(levels), m)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_xticks(range(3), [f"{int(v * 100)}%" if by == "rate" else v for v in levels])
        ax.set_xlabel(lab)
    axes[0].set_ylabel("naive $-$ nested AUC")
    fig.tight_layout(rect=(0, 0.11, 1, 1), w_pad=0.8)
    legend(fig, ["LR", "XGB"], NAME)
    fig.savefig(path)
    plt.close(fig)


DATA = {k: F.label[k] for k in ("sim", "credit", "telco")}  # names of the three data sources


def real_frames():
    """AUC rows of the simulation (current design) and of the two real datasets, with the columns n, seed, model, estimators, true and gaps."""
    from scripts.real import load_real
    frames = {"sim": load("current")[1], "credit": load_real("credit"), "telco": load_real("telco")}
    return {k: v[v.metric == "auc"] for k, v in frames.items()}


def real_gap(frames, path):
    """Mean AUC gap by n and estimator (all models pooled) in the simulation and on the two real datasets."""
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["real_gap"]), sharey=True)
    for ax, (k, auc) in zip(axes, frames.items()):
        for e in EST:
            g = auc.groupby("n")[e + "_gap"]
            mean = g.mean().reindex(NS)
            line(ax, np.arange(3) + DODGE[e], mean, e)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(DATA[k], fontsize=F.title_size)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("observed $-$ true AUC")
    fig.tight_layout(rect=(0, 0.1, 1, 1), w_pad=0.6)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def real_tuning(frames, path):
    """Tuning effect of LR and XGBoost by n: one panel for the simulation and for each real dataset."""
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["real_tuning"]), sharey=True)
    for ax, (k, auc) in zip(axes, frames.items()):
        for m in ["LR", "XGB"]:
            x = auc[auc.model == m].assign(sel=lambda d: d.naive_cv - d.nested_cv).groupby("n").sel
            line(ax, range(3), x.mean().reindex(NS), m)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(DATA[k], fontsize=F.title_size)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("naive $-$ nested AUC")
    fig.tight_layout(rect=(0, 0.11, 1, 1), w_pad=0.6)
    legend(fig, ["LR", "XGB"], NAME)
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


def real_bars(frames, path, value, label):
    """One bar per estimator for the simulation and each real dataset: value(auc rows, estimator) in percent."""
    fig, ax = plt.subplots(figsize=(F.width, F.heights["real_spread"]))
    xs, w = np.arange(3), 0.26
    for j, e in enumerate(EST):
        vals = [value(a, e) for a in frames.values()]
        ax.bar(xs + (j - 1) * w, vals, w, color=COLOR[e], edgecolor="black", lw=0.5, hatch=HATCH[e])
        for x, v in zip(xs + (j - 1) * w, vals):
            ax.text(x, v + 1, f"{v:.0f}", ha="center", fontsize=F.font_size - 2)
    ax.set_xticks(xs, [F.label[k + "_short"] for k in frames])
    ax.set_ylabel(label)
    fig.legend(patches(), [LABEL[e] for e in EST], loc="lower center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def true_performance(w, path):
    """True AUC of the final models against the number of irrelevant columns, one panel per sample size: TabPFN stays flat, LR and XGBoost fall."""
    auc = w[w.metric == "auc"]
    levels = sorted(auc.n_noise.unique())
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["gap"]), sharey=True)
    for ax, n in zip(axes, NS):
        for m in MODELS:
            g = auc[(auc.n == n) & (auc.model == m)].groupby("n_noise")["true"]
            mean = g.mean().reindex(levels)
            line(ax, range(len(levels)), mean, m)
        ax.axhline(CFG.truth.ceiling_auc, color="0.6", lw=0.5, ls="--")
        ax.set_title(f"$n={n}$", fontsize=F.title_size)
        ax.set_xticks(range(len(levels)), levels)
        ax.set_xlabel("irrelevant columns")
    axes[0].set_ylabel("true AUC")
    fig.tight_layout(rect=(0, 0.09, 1, 1), w_pad=0.6)
    legend(fig, MODELS, NAME)
    fig.savefig(path)
    plt.close(fig)


def size_split(path):
    """Total gap = training-size effect + estimator bias, one panel each, by sample size (LR and XGBoost, whole grid, seeds 0-19)."""
    from scripts.decompose import RES, load as dload
    w = dload(sorted(RES.glob("same_size_full_*.csv")))
    x = w[(w.metric == "auc") & w.model.isin(["LR", "XGB"])]
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["gap"]), sharey=True)
    for ax, part, title in zip(axes, ["total", "size", "error"], ["total gap", "= training size", "+ estimator bias"]):
        for e in EST:
            g = x.groupby("n")[f"{e} {part}"]
            line(ax, np.arange(3) + DODGE[e], g.mean().reindex(NS), e)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(title, fontsize=F.title_size)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("AUC (LR and XGBoost)")
    fig.tight_layout(rect=(0, 0.09, 1, 1), w_pad=0.6)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def prauc_gap(w, path):
    """PR-AUC gap by sample size, one panel per positive rate."""
    pr = w[w.metric == "prauc"]
    fig, axes = plt.subplots(1, 3, figsize=(F.width, F.heights["gap"]), sharey=True)
    for ax, rate in zip(axes, F.rates):
        for e in EST:
            g = pr[pr.rate == rate].groupby("n")[e + "_gap"]
            mean = g.mean().reindex(NS)
            line(ax, np.arange(3) + DODGE[e], mean, e)
        ax.axhline(0, color="0.4", lw=0.5)
        ax.set_title(f"{int(rate * 100)}% positives", fontsize=F.title_size)
        ax.set_xticks(range(3), NS)
        ax.set_xlabel("$n$")
    axes[0].set_ylabel("observed $-$ true PR-AUC")
    fig.tight_layout(rect=(0, 0.09, 1, 1), w_pad=0.6)
    legend(fig)
    fig.savefig(path)
    plt.close(fig)


def robustness(path):
    """Gap under the main design (x) against the gap under one check (y), one panel per check, one point per model-estimator pair.
    A point on the diagonal means the check changes nothing; always on matching conditions."""
    from scripts.analyze import load as aload
    from scripts.sensitivity import load as sload
    cells = [(m, e) for m in MODELS for e in EST if not (m == "TabPFN" and e == "nested_cv")]
    main_all, main24 = aload("current")[1], sload("base")
    panels = [("fitted-LR truth\n(all conditions)", main_all, aload("v2")[1]), ("equal weights\n(24 conditions)", main24, sload("equal")),
              ("reversed weights\n(24 conditions)", main24, sload("reversed")), ("sparse weights\n(24 conditions)", main24, sload("sparse")),
              ("weak signal, AUC 0.75\n(24 conditions)", main24, sload("weak"))]
    lo, hi = -0.034, 0.014
    ticks = [-0.03, -0.01, 0.01]
    tick_labels = ["$-$0.03", "$-$0.01", "0.01"]
    fig, axes = plt.subplots(3, 2, figsize=(F.width, 5.3))
    for ax, (title, main, check) in zip(axes.flat, panels):
        ax.plot([lo, hi], [lo, hi], color="0.35", lw=0.8, zorder=1)
        ax.axhline(0, color="0.8", lw=0.5, zorder=1)
        ax.axvline(0, color="0.8", lw=0.5, zorder=1)
        for m, e in cells:
            a, b = (d[(d.metric == "auc") & (d.model == m)][e + "_gap"].mean() for d in (main, check))
            ax.scatter(a, b, color=COLOR[e], marker=MARK[e], s=26, zorder=3, edgecolor="white", linewidth=0.4)
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_aspect("equal")
        ax.set_xticks(ticks, tick_labels)
        ax.set_yticks(ticks, tick_labels)
        ax.set_title(title, fontsize=F.title_size - 1)
    for ax in axes[:, 0]:
        ax.set_ylabel("gap under the check")
    for ax in (axes[1, 0], axes[1, 1], axes[2, 0]):
        ax.set_xlabel("gap, main design")
    leg = axes[2, 1]
    leg.axis("off")
    hs = [plt.Line2D([], [], color=COLOR[e], marker=MARK[e], lw=0, ms=F.marker_size + 1) for e in EST] + [plt.Line2D([], [], color="0.35", lw=0.8)]
    leg.legend(hs, [LABEL[e] for e in EST] + ["same gap in both\n(the check changes nothing)"], loc="center", frameon=False, handletextpad=0.4, fontsize=F.font_size - 1.5, labelspacing=0.9)
    fig.tight_layout(w_pad=0.6, h_pad=0.8)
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
    real_bars(frames, out / "fig_real_misses.pdf", lambda a, e: (a[a.n == F.spread_n][e + "_gap"].abs() > F.cut).mean() * 100, f"off by $>{F.cut}$ at $n={F.spread_n}$ (%)")
    real_bars(frames, out / "fig_real_choice.pdf", wrong_rate, "wrong winner picked (%)")
    true_performance(w, out / "fig_trueperf.pdf")
    size_split(out / "fig_split.pdf")
    prauc_gap(w, out / "fig_prauc.pdf")
    robustness(out / "fig_robust.pdf")
    print(f"wrote 13 figures to {out}")
