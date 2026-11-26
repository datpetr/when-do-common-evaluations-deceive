# Robustness check, `_v2` truth with the n = 200, 5% cell re-run (2026-11-22)

What changed against `robustness_v2_2026-11-01.md`: the `_v2` cell n = 200 at 5% (2 rules x 4 noise levels x 80 seeds = 640 replications per model) was re-run with the number of positives fixed at 10 (`doc/results/main_results/fixed_count_2026-11-22.md`). The archive had 344 of these 640 (the skip rule). New files: `data/results/archive/altruth_n200_r5_{lrxgb,tabpfn}_v2.csv`, produced by the code of commit 02002d9 plus the fixed-count rule of d7db1a6 (`Generator.fixed_count`, `draw(n_pos=...)`, `design.max_skip = 0.01`; same logic, ported by hand into a separate worktree; `grid.py` got `--rate`, `--n-noise` and `--boundary` filters). The other 71 conditions are unchanged.

Checks: the old code reproduced one archived replication exactly (n = 200, 25%, linear, noise 0, seed 0; LR and TabPFN, 24 rows each, max difference 0.0) before any change. After the port, `fixed_count` fires only at n = 200 and 5% (k = 10 for both rules); all other cells return None. The new files have 640 replications per model, none skipped, every draw has exactly 10 positives, no duplicates or NaN. On the 17 rule-seed pairs (x 4 noise levels = 68 replications per model, 1,632 rows per model) whose plain draw already had exactly 10 positives, LR, XGBoost and TabPFN equal the archive exactly (max difference 0.0). The 344 archived replications are the pairs with 10 or more positives; only those with exactly 10 give the same sample, the others are redrawn.

Tooling: `scripts/analyze.py` had no replacement for `v2`; `RERUN["v2"]` now points to the two new files. `uv run manage.py analyze v2` reproduces the output below. Replications per model are now 5,760 (before 5,464).

## Comparison (before = 2026-11-01, after = this file)

**Nine AUC gaps (mean gap, observed minus true)**

| model | naive_cv | nested_cv | holdout |
|---|---|---|---|
| LR | -0.0117 -> -0.0078 | -0.0265 -> -0.0258 | -0.0099 -> -0.0123 |
| XGB | -0.0037 -> -0.0019 | -0.0205 -> -0.0209 | -0.0155 -> -0.0163 |
| TabPFN | -0.0138 -> -0.0145 | -0.0138 -> -0.0145 | -0.0088 -> -0.0107 |

All nine stay negative. Share of model-level replications that underestimate AUC: naive 60.3 -> 59.1%, nested 68.6 -> 67.9%, hold-out 57.3 -> 57.5%.

**Tuning effect (naive minus nested AUC)**: LR +0.0148 -> +0.0180, XGB +0.0168 -> +0.0191. At n = 200: LR +0.0233 -> +0.0316, XGB +0.0251 -> +0.0306. At a 5% rate: LR +0.0221 -> +0.0305, XGB +0.0328 -> +0.0371.

**Best of three is not the true best**

| | naive_cv | nested_cv | holdout |
|---|---|---|---|
| before | 33.8% | 23.2% | 36.5% |
| after | 35.5% | 24.4% | 37.7% |

Nested CV is still wrong least often; naive CV is still better than hold-out under `_v2` (the order in the current design is the other way round, so the paper should still not rank them).

**Hold-out PR-AUC gap by model**: LR +0.021 -> +0.022, XGB +0.017 -> +0.019, TabPFN +0.023 -> +0.024. By n (200 / 500 / 1000): 0.035 / 0.016 / 0.012 -> 0.038 / 0.016 / 0.012. By rate (5% / 25% / 50%): 0.066 / 0.007 / -0.005 -> 0.064 / 0.007 / -0.005.

**True AUC (all conditions)**: TabPFN 0.826 -> 0.823, LR 0.805 -> 0.802, XGBoost 0.793 -> 0.787. TabPFN is still the best. At n = 200: TabPFN 0.812 -> 0.804, LR 0.789 -> 0.782, XGBoost 0.767 -> 0.753.

**LR is the truly best model**: 11.7% -> 12.7% of replications (XGBoost 1.3 -> 1.4%, TabPFN 87.0 -> 86.0%). XGB truly better than LR: 35.4 -> 33.8%.

**Do the 2026-11-01 conclusions hold?** Yes, all of them: the signs and sizes of the gaps, the selection optimism, nested CV choosing best, the PR-AUC hold-out optimism that grows at small n and low rate, TabPFN best, and LR/XGBoost swapping places relative to the current design. The largest movement is in the n = 200 and 5% conditions (tuning effect about +0.008 larger, true AUC of XGBoost 0.014 lower), as expected when the samples no longer have extra positives.

## Full output

Gap = observed minus true, per replication, averaged with equal weight per replication.

## 1. Coverage

- Replications per model: {'LR': 5760, 'TabPFN': 5760, 'XGB': 5760}; rows: {'LR': 138240, 'TabPFN': 138240, 'XGB': 138240}
- Conditions with data: 72; seeds: 80
- Kept per condition (n=200, rate=0.05): {'min': 80.0, 'mean': 80.0, 'max': 80.0}

## 2. AUC gap by model (mean, SE)

| model | naive_cv | nested_cv | holdout |
|---|---|---|---|
| LR | -0.0078 (0.0006) | -0.0258 (0.0007) | -0.0123 (0.0009) |
| XGB | -0.0019 (0.0006) | -0.0209 (0.0007) | -0.0163 (0.0010) |
| TabPFN | -0.0145 (0.0006) | -0.0145 (0.0006) | -0.0107 (0.0009) |

### AUC gap by n

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 200 | -0.0055 | -0.0371 | -0.0175 |
| LR, 500 | -0.0141 | -0.0281 | -0.0126 |
| LR, 1000 | -0.0038 | -0.0122 | -0.0068 |
| XGB, 200 | +0.0054 | -0.0252 | -0.0198 |
| XGB, 500 | -0.0075 | -0.0249 | -0.0185 |
| XGB, 1000 | -0.0035 | -0.0127 | -0.0105 |
| TabPFN, 200 | -0.0192 | -0.0192 | -0.0147 |
| TabPFN, 500 | -0.0174 | -0.0174 | -0.0124 |
| TabPFN, 1000 | -0.0069 | -0.0069 | -0.0051 |

### AUC gap by rate

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 0.05 | -0.0085 | -0.0390 | -0.0156 |
| LR, 0.25 | -0.0071 | -0.0199 | -0.0097 |
| LR, 0.5 | -0.0078 | -0.0185 | -0.0115 |
| XGB, 0.05 | +0.0070 | -0.0301 | -0.0201 |
| XGB, 0.25 | -0.0058 | -0.0180 | -0.0143 |
| XGB, 0.5 | -0.0068 | -0.0147 | -0.0145 |
| TabPFN, 0.05 | -0.0236 | -0.0236 | -0.0156 |
| TabPFN, 0.25 | -0.0106 | -0.0106 | -0.0079 |
| TabPFN, 0.5 | -0.0094 | -0.0094 | -0.0087 |

### AUC gap by n_noise

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 0 | -0.0040 | -0.0272 | -0.0083 |
| LR, 10 | -0.0049 | -0.0286 | -0.0087 |
| LR, 50 | -0.0083 | -0.0221 | -0.0113 |
| LR, 200 | -0.0140 | -0.0252 | -0.0208 |
| XGB, 0 | -0.0028 | -0.0139 | -0.0083 |
| XGB, 10 | +0.0002 | -0.0171 | -0.0102 |
| XGB, 50 | -0.0017 | -0.0237 | -0.0189 |
| XGB, 200 | -0.0031 | -0.0290 | -0.0278 |
| TabPFN, 0 | -0.0129 | -0.0129 | -0.0084 |
| TabPFN, 10 | -0.0121 | -0.0121 | -0.0076 |
| TabPFN, 50 | -0.0144 | -0.0144 | -0.0107 |
| TabPFN, 200 | -0.0187 | -0.0187 | -0.0163 |

### AUC gap by boundary

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, curved | -0.0061 | -0.0247 | -0.0123 |
| LR, linear | -0.0095 | -0.0268 | -0.0123 |
| XGB, curved | -0.0005 | -0.0200 | -0.0167 |
| XGB, linear | -0.0032 | -0.0219 | -0.0159 |
| TabPFN, curved | -0.0132 | -0.0132 | -0.0110 |
| TabPFN, linear | -0.0158 | -0.0158 | -0.0105 |

## 3. Decomposition (tuned models)

| model | training-size effect (nested gap) | selection optimism AUC (naive - nested) | SE | selection optimism PR-AUC |
|---|---|---|---|---|
| LR | -0.0258 | +0.0180 | +0.0004 | +0.0205 |
| XGB | -0.0209 | +0.0191 | +0.0004 | +0.0128 |

### Selection optimism (AUC) by n and by rate

| model | 200.0 | 500.0 | 1000.0 | 0.05 | 0.25 | 0.5 |
|---|---|---|---|---|---|---|
| LR | +0.0316 | +0.0140 | +0.0083 | +0.0305 | +0.0127 | +0.0107 |
| XGB | +0.0306 | +0.0174 | +0.0092 | +0.0371 | +0.0122 | +0.0079 |

## 4. RQ4: choosing the wrong model (by AUC)

|  | naive_cv | nested_cv | holdout |
|---|---|---|---|
| observed best of 3 is not the true best (%) | 35.5 | 24.4 | 37.7 |
| replications with a tied best (count) | 6.0 | 3.0 | 55.0 |

### Pairwise: % of replications where the estimator picks the truly worse model

| pair | naive_cv | nested_cv | holdout |
|---|---|---|---|
| TabPFN vs LR (TabPFN truly better 87.3%) | 28.1 | 19.5 | 27.7 |
| TabPFN vs XGB (TabPFN truly better 98.2%) | 15.2 | 8.2 | 17.1 |
| XGB vs LR (XGB truly better 33.8%) | 29.6 | 34.7 | 34.6 |

## 5. PR-AUC gap

| model | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR | +0.0008 | -0.0197 | +0.0225 |
| XGB | +0.0076 | -0.0052 | +0.0195 |
| TabPFN | -0.0057 | -0.0057 | +0.0245 |

### PR-AUC gap by n and rate

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 200, 0.05 | +0.0474 | +0.0170 | +0.1035 |
| LR, 200, 0.25 | -0.0141 | -0.0521 | +0.0177 |
| LR, 200, 0.5 | -0.0098 | -0.0363 | -0.0081 |
| LR, 500, 0.05 | -0.0010 | -0.0183 | +0.0598 |
| LR, 500, 0.25 | -0.0083 | -0.0319 | +0.0027 |
| LR, 500, 0.5 | -0.0081 | -0.0202 | -0.0065 |
| LR, 1000, 0.05 | +0.0046 | -0.0120 | +0.0313 |
| LR, 1000, 0.25 | -0.0014 | -0.0153 | +0.0027 |
| LR, 1000, 0.5 | -0.0019 | -0.0086 | -0.0006 |
| XGB, 200, 0.05 | +0.0615 | +0.0385 | +0.0991 |
| XGB, 200, 0.25 | +0.0014 | -0.0248 | +0.0161 |
| XGB, 200, 0.5 | -0.0045 | -0.0240 | -0.0090 |
| XGB, 500, 0.05 | +0.0198 | +0.0061 | +0.0478 |
| XGB, 500, 0.25 | -0.0104 | -0.0210 | -0.0029 |
| XGB, 500, 0.5 | -0.0085 | -0.0156 | -0.0083 |
| XGB, 1000, 0.05 | +0.0148 | +0.0069 | +0.0303 |
| XGB, 1000, 0.25 | -0.0021 | -0.0066 | +0.0042 |
| XGB, 1000, 0.5 | -0.0038 | -0.0066 | -0.0019 |
| TabPFN, 200, 0.05 | +0.0305 | +0.0305 | +0.1082 |
| TabPFN, 200, 0.25 | -0.0233 | -0.0233 | +0.0156 |
| TabPFN, 200, 0.5 | -0.0146 | -0.0146 | -0.0042 |
| TabPFN, 500, 0.05 | -0.0039 | -0.0039 | +0.0598 |
| TabPFN, 500, 0.25 | -0.0174 | -0.0174 | +0.0011 |
| TabPFN, 500, 0.5 | -0.0119 | -0.0119 | -0.0049 |
| TabPFN, 1000, 0.05 | -0.0012 | -0.0012 | +0.0345 |
| TabPFN, 1000, 0.25 | -0.0056 | -0.0056 | +0.0079 |
| TabPFN, 1000, 0.5 | -0.0037 | -0.0037 | +0.0021 |

## 6. Other metrics (mean gaps; for Brier and log loss a positive gap is pessimistic)

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| acc, LR | -0.0054 | -0.0051 | -0.0062 |
| acc, TabPFN | -0.0062 | -0.0062 | -0.0081 |
| acc, XGB | -0.0002 | -0.0024 | -0.0028 |
| brier, LR | +0.0002 | +0.0017 | +0.0030 |
| brier, TabPFN | +0.0007 | +0.0007 | +0.0015 |
| brier, XGB | -0.0003 | +0.0020 | +0.0032 |
| f1, LR | -0.0065 | -0.0097 | -0.0114 |
| f1, TabPFN | -0.0071 | -0.0071 | -0.0098 |
| f1, XGB | -0.0030 | -0.0107 | -0.0169 |
| logloss, LR | -0.0013 | +0.0055 | +0.0097 |
| logloss, TabPFN | +0.0023 | +0.0023 | +0.0048 |
| logloss, XGB | -0.0040 | +0.0075 | +0.0119 |

## 7. Regression of the AUC gap (OLS, SE clustered by seed)

n as log(n/500), noise as columns/100, rate as log(rate/0.25); reference = LR and the first rule listed below.

| term | naive_cv | nested_cv | holdout |
|---|---|---|---|
| Intercept | -0.0072 (0.0015) | -0.0219 (0.0016) | -0.0065 (0.0022) |
| log(n/500) | +0.0006 (0.0019) | +0.0100 (0.0019) | +0.0060 (0.0026) |
| noise/100 | -0.0029 (0.0005) | -0.0029 (0.0005) | -0.0066 (0.0009) |
| log(rate/0.25) | +0.0002 (0.0011) | +0.0076 (0.0012) | +0.0027 (0.0017) |
| XGB (vs LR) | +0.0059 (0.0009) | +0.0048 (0.0011) | -0.0040 (0.0013) |
| TabPFN (vs LR) | -0.0067 (0.0006) | +0.0113 (0.0007) | +0.0015 (0.0009) |
| rule: curved (vs linear) | +0.0029 (0.0016) | +0.0022 (0.0016) | -0.0005 (0.0025) |

## 8. True AUC

| n | LR | XGB | TabPFN |
|---|---|---|---|
| 200 | 0.7821 | 0.7529 | 0.8044 |
| 500 | 0.8066 | 0.7937 | 0.8277 |
| 1000 | 0.8184 | 0.8147 | 0.8359 |

| n_noise | LR | XGB | TabPFN |
|---|---|---|---|
| 0 | 0.8205 | 0.8102 | 0.8258 |
| 10 | 0.8151 | 0.7949 | 0.8246 |
| 50 | 0.8023 | 0.7788 | 0.8234 |
| 200 | 0.7716 | 0.7646 | 0.8170 |

| boundary | LR | XGB | TabPFN |
|---|---|---|---|
| curved | 0.7882 | 0.7829 | 0.8165 |
| linear | 0.8166 | 0.7913 | 0.8289 |

| rate | LR | XGB | TabPFN |
|---|---|---|---|
| 0.05 | 0.7873 | 0.7493 | 0.8097 |
| 0.25 | 0.8068 | 0.7996 | 0.8259 |
| 0.5 | 0.8130 | 0.8126 | 0.8325 |

