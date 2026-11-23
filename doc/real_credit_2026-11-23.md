# Real-data check: Taiwan credit default (RQ5)

**Headline.** (1) Selection optimism (naive minus nested AUC) is positive for LR and XGB at every n and shrinks with n, as in the simulation (credit: +0.019/+0.024 at n = 200, +0.004/+0.006 at n = 1000). (2) Nested CV is the closest to the reference on average for the tuned models; the naive CV gap is positive for LR (+0.011) while TabPFN is slightly pessimistic (-0.007). The mean-gap signs differ from the simulation, where all gaps are negative; the reference score is noisy (SE about 0.007), so a mean gap of this size is not interpretable on its own. (3) The estimators' spread is large at n = 200 (SD of the AUC gap 0.06 for CV, 0.09 for hold-out) and the best-of-three model choice is wrong in 60-81% of replications at n = 200, 13-29% at n = 1000. One dataset, one reference split: this is a check of direction, not a replication of the simulation numbers.

**Overlap between seeds.** Within a seed the three samples share no row. Across seeds the samples overlap: the pool has 21,000 rows and one seed uses 1,700 of them (8%), so two seeds share about 138 rows in expectation (two n = 200 samples about 2). The 80 seeds are therefore not independent draws from a population; the SEs are slightly too small.

One real dataset, one reference split (seed 0, 30% of the rows, stratified), one reference score per final model. Training samples of n = 200 / 500 / 1000 are drawn at random from the other 70% (natural positive count; the three samples of a seed are disjoint). Gap = observed estimate minus the reference score of the final model (trained on all n rows). **The reference score is itself noisy** (section 8), and the same noise is shared by all replications of a model and n, so it shifts a mean gap but adds little to the spread across seeds. Mean (SE).

Replications per model: {'LR': 240, 'TabPFN': 240, 'XGB': 240}.

## 1. AUC gap by model

| model | naive_cv | nested_cv | holdout |
|---|---|---|---|
| LR | +0.0113 (0.0024) | -0.0009 (0.0027) | +0.0069 (0.0040) |
| TabPFN | -0.0073 (0.0028) | -0.0073 (0.0028) | -0.0054 (0.0040) |
| XGB | +0.0084 (0.0027) | -0.0040 (0.0028) | -0.0044 (0.0040) |

## 2. AUC gap by model and n

| model | n | naive_cv | nested_cv | holdout |
|---|---|---|---|---|
| LR | 200 | +0.0120 (0.0060) | -0.0068 (0.0065) | +0.0008 (0.0097) |
| LR | 500 | +0.0129 (0.0035) | -0.0010 (0.0040) | +0.0115 (0.0060) |
| LR | 1000 | +0.0092 (0.0022) | +0.0052 (0.0022) | +0.0084 (0.0038) |
| TabPFN | 200 | -0.0221 (0.0066) | -0.0221 (0.0066) | -0.0261 (0.0099) |
| TabPFN | 500 | -0.0026 (0.0040) | -0.0026 (0.0040) | +0.0038 (0.0052) |
| TabPFN | 1000 | +0.0027 (0.0023) | +0.0027 (0.0023) | +0.0061 (0.0037) |
| XGB | 200 | +0.0164 (0.0065) | -0.0073 (0.0067) | -0.0086 (0.0096) |
| XGB | 500 | +0.0041 (0.0042) | -0.0039 (0.0044) | -0.0070 (0.0059) |
| XGB | 1000 | +0.0048 (0.0023) | -0.0008 (0.0024) | +0.0024 (0.0041) |

## 3. PR-AUC gap by n (all models) and by model

| n | naive_cv | nested_cv | holdout |
|---|---|---|---|
| 200 | +0.0065 (0.0061) | -0.0099 (0.0059) | +0.0384 (0.0079) |
| 500 | +0.0057 (0.0038) | -0.0045 (0.0039) | +0.0231 (0.0050) |
| 1000 | -0.0019 (0.0022) | -0.0060 (0.0022) | +0.0105 (0.0034) |

| model | n | naive_cv | nested_cv | holdout |
|---|---|---|---|---|
| LR | 200 | +0.0235 (0.0100) | -0.0091 (0.0097) | +0.0574 (0.0134) |
| LR | 500 | +0.0207 (0.0062) | -0.0036 (0.0066) | +0.0393 (0.0088) |
| LR | 1000 | +0.0053 (0.0034) | -0.0007 (0.0034) | +0.0147 (0.0056) |
| TabPFN | 200 | -0.0245 (0.0106) | -0.0245 (0.0106) | +0.0197 (0.0140) |
| TabPFN | 500 | -0.0062 (0.0068) | -0.0062 (0.0068) | +0.0224 (0.0085) |
| TabPFN | 1000 | -0.0079 (0.0040) | -0.0079 (0.0040) | +0.0127 (0.0059) |
| XGB | 200 | +0.0205 (0.0101) | +0.0038 (0.0103) | +0.0380 (0.0134) |
| XGB | 500 | +0.0027 (0.0066) | -0.0038 (0.0070) | +0.0078 (0.0086) |
| XGB | 1000 | -0.0032 (0.0041) | -0.0095 (0.0041) | +0.0042 (0.0060) |

## 4. Spread of the AUC gap (all models pooled)

### n = 200

| estimator | SD of the AUC gap | % off by > 0.05 |
|---|---|---|
| naive_cv | 0.0595 | 39.2 |
| nested_cv | 0.0594 | 39.2 |
| holdout | 0.0873 | 52.9 |

### n = 1000

| estimator | SD of the AUC gap | % off by > 0.05 |
|---|---|---|
| naive_cv | 0.0200 | 1.2 |
| nested_cv | 0.0204 | 0.8 |
| holdout | 0.0345 | 12.9 |

## 5. Best of the three models is not the reference-best (%, by AUC)

| n | naive_cv | nested_cv | holdout |
|---|---|---|---|
| 200 | 81.2 | 60.0 | 68.1 |
| 500 | 37.5 | 23.8 | 46.2 |
| 1000 | 18.8 | 12.5 | 28.8 |

| sample size | naive_cv | nested_cv | holdout |
|---|---|---|---|
| all | 45.8 | 32.1 | 47.7 |

## 6. Selection optimism (naive minus nested AUC) for the tuned models

| model | n | naive minus nested AUC |
|---|---|---|
| LR | 200 | +0.0188 (0.0028) |
| LR | 500 | +0.0139 (0.0015) |
| LR | 1000 | +0.0040 (0.0006) |
| XGB | 200 | +0.0238 (0.0022) |
| XGB | 500 | +0.0081 (0.0012) |
| XGB | 1000 | +0.0056 (0.0008) |

## 7. The simulation, for comparison (current design, all conditions; same statistics)

### AUC gap by model

| model | naive_cv | nested_cv | holdout |
|---|---|---|---|
| LR | -0.0079 (0.0005) | -0.0260 (0.0006) | -0.0128 (0.0008) |
| TabPFN | -0.0166 (0.0005) | -0.0166 (0.0005) | -0.0105 (0.0007) |
| XGB | -0.0033 (0.0005) | -0.0205 (0.0006) | -0.0164 (0.0008) |

### AUC gap by n (all models)

| n | naive_cv | nested_cv | holdout |
|---|---|---|---|
| 200 | -0.0092 (0.0008) | -0.0295 (0.0008) | -0.0166 (0.0011) |
| 500 | -0.0126 (0.0004) | -0.0225 (0.0004) | -0.0156 (0.0006) |
| 1000 | -0.0060 (0.0002) | -0.0112 (0.0003) | -0.0075 (0.0004) |

### Spread of the AUC gap, n = 200

| estimator | SD of the AUC gap | % off by > 0.05 |
|---|---|---|
| naive_cv | 0.0718 | 35.7 |
| nested_cv | 0.0739 | 40.2 |
| holdout | 0.1022 | 55.6 |

### Best of the three is not the true best (%)

| n | naive_cv | nested_cv | holdout |
|---|---|---|---|
| 200 | 47.3 | 30.3 | 43.0 |
| 500 | 33.5 | 21.0 | 33.3 |
| 1000 | 36.0 | 24.6 | 31.0 |

### Selection optimism (naive minus nested AUC)

| model | n | naive minus nested AUC |
|---|---|---|
| LR | 200 | +0.0330 (0.0008) |
| LR | 500 | +0.0139 (0.0004) |
| LR | 1000 | +0.0075 (0.0003) |
| XGB | 200 | +0.0279 (0.0006) |
| XGB | 500 | +0.0156 (0.0004) |
| XGB | 1000 | +0.0081 (0.0003) |

## 8. Noise of the reference score

The reference set has 9,000 rows (1,991 positives, 7,009 negatives). The reference score is itself an estimate: bootstrap SE of the AUC of one LR fitted on n = 1000 (seed 0): 0.0068.

| model | n | mean reference AUC | SE of the reference AUC (Hanley-McNeil) |
|---|---|---|---|
| LR | 200 | 0.7076 | 0.0071 |
| LR | 500 | 0.7232 | 0.0070 |
| LR | 1000 | 0.7315 | 0.0069 |
| TabPFN | 200 | 0.7370 | 0.0069 |
| TabPFN | 500 | 0.7545 | 0.0067 |
| TabPFN | 1000 | 0.7643 | 0.0066 |
| XGB | 200 | 0.7045 | 0.0071 |
| XGB | 500 | 0.7349 | 0.0069 |
| XGB | 1000 | 0.7503 | 0.0068 |

