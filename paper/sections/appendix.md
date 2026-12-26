```{=latex}
\clearpage
\onecolumn
\setlength{\intextsep}{4pt}\setlength{\floatsep}{4pt}\setlength{\textfloatsep}{4pt}
\renewcommand{\thetable}{A\arabic{table}}
\renewcommand{\thefigure}{A\arabic{figure}}
\setcounter{figure}{0}
\makeatletter\def\fps@figure{!htbp}\makeatother
\setcounter{table}{0}
```

# Appendix: supplementary tables and figures {-}

This appendix gives the detailed tables and two figures behind the results in the main text. Its tables and figures are numbered A1 to A5 and A1 to A2.

## A.1 Regression of the gap on the factors {-}

\tref{tbl:reg} gives the coefficients behind the effects of the sample size, the irrelevant columns, the positive rate and the rule on the AUC gap (\sref{sec:gap}), and \tref{tbl:regpr} those for the PR-AUC gap (\sref{sec:metrics-res}).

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

: Regression of the AUC gap on the factors (OLS, standard errors clustered by seed in parentheses). The intercept is the gap of LR under the additive rule at $n=500$, a 25% rate and no irrelevant columns; where the gap is negative, a positive coefficient means less pessimism. {#tbl:reg .tight .here}

| Term | Naive CV | Nested CV | Hold-out |
|-------------|-----------|-----------|-----------|
| Intercept | $+0.0021$ (0.0021) | $-0.0145$ (0.0020) | $+0.0172$ (0.0030) |
| TabPFN (vs LR) | $-0.0109$ (0.0008) | $+0.0052$ (0.0008) | $+0.0031$ (0.0011) |
| XGBoost (vs LR) | $+0.0038$ (0.0010) | $+0.0088$ (0.0008) | $-0.0029$ (0.0014) |
| Rule: interaction (vs additive) | $+0.0013$ (0.0012) | $+0.0018$ (0.0011) | $+0.0030$ (0.0023) |
| Rule: if-then (vs additive) | $+0.0010$ (0.0018) | $+0.0023$ (0.0017) | $+0.0045$ (0.0029) |
| $\log(n/500)$ | $-0.0075$ (0.0024) | $-0.0003$ (0.0024) | $-0.0196$ (0.0032) |
| Irrelevant columns / 100 | $-0.0009$ (0.0006) | $+0.0001$ (0.0006) | $-0.0048$ (0.0010) |
| $\log(\mathrm{rate}/0.25)$ | $-0.0103$ (0.0013) | $-0.0099$ (0.0013) | $-0.0267$ (0.0018) |

: Regression of the PR-AUC gap on the factors (OLS, standard errors clustered by seed in parentheses). The terms and the reference condition are those of \tref{tbl:reg}. A positive gap means that the estimate is optimistic. {#tbl:regpr .tight .here}

## A.2 Paired differences between the estimators {-}

\tref{tbl:paired} gives the differences between the estimators on the same samples, including the tuning effect (\sref{sec:gap}).

| Difference | LR | XGBoost | TabPFN |
|---|---|---|---|
| Naive CV $-$ nested CV | $+0.0181$ (0.0004) | $+0.0172$ (0.0003) | $0$ |
| Hold-out $-$ naive CV | $-0.0049$ (0.0011) | $-0.0131$ (0.0011) | $+0.0061$ (0.0012) |
| Hold-out $-$ nested CV | $+0.0133$ (0.0011) | $+0.0041$ (0.0011) | $+0.0061$ (0.0012) |

: Paired differences between the estimators in the AUC gap, per replication (mean, standard error clustered by seed in parentheses; 8640 replications per model). {#tbl:paired .tight .here}

## A.3 Gap by sample size and positive rate {-}

\tref{tbl:bycond} gives the mean AUC gap for every combination of sample size and positive rate (\sref{sec:gap}).

| $n$, rate | LR naive | LR nested | LR hold-out | XGB naive | XGB nested | XGB hold-out | TabPFN CV | TabPFN hold-out |
|---|---|---|---|---|---|---|---|---|
| 200, 50% | $-0.006$ | $-0.025$ | $-0.018$ | $-0.007$ | $-0.021$ | $-0.026$ | $-0.011$ | $-0.012$ |
| 200, 25% | $-0.006$ | $-0.028$ | $-0.009$ | $-0.003$ | $-0.023$ | $-0.020$ | $-0.013$ | $-0.005$ |
| 200, 5% | $-0.004$ | $\mathbf{-0.063}$ | $-0.018$ | $\mathbf{+0.014}$ | $-0.035$ | $-0.014$ | $-0.046$ | $-0.029$ |
| 500, 50% | $-0.007$ | $-0.014$ | $-0.013$ | $-0.008$ | $-0.013$ | $-0.015$ | $-0.011$ | $-0.010$ |
| 500, 25% | $-0.008$ | $-0.017$ | $-0.007$ | $-0.008$ | $-0.016$ | $-0.010$ | $-0.012$ | $-0.005$ |
| 500, 5% | $-0.026$ | $-0.052$ | $-0.027$ | $-0.005$ | $-0.038$ | $-0.032$ | $-0.030$ | $-0.021$ |
| 1000, 50% | $-0.002$ | $-0.005$ | $-0.004$ | $-0.002$ | $-0.004$ | $-0.004$ | $-0.004$ | $-0.001$ |
| 1000, 25% | $-0.004$ | $-0.009$ | $-0.007$ | $-0.004$ | $-0.007$ | $-0.007$ | $-0.008$ | $-0.005$ |
| 1000, 5% | $-0.008$ | $-0.022$ | $-0.012$ | $-0.007$ | $-0.026$ | $-0.019$ | $-0.015$ | $-0.008$ |

: Mean AUC gap (observed minus true) by sample size and positive rate, for each model and estimator, averaged over the irrelevant columns and the three rules (960 replications per entry and model). For TabPFN, naive and nested CV coincide. Bold: the two cells quoted in \sref{sec:gap}. {#tbl:bycond .tight .here}

## A.4 Weight variants and weaker signal {-}

\tref{tbl:variants} compares the three weight variants and the weaker signal with the main design on the same 24 conditions (\sref{sec:robust}).

| Finding | Main | Equal | Reversed | Sparse | Weak |
|----------------------|----------|----------|----------|----------|----------|
| TabPFN is truly best (%) | 83.4 | 82.6 | 82.8 | 85.8 | 73.6 |
| Tuning effect, AUC, LR | $+0.026$ | $+0.025$ | $+0.026$ | $+0.026$ | $+0.022$ |
| Tuning effect, AUC, XGBoost | $+0.021$ | $+0.020$ | $+0.021$ | $+0.020$ | $+0.027$ |
| Wrong winner picked, naive CV (%) | 50.0 | 49.6 | 51.9 | 47.8 | 52.1 |
| Wrong winner picked, nested CV (%) | 35.1 | 35.0 | 37.2 | 31.3 | 43.5 |
| Wrong winner picked, hold-out (%) | 43.9 | 42.7 | 43.6 | 40.8 | 48.0 |
| Hold-out PR-AUC gap, 5% rate | $+0.064$ | $+0.070$ | $+0.063$ | $+0.063$ | $+0.063$ |
| Off by $>0.05$, $n=200$, naive CV (%) | 44.1 | 40.8 | 41.0 | 40.6 | 53.7 |
| Off by $>0.05$, $n=200$, nested CV (%) | 46.7 | 45.5 | 42.6 | 43.3 | 54.7 |
| Off by $>0.05$, $n=200$, hold-out (%) | 61.9 | 59.7 | 58.1 | 62.3 | 67.3 |

: The three weight variants and the weaker signal (best possible AUC 0.75) against the main design, on the same 24 conditions and seeds 0 to 39 (960 replications per model and column). {#tbl:variants .tight .here}

## A.5 Real data: tuning effect {-}

\fref{fig:real-tuning} compares the tuning effect (naive CV minus nested CV) of LR and XGBoost in the simulation and on the two real datasets (\sref{sec:real}).

![Tuning effect (naive minus nested AUC) of LR and XGBoost by sample size, in the simulation and on the two real datasets.](figures/fig_real_tuning.pdf){#fig:real-tuning}

## A.6 Real data: choice of the wrong model {-}

\fref{fig:real-choice} compares how often each estimator picks the wrong winner in the simulation and on the two real datasets (\sref{sec:real}).

![Share of replications in which the observed best of the three models is not the best by the truth or the reference score, over all sample sizes.](figures/fig_real_choice.pdf){#fig:real-choice}
