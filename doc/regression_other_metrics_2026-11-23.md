# Regression of the PR-AUC, Brier and log-loss gaps (2026-11-23)

Same model as the AUC regression (`results_review_2026-11-22.md`, section 7): OLS of the gap on log(n/500), noise columns/100, log(rate/0.25), model (reference LR) and rule (reference additive), standard errors clustered by seed, design `current` (8,640 replications per model, the n = 200, 5% cell with 10 positives). Gap = observed minus true. Reproduce with `uv run manage.py analyze current` (section 8). The AUC coefficients are unchanged by this addition (checked against `results_review_2026-11-22.md`). **Sign:** a positive PR-AUC gap is optimistic; for Brier score and log loss (lower is better) a positive gap is pessimistic.

## Reading

1. **PR-AUC is the only metric with a sizeable optimistic term.** The hold-out intercept is +0.017 (naive CV +0.002, nested CV -0.015), against -0.009 for the hold-out AUC. The optimism of the hold-out falls with n (-0.020 per log unit of n, so about 0.014 less for n = 1000 than for n = 500) and rises as the positive rate falls (-0.027 per log unit of the rate, about +0.043 more at 5% than at 25%). For naive and nested CV the rate effect is about -0.010 per log unit (+0.016 at 5%), also in the optimistic direction, whereas for AUC the rate effect has the opposite sign (+0.003 to +0.011): a low rate makes PR-AUC more optimistic and AUC more pessimistic.
2. **Noise columns** lower the hold-out PR-AUC optimism (-0.005 per 100 columns, the same size as for AUC) and have no clear effect for CV.
3. **Models:** TabPFN has a lower naive-CV PR-AUC gap than LR (-0.011) and a higher nested-CV and hold-out gap (+0.005, +0.003); XGBoost has a higher naive and nested-CV gap (+0.004, +0.009). The same ordering of models as for AUC appears in the naive and nested columns, since naive minus nested is the tuning effect.
4. **Brier score and log loss are pessimistic on average for all estimators**, as AUC is (positive gap = worse than the truth): intercepts +0.001 (naive CV), +0.003 (nested) and +0.006 (hold-out) for Brier, +0.001, +0.008 and +0.017 for log loss. The hold-out is the most pessimistic, the opposite of its order for AUC, probably because it trains on 70% of the sample and tuned probabilities are less well calibrated on small training sets; we have not tested this. Only naive CV shows an effect of n (the gap grows with n: +0.001 for Brier and +0.006 for log loss per log unit); the effects of noise are within two standard errors; a higher positive rate raises the pessimism (+0.0005 to +0.005 per log unit).
5. **TabPFN** has the best-calibrated probabilities relative to LR in the nested-CV and hold-out columns (Brier -0.001 and -0.002, log loss -0.003 and -0.007) but a higher naive-CV log-loss gap (+0.004), consistent with its lack of tuning on the scoring folds.
6. **Rule:** the interaction rule lowers the Brier and log-loss gaps (-0.001 to -0.005) for all estimators; the third rule is indistinguishable from the additive one. Nothing in these regressions contradicts the AUC findings; the new information is that the optimism is specific to PR-AUC under imbalance.


### PR-AUC

| term | naive_cv | nested_cv | holdout |
|---|---|---|---|
| Intercept | +0.0021 (0.0021) | -0.0145 (0.0020) | +0.0172 (0.0030) |
| log(n/500) | -0.0075 (0.0024) | -0.0003 (0.0024) | -0.0196 (0.0032) |
| noise/100 | -0.0009 (0.0006) | +0.0001 (0.0006) | -0.0048 (0.0010) |
| log(rate/0.25) | -0.0103 (0.0013) | -0.0099 (0.0013) | -0.0267 (0.0018) |
| XGB (vs LR) | +0.0038 (0.0010) | +0.0088 (0.0008) | -0.0029 (0.0014) |
| TabPFN (vs LR) | -0.0109 (0.0008) | +0.0052 (0.0008) | +0.0031 (0.0011) |
| rule: interaction (vs additive) | +0.0013 (0.0012) | +0.0018 (0.0011) | +0.0030 (0.0023) |
| rule: rules (vs additive) | +0.0010 (0.0018) | +0.0023 (0.0017) | +0.0045 (0.0029) |

### Brier score

| term | naive_cv | nested_cv | holdout |
|---|---|---|---|
| Intercept | +0.0011 (0.0004) | +0.0031 (0.0004) | +0.0056 (0.0005) |
| log(n/500) | +0.0014 (0.0005) | +0.0003 (0.0005) | -0.0003 (0.0006) |
| noise/100 | +0.0003 (0.0001) | +0.0001 (0.0001) | +0.0001 (0.0001) |
| log(rate/0.25) | +0.0005 (0.0002) | +0.0012 (0.0002) | +0.0024 (0.0003) |
| XGB (vs LR) | -0.0002 (0.0002) | +0.0003 (0.0002) | +0.0002 (0.0004) |
| TabPFN (vs LR) | +0.0004 (0.0002) | -0.0013 (0.0002) | -0.0020 (0.0003) |
| rule: interaction (vs additive) | -0.0011 (0.0002) | -0.0012 (0.0002) | -0.0018 (0.0004) |
| rule: rules (vs additive) | +0.0000 (0.0003) | -0.0000 (0.0003) | -0.0005 (0.0005) |

### Log loss

| term | naive_cv | nested_cv | holdout |
|---|---|---|---|
| Intercept | +0.0008 (0.0010) | +0.0084 (0.0011) | +0.0165 (0.0019) |
| log(n/500) | +0.0059 (0.0014) | -0.0001 (0.0015) | -0.0020 (0.0019) |
| noise/100 | +0.0005 (0.0003) | +0.0000 (0.0004) | +0.0004 (0.0007) |
| log(rate/0.25) | +0.0016 (0.0006) | +0.0019 (0.0007) | +0.0046 (0.0009) |
| XGB (vs LR) | -0.0008 (0.0007) | +0.0024 (0.0009) | +0.0016 (0.0016) |
| TabPFN (vs LR) | +0.0042 (0.0006) | -0.0034 (0.0007) | -0.0068 (0.0014) |
| rule: interaction (vs additive) | -0.0027 (0.0006) | -0.0030 (0.0009) | -0.0046 (0.0017) |
| rule: rules (vs additive) | +0.0004 (0.0008) | +0.0007 (0.0009) | -0.0010 (0.0018) |

