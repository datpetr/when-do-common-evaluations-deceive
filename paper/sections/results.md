# Results {#sec:results}

All three models completed 8,220 usable replications over the 108 conditions, and the replications are the same for every model, so the models can be compared on identical data. Gaps are *observed minus true*, averaged with equal weight per replication (\sref{sec:analysis}). "Naive CV" is the cross-validation in which tuning and scoring share the same folds; for TabPFN, which is not tuned, it equals nested CV.

## True performance of the models {#sec:true-perf}

TabPFN has the highest true AUC (\tref{tbl:true}): 0.832 on average, against 0.806 for XGBoost and 0.803 for LR, with a best possible AUC of 0.85. It is the best of the three models in 90.1% of the replications (XGBoost 7.0%, LR 2.9%). Its true AUC is flat in the number of irrelevant columns (0.832 with none, 0.831 with 200), whereas that of LR falls from 0.822 to 0.772 and that of XGBoost from 0.822 to 0.793. LR does not profit from the construction of the rule: under the additive rule its true AUC (0.807) is below that of TabPFN (0.831).

| Model | All | $n=200$ | $n=1000$ | $k=0$ | $k=200$ |
|---|---|---|---|---|---|
| LR | 0.803 | 0.785 | 0.817 | 0.822 | 0.772 |
| XGBoost | 0.806 | 0.781 | 0.827 | 0.822 | 0.793 |
| TabPFN | 0.832 | 0.818 | 0.842 | 0.832 | 0.831 |

: True AUC of the final models (mean over replications; best possible 0.85). {#tbl:true}

## The gap between observed and true AUC {#sec:gap}

Observed AUC was on average below the true AUC for all three models (\tref{tbl:gap}, \fref{fig:gap}). The mean gaps lie between $-0.004$ and $-0.025$, that is mostly one to three AUC points. Nested CV was the most pessimistic estimator for LR and XGBoost, and for TabPFN the hold-out was less pessimistic than the 5-fold CV ($-0.008$ against $-0.014$). The sign is not uniform across conditions: tuned XGBoost with naive CV was slightly optimistic at $n=200$ ($+0.0014$) and at a positive rate of 5% ($+0.0010$).

| Model | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| LR | $-0.0104$ (0.0005) | $-0.0248$ (0.0005) | $-0.0112$ (0.0007) |
| XGBoost | $-0.0035$ (0.0005) | $-0.0186$ (0.0005) | $-0.0158$ (0.0008) |
| TabPFN | $-0.0141$ (0.0004) | $-0.0141$ (0.0004) | $-0.0080$ (0.0006) |

: Mean AUC gap (observed minus true), with standard errors in parentheses. {#tbl:gap}

![Mean AUC gap (observed minus true) by sample size for each model and estimator, pooled over the other factors. Bars are 95% intervals. TabPFN is not tuned, so its naive and nested CV coincide; the two are drawn side by side.](figures/fig_gap.pdf){#fig:gap}

The gaps shrink as the sample size grows and as the positive rate rises. For nested CV with LR, the gap goes from $-0.0367$ at $n=200$ to $-0.0120$ at $n=1000$, and from $-0.0450$ at a 5% positive rate to $-0.0146$ at 50%. The regression of the gap on the factors (\tref{tbl:reg}) confirms this. More irrelevant columns deepen the gap for all three estimators, and the effect is about twice as large for the hold-out. Lower positive rates deepen it, clearly for nested CV. A larger $n$ reduces it clearly for nested CV but not significantly for naive CV or the hold-out, where the tuning effect and the training-size effect (\sref{sec:decomp}) both shrink with $n$ and offset each other. The rule changes the gap by at most 0.003.

| Term | Naive CV | Nested CV | Hold-out |
|-------------|-----------|-----------|-----------|
| Intercept | $-0.0088$ (0.0011) | $-0.0216$ (0.0012) | $-0.0082$ (0.0020) |
| TabPFN (vs LR) | $-0.0037$ (0.0007) | $+0.0107$ (0.0007) | $+0.0032$ (0.0008) |
| XGBoost (vs LR) | $+0.0069$ (0.0009) | $+0.0062$ (0.0009) | $-0.0046$ (0.0011) |
| Rule: interaction (vs additive) | $+0.0032$ (0.0007) | $+0.0025$ (0.0008) | $+0.0019$ (0.0018) |
| Rule: rules (vs additive) | $+0.0003$ (0.0011) | $+0.0011$ (0.0012) | $+0.0027$ (0.0022) |
| $\log(n/500)$ | $+0.0026$ (0.0020) | $+0.0097$ (0.0021) | $+0.0030$ (0.0026) |
| Irrelevant columns / 100 | $-0.0027$ (0.0005) | $-0.0026$ (0.0005) | $-0.0058$ (0.0008) |
| $\log(\mathrm{rate}/0.25)$ | $+0.0041$ (0.0013) | $+0.0100$ (0.0013) | $+0.0026$ (0.0019) |

: Regression of the AUC gap on the factors (OLS, standard errors clustered by seed in parentheses). A positive coefficient means a smaller pessimism. {#tbl:reg .wide}

The grid averages hide how the gap changes from one condition to the next (\tref{tbl:bycond}). The pessimism is concentrated where data are scarce and positives are rare: for LR with nested CV the gap is $-0.073$ at $n=200$ and a 5% rate, and $-0.005$ at $n=1000$ and a 50% rate. At $n=1000$ all 27 gaps lie between $-0.001$ and $-0.026$. The sign is not uniform. The one clearly optimistic cell is tuned XGBoost with naive CV at $n=200$ and a 5% rate ($+0.025$), where the inflation from tuning on the scoring folds exceeds the pessimism of the estimator; the hold-out of LR is also slightly positive there ($+0.003$). The small positive averages reported above for $n=200$ and for a 5% rate therefore come mostly from this one cell. Standard errors of a cell range from 0.0005 to 0.0063.

| $n$, rate | LR naive | LR nested | LR hold-out | XGB naive | XGB nested | XGB hold-out | TabPFN CV | TabPFN hold-out |
|---|---|---|---|---|---|---|---|---|
| 200, 50% | $-0.006$ | $-0.025$ | $-0.018$ | $-0.007$ | $-0.021$ | $-0.026$ | $-0.011$ | $-0.012$ |
| 200, 25% | $-0.006$ | $-0.028$ | $-0.009$ | $-0.003$ | $-0.023$ | $-0.020$ | $-0.013$ | $-0.005$ |
| 200, 5% | $-0.039$ | $-0.073$ | $+0.003$ | $+0.025$ | $-0.017$ | $-0.004$ | $-0.031$ | $-0.005$ |
| 500, 50% | $-0.007$ | $-0.014$ | $-0.013$ | $-0.008$ | $-0.013$ | $-0.015$ | $-0.011$ | $-0.010$ |
| 500, 25% | $-0.008$ | $-0.017$ | $-0.007$ | $-0.008$ | $-0.016$ | $-0.010$ | $-0.012$ | $-0.005$ |
| 500, 5% | $-0.026$ | $-0.052$ | $-0.027$ | $-0.005$ | $-0.038$ | $-0.032$ | $-0.030$ | $-0.021$ |
| 1000, 50% | $-0.002$ | $-0.005$ | $-0.004$ | $-0.002$ | $-0.004$ | $-0.004$ | $-0.004$ | $-0.001$ |
| 1000, 25% | $-0.004$ | $-0.009$ | $-0.007$ | $-0.004$ | $-0.007$ | $-0.007$ | $-0.008$ | $-0.005$ |
| 1000, 5% | $-0.008$ | $-0.022$ | $-0.012$ | $-0.007$ | $-0.026$ | $-0.019$ | $-0.015$ | $-0.008$ |

: Mean AUC gap (observed minus true) by sample size and positive rate, for each model and estimator, pooled over the noise columns and the three rules (540 to 960 replications per cell and model). For TabPFN, naive and nested CV coincide. Reproduce with `uv run manage.py bycond current`. {#tbl:bycond .wide}

## Training size and the effect of tuning {#sec:decomp}

The final model is trained on all $n$ customers, whereas the models scored by CV are trained on 80% and the hold-out model on 70% of them, so every gap mixes a training-size effect with the error of the estimator. To separate the two we reran 8 of the 24 conditions of the sensitivity grid with the main rule ($n\in\{200,1000\}$, rates of 5% and 25%, $k\in\{0,50\}$; seeds 0 to 19, 434 replications per model), and scored the models that each estimator actually trained (the five fold models and the hold-out model) on the truth pool. The *training-size effect* is the true AUC of these models minus that of the final model; the *estimator error* is the observed AUC minus the true AUC of the same models. The observed values and the true values of the final models reproduce the main results exactly for LR and TabPFN; for XGBoost they agree on average (mean difference below 0.001) but not replication by replication (\sref{sec:validity}).

| Model | Estimator | Gap | Training size | Estimator error |
|---|---|---|---|---|
| LR | Naive CV | $-0.0101$ | $-0.0043$ | $-0.0058$ |
| LR | Nested CV | $-0.0261$ | $-0.0050$ | $-0.0211$ |
| LR | Hold-out | $-0.0008$ | $-0.0089$ | $+0.0081$ |
| XGBoost | Naive CV | $+0.0050$ | $-0.0068$ | $+0.0117$ |
| XGBoost | Nested CV | $-0.0119$ | $-0.0089$ | $-0.0031$ |
| XGBoost | Hold-out | $-0.0019$ | $-0.0140$ | $+0.0121$ |
| TabPFN | CV | $-0.0113$ | $-0.0046$ | $-0.0067$ |
| TabPFN | Hold-out | $+0.0016$ | $-0.0075$ | $+0.0092$ |

: Mean AUC gap split into the training-size effect and the estimator error (8 conditions, 434 replications per model). Standard errors are 0.002 to 0.004 for the gap and the error, and 0.0001 to 0.0012 for the size effect. {#tbl:split}

The training-size effect is small, between $-0.004$ and $-0.014$ AUC, and it is larger for the hold-out (70% of $n$) and for XGBoost. It explains only about 40% of the negative gap of naive CV for LR and TabPFN. Most of the pessimism of CV is therefore error of the estimator itself, and our earlier reading of the nested-CV gap as mostly a training-size effect is not supported: for LR the nested-CV error is $-0.021$ against a size effect of $-0.005$. The estimator error of the hold-out is positive ($+0.008$ for LR, $+0.012$ for XGBoost, $+0.009$ for TabPFN) and reaches $+0.022$ at $n=200$ (pooled over models), against $-0.0003$ at $n=1000$. The near-zero total gap of the hold-out is thus a cancellation of a negative size effect and a positive error, not a sign of an accurate estimate. For PR-AUC the hold-out error is about $+0.06$ for all models, which agrees with an upward bias of average precision on few positives. We have no tested explanation for the positive AUC error of the small hold-out.

Tuning on the scoring folds inflated AUC by $+0.0144$ for LR and $+0.0150$ for XGBoost, and by nothing for TabPFN (\tref{tbl:decomp}). The two effects partly cancel in naive CV, which is why it looks almost unbiased for XGBoost ($-0.0035$) while nested CV looks pessimistic ($-0.0186$). The tuning effect is larger at small $n$ and at low positive rates: for LR it falls from $+0.0230$ at $n=200$ to $+0.0075$ at $n=1000$ and from $+0.0233$ at a 5% rate to $+0.0094$ at 50%, and the pattern for XGBoost is the same ($+0.0225$ to $+0.0081$; $+0.0298$ to $+0.0071$). LR, with one tuned hyperparameter, and XGBoost, with five, show almost the same effect in AUC (RQ2).

| Model | Nested-CV gap | Naive $-$ nested, AUC | Naive $-$ nested, PR-AUC |
|---|---|---|---|
| LR | $-0.0248$ | $+0.0144$ (0.0003) | $+0.0154$ |
| XGBoost | $-0.0186$ | $+0.0150$ (0.0002) | $+0.0107$ |
| TabPFN | $-0.0141$ | 0 | 0 |

: Nested-CV gap and tuning effect (naive minus nested) over the full grid. TabPFN is not tuned. {#tbl:decomp}

## How far a single estimate is from the truth {#sec:spread}

The averages hide how much a single estimate can miss (\tref{tbl:spread}, \fref{fig:misses}). At $n=200$ the standard deviation of the AUC gap is 0.060 for naive CV, 0.061 for nested CV and 0.088 for the hold-out, between two and seven times the mean gap of the same estimator. The share of estimates that are off by more than 0.05 AUC is 31%, 35% and 51%. At $n=500$ it is 14%, 18% and 29%, and at $n=1000$ it is 5%, 7% and 14%. The spread is replication noise and not a difference between conditions: the standard deviation within a single condition is about as large as the overall one. The hold-out is the noisiest estimator, with a spread 1.5 to 1.7 times that of naive CV, and nested CV is close to naive CV (1.0 to 1.1 times). Low positive rates multiply the spread: at a 5% rate and $n=200$ the standard deviation is 0.10 for CV and 0.13 for the hold-out, and 62% to 71% of the estimates miss by more than 0.05 (RQ4).

| $n$ | Estimator | Mean gap | SD | % off by $>0.05$ |
|---|---|---|---|---|
| 200 | Naive CV | $-0.0095$ | 0.0598 | 31.3 |
| 200 | Nested CV | $-0.0247$ | 0.0605 | 35.3 |
| 200 | Hold-out | $-0.0120$ | 0.0878 | 51.2 |
| 500 | Naive CV | $-0.0126$ | 0.0373 | 14.1 |
| 500 | Nested CV | $-0.0225$ | 0.0413 | 18.2 |
| 500 | Hold-out | $-0.0156$ | 0.0581 | 29.4 |
| 1000 | Naive CV | $-0.0060$ | 0.0226 | 4.7 |
| 1000 | Nested CV | $-0.0112$ | 0.0257 | 7.1 |
| 1000 | Hold-out | $-0.0075$ | 0.0376 | 13.5 |

: Spread of the AUC gap by sample size and estimator (all models and conditions pooled): mean, standard deviation, and share of estimates with an absolute gap above 0.05. {#tbl:spread}

![Share of AUC estimates that are off by more than 0.05, by sample size and positive rate (pooled over models, irrelevant columns and rules).](figures/fig_misses.pdf){#fig:misses}

## Choosing the wrong model {#sec:choice}

When the three models are ranked by an estimator, the observed best model is not the truly best one in 36.9% of the replications with naive CV, 34.1% with the hold-out and 23.4% with nested CV (\tref{tbl:choice}); always choosing TabPFN would be wrong in only 9.9%. The wrong-choice rate of naive CV falls as the positive rate rises (46.9% at 5%, 34.5% at 25%, 30.8% at 50%) and is not monotone in $n$ (41.9%, 33.5% and 36.0% at $n=200$, 500 and 1000). Between TabPFN and LR, nested CV makes about half as many wrong choices as naive CV (8.2% against 18.5%). This is consistent with the tuning effect of \sref{sec:decomp}: tuned models receive about $+0.015$ AUC under naive CV and TabPFN does not, which narrows the true lead of TabPFN of about 0.03. XGBoost and LR are close to a coin flip under every estimator, since their true difference is only about 0.004 AUC on average, small against the spread of one estimate (RQ4).

| Comparison | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| Best of three is not the true best | 36.9 | 23.4 | 34.1 |
| TabPFN vs LR (TabPFN better in 96.8%) | 18.5 | 8.2 | 16.2 |
| TabPFN vs XGBoost (TabPFN better in 92.8%) | 26.3 | 17.8 | 23.9 |
| XGBoost vs LR (XGBoost better in 66.5%) | 31.3 | 31.4 | 34.4 |

: Percentage of replications in which the estimator picks the wrong model, by AUC. {#tbl:choice .wide}

## PR-AUC and the other metrics {#sec:metrics-res}

PR-AUC tells a different story from ROC-AUC. Its mean gap is positive for the hold-out for all three models ($+0.0264$ for LR, $+0.0222$ for XGBoost, $+0.0291$ for TabPFN), whereas for naive CV it lies between $-0.0034$ and $+0.0103$ and for nested CV between $-0.0099$ and $-0.0004$. The optimism is concentrated at small $n$ and low positive rates (\tref{tbl:prauc}): at a 5% rate the hold-out gap is $+0.151$ at $n=200$, $+0.049$ at $n=500$ and $+0.032$ at $n=1000$, and the naive-CV gap is $+0.068$, $+0.011$ and $+0.006$. Part of the $n=200$ result comes from the selection of replications, since the kept samples have a positive rate of 6.2% and PR-AUC rises with prevalence. At $n=500$ and $1000$ the sample prevalence is unbiased (5.0%) and the hold-out is still optimistic. All three models behave alike (RQ3).

| $n$ | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| 200 | $+0.0683$ | $+0.0568$ | $+0.1512$ |
| 500 | $+0.0109$ | $+0.0030$ | $+0.0490$ |
| 1000 | $+0.0062$ | $+0.0006$ | $+0.0315$ |

: Mean PR-AUC gap at a 5% positive rate (all models pooled). {#tbl:prauc}

The probability metrics show positive gaps, that is observed scores worse than the true ones, as ROC-AUC does. The Brier-score gaps lie between $+0.001$ and $+0.005$ and the log-loss gaps between $+0.001$ and $+0.018$, with the hold-out the most pessimistic. The gaps of F1 and accuracy are small, below 0.013 in absolute value for every model and estimator.

## Robustness {#sec:robust}

*Alternative truth.* Under a truth based on a logistic regression fitted to the churn labels, the findings of the main design are unchanged (\tref{tbl:robust}). The ranking of LR and XGBoost moves, as expected, because the truth is itself a logistic regression, and the order of naive CV and the hold-out in model choice flips, so the two should not be ranked against each other. What is robust is that both are wrong about 34% to 37% of the time, against about 23% for nested CV.

| Finding | Main design | Alternative truth |
|----------------------|---------|---------|
| Range of the nine mean AUC gaps | $-0.004$ to $-0.025$ | $-0.004$ to $-0.027$ |
| Tuning effect, AUC (LR / XGBoost) | $+0.014$ / $+0.015$ | $+0.015$ / $+0.017$ |
| Nested CV: best of three wrong | 23.4% | 23.2% |
| Naive CV / hold-out: best of three wrong | 36.9% / 34.1% | 33.8% / 36.5% |
| Hold-out PR-AUC gap, range over models | $+0.022$ to $+0.029$ | $+0.017$ to $+0.023$ |
| True AUC of TabPFN | 0.832 | 0.826 |
| LR is the truly best model in | 2.9% | 11.7% |

: Main findings under the main design and under the alternative truth (a logistic regression fitted to the churn labels). {#tbl:robust .wide}

*Alternative weights.* In the three variants of the rule (874 to 892 replications each), TabPFN was the truly best model in 82% to 86% of replications (85% in the same conditions of the main design). The tuning effect was $+0.016$ to $+0.019$ for LR and $+0.015$ to $+0.017$ for XGBoost (main design $+0.017$ for both). The best of three models was wrong in 30% to 38% of replications with nested CV, 44% to 52% with naive CV and 39% to 43% with the hold-out (main design 32%, 46% and 41%). The hold-out PR-AUC gap at a 5% rate was $+0.082$ to $+0.097$ (main design $+0.097$). The reversed variant, which gave the lowest true AUCs of the three, gave XGBoost its best showing: it was the truly best model in 13.6% of replications. These differences between variants are at the level of the sampling noise of the subset, about 0.002 to 0.003 for a hold-out gap, so only differences larger than about 0.005 should be interpreted.
