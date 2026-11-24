# Training-size effect and estimator error on the whole grid (2026-11-24)

The same-size experiment of `same_size_2026-11-22.md` (8 cell types, seeds 0-19) extended to all 108 conditions: n 200/500/1000 x noise columns 0/10/50/200 x positive rate 5/25/50% x 3 rules. New files: `data/results/same_size_full_lrxgb.csv` (LR and XGBoost, seeds 0-19, 2,160 replications per model) and `data/results/same_size_full_tabpfn.csv` (**TabPFN, seeds 0-2 only, 324 replications**). TabPFN was cut at 3 seeds because it ran at 15-60 replications per hour on this machine (its GPU memory filled the 32 GB; a full run would have taken days). All 108 conditions have TabPFN data, but 3 replications each; read TabPFN numbers pooled, not per condition. `uv run manage.py decompose` reproduces the output below (it reads `same_size_full_*.csv` when they exist).

Checks: no NaN, no duplicates, 42 rows per replication, the same columns as `same_size_lrxgb.csv`. Every n = 200, 5% draw has exactly 10 positives (240 of 240 draws regenerated and counted). The 480 replications of the old files (with the n = 200, 5% re-run) are reproduced exactly: LR and XGBoost on all 480 (40,320 rows, max difference 0.0), TabPFN on the 72 that fall in seeds 0-2 (3,024 rows, max difference 0.0). Against the main results, LR and TabPFN are identical on every replication; XGBoost differs on some replications (mean difference at most 0.0003, max 0.11-0.20 in AUC), as in `same_size_2026-11-22.md`: the main XGBoost rows were run on another machine (`provenance.csv`), and the same-size XGBoost rows equal the old same-size rows exactly.

## Answers (ROC-AUC, mean over replications; LR and XGBoost use 20 seeds, TabPFN 3)

**(i) Range of the training-size effect.** It is negative in every condition for LR and XGBoost (naive and nested CV folds, and the hold-out model): the models the estimators train are always a little worse than the final model, because they see less data. Averaged over a model: -0.005 (LR, naive CV) to -0.016 (XGBoost, hold-out model). Per condition (mean over seeds): naive CV folds -0.002 to -0.019, nested CV -0.002 to -0.026, hold-out model -0.003 to -0.044. It is largest for the hold-out model (70% of the sample), at small n (hold-out -0.018 at n = 200, -0.007 at n = 1000, all models), at low positive rate (-0.021 at 5%, -0.009 at 50%) and with many noise columns (-0.009 at 0, -0.020 at 200). TabPFN is in the same range (-0.005 to -0.007 on average) on 3 seeds.

**(ii) Hold-out estimator error.** About zero on average: LR -0.0005 (0.0014), XGBoost +0.0011 (0.0016), TabPFN +0.0061 (0.0034, 3 seeds). By n (all models): +0.0056 (0.0025) at 200, -0.0029 (0.0014) at 500, -0.0004 (0.0009) at 1000. Its spread is large (SD 0.07 per replication), so the hold-out gap is mostly the training-size effect plus noise; there is no systematic optimism or pessimism beyond that. The positive 0.0056 at n = 200 is about two SEs.

**(iii) CV estimator error by model.**

| model | naive CV | nested CV |
|---|---|---|
| LR | -0.0010 (0.0010) | -0.0187 (0.0010) |
| XGBoost | +0.0066 (0.0010) | -0.0087 (0.0010) |
| TabPFN (3 seeds) | -0.0015 (0.0024) | -0.0015 (0.0024) (identical: no tuning) |

Naive CV is close to unbiased for the models its folds train (it is optimistic for XGBoost, +0.007, and at n = 200, +0.013). Nested CV is pessimistic for the tuned models, by -0.019 for LR and -0.009 for XGBoost: it estimates the whole tuning procedure on 80% of the data and the folds' models are weaker than the final model. Both errors are largest at n = 200 for naive CV (+0.013) and at 5% positives for nested CV (LR -0.034, XGBoost -0.016, against -0.008 and -0.004 at 50%).

**(iv) Does the picture of `same_size_2026-11-22.md` hold, and what changes?** The main message holds: most of the negative gap of hold-out and a large part of the gap of the other estimators is the training-size effect, which is negative everywhere; the hold-out estimator error is about zero; nested CV is pessimistic for the tuned models (LR -0.022 -> -0.019, XGBoost -0.008 -> -0.009). What changes: (a) the naive CV estimator error of LR was +0.0034 on 8 cells and is -0.0010 on the whole grid, no longer different from zero; it changes sign with n (+0.009 at 200, -0.012 at 500, +0.001 at 1000), so the 8-cell value came from the two sample sizes chosen. (b) XGBoost's naive CV optimism stays (+0.011 -> +0.007). (c) TabPFN's estimator error was -0.0105 (naive and nested CV) and is -0.0015 on 3 seeds over the whole grid; the earlier pessimism does not hold up, with the caveat of 3 seeds (SE 0.0024). (d) The n = 200 hold-out estimator error, -0.003 on the 8 cells, is +0.005 on the whole grid; it is small either way. (e) The training-size effect by noise and rate is new: it grows with noise columns and shrinks with the positive rate, which the 8 cells (noise 0/50, rate 5/25%) could only show in part.

**Caveat on the tables by n.** The pooled tables ("by sample size" over all models) mix 2,160 replications of LR and XGBoost with 324 of TabPFN; the tables "by design factor" separate LR+XGBoost from TabPFN.

## Full output

Replications: {'LR': 2160, 'TabPFN': 324, 'XGB': 2160}. Gap = observed minus true of the final model; training-size effect = true performance of the models the estimator trained minus true performance of the final model; estimator error = observed minus true performance of the models the estimator trained. Mean (SE).

## ROC-AUC

| model | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| LR | naive_cv | -0.0061 (0.0011) | -0.0051 (0.0001) | -0.0010 (0.0010) |
| LR | nested_cv | -0.0243 (0.0011) | -0.0056 (0.0002) | -0.0187 (0.0010) |
| LR | holdout | -0.0111 (0.0015) | -0.0106 (0.0004) | -0.0005 (0.0014) |
| TabPFN | naive_cv | -0.0064 (0.0024) | -0.0049 (0.0003) | -0.0015 (0.0024) |
| TabPFN | nested_cv | -0.0064 (0.0024) | -0.0049 (0.0003) | -0.0015 (0.0024) |
| TabPFN | holdout | -0.0010 (0.0034) | -0.0072 (0.0009) | +0.0061 (0.0034) |
| XGB | naive_cv | -0.0007 (0.0010) | -0.0073 (0.0002) | +0.0066 (0.0010) |
| XGB | nested_cv | -0.0177 (0.0011) | -0.0090 (0.0003) | -0.0087 (0.0010) |
| XGB | holdout | -0.0148 (0.0017) | -0.0160 (0.0006) | +0.0011 (0.0016) |

## ROC-AUC by sample size

| n | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| 200 | naive_cv | +0.0046 (0.0018) | -0.0084 (0.0002) | +0.0130 (0.0017) |
| 200 | nested_cv | -0.0242 (0.0019) | -0.0100 (0.0004) | -0.0142 (0.0017) |
| 200 | holdout | -0.0128 (0.0026) | -0.0184 (0.0008) | +0.0056 (0.0025) |
| 500 | naive_cv | -0.0128 (0.0010) | -0.0060 (0.0001) | -0.0069 (0.0010) |
| 500 | nested_cv | -0.0260 (0.0011) | -0.0069 (0.0003) | -0.0191 (0.0010) |
| 500 | holdout | -0.0158 (0.0015) | -0.0128 (0.0005) | -0.0029 (0.0014) |
| 1000 | naive_cv | -0.0026 (0.0006) | -0.0039 (0.0001) | +0.0014 (0.0006) |
| 1000 | nested_cv | -0.0097 (0.0007) | -0.0044 (0.0001) | -0.0053 (0.0006) |
| 1000 | holdout | -0.0078 (0.0010) | -0.0074 (0.0003) | -0.0004 (0.0009) |

## ROC-AUC by design factor

### LR and XGBoost, by sample size

| n | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| 200 | naive_cv | +0.0045 (0.0019) | -0.0084 (0.0002) | +0.0129 (0.0018) |
| 200 | nested_cv | -0.0265 (0.0019) | -0.0102 (0.0005) | -0.0163 (0.0018) |
| 200 | holdout | -0.0144 (0.0027) | -0.0190 (0.0008) | +0.0047 (0.0026) |
| 500 | naive_cv | -0.0123 (0.0010) | -0.0061 (0.0001) | -0.0062 (0.0010) |
| 500 | nested_cv | -0.0265 (0.0011) | -0.0072 (0.0003) | -0.0193 (0.0011) |
| 500 | holdout | -0.0168 (0.0016) | -0.0132 (0.0005) | -0.0036 (0.0015) |
| 1000 | naive_cv | -0.0024 (0.0006) | -0.0041 (0.0001) | +0.0017 (0.0006) |
| 1000 | nested_cv | -0.0101 (0.0007) | -0.0046 (0.0001) | -0.0055 (0.0006) |
| 1000 | holdout | -0.0077 (0.0010) | -0.0077 (0.0003) | -0.0000 (0.0010) |

### LR and XGBoost, by positive rate

| rate | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| 0.05 | naive_cv | -0.0020 (0.0020) | -0.0090 (0.0002) | +0.0071 (0.0019) |
| 0.05 | nested_cv | -0.0357 (0.0021) | -0.0110 (0.0005) | -0.0247 (0.0019) |
| 0.05 | holdout | -0.0175 (0.0028) | -0.0212 (0.0009) | +0.0037 (0.0026) |
| 0.25 | naive_cv | -0.0053 (0.0008) | -0.0050 (0.0001) | -0.0003 (0.0008) |
| 0.25 | nested_cv | -0.0162 (0.0008) | -0.0058 (0.0002) | -0.0104 (0.0008) |
| 0.25 | holdout | -0.0119 (0.0013) | -0.0093 (0.0004) | -0.0026 (0.0013) |
| 0.5 | naive_cv | -0.0029 (0.0007) | -0.0045 (0.0001) | +0.0016 (0.0007) |
| 0.5 | nested_cv | -0.0112 (0.0007) | -0.0051 (0.0002) | -0.0061 (0.0007) |
| 0.5 | holdout | -0.0095 (0.0012) | -0.0094 (0.0004) | -0.0001 (0.0011) |

### LR and XGBoost, by noise columns

| n_noise | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| 0 | naive_cv | -0.0012 (0.0013) | -0.0037 (0.0001) | +0.0025 (0.0012) |
| 0 | nested_cv | -0.0162 (0.0015) | -0.0048 (0.0003) | -0.0114 (0.0014) |
| 0 | holdout | -0.0082 (0.0020) | -0.0093 (0.0006) | +0.0010 (0.0019) |
| 10 | naive_cv | -0.0022 (0.0014) | -0.0049 (0.0001) | +0.0026 (0.0014) |
| 10 | nested_cv | -0.0208 (0.0016) | -0.0060 (0.0004) | -0.0148 (0.0014) |
| 10 | holdout | -0.0106 (0.0021) | -0.0103 (0.0006) | -0.0004 (0.0019) |
| 50 | naive_cv | -0.0038 (0.0015) | -0.0067 (0.0002) | +0.0029 (0.0015) |
| 50 | nested_cv | -0.0228 (0.0016) | -0.0073 (0.0004) | -0.0155 (0.0015) |
| 50 | holdout | -0.0168 (0.0025) | -0.0141 (0.0008) | -0.0027 (0.0023) |
| 200 | naive_cv | -0.0063 (0.0017) | -0.0095 (0.0003) | +0.0031 (0.0017) |
| 200 | nested_cv | -0.0243 (0.0017) | -0.0112 (0.0004) | -0.0131 (0.0015) |
| 200 | holdout | -0.0161 (0.0022) | -0.0195 (0.0008) | +0.0034 (0.0021) |

### LR and XGBoost, by rule

| boundary | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| additive | naive_cv | -0.0043 (0.0013) | -0.0066 (0.0002) | +0.0023 (0.0013) |
| additive | nested_cv | -0.0223 (0.0014) | -0.0076 (0.0004) | -0.0148 (0.0013) |
| additive | holdout | -0.0148 (0.0020) | -0.0135 (0.0007) | -0.0013 (0.0019) |
| interaction | naive_cv | -0.0025 (0.0013) | -0.0064 (0.0002) | +0.0039 (0.0013) |
| interaction | nested_cv | -0.0210 (0.0014) | -0.0075 (0.0003) | -0.0135 (0.0013) |
| interaction | holdout | -0.0128 (0.0020) | -0.0136 (0.0006) | +0.0008 (0.0018) |
| rules | naive_cv | -0.0035 (0.0012) | -0.0057 (0.0001) | +0.0022 (0.0012) |
| rules | nested_cv | -0.0197 (0.0013) | -0.0069 (0.0003) | -0.0128 (0.0012) |
| rules | holdout | -0.0112 (0.0018) | -0.0128 (0.0006) | +0.0016 (0.0016) |

### TabPFN, by sample size

| n | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| 200 | naive_cv | +0.0055 (0.0063) | -0.0081 (0.0008) | +0.0137 (0.0061) |
| 200 | nested_cv | +0.0055 (0.0063) | -0.0081 (0.0008) | +0.0137 (0.0061) |
| 200 | holdout | +0.0088 (0.0085) | -0.0101 (0.0022) | +0.0189 (0.0086) |
| 500 | naive_cv | -0.0194 (0.0028) | -0.0040 (0.0003) | -0.0153 (0.0027) |
| 500 | nested_cv | -0.0194 (0.0028) | -0.0040 (0.0003) | -0.0153 (0.0027) |
| 500 | holdout | -0.0028 (0.0049) | -0.0083 (0.0011) | +0.0054 (0.0049) |
| 1000 | naive_cv | -0.0054 (0.0018) | -0.0025 (0.0002) | -0.0029 (0.0018) |
| 1000 | nested_cv | -0.0054 (0.0018) | -0.0025 (0.0002) | -0.0029 (0.0018) |
| 1000 | holdout | -0.0090 (0.0026) | -0.0031 (0.0006) | -0.0059 (0.0025) |

### TabPFN, by positive rate

| rate | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| 0.05 | naive_cv | -0.0129 (0.0061) | -0.0090 (0.0008) | -0.0040 (0.0060) |
| 0.05 | nested_cv | -0.0129 (0.0061) | -0.0090 (0.0008) | -0.0040 (0.0060) |
| 0.05 | holdout | +0.0059 (0.0084) | -0.0121 (0.0024) | +0.0180 (0.0085) |
| 0.25 | naive_cv | -0.0025 (0.0030) | -0.0030 (0.0002) | +0.0005 (0.0030) |
| 0.25 | nested_cv | -0.0025 (0.0030) | -0.0030 (0.0002) | +0.0005 (0.0030) |
| 0.25 | holdout | -0.0075 (0.0044) | -0.0049 (0.0006) | -0.0026 (0.0043) |
| 0.5 | naive_cv | -0.0039 (0.0026) | -0.0027 (0.0002) | -0.0012 (0.0025) |
| 0.5 | nested_cv | -0.0039 (0.0026) | -0.0027 (0.0002) | -0.0012 (0.0025) |
| 0.5 | holdout | -0.0015 (0.0038) | -0.0045 (0.0005) | +0.0030 (0.0038) |

### TabPFN, by noise columns

| n_noise | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| 0 | naive_cv | -0.0064 (0.0044) | -0.0040 (0.0004) | -0.0024 (0.0044) |
| 0 | nested_cv | -0.0064 (0.0044) | -0.0040 (0.0004) | -0.0024 (0.0044) |
| 0 | holdout | -0.0030 (0.0067) | -0.0060 (0.0015) | +0.0030 (0.0068) |
| 10 | naive_cv | -0.0072 (0.0052) | -0.0039 (0.0004) | -0.0032 (0.0051) |
| 10 | nested_cv | -0.0072 (0.0052) | -0.0039 (0.0004) | -0.0032 (0.0051) |
| 10 | holdout | -0.0015 (0.0066) | -0.0054 (0.0013) | +0.0038 (0.0069) |
| 50 | naive_cv | -0.0062 (0.0051) | -0.0046 (0.0006) | -0.0016 (0.0049) |
| 50 | nested_cv | -0.0062 (0.0051) | -0.0046 (0.0006) | -0.0016 (0.0049) |
| 50 | holdout | -0.0045 (0.0071) | -0.0081 (0.0019) | +0.0035 (0.0071) |
| 200 | naive_cv | -0.0059 (0.0047) | -0.0070 (0.0010) | +0.0010 (0.0048) |
| 200 | nested_cv | -0.0059 (0.0047) | -0.0070 (0.0010) | +0.0010 (0.0048) |
| 200 | holdout | +0.0050 (0.0067) | -0.0092 (0.0021) | +0.0142 (0.0067) |

### TabPFN, by rule

| boundary | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| additive | naive_cv | -0.0092 (0.0046) | -0.0050 (0.0006) | -0.0042 (0.0043) |
| additive | nested_cv | -0.0092 (0.0046) | -0.0050 (0.0006) | -0.0042 (0.0043) |
| additive | holdout | -0.0080 (0.0057) | -0.0077 (0.0016) | -0.0003 (0.0056) |
| interaction | naive_cv | -0.0001 (0.0041) | -0.0052 (0.0006) | +0.0050 (0.0040) |
| interaction | nested_cv | -0.0001 (0.0041) | -0.0052 (0.0006) | +0.0050 (0.0040) |
| interaction | holdout | +0.0059 (0.0064) | -0.0064 (0.0012) | +0.0123 (0.0061) |
| rules | naive_cv | -0.0099 (0.0039) | -0.0045 (0.0006) | -0.0054 (0.0040) |
| rules | nested_cv | -0.0099 (0.0039) | -0.0045 (0.0006) | -0.0054 (0.0040) |
| rules | holdout | -0.0010 (0.0055) | -0.0074 (0.0017) | +0.0064 (0.0062) |


## PR-AUC

| model | estimator | total gap | training-size effect | estimator error |
|---|---|---|---|---|
| LR | naive_cv | +0.0064 (0.0013) | -0.0046 (0.0001) | +0.0110 (0.0012) |
| LR | nested_cv | -0.0103 (0.0011) | -0.0049 (0.0002) | -0.0054 (0.0010) |
| LR | holdout | +0.0234 (0.0018) | -0.0085 (0.0003) | +0.0319 (0.0018) |
| TabPFN | naive_cv | +0.0100 (0.0032) | -0.0039 (0.0002) | +0.0139 (0.0032) |
| TabPFN | nested_cv | +0.0100 (0.0032) | -0.0039 (0.0002) | +0.0139 (0.0032) |
| TabPFN | holdout | +0.0367 (0.0054) | -0.0059 (0.0005) | +0.0426 (0.0054) |
| XGB | naive_cv | +0.0103 (0.0012) | -0.0060 (0.0001) | +0.0162 (0.0012) |
| XGB | nested_cv | +0.0003 (0.0012) | -0.0072 (0.0002) | +0.0075 (0.0011) |
| XGB | holdout | +0.0226 (0.0020) | -0.0119 (0.0004) | +0.0345 (0.0020) |

## Observed values against the main results (ROC-AUC, same replications)

| model | replications | estimator | mean difference | max abs difference |
|---|---|---|---|---|
| LR | 2160 | true | +0.0000 | 0.0000 |
| LR | 2160 | naive_cv | -0.0000 | 0.0000 |
| LR | 2160 | nested_cv | -0.0000 | 0.0000 |
| LR | 2160 | holdout | +0.0000 | 0.0000 |
| TabPFN | 324 | true | +0.0000 | 0.0000 |
| TabPFN | 324 | naive_cv | +0.0000 | 0.0000 |
| TabPFN | 324 | nested_cv | +0.0000 | 0.0000 |
| TabPFN | 324 | holdout | +0.0000 | 0.0000 |
| XGB | 2160 | true | +0.0000 | 0.1090 |
| XGB | 2160 | naive_cv | +0.0001 | 0.1263 |
| XGB | 2160 | nested_cv | -0.0002 | 0.1037 |
| XGB | 2160 | holdout | +0.0003 | 0.2008 |
