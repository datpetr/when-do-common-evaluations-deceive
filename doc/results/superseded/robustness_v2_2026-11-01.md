# Robustness check: current design vs archived `_v2` truth (2026-11-01)

**Question.** Do the main conclusions depend on how the true churn probability is generated?

**Setup.** Both designs use the same customers, the same 70/30 training/truth pools, the same estimators (naive CV, nested CV, hold-out) and the same grid of n (200/500/1000), noise columns (0/10/50/200) and positive rates (5/25/50%), with 80 seeds. They differ only in the truth:

- **Current** (`results_new_*.csv`): the hand-written points rule (additive / interaction / rules), 108 conditions, 8,220 kept replications.
- **`_v2`** (`archive/results_*_v2.csv`): a logistic regression fitted to Telco (linear / curved), 72 conditions, 5,464 kept replications.

Reproduce with `uv run manage.py analyze current` and `uv run manage.py analyze v2` (script: `scripts/analyze.py`).

## Summary

| Finding | Current | `_v2` | Holds? |
|---|---|---|---|
| AUC gaps mostly pessimistic on average over the full grid (all 9 model × estimator cells negative; for XGBoost with naive CV the sign depends on the conditions, see below) | -0.004 to -0.025 | -0.004 to -0.027 | Yes |
| Share of replications that underestimate AUC | 54-72% | 56-73% | Yes |
| Selection optimism (naive - nested AUC) | LR +0.014, XGB +0.015 | LR +0.015, XGB +0.017 | Yes |
| Nested CV picks the wrong best model least often | 23.4% | 23.2% | Yes |
| Wrong best model: naive CV / hold-out | 36.9% / 34.1% | 33.8% / 36.5% | Order flips |
| PR-AUC optimistic in hold-out (by model) | +0.022 to +0.029 | +0.017 to +0.023 | Yes |
| ...larger at small n (n = 200 / 500 / 1000) | 0.046 / 0.021 / 0.014 | 0.035 / 0.017 / 0.012 | Yes |
| ...larger at low positive rate (5% / 25% / 50%) | 0.065 / 0.022 / -0.003 | 0.066 / 0.007 / -0.005 | Yes |
| TabPFN has the best true AUC | 0.832 | 0.826 | Yes |

### Differences

1. **LR and XGBoost swap places.** Under `_v2`, LR's true AUC is higher (0.805 vs 0.793) and LR is the true best model in 11.7% of replications (2.9% under the current design). This is expected, because the `_v2` truth is itself a logistic regression. The evaluation-gap findings do not depend on it.
2. **Naive CV vs hold-out for choosing a model.** Which one is worse flips between the designs, so the paper should not rank them against each other. The robust claim is that both are wrong about 34-37% of the time, against about 23% for nested CV.
3. **The sign for tuned XGBoost with naive CV depends on the conditions.** In the current design its AUC gap is -0.0035 over the full grid, but +0.0014 at n = 200 and +0.0010 at a 5% rate. In `sensitivity_2026-11-03.md` it is positive (+0.002 to +0.007) on the small-n, low-rate subset in all four designs. The same breakdown has not been checked for `_v2`, so the "all 9 cells negative" row above refers to the full-grid averages only.

### Sentence for the paper

Under an alternative truth (a logistic regression fitted to Telco), the sign and approximate size of every gap is unchanged; only the LR-XGBoost ranking moves, as expected.

---

# Appendix A: full tables, current design

## Results review tables: design 'current'

Gap = observed minus true, per replication, averaged with equal weight per replication.

### 1. Coverage

- Replications per model: {'LR': 8220, 'TabPFN': 8220, 'XGB': 8220}; rows: {'LR': 197280, 'TabPFN': 197280, 'XGB': 197280}
- Conditions with data: 108; seeds: 80
- Kept per condition (n=200, rate=0.05): {'min': 44.0, 'mean': 45.0, 'max': 46.0}

### 2. AUC gap by model (mean, SE)

| model | naive_cv | nested_cv | holdout |
|---|---|---|---|
| LR | -0.0104 (0.0005) | -0.0248 (0.0005) | -0.0112 (0.0007) |
| XGB | -0.0035 (0.0005) | -0.0186 (0.0005) | -0.0158 (0.0008) |
| TabPFN | -0.0141 (0.0004) | -0.0141 (0.0004) | -0.0080 (0.0006) |

### AUC gap by n

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 200 | -0.0137 | -0.0367 | -0.0100 |
| LR, 500 | -0.0136 | -0.0275 | -0.0157 |
| LR, 1000 | -0.0045 | -0.0120 | -0.0077 |
| XGB, 200 | +0.0014 | -0.0211 | -0.0185 |
| XGB, 500 | -0.0068 | -0.0224 | -0.0191 |
| XGB, 1000 | -0.0045 | -0.0126 | -0.0102 |
| TabPFN, 200 | -0.0162 | -0.0162 | -0.0074 |
| TabPFN, 500 | -0.0176 | -0.0176 | -0.0119 |
| TabPFN, 1000 | -0.0089 | -0.0089 | -0.0046 |

### AUC gap by rate

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 0.05 | -0.0217 | -0.0450 | -0.0147 |
| LR, 0.25 | -0.0061 | -0.0179 | -0.0078 |
| LR, 0.5 | -0.0052 | -0.0146 | -0.0116 |
| XGB, 0.05 | +0.0010 | -0.0288 | -0.0207 |
| XGB, 0.25 | -0.0052 | -0.0156 | -0.0122 |
| XGB, 0.5 | -0.0057 | -0.0128 | -0.0152 |
| TabPFN, 0.05 | -0.0246 | -0.0246 | -0.0125 |
| TabPFN, 0.25 | -0.0109 | -0.0109 | -0.0048 |
| TabPFN, 0.5 | -0.0084 | -0.0084 | -0.0074 |

### AUC gap by n_noise

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 0 | -0.0056 | -0.0217 | -0.0067 |
| LR, 10 | -0.0063 | -0.0246 | -0.0075 |
| LR, 50 | -0.0133 | -0.0285 | -0.0107 |
| LR, 200 | -0.0165 | -0.0245 | -0.0199 |
| XGB, 0 | -0.0043 | -0.0135 | -0.0082 |
| XGB, 10 | -0.0026 | -0.0161 | -0.0126 |
| XGB, 50 | -0.0030 | -0.0199 | -0.0174 |
| XGB, 200 | -0.0043 | -0.0248 | -0.0250 |
| TabPFN, 0 | -0.0125 | -0.0125 | -0.0060 |
| TabPFN, 10 | -0.0125 | -0.0125 | -0.0059 |
| TabPFN, 50 | -0.0142 | -0.0142 | -0.0074 |
| TabPFN, 200 | -0.0173 | -0.0173 | -0.0129 |

### AUC gap by boundary

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, additive | -0.0119 | -0.0255 | -0.0124 |
| LR, interaction | -0.0090 | -0.0240 | -0.0102 |
| LR, rules | -0.0105 | -0.0250 | -0.0110 |
| XGB, additive | -0.0044 | -0.0202 | -0.0183 |
| XGB, interaction | -0.0009 | -0.0177 | -0.0149 |
| XGB, rules | -0.0053 | -0.0178 | -0.0142 |
| TabPFN, additive | -0.0152 | -0.0152 | -0.0090 |
| TabPFN, interaction | -0.0121 | -0.0121 | -0.0088 |
| TabPFN, rules | -0.0150 | -0.0150 | -0.0063 |

### 3. Decomposition (tuned models)

| model | training-size effect (nested gap) | selection optimism AUC (naive - nested) | SE | selection optimism PR-AUC |
|---|---|---|---|---|
| LR | -0.0248 | +0.0144 | +0.0003 | +0.0154 |
| XGB | -0.0186 | +0.0150 | +0.0002 | +0.0107 |

### Selection optimism (AUC) by n and by rate

| model | 200.0 | 500.0 | 1000.0 | 0.05 | 0.25 | 0.5 |
|---|---|---|---|---|---|---|
| LR | +0.0230 | +0.0139 | +0.0075 | +0.0233 | +0.0117 | +0.0094 |
| XGB | +0.0225 | +0.0156 | +0.0081 | +0.0298 | +0.0104 | +0.0071 |

### 4. RQ4: choosing the wrong model (by AUC)

|  | naive_cv | nested_cv | holdout |
|---|---|---|---|
| observed best of 3 is not the true best (%) | 36.9 | 23.4 | 34.1 |
| replications with a tied best (count) | 4.0 | 5.0 | 44.0 |

### Pairwise: % of replications where the estimator picks the truly worse model

| pair | naive_cv | nested_cv | holdout |
|---|---|---|---|
| TabPFN vs LR (TabPFN truly better 96.8%) | 18.5 | 8.2 | 16.2 |
| TabPFN vs XGB (TabPFN truly better 92.8%) | 26.3 | 17.8 | 23.9 |
| XGB vs LR (XGB truly better 66.5%) | 31.3 | 31.4 | 34.4 |

### 5. PR-AUC gap

| model | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR | +0.0055 | -0.0099 | +0.0264 |
| XGB | +0.0103 | -0.0004 | +0.0222 |
| TabPFN | -0.0034 | -0.0034 | +0.0291 |

### PR-AUC gap by n and rate

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 200, 0.05 | +0.0589 | +0.0398 | +0.1515 |
| LR, 200, 0.25 | +0.0072 | -0.0281 | +0.0413 |
| LR, 200, 0.5 | -0.0026 | -0.0280 | -0.0023 |
| LR, 500, 0.05 | +0.0087 | -0.0028 | +0.0481 |
| LR, 500, 0.25 | +0.0014 | -0.0149 | +0.0206 |
| LR, 500, 0.5 | -0.0059 | -0.0158 | -0.0053 |
| LR, 1000, 0.05 | +0.0069 | -0.0021 | +0.0310 |
| LR, 1000, 0.25 | -0.0025 | -0.0117 | +0.0069 |
| LR, 1000, 0.5 | +0.0005 | -0.0043 | +0.0010 |
| XGB, 200, 0.05 | +0.0874 | +0.0717 | +0.1441 |
| XGB, 200, 0.25 | +0.0109 | -0.0115 | +0.0250 |
| XGB, 200, 0.5 | -0.0023 | -0.0196 | -0.0095 |
| XGB, 500, 0.05 | +0.0241 | +0.0117 | +0.0458 |
| XGB, 500, 0.25 | +0.0009 | -0.0091 | +0.0173 |
| XGB, 500, 0.5 | -0.0070 | -0.0133 | -0.0093 |
| XGB, 1000, 0.05 | +0.0134 | +0.0056 | +0.0328 |
| XGB, 1000, 0.25 | -0.0004 | -0.0045 | +0.0073 |
| XGB, 1000, 0.5 | -0.0009 | -0.0032 | -0.0004 |
| TabPFN, 200, 0.05 | +0.0587 | +0.0587 | +0.1581 |
| TabPFN, 200, 0.25 | -0.0074 | -0.0074 | +0.0452 |
| TabPFN, 200, 0.5 | -0.0110 | -0.0110 | +0.0020 |
| TabPFN, 500, 0.05 | -0.0001 | -0.0001 | +0.0530 |
| TabPFN, 500, 0.25 | -0.0108 | -0.0108 | +0.0222 |
| TabPFN, 500, 0.5 | -0.0136 | -0.0136 | -0.0041 |
| TabPFN, 1000, 0.05 | -0.0016 | -0.0016 | +0.0306 |
| TabPFN, 1000, 0.25 | -0.0132 | -0.0132 | +0.0086 |
| TabPFN, 1000, 0.5 | -0.0042 | -0.0042 | +0.0032 |

### 6. Other metrics (mean gaps; for Brier and log loss a positive gap is pessimistic)

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| acc, LR | -0.0072 | -0.0090 | -0.0113 |
| acc, TabPFN | -0.0062 | -0.0062 | -0.0108 |
| acc, XGB | -0.0008 | -0.0028 | -0.0039 |
| brier, LR | +0.0013 | +0.0030 | +0.0049 |
| brier, TabPFN | +0.0016 | +0.0016 | +0.0028 |
| brier, XGB | +0.0010 | +0.0033 | +0.0051 |
| f1, LR | -0.0025 | -0.0060 | -0.0083 |
| f1, TabPFN | -0.0020 | -0.0020 | -0.0053 |
| f1, XGB | +0.0009 | -0.0057 | -0.0124 |
| logloss, LR | +0.0021 | +0.0089 | +0.0160 |
| logloss, TabPFN | +0.0052 | +0.0052 | +0.0085 |
| logloss, XGB | +0.0009 | +0.0117 | +0.0182 |

### 7. Regression of the AUC gap (OLS, SE clustered by seed)

n as log(n/500), noise as columns/100, rate as log(rate/0.25); reference = LR and the first rule listed below.

| term | naive_cv | nested_cv | holdout |
|---|---|---|---|
| Intercept | -0.0088 (0.0011) | -0.0216 (0.0012) | -0.0082 (0.0020) |
| log(n/500) | +0.0026 (0.0020) | +0.0097 (0.0021) | +0.0030 (0.0026) |
| noise/100 | -0.0027 (0.0005) | -0.0026 (0.0005) | -0.0058 (0.0008) |
| log(rate/0.25) | +0.0041 (0.0013) | +0.0100 (0.0013) | +0.0026 (0.0019) |
| XGB (vs LR) | +0.0069 (0.0009) | +0.0062 (0.0009) | -0.0046 (0.0011) |
| TabPFN (vs LR) | -0.0037 (0.0007) | +0.0107 (0.0007) | +0.0032 (0.0008) |
| rule: interaction (vs additive) | +0.0032 (0.0007) | +0.0025 (0.0008) | +0.0019 (0.0018) |
| rule: rules (vs additive) | +0.0003 (0.0011) | +0.0011 (0.0012) | +0.0027 (0.0022) |

### 8. True AUC

| n | LR | XGB | TabPFN |
|---|---|---|---|
| 200 | 0.7848 | 0.7809 | 0.8183 |
| 500 | 0.8038 | 0.8073 | 0.8335 |
| 1000 | 0.8168 | 0.8274 | 0.8416 |

| n_noise | LR | XGB | TabPFN |
|---|---|---|---|
| 0 | 0.8219 | 0.8215 | 0.8323 |
| 10 | 0.8155 | 0.8103 | 0.8319 |
| 50 | 0.8018 | 0.8010 | 0.8324 |
| 200 | 0.7715 | 0.7930 | 0.8306 |

| boundary | LR | XGB | TabPFN |
|---|---|---|---|
| additive | 0.8065 | 0.8031 | 0.8305 |
| interaction | 0.7995 | 0.8000 | 0.8276 |
| rules | 0.8020 | 0.8162 | 0.8373 |

| rate | LR | XGB | TabPFN |
|---|---|---|---|
| 0.05 | 0.7857 | 0.7752 | 0.8212 |
| 0.25 | 0.8088 | 0.8175 | 0.8362 |
| 0.5 | 0.8110 | 0.8220 | 0.8365 |


---

# Appendix B: full tables, `_v2` design

## Results review tables: design 'v2'

Gap = observed minus true, per replication, averaged with equal weight per replication.

### 1. Coverage

- Replications per model: {'LR': 5464, 'TabPFN': 5464, 'XGB': 5464}; rows: {'LR': 131136, 'TabPFN': 131136, 'XGB': 131136}
- Conditions with data: 72; seeds: 80
- Kept per condition (n=200, rate=0.05): {'min': 43.0, 'mean': 43.0, 'max': 43.0}

### 2. AUC gap by model (mean, SE)

| model | naive_cv | nested_cv | holdout |
|---|---|---|---|
| LR | -0.0117 (0.0006) | -0.0265 (0.0006) | -0.0099 (0.0008) |
| XGB | -0.0037 (0.0006) | -0.0205 (0.0007) | -0.0155 (0.0009) |
| TabPFN | -0.0138 (0.0005) | -0.0138 (0.0005) | -0.0088 (0.0008) |

### AUC gap by n

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 200 | -0.0182 | -0.0416 | -0.0105 |
| LR, 500 | -0.0141 | -0.0281 | -0.0126 |
| LR, 1000 | -0.0038 | -0.0122 | -0.0068 |
| XGB, 200 | +0.0007 | -0.0244 | -0.0177 |
| XGB, 500 | -0.0075 | -0.0249 | -0.0185 |
| XGB, 1000 | -0.0035 | -0.0127 | -0.0105 |
| TabPFN, 200 | -0.0178 | -0.0178 | -0.0089 |
| TabPFN, 500 | -0.0174 | -0.0174 | -0.0124 |
| TabPFN, 1000 | -0.0069 | -0.0069 | -0.0051 |

### AUC gap by rate

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 0.05 | -0.0217 | -0.0438 | -0.0084 |
| LR, 0.25 | -0.0071 | -0.0199 | -0.0097 |
| LR, 0.5 | -0.0078 | -0.0185 | -0.0115 |
| XGB, 0.05 | +0.0025 | -0.0302 | -0.0181 |
| XGB, 0.25 | -0.0058 | -0.0180 | -0.0143 |
| XGB, 0.5 | -0.0068 | -0.0147 | -0.0145 |
| TabPFN, 0.05 | -0.0230 | -0.0230 | -0.0100 |
| TabPFN, 0.25 | -0.0106 | -0.0106 | -0.0079 |
| TabPFN, 0.5 | -0.0094 | -0.0094 | -0.0087 |

### AUC gap by n_noise

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 0 | -0.0074 | -0.0275 | -0.0059 |
| LR, 10 | -0.0086 | -0.0295 | -0.0073 |
| LR, 50 | -0.0136 | -0.0236 | -0.0095 |
| LR, 200 | -0.0172 | -0.0254 | -0.0172 |
| XGB, 0 | -0.0043 | -0.0139 | -0.0079 |
| XGB, 10 | -0.0021 | -0.0176 | -0.0115 |
| XGB, 50 | -0.0030 | -0.0229 | -0.0184 |
| XGB, 200 | -0.0052 | -0.0275 | -0.0242 |
| TabPFN, 0 | -0.0126 | -0.0126 | -0.0075 |
| TabPFN, 10 | -0.0124 | -0.0124 | -0.0073 |
| TabPFN, 50 | -0.0135 | -0.0135 | -0.0076 |
| TabPFN, 200 | -0.0169 | -0.0169 | -0.0128 |

### AUC gap by boundary

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, curved | -0.0112 | -0.0261 | -0.0106 |
| LR, linear | -0.0122 | -0.0269 | -0.0093 |
| XGB, curved | -0.0030 | -0.0201 | -0.0149 |
| XGB, linear | -0.0043 | -0.0209 | -0.0161 |
| TabPFN, curved | -0.0138 | -0.0138 | -0.0097 |
| TabPFN, linear | -0.0139 | -0.0139 | -0.0079 |

### 3. Decomposition (tuned models)

| model | training-size effect (nested gap) | selection optimism AUC (naive - nested) | SE | selection optimism PR-AUC |
|---|---|---|---|---|
| LR | -0.0265 | +0.0148 | +0.0004 | +0.0201 |
| XGB | -0.0205 | +0.0168 | +0.0003 | +0.0122 |

### Selection optimism (AUC) by n and by rate

| model | 200.0 | 500.0 | 1000.0 | 0.05 | 0.25 | 0.5 |
|---|---|---|---|---|---|---|
| LR | +0.0233 | +0.0140 | +0.0083 | +0.0221 | +0.0127 | +0.0107 |
| XGB | +0.0251 | +0.0174 | +0.0092 | +0.0328 | +0.0122 | +0.0079 |

### 4. RQ4: choosing the wrong model (by AUC)

|  | naive_cv | nested_cv | holdout |
|---|---|---|---|
| observed best of 3 is not the true best (%) | 33.8 | 23.2 | 36.5 |
| replications with a tied best (count) | 3.0 | 3.0 | 42.0 |

### Pairwise: % of replications where the estimator picks the truly worse model

| pair | naive_cv | nested_cv | holdout |
|---|---|---|---|
| TabPFN vs LR (TabPFN truly better 88.3%) | 26.2 | 17.9 | 26.8 |
| TabPFN vs XGB (TabPFN truly better 98.3%) | 14.3 | 7.9 | 16.3 |
| XGB vs LR (XGB truly better 35.4%) | 30.8 | 35.6 | 34.6 |

### 5. PR-AUC gap

| model | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR | -0.0009 | -0.0210 | +0.0211 |
| XGB | +0.0063 | -0.0060 | +0.0171 |
| TabPFN | -0.0058 | -0.0058 | +0.0233 |

### PR-AUC gap by n and rate

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| LR, 200, 0.05 | +0.0609 | +0.0288 | +0.1508 |
| LR, 200, 0.25 | -0.0141 | -0.0521 | +0.0177 |
| LR, 200, 0.5 | -0.0098 | -0.0363 | -0.0081 |
| LR, 500, 0.05 | -0.0010 | -0.0183 | +0.0598 |
| LR, 500, 0.25 | -0.0083 | -0.0319 | +0.0027 |
| LR, 500, 0.5 | -0.0081 | -0.0202 | -0.0065 |
| LR, 1000, 0.05 | +0.0046 | -0.0120 | +0.0313 |
| LR, 1000, 0.25 | -0.0014 | -0.0153 | +0.0027 |
| LR, 1000, 0.5 | -0.0019 | -0.0086 | -0.0006 |
| XGB, 200, 0.05 | +0.0872 | +0.0643 | +0.1303 |
| XGB, 200, 0.25 | +0.0014 | -0.0248 | +0.0161 |
| XGB, 200, 0.5 | -0.0045 | -0.0240 | -0.0090 |
| XGB, 500, 0.05 | +0.0198 | +0.0061 | +0.0478 |
| XGB, 500, 0.25 | -0.0104 | -0.0210 | -0.0029 |
| XGB, 500, 0.5 | -0.0085 | -0.0156 | -0.0083 |
| XGB, 1000, 0.05 | +0.0148 | +0.0069 | +0.0303 |
| XGB, 1000, 0.25 | -0.0021 | -0.0066 | +0.0042 |
| XGB, 1000, 0.5 | -0.0038 | -0.0066 | -0.0019 |
| TabPFN, 200, 0.05 | +0.0595 | +0.0595 | +0.1617 |
| TabPFN, 200, 0.25 | -0.0233 | -0.0233 | +0.0156 |
| TabPFN, 200, 0.5 | -0.0146 | -0.0146 | -0.0042 |
| TabPFN, 500, 0.05 | -0.0039 | -0.0039 | +0.0598 |
| TabPFN, 500, 0.25 | -0.0174 | -0.0174 | +0.0011 |
| TabPFN, 500, 0.5 | -0.0119 | -0.0119 | -0.0049 |
| TabPFN, 1000, 0.05 | -0.0012 | -0.0012 | +0.0345 |
| TabPFN, 1000, 0.25 | -0.0056 | -0.0056 | +0.0079 |
| TabPFN, 1000, 0.5 | -0.0037 | -0.0037 | +0.0021 |

### 6. Other metrics (mean gaps; for Brier and log loss a positive gap is pessimistic)

| index | naive_cv_gap | nested_cv_gap | holdout_gap |
|---|---|---|---|
| acc, LR | -0.0066 | -0.0079 | -0.0075 |
| acc, TabPFN | -0.0051 | -0.0051 | -0.0072 |
| acc, XGB | -0.0001 | -0.0023 | -0.0024 |
| brier, LR | +0.0009 | +0.0024 | +0.0038 |
| brier, TabPFN | +0.0012 | +0.0012 | +0.0020 |
| brier, XGB | +0.0003 | +0.0027 | +0.0039 |
| f1, LR | -0.0062 | -0.0098 | -0.0092 |
| f1, TabPFN | -0.0052 | -0.0052 | -0.0064 |
| f1, XGB | -0.0019 | -0.0092 | -0.0151 |
| logloss, LR | +0.0011 | +0.0073 | +0.0121 |
| logloss, TabPFN | +0.0039 | +0.0039 | +0.0061 |
| logloss, XGB | -0.0013 | +0.0102 | +0.0150 |

### 7. Regression of the AUC gap (OLS, SE clustered by seed)

n as log(n/500), noise as columns/100, rate as log(rate/0.25); reference = LR and the first rule listed below.

| term | naive_cv | nested_cv | holdout |
|---|---|---|---|
| Intercept | -0.0095 (0.0014) | -0.0228 (0.0014) | -0.0061 (0.0022) |
| log(n/500) | +0.0047 (0.0021) | +0.0120 (0.0022) | +0.0030 (0.0027) |
| noise/100 | -0.0026 (0.0006) | -0.0023 (0.0005) | -0.0051 (0.0008) |
| log(rate/0.25) | +0.0031 (0.0015) | +0.0091 (0.0016) | +0.0006 (0.0020) |
| XGB (vs LR) | +0.0080 (0.0009) | +0.0060 (0.0010) | -0.0055 (0.0015) |
| TabPFN (vs LR) | -0.0021 (0.0008) | +0.0127 (0.0008) | +0.0011 (0.0010) |
| rule: curved (vs linear) | +0.0008 (0.0010) | +0.0005 (0.0010) | -0.0006 (0.0022) |

### 8. True AUC

| n | LR | XGB | TabPFN |
|---|---|---|---|
| 200 | 0.7885 | 0.7672 | 0.8118 |
| 500 | 0.8066 | 0.7937 | 0.8277 |
| 1000 | 0.8184 | 0.8147 | 0.8359 |

| n_noise | LR | XGB | TabPFN |
|---|---|---|---|
| 0 | 0.8222 | 0.8138 | 0.8281 |
| 10 | 0.8169 | 0.7999 | 0.8270 |
| 50 | 0.8056 | 0.7856 | 0.8262 |
| 200 | 0.7768 | 0.7736 | 0.8222 |

| boundary | LR | XGB | TabPFN |
|---|---|---|---|
| curved | 0.7908 | 0.7875 | 0.8193 |
| linear | 0.8199 | 0.7989 | 0.8324 |

| rate | LR | XGB | TabPFN |
|---|---|---|---|
| 0.05 | 0.7947 | 0.7629 | 0.8180 |
| 0.25 | 0.8068 | 0.7996 | 0.8259 |
| 0.5 | 0.8130 | 0.8126 | 0.8325 |

