# Archived result files (earlier designs)

These files come from earlier stages of the project. **They must not be pooled with the current results** (`../results_new_lrxgb.csv`, `../results_new_tabpfn.csv`), because the truth, the customer split and the conditions differ. They are kept as history; the code that produced them is in git history.

| File | Models | Design | Conditions × seeds | Replications kept |
|---|---|---|---|---|
| `results.csv` | LR, XGB | 50,000-row truth, truth sampled from the same customers as training, n = 200 / 1000 / 5000, truth = logistic regression fitted to Telco (linear, curved) | 72 × 100 | 6,828 |
| `results_lrxgb.csv`, `results_tabpfn.csv` | LR+XGB, TabPFN | first reduced run: n = 200 / 1000, 10 seeds, same fitted-LR truth | 48 × 10 | 424 |
| `results_lrxgb_v2.csv`, `results_tabpfn_v2.csv` | LR+XGB, TabPFN | disjoint training and truth pools (70/30), n = 200 / 500 / 1000, 80 seeds, truth = logistic regression fitted to Telco (linear, curved) | 72 × 80 | 5,464 |

Replications are fewer than conditions × seeds because replications with fewer than 10 positives are skipped (only n = 200 at a 5% positive rate).

The only difference between the `_v2` files and the current files is the true churn rule (fitted logistic regression versus the hand-written rules), so `_v2` can serve as a robustness check on the choice of generator, with that caveat.
