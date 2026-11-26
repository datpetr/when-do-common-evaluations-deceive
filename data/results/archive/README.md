# Archived result files (earlier designs)

These files come from earlier stages of the project. **They must not be pooled with the current results** (`../results_new_lrxgb.csv`, `../results_new_tabpfn.csv`), because the truth, the customer split and the conditions differ. They are kept as history; the code that produced them is in git history.

| File | Models | Design | Conditions × seeds | Replications kept |
|---|---|---|---|---|
| `results.csv` | LR, XGB | 50,000-row truth, truth sampled from the same customers as training, n = 200 / 1000 / 5000, truth = logistic regression fitted to Telco (linear, curved) | 72 × 100 | 6,828 |
| `results_lrxgb.csv`, `results_tabpfn.csv` | LR+XGB, TabPFN | first reduced run: n = 200 / 1000, 10 seeds, same fitted-LR truth | 48 × 10 | 424 |
| `results_lrxgb_v2.csv`, `results_tabpfn_v2.csv` | LR+XGB, TabPFN | disjoint training and truth pools (70/30), n = 200 / 500 / 1000, 80 seeds, truth = logistic regression fitted to Telco (linear, curved) | 72 × 80 | 5,464 |

Replications are fewer than conditions × seeds because replications with fewer than 10 positives are skipped (only n = 200 at a 5% positive rate).

The only difference between the `_v2` files and the current files is the true churn rule (fitted logistic regression versus the hand-written rules), so `_v2` can serve as a robustness check on the choice of generator, with that caveat.

`altruth_n200_r5_*_v2.csv` re-run the n = 200, 5% cell of `_v2` with the number of positives fixed at 10 (see `doc/results/side_checks/robustness_v2_2026-11-22.md`). They were produced by commit 02002d9 plus `altruth_v2_fixedcount.patch` (the fixed-count rule of d7db1a6 ported to the old code, and `--rate`, `--n-noise`, `--boundary` filters in `grid.py`). To reproduce: `git worktree add ../v2code 02002d9`, `git apply` the patch there, copy `config.example.toml` to `config.toml` with `max_skip = 0.01` under `[design]`, then run `grid.py --n 200 --rate 0.05`.
