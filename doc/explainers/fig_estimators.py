"""Schematic of naive CV, nested CV and hold-out, for personal study (not part of the paper): estimators.png."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT = Path(__file__).with_name("estimators.png")
TRAIN, ASIDE, INK = "#d9d9d9", "#ffffff", "#222222"
COLOR = {"naive": "#2a78d6", "nested": "#eb6834", "holdout": "#1baf7a"}  # same as the result figures
W, H, GAP = 10.0, 0.55, 0.22  # bar width, row height, space between rows

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
                     "pdf.fonttype": 42, "hatch.linewidth": 0.5})


def cell(ax, x, y, w, face, hatch=None):
    ax.add_patch(Rectangle((x, y), w, H, facecolor=face, edgecolor="#777777", linewidth=0.5, hatch=hatch))


def folds(ax, y, width, color, aside=0.0):
    """Five rounds of 5-fold CV on the first `width` of the bar; the rest is kept aside."""
    for r in range(5):
        for f in range(5):
            cell(ax, f * width / 5, y - r * (H + GAP), width / 5, color if f == r else TRAIN)
        if aside:
            cell(ax, width, y - r * (H + GAP), aside, ASIDE, "////")


def text(ax, y, s, **kw):
    ax.text(0, y, s, ha="left", va="bottom", color=INK, **kw)


# one row per estimator, step 1 left and step 2 right; drawn at the paper's column width so the fonts keep their size
ROWS = [("naive", "Naive CV: scoring data also chose the settings", "on all $n$", "same folds", 1.0),
        ("nested", "Nested CV: scoring data never chose them", "inside 80%", "the 20%, ×5", 0.8),
        ("holdout", "Hold-out: scoring data never chose them", "inside 70%", "the 30%, once", 0.7)]
fig, axes = plt.subplots(3, 2, figsize=(3.4, 4.3))
for (left, right), (key, title, first, second, part) in zip(axes, ROWS):
    for ax in (left, right):
        ax.set_xlim(-0.1, W + 0.1)
        ax.set_ylim(-3.8, 1.5)
        ax.axis("off")
    left.text(0, 2.6, title, ha="left", va="bottom", fontsize=8.5, fontweight="bold", color=COLOR[key])
    text(left, 0.7, f"1. Choose, {first}")
    text(right, 0.7, f"2. Score {second}")
    folds(left, 0.0, part * W, COLOR[key], (1 - part) * W)
    if key == "holdout":
        cell(right, 0, 0.0, part * W, TRAIN)
        cell(right, part * W, 0.0, (1 - part) * W, COLOR[key])
    else:
        folds(right, 0.0, W, COLOR[key])

keys = [Rectangle((0, 0), 1, 1, facecolor=f, edgecolor="#777777", linewidth=0.5, hatch=h) for f, h in [(TRAIN, None), ("#555555", None), (ASIDE, "////")]]
fig.legend(keys, ["fitting", "scoring (in colour)", "kept aside"], loc="lower center", ncol=3, frameon=False, handlelength=1.4, columnspacing=1.0)
fig.subplots_adjust(left=0.01, right=0.99, top=0.91, bottom=0.07, wspace=0.14, hspace=0.6)
fig.savefig(OUT, dpi=250)
