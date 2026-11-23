# Real-data check on Taiwan credit default (RQ5), 2026-11-23

**One dataset, one reference split, a noisy reference score.** Everything below comes from a single real dataset (UCI/OpenML 42477, 30,000 clients, default rate 22.1%) and a single reference test set, so it is a check of the simulation, not a second full study.

## Design
- Code: `src/2_simulation/real.py` (reuses `run.evaluate`, the estimator and metric code of the simulation; `run.py` was refactored only to expose it, and the simulation output is unchanged: 432 rows in two cells identical to before, max difference 0.0). Report: `uv run manage.py real` (`scripts/real.py`).
- Data: `data/credit/encoded.csv`, 26 features, target `default`. The reference set is 9,000 rows (30%, stratified, `random_state = 0`), fixed. (The task text said 6,000; 30% of 30,000 is 9,000.)
- Replications: training samples of n = 200, 500, 1000 drawn at random without replacement from the other 21,000 rows, natural positive count (48 / 115 / 212 positives in seed 0; the min_pos = 10 floor never binds), seeds 0-79, 240 replications per model, none skipped.
- Models and estimators exactly as in the simulation: LR (tuned over C, with the credit preprocessing: cube root on BILL_AMT, Yeo-Johnson on LIMIT_BAL and PAY_AMT, z-scores for the rest; `features.credit_preprocessor(encoded=True)`, new option that applies the same transformations to the dummy-coded frame, identical features to 2e-12), XGBoost (tuned, raw encoded columns), TabPFN (default); naive CV, nested CV, hold-out (30%).
- Reference score: the final model (trained on all n rows) scored on the reference set. Gap = observed minus reference.
- Files: `data/results/real_credit_{lrxgb,tabpfn}.csv` (MacBook Pro M5; about 20 s per LR+XGBoost replication, 27 s per TabPFN replication; 0.2 h and 0.9 h).

## Short comparison with the simulation
Same sign, same ordering, same size? Compared only where the reference noise cancels or is small against the effect; the mean gap itself carries the shared reference error (SE about 0.007 per model and n, section 8).

- **Selection optimism (naive minus nested AUC) for LR and XGBoost: same sign, same ordering, smaller.** It is positive in every cell, shrinks with n (LR +0.025 / +0.011 / +0.007 against +0.033 / +0.014 / +0.008 in the simulation; XGBoost +0.022 / +0.010 / +0.004 against +0.028 / +0.016 / +0.008). This difference does not depend on the reference score, because both estimators share it.
- **Spread of a single estimate: same size and ordering.** At n = 200 the AUC gap has SD 0.052 / 0.055 / 0.089 (naive / nested / hold-out) against 0.072 / 0.074 / 0.102, and 34 / 39 / 59% of estimates are off by more than 0.05 (simulation 36 / 40 / 56%). The hold-out is the most scattered, nested CV slightly above naive CV; at n = 1000 the shares drop to 2 / 3 / 20%.
- **Wrong best model: nested CV is wrong least often, as in the simulation, but all rates are higher at n = 200.** Naive / nested / hold-out: 68 / 43 / 59% (simulation 47 / 30 / 43%), overall 40 / 26 / 41%. The three models are closer together in the credit data, so every estimator mistakes the order more often. As in the simulation, naive CV and the hold-out are about equally bad.
- **PR-AUC of the hold-out is optimistic at small n, and not at larger n: same pattern.** +0.030 at n = 200, +0.005 at n = 500, -0.001 at n = 1000 (all models).
- **Sign of the mean AUC gap: not the same for naive CV.** In the simulation every estimator is pessimistic on average. On the credit data nested CV (-0.005 to -0.006 per model) and the hold-out (-0.002 to -0.011) are, but naive CV of the tuned models is optimistic (LR +0.009, XGBoost +0.006; TabPFN -0.006). The reference error (SE about 0.007, shared by all replications) is as large as these gaps, so the data do not settle the sign of the mean; the order naive > hold-out/nested within a model is robust. TabPFN's gaps at n = 1000 are +0.002 (naive and nested CV) and -0.005 (hold-out), against -0.007 and -0.005 in the simulation.

## Caveats
One dataset and one reference split: the reference score of every final model carries a common error with SE about 0.007 AUC (Hanley-McNeil for 9,000 rows with 1,991 positives; bootstrap 0.0067 for one fitted LR), which shifts mean gaps but not differences between estimators or the spread across seeds. The seeds share the same 21,000-row pool, so samples overlap (n = 1000 is about 5% of the pool, the overlap is small but not zero). Telco as a secondary check was not run.

## Output of `uv run manage.py real`

One real dataset, one reference split (seed 0, 30% = 9,000 rows, stratified), one reference score per final model. Training samples of n = 200 / 500 / 1000 are drawn at random from the other 70% (natural positive count, about 22%). Gap = observed estimate minus the reference score of the final model (trained on all n rows). **The reference score is itself noisy** (section 8), and the same noise is shared by all replications of a model and n, so it shifts a mean gap but adds little to the spread across seeds. Mean (SE).

Replications per model: {'LR': 240, 'TabPFN': 240, 'XGB': 240}.

## 1. AUC gap by model

| model | naive_cv | nested_cv | holdout |
|---|---|---|---|
| LR | +0.0094 (0.0023) | -0.0048 (0.0026) | -0.0018 (0.0044) |
| TabPFN | -0.0055 (0.0026) | -0.0055 (0.0026) | -0.0066 (0.0040) |
| XGB | +0.0063 (0.0025) | -0.0056 (0.0028) | -0.0109 (0.0040) |

## 2. AUC gap by model and n

| model | n | naive_cv | nested_cv | holdout |
|---|---|---|---|---|
| LR | 200 | +0.0048 (0.0053) | -0.0199 (0.0058) | -0.0048 (0.0106) |
| LR | 500 | +0.0122 (0.0036) | +0.0009 (0.0040) | +0.0016 (0.0062) |
| LR | 1000 | +0.0112 (0.0026) | +0.0046 (0.0028) | -0.0021 (0.0047) |
| TabPFN | 200 | -0.0152 (0.0062) | -0.0152 (0.0062) | -0.0079 (0.0097) |
| TabPFN | 500 | -0.0033 (0.0039) | -0.0033 (0.0039) | -0.0068 (0.0055) |
| TabPFN | 1000 | +0.0021 (0.0024) | +0.0021 (0.0024) | -0.0051 (0.0043) |
| XGB | 200 | +0.0086 (0.0055) | -0.0134 (0.0065) | -0.0148 (0.0096) |
| XGB | 500 | +0.0027 (0.0043) | -0.0072 (0.0042) | -0.0165 (0.0060) |
| XGB | 1000 | +0.0075 (0.0025) | +0.0037 (0.0027) | -0.0015 (0.0039) |

## 3. PR-AUC gap by n (all models) and by model

| n | naive_cv | nested_cv | holdout |
|---|---|---|---|
| 200 | +0.0047 (0.0055) | -0.0164 (0.0056) | +0.0302 (0.0074) |
| 500 | +0.0031 (0.0039) | -0.0081 (0.0039) | +0.0053 (0.0053) |
| 1000 | +0.0020 (0.0027) | -0.0033 (0.0027) | -0.0011 (0.0043) |

| model | n | naive_cv | nested_cv | holdout |
|---|---|---|---|---|
| LR | 200 | +0.0155 (0.0087) | -0.0291 (0.0092) | +0.0396 (0.0133) |
| LR | 500 | +0.0177 (0.0062) | -0.0021 (0.0063) | +0.0226 (0.0089) |
| LR | 1000 | +0.0105 (0.0046) | -0.0004 (0.0048) | +0.0024 (0.0077) |
| TabPFN | 200 | -0.0166 (0.0101) | -0.0166 (0.0101) | +0.0298 (0.0131) |
| TabPFN | 500 | -0.0114 (0.0067) | -0.0114 (0.0067) | +0.0010 (0.0090) |
| TabPFN | 1000 | -0.0074 (0.0048) | -0.0074 (0.0048) | -0.0044 (0.0077) |
| XGB | 200 | +0.0151 (0.0091) | -0.0033 (0.0095) | +0.0210 (0.0123) |
| XGB | 500 | +0.0029 (0.0072) | -0.0109 (0.0071) | -0.0076 (0.0095) |
| XGB | 1000 | +0.0030 (0.0045) | -0.0022 (0.0045) | -0.0014 (0.0073) |

## 4. Spread of the AUC gap (all models pooled)

### n = 200

| estimator | SD of the AUC gap | % off by > 0.05 |
|---|---|---|
| naive_cv | 0.0516 | 33.8 |
| nested_cv | 0.0549 | 39.2 |
| holdout | 0.0888 | 58.8 |

### n = 1000

| estimator | SD of the AUC gap | % off by > 0.05 |
|---|---|---|
| naive_cv | 0.0227 | 1.7 |
| nested_cv | 0.0234 | 2.5 |
| holdout | 0.0385 | 19.6 |

## 5. Best of the three models is not the reference-best (%, by AUC)

| n | naive_cv | nested_cv | holdout |
|---|---|---|---|
| 200 | 67.5 | 42.5 | 59.4 |
| 500 | 32.5 | 17.5 | 33.8 |
| 1000 | 21.2 | 17.5 | 30.0 |

| sample size | naive_cv | nested_cv | holdout |
|---|---|---|---|
| all | 40.4 | 25.8 | 41.0 |

## 6. Selection optimism (naive minus nested AUC) for the tuned models

| model | n | naive minus nested AUC |
|---|---|---|
| LR | 200 | +0.0247 (0.0022) |
| LR | 500 | +0.0113 (0.0012) |
| LR | 1000 | +0.0066 (0.0008) |
| XGB | 200 | +0.0220 (0.0021) |
| XGB | 500 | +0.0100 (0.0012) |
| XGB | 1000 | +0.0038 (0.0006) |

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

The reference set has 9,000 rows (1,991 positives, 7,009 negatives). The reference score is itself an estimate: bootstrap SE of the AUC of one LR fitted on n = 1000 (seed 0): 0.0067.

| model | n | mean reference AUC | SE of the reference AUC (Hanley-McNeil) |
|---|---|---|---|
| LR | 200 | 0.7127 | 0.0070 |
| LR | 500 | 0.7232 | 0.0070 |
| LR | 1000 | 0.7312 | 0.0069 |
| TabPFN | 200 | 0.7328 | 0.0069 |
| TabPFN | 500 | 0.7554 | 0.0067 |
| TabPFN | 1000 | 0.7658 | 0.0066 |
| XGB | 200 | 0.7057 | 0.0071 |
| XGB | 500 | 0.7362 | 0.0069 |
| XGB | 1000 | 0.7507 | 0.0068 |

