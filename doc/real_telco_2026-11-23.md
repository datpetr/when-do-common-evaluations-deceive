# Real-data check: Telco churn (RQ5)

**Headline.** Secondary check, 7,043 customers (pool 4,930, reference set 2,113 rows, SE of the reference AUC about 0.011). (1) Selection optimism is positive for both tuned models at every n and shrinks with n, as in the simulation (LR +0.027 at n = 200, XGB +0.015). (2) The signs of the mean gaps match the simulation: all negative, and nested CV is the most pessimistic for LR and XGB (-0.017, -0.012); TabPFN is pessimistic by about -0.009. The naive CV gap is near zero for LR here, and the hold-out gap is the noisiest. (3) Spread at n = 200: SD of the AUC gap 0.04 for CV and 0.07 for hold-out, smaller than in the simulation; the best-of-three choice is wrong in 51-71% of replications at n = 200. One dataset, noisy reference: a check of direction only.

**Overlap between seeds.** Within a seed the three samples share no row. The pool is small (4,930 rows) and one seed uses 1,700 of them (34%), so two seeds share about 590 rows in expectation (two n = 200 samples about 8). The 80 seeds are far from independent here; the SEs are too small, more so than for the credit data.

One real dataset, one reference split (seed 0, 30% of the rows, stratified), one reference score per final model. Training samples of n = 200 / 500 / 1000 are drawn at random from the other 70% (natural positive count; the three samples of a seed are disjoint). Gap = observed estimate minus the reference score of the final model (trained on all n rows). **The reference score is itself noisy** (section 8), and the same noise is shared by all replications of a model and n, so it shifts a mean gap but adds little to the spread across seeds. Mean (SE).

Replications per model: {'LR': 240, 'TabPFN': 240, 'XGB': 240}.

## 1. AUC gap by model

| model | naive_cv | nested_cv | holdout |
|---|---|---|---|
| LR | -0.0007 (0.0015) | -0.0170 (0.0018) | -0.0002 (0.0029) |
| TabPFN | -0.0091 (0.0017) | -0.0091 (0.0017) | -0.0049 (0.0031) |
| XGB | -0.0046 (0.0018) | -0.0117 (0.0019) | -0.0068 (0.0031) |

## 2. AUC gap by model and n

| model | n | naive_cv | nested_cv | holdout |
|---|---|---|---|---|
| LR | 200 | -0.0033 (0.0038) | -0.0304 (0.0041) | +0.0025 (0.0073) |
| LR | 500 | +0.0021 (0.0021) | -0.0131 (0.0025) | +0.0010 (0.0040) |
| LR | 1000 | -0.0010 (0.0015) | -0.0075 (0.0018) | -0.0040 (0.0031) |
| TabPFN | 200 | -0.0155 (0.0042) | -0.0155 (0.0042) | -0.0064 (0.0078) |
| TabPFN | 500 | -0.0054 (0.0023) | -0.0054 (0.0023) | -0.0013 (0.0039) |
| TabPFN | 1000 | -0.0063 (0.0015) | -0.0063 (0.0015) | -0.0069 (0.0028) |
| XGB | 200 | -0.0075 (0.0044) | -0.0226 (0.0048) | -0.0104 (0.0080) |
| XGB | 500 | -0.0028 (0.0024) | -0.0073 (0.0024) | -0.0044 (0.0041) |
| XGB | 1000 | -0.0034 (0.0018) | -0.0050 (0.0018) | -0.0055 (0.0028) |

## 3. PR-AUC gap by n (all models) and by model

| n | naive_cv | nested_cv | holdout |
|---|---|---|---|
| 200 | -0.0127 (0.0049) | -0.0362 (0.0050) | +0.0237 (0.0080) |
| 500 | -0.0007 (0.0030) | -0.0129 (0.0031) | +0.0153 (0.0045) |
| 1000 | -0.0060 (0.0019) | -0.0122 (0.0020) | +0.0035 (0.0032) |

| model | n | naive_cv | nested_cv | holdout |
|---|---|---|---|---|
| LR | 200 | -0.0018 (0.0077) | -0.0527 (0.0078) | +0.0337 (0.0137) |
| LR | 500 | +0.0075 (0.0048) | -0.0221 (0.0051) | +0.0191 (0.0075) |
| LR | 1000 | +0.0000 (0.0033) | -0.0151 (0.0038) | +0.0066 (0.0056) |
| TabPFN | 200 | -0.0285 (0.0090) | -0.0285 (0.0090) | +0.0188 (0.0144) |
| TabPFN | 500 | -0.0100 (0.0051) | -0.0100 (0.0051) | +0.0127 (0.0076) |
| TabPFN | 1000 | -0.0118 (0.0031) | -0.0118 (0.0031) | +0.0013 (0.0054) |
| XGB | 200 | -0.0079 (0.0087) | -0.0274 (0.0090) | +0.0187 (0.0135) |
| XGB | 500 | +0.0004 (0.0057) | -0.0067 (0.0057) | +0.0142 (0.0083) |
| XGB | 1000 | -0.0060 (0.0035) | -0.0097 (0.0035) | +0.0027 (0.0057) |

## 4. Spread of the AUC gap (all models pooled)

### n = 200

| estimator | SD of the AUC gap | % off by > 0.05 |
|---|---|---|
| naive_cv | 0.0376 | 20.8 |
| nested_cv | 0.0396 | 30.4 |
| holdout | 0.0688 | 45.8 |

### n = 1000

| estimator | SD of the AUC gap | % off by > 0.05 |
|---|---|---|
| naive_cv | 0.0145 | 0.0 |
| nested_cv | 0.0152 | 0.0 |
| holdout | 0.0261 | 6.7 |

## 5. Best of the three models is not the reference-best (%, by AUC)

| n | naive_cv | nested_cv | holdout |
|---|---|---|---|
| 200 | 71.2 | 51.2 | 69.4 |
| 500 | 65.0 | 23.8 | 46.9 |
| 1000 | 58.8 | 27.5 | 53.8 |

| sample size | naive_cv | nested_cv | holdout |
|---|---|---|---|
| all | 65.0 | 34.2 | 56.7 |

## 6. Selection optimism (naive minus nested AUC) for the tuned models

| model | n | naive minus nested AUC |
|---|---|---|
| LR | 200 | +0.0271 (0.0021) |
| LR | 500 | +0.0152 (0.0013) |
| LR | 1000 | +0.0065 (0.0007) |
| XGB | 200 | +0.0151 (0.0020) |
| XGB | 500 | +0.0045 (0.0007) |
| XGB | 1000 | +0.0016 (0.0003) |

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

The reference set has 2,113 rows (561 positives, 1,552 negatives). The reference score is itself an estimate: bootstrap SE of the AUC of one LR fitted on n = 1000 (seed 0): 0.0088.

| model | n | mean reference AUC | SE of the reference AUC (Hanley-McNeil) |
|---|---|---|---|
| LR | 200 | 0.8266 | 0.0114 |
| LR | 500 | 0.8345 | 0.0112 |
| LR | 1000 | 0.8414 | 0.0110 |
| TabPFN | 200 | 0.8298 | 0.0113 |
| TabPFN | 500 | 0.8405 | 0.0110 |
| TabPFN | 1000 | 0.8474 | 0.0108 |
| XGB | 200 | 0.8122 | 0.0117 |
| XGB | 500 | 0.8302 | 0.0113 |
| XGB | 1000 | 0.8390 | 0.0110 |

