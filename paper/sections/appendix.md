```{=latex}
\clearpage
\renewcommand{\thetable}{A\arabic{table}}
\setcounter{table}{0}
```

# Appendix: supplementary tables {-}

These tables give the detailed numbers behind the results in the main text. They are numbered A1 to A7.

| Term | Naive CV | Nested CV | Hold-out |
|-------------|-----------|-----------|-----------|
| Intercept | $-0.0061$ (0.0013) | $-0.0216$ (0.0014) | $-0.0087$ (0.0022) |
| TabPFN (vs LR) | $-0.0087$ (0.0006) | $+0.0094$ (0.0007) | $+0.0023$ (0.0008) |
| XGBoost (vs LR) | $+0.0046$ (0.0008) | $+0.0055$ (0.0008) | $-0.0036$ (0.0012) |
| Rule: interaction (vs additive) | $+0.0016$ (0.0011) | $+0.0013$ (0.0011) | $+0.0005$ (0.0019) |
| Rule: if-then (vs additive) | $+0.0004$ (0.0015) | $+0.0016$ (0.0015) | $+0.0018$ (0.0025) |
| $\log(n/500)$ | $+0.0017$ (0.0019) | $+0.0112$ (0.0019) | $+0.0054$ (0.0024) |
| Irrelevant columns / 100 | $-0.0019$ (0.0005) | $-0.0018$ (0.0005) | $-0.0048$ (0.0008) |
| $\log(\mathrm{rate}/0.25)$ | $+0.0034$ (0.0011) | $+0.0111$ (0.0011) | $+0.0044$ (0.0016) |

: Regression of the AUC gap on the factors (OLS, standard errors clustered by seed in parentheses). The intercept is the gap of LR under the additive rule at $n=500$, a 25% rate and no irrelevant columns; where the gap is negative, a positive coefficient means less pessimism. {#tbl:reg .here}

| Difference | LR | XGBoost | TabPFN |
|---|---|---|---|
| Naive CV $-$ nested CV | $+0.0181$ (0.0004) | $+0.0172$ (0.0003) | $0$ |
| Hold-out $-$ naive CV | $-0.0049$ (0.0011) | $-0.0131$ (0.0011) | $+0.0061$ (0.0012) |
| Hold-out $-$ nested CV | $+0.0133$ (0.0011) | $+0.0041$ (0.0011) | $+0.0061$ (0.0012) |

: Paired differences between the estimators in the AUC gap, per replication (mean, standard error clustered by seed in parentheses; 8640 replications per model). {#tbl:paired .tight .here}

| $n$, rate | LR naive | LR nested | LR hold-out | XGB naive | XGB nested | XGB hold-out | TabPFN CV | TabPFN hold-out |
|---|---|---|---|---|---|---|---|---|
| 200, 50% | $-0.006$ | $-0.025$ | $-0.018$ | $-0.007$ | $-0.021$ | $-0.026$ | $-0.011$ | $-0.012$ |
| 200, 25% | $-0.006$ | $-0.028$ | $-0.009$ | $-0.003$ | $-0.023$ | $-0.020$ | $-0.013$ | $-0.005$ |
| 200, 5% | $-0.004$ | $-0.063$ | $-0.018$ | $+0.014$ | $-0.035$ | $-0.014$ | $-0.046$ | $-0.029$ |
| 500, 50% | $-0.007$ | $-0.014$ | $-0.013$ | $-0.008$ | $-0.013$ | $-0.015$ | $-0.011$ | $-0.010$ |
| 500, 25% | $-0.008$ | $-0.017$ | $-0.007$ | $-0.008$ | $-0.016$ | $-0.010$ | $-0.012$ | $-0.005$ |
| 500, 5% | $-0.026$ | $-0.052$ | $-0.027$ | $-0.005$ | $-0.038$ | $-0.032$ | $-0.030$ | $-0.021$ |
| 1000, 50% | $-0.002$ | $-0.005$ | $-0.004$ | $-0.002$ | $-0.004$ | $-0.004$ | $-0.004$ | $-0.001$ |
| 1000, 25% | $-0.004$ | $-0.009$ | $-0.007$ | $-0.004$ | $-0.007$ | $-0.007$ | $-0.008$ | $-0.005$ |
| 1000, 5% | $-0.008$ | $-0.022$ | $-0.012$ | $-0.007$ | $-0.026$ | $-0.019$ | $-0.015$ | $-0.008$ |

: Mean AUC gap (observed minus true) by sample size and positive rate, for each model and estimator, averaged over the irrelevant columns and the three rules (960 replications per entry and model). For TabPFN, naive and nested CV coincide. {#tbl:bycond .wide}

| Rule | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| Additive | 40.9 | **26.2** | 38.4 |
| Interaction | 37.8 | **25.6** | 37.5 |
| If-then | 38.1 | **24.1** | 31.3 |

: Percentage of replications in which the observed best of the three models is not the true best, by rule (2880 replications per rule). Bold: lowest in the row. {#tbl:choice-rule .here}

| $n$ | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| 200 | $+0.0358$ | $+0.0225$ | $+0.0996$ |
| 500 | $+0.0109$ | $+0.0030$ | $+0.0490$ |
| 1000 | $+0.0062$ | $+0.0006$ | $+0.0315$ |

: Mean PR-AUC gap at a 5% positive rate (averaged over models). {#tbl:prauc .here}

| Finding | Main design | Alternative truth |
|----------------------|---------|---------|
| Range of the nine mean AUC gaps | $-0.003$ to $-0.026$ | $-0.002$ to $-0.026$ |
| Tuning effect, AUC (LR / XGBoost) | $+0.018$ / $+0.017$ | $+0.018$ / $+0.019$ |
| Nested CV: best of three wrong | 25.3% | 24.4% |
| Naive CV / hold-out: best of three wrong | 38.9% / 35.7% | 35.5% / 37.7% |
| Hold-out PR-AUC gap, range over models | $+0.023$ to $+0.029$ | $+0.019$ to $+0.024$ |
| True AUC of TabPFN | 0.828 | 0.823 |
| LR is the truly best model in | 3.9% | 12.7% |
| Off by $>0.05$, $n=200$ (%) | 36 / 40 / 56 | 36 / 40 / 55 |

: Main findings under the main design and under the alternative truth (a logistic regression fitted to the churn labels). Both designs fix the number of positives at 10 for $n=200$ at a 5% rate. {#tbl:robust .here}

| Finding | Main | Equal | Reversed | Sparse | Weak |
|----------------------|----------|----------|----------|----------|----------|
| TabPFN is truly best (%) | 83.4 | 82.6 | 82.8 | 85.8 | 73.6 |
| Tuning effect, AUC, LR | $+0.026$ | $+0.025$ | $+0.026$ | $+0.026$ | $+0.022$ |
| Tuning effect, AUC, XGBoost | $+0.021$ | $+0.020$ | $+0.021$ | $+0.020$ | $+0.027$ |
| Wrong best model, naive CV (%) | 50.0 | 49.6 | 51.9 | 47.8 | 52.1 |
| Wrong best model, nested CV (%) | 35.1 | 35.0 | 37.2 | 31.3 | 43.5 |
| Wrong best model, hold-out (%) | 43.9 | 42.7 | 43.6 | 40.8 | 48.0 |
| Hold-out PR-AUC gap, 5% rate | $+0.064$ | $+0.070$ | $+0.063$ | $+0.063$ | $+0.063$ |
| Off by $>0.05$, $n=200$, naive CV (%) | 44.1 | 40.8 | 41.0 | 40.6 | 53.7 |
| Off by $>0.05$, $n=200$, nested CV (%) | 46.7 | 45.5 | 42.6 | 43.3 | 54.7 |
| Off by $>0.05$, $n=200$, hold-out (%) | 61.9 | 59.7 | 58.1 | 62.3 | 67.3 |

: The three weight variants and the weaker signal (best possible AUC 0.75) against the main design, on the same 24 conditions and seeds 0 to 39 (960 replications per model and column). {#tbl:variants .tight .here}
