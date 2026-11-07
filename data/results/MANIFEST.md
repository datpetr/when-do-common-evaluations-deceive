# Results manifest

*Generated 2026-11-07 08:37 by `uv run manage.py manifest`. Regenerate it whenever a result file changes.*

Which file belongs to which design is described in `archive/README.md` (older designs) and in `doc/results_review_*.md`, `doc/sensitivity_*.md` (current design and its variants). `header` is checked against the expected column names, so a damaged header is reported here.

## Files

| file | MB | sha256 | header | models | replications | conditions | seeds | n | rules | variant | last commit | file date | produced on |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| results_new_lrxgb.csv | 30.3 | 2fd2988f0ff6 | ok | LR+XGB | 8220 | 108 | 0-79 | 200,500,1000 | additive,interaction,rules | - | 1e78fdd 2026-10-25 | 2026-10-26 | XGBoost: Lenovo Legion 5 (Ryzen 5 4600H, GTX 1650 Ti); LR rerun reproduces exactly on MacBook Pro M5 (stated by the author on 2026-11-07; earlier entry (MacBook) was wrong for XGBoost) |
| results_new_tabpfn.csv | 15.8 | 4ec02634257e | ok | TabPFN | 8220 | 108 | 0-79 | 200,500,1000 | additive,interaction,rules | - | b9f9c74 2026-10-26 | 2026-10-26 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| same_size_lrxgb.csv | 3.0 | 160eedd66d22 | ok | LR+XGB | 434 | 24 | 0-19 | 200,1000 | additive,interaction,rules | - | b313819 2026-11-07 | 2026-11-06 | unknown (add to provenance.csv) |
| same_size_tabpfn.csv | 1.5 | b62b5625655a | ok | TabPFN | 434 | 24 | 0-19 | 200,1000 | additive,interaction,rules | - | b313819 2026-11-07 | 2026-11-07 | unknown (add to provenance.csv) |
| sensitivity_equal_lrxgb.csv | 3.5 | a9f32ca8cc04 | ok | LR+XGB | 882 | 24 | 0-39 | 200,1000 | additive,interaction,rules | equal | 97b96d9 2026-11-02 | 2026-11-02 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| sensitivity_equal_tabpfn.csv | 1.8 | e062660491ba | ok | TabPFN | 882 | 24 | 0-39 | 200,1000 | additive,interaction,rules | equal | 2c78318 2026-11-03 | 2026-11-03 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| sensitivity_reversed_lrxgb.csv | 3.7 | 598c67c849f7 | ok | LR+XGB | 892 | 24 | 0-39 | 200,1000 | additive,interaction,rules | reversed | 97b96d9 2026-11-02 | 2026-11-02 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| sensitivity_reversed_tabpfn.csv | 1.9 | 38ba71441798 | ok | TabPFN | 892 | 24 | 0-39 | 200,1000 | additive,interaction,rules | reversed | 2c78318 2026-11-03 | 2026-11-03 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| sensitivity_sparse_lrxgb.csv | 3.5 | d02c23150e72 | ok | LR+XGB | 874 | 24 | 0-39 | 200,1000 | additive,interaction,rules | sparse | 97b96d9 2026-11-02 | 2026-11-02 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| sensitivity_sparse_tabpfn.csv | 1.8 | 8259065358bd | ok | TabPFN | 874 | 24 | 0-39 | 200,1000 | additive,interaction,rules | sparse | 2c78318 2026-11-03 | 2026-11-03 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| archive/results.csv | 24.6 | ea1c5f017b85 | ok | LR+XGB | 6828 | 72 | 0-99 | 200,1000,5000 | curved,linear | - | bdfbcc0 2026-11-01 | 2026-10-24 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| archive/results_lrxgb.csv | 1.5 | 8f33241167dc | ok | LR+XGB | 424 | 48 | 0-9 | 200,1000 | curved,linear | - | bdfbcc0 2026-11-01 | 2026-10-24 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| archive/results_lrxgb_v2.csv | 19.6 | f804329b9e7b | ok | LR+XGB | 5464 | 72 | 0-79 | 200,500,1000 | curved,linear | - | bdfbcc0 2026-11-01 | 2026-10-24 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| archive/results_tabpfn.csv | 0.8 | d1e32f3c1331 | ok | TabPFN | 424 | 48 | 0-9 | 200,1000 | curved,linear | - | bdfbcc0 2026-11-01 | 2026-10-24 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |
| archive/results_tabpfn_v2.csv | 10.3 | 506880155754 | ok | TabPFN | 5464 | 72 | 0-79 | 200,500,1000 | curved,linear | - | bdfbcc0 2026-11-01 | 2026-10-24 | MacBook Pro M5, 32 GB (stated by the author on 2026-11-06) |

`sha256` is the first 12 hex characters of the file's SHA-256 (verify with `shasum -a 256 <file>`). `produced on` is not recorded in the files: it comes from the hand-kept `provenance.csv` in this folder (edit it there, not here).

## Environment when this manifest was generated

This is the environment now, which may differ from the one that produced older files.

- Code version: `c578db0` (branch `master`)
- Machine: macOS-26.6.2-arm64-arm-64bit, Apple M5
- Python 3.12.13; scikit-learn 1.9.1, xgboost 3.4.1, tabpfn 9.2.0, torch 2.14.1, numpy 2.5.4, pandas 3.0.6, scipy 1.18.1
- `uv.lock` SHA-256: `6ae3158e8f4b`

## Local `config.toml` (gitignored; the design values at the time of generation)

```toml
# Simulation design: every variable of the experiment lives here. This file is gitignored.
# The TabPFN API key is NOT stored here, it stays in the TABPFN_TOKEN environment variable.

[design]
boundary = ["additive", "interaction", "rules"]   # shape of the true churn rule, see [truth]
rate = [0.5, 0.25, 0.05]          # target positive rate over the Telco pool
n = [200, 500, 1000]              # training sample sizes (distinct customers drawn from the ~4,930-customer training pool)
n_noise = [0, 10, 50, 200]        # irrelevant N(0,1) columns appended to X
reps = 80                         # replications per condition, seeds 0..reps-1
truth_frac = 0.3                  # share of the Telco customers reserved as the truth pool; training samples never touch them
pool_seed = 0                     # seed of that one-off split, the same for every condition and model
min_pos = 10                      # skip a replication with fewer positives than this

[truth]                           # churn rule: score from five real columns -> probability. All weights are our own choice, nothing is fitted.
ceiling_auc = 0.85                # all weights are rescaled together until the best possible AUC (that of the true p) equals this
short_tenure = 12                 # "short tenure" means fewer months than this
w_contract = 1.0                  # month-to-month contract
w_tenure = 0.8                    # short tenure
w_fiber = 0.5                     # fiber optic internet
w_nosupport = 0.4                 # no tech support
w_charges = 0.3                   # monthly charges above the median
w_interaction = 0.8               # "interaction" version only: extra points for (month-to-month AND short tenure) and for (fiber AND high charges)
leaf_scores = [2.0, 1.0, 0.5, 0.5]  # "rules" version only, see sim.py: m2m+short | m2m+(fiber or no support) | other m2m | fiber+no support (not m2m); everyone else 0

[sensitivity]                     # variants of [truth] for the sensitivity check (grid.py --variant NAME); each overrides some [truth] keys
equal    = { w_contract = 1.0, w_tenure = 1.0, w_fiber = 1.0, w_nosupport = 1.0, w_charges = 1.0, w_interaction = 1.0, leaf_scores = [1.5, 1.0, 0.5, 0.5] }
reversed = { w_contract = 0.3, w_tenure = 0.4, w_fiber = 0.5, w_nosupport = 0.8, w_charges = 1.0, leaf_scores = [2.0, 0.5, 0.0, 1.0] }
sparse   = { w_nosupport = 0.0, w_charges = 0.0, leaf_scores = [2.0, 1.0, 1.0, 0.5] }

[evaluation]
cv_folds = 5                      # stratified; tuned models select on these same folds
holdout_test_size = 0.3           # stratified single split

[lr]
C = [0.001, 0.01, 0.1, 1, 10]     # grid searched, scoring roc_auc

[xgb]                             # random search, scoring roc_auc
n_iter = 8
max_depth = [2, 3, 4, 6]
learning_rate = [0.03, 0.1, 0.3]
n_estimators = [100, 300]
subsample = [0.7, 1.0]
colsample_bytree = [0.5, 1.0]
```
