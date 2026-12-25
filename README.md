# When Do Common Evaluations Deceive?

How far is a model's measured performance from its true performance on new data? This project answers that with a simulation study, plus a check on two real datasets. It is the code, data and paper for a METU STAT499 research project.

## What the research is about

When we train a model and report a score such as AUC, that score is only an estimate. Three common ways to get it:

- **Naive cross-validation (CV):** tune the model and score it on the same folds.
- **Nested CV:** repeat the tuning inside each training part, so the scoring folds are never used for tuning.
- **Hold-out:** tune on 70% of the customers and score on the other 30%.

We ask how far each estimate is from the true performance, for three models: logistic regression, XGBoost and TabPFN (a pretrained model that needs no tuning).

To know the true performance exactly, we use the real customers of the Telco churn data but simulate their churn labels from a known rule. Then each model's true AUC on new data can be computed. We vary the sample size (200, 500 or 1000 customers), the share of positives (5%, 25% or 50%) and the number of irrelevant columns (0, 10, 50 or 200), which gives 36 settings. Each model is run in each setting, which is the 108 conditions of the paper, with 80 repeated samples per condition.

## Main findings

1. **On average the error is small.** Observed AUC was 0.003 to 0.026 below the true AUC. Naive CV scored about 0.017 to 0.018 higher than nested CV for the tuned models.
2. **A single estimate is often far off.** With 200 customers, 36% to 56% of the estimates were wrong by more than 0.05 AUC.
3. **Nested CV picked the wrong best model least often** (25%, against 39% for naive CV and 36% for the hold-out).
4. **With 5% positives, the hold-out overstated PR-AUC** by 0.03 to 0.10.
5. The patterns reappeared on the Taiwan credit default data and on the real Telco labels, with some sign differences.

The results rest on simulated rules and a limited real-data check. Four robustness checks (three reweighted rules and a weaker signal, best possible AUC 0.75) and a truth based on a fitted logistic regression leave the conclusions unchanged.

## Repository layout

| Folder | What is in it |
|---|---|
| `paper/` | The paper: markdown sections in `paper/sections/`, figures, and the built PDF `paper/build/paper.pdf` |
| `src/` | Data preparation (`1_preprocessing/`) and the simulation (`2_simulation/`) |
| `scripts/` | Analysis, figure and paper-building commands, run through `manage.py` |
| `data/` | Raw and cleaned data, simulated data, and `data/results/` (per-replication results, `MANIFEST.md` with hashes, `provenance.csv`) |
| `doc/` | Planning notes, written results, progress reports and presentations (see `doc/README.md`) |
| `config.example.toml` | Settings for the simulation and the robustness variants |

## How to reproduce

You need Python 3.12 or newer and [uv](https://docs.astral.sh/uv/). Building the paper also needs pandoc and LaTeX (`latexmk`).

```bash
uv sync
cp config.example.toml config.toml     # your local settings (not tracked by git)
uv run manage.py                       # lists every command
```

Useful commands:

```bash
uv run python src/2_simulation/grid.py --time    # time one replication at the extreme conditions
uv run python src/2_simulation/grid.py           # the full grid (reps from config.toml); an interrupted run resumes
uv run python src/2_simulation/grid.py --variant weak --n 200 1000 --rate 0.05 0.25 --n-noise 0 50 --reps 40 --out data/results/sensitivity_weak_lrxgb.csv
uv run manage.py analyze                         # results tables
uv run manage.py figures                         # draw the paper figures
uv run manage.py paper                           # build paper/build/paper.pdf
```

TabPFN runs only if the environment variable `TABPFN_TOKEN` is set (a free token from Prior Labs) and is slow without a GPU. Without it, the grid runs logistic regression and XGBoost only.

## Data

- **Telco Customer Churn** (Kaggle): the customers used for the simulation and one real-data check. Used under the licence of its provider.
- **Default of Credit Card Clients, Taiwan** (UCI Machine Learning Repository): the second real-data check. Licence CC BY 4.0.

The raw files are in `data/telco/` and `data/credit/`, with cleaned and encoded versions next to them.

## Status

The paper is the STAT499 final report. The code and results are archived on Zenodo: [10.5281/zenodo.25626401](https://doi.org/10.5281/zenodo.25626401). The archive does not include the Telco data: download it from Kaggle and save it as `data/telco/raw.csv`.

## Licence

Code: MIT. Paper, figures and results: CC BY 4.0. See `LICENSE`. The datasets keep their own licences.
