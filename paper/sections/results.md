# Results {#sec:results}

All three models completed 8,640 replications over the 108 conditions, and the replications are the same for every model, so the models can be compared on identical data. Gaps are *observed minus true*, averaged with equal weight per replication (\sref{sec:analysis}). "Naive CV" is the cross-validation in which tuning and scoring share the same folds; for TabPFN, which is not tuned, it equals nested CV.

## True performance of the models {#sec:true-perf}

TabPFN has the highest true AUC (\tref{tbl:true}): 0.828 on average, against 0.800 for XGBoost and 0.798 for LR, with a best possible AUC of 0.85. It is the best of the three models in 89.1% of the replications (XGBoost 7.0%, LR 3.9%). Its true AUC is flat in the number of irrelevant columns (0.829 with none, 0.824 with 200), whereas that of LR falls from 0.819 to 0.765 and that of XGBoost from 0.818 to 0.784 (\fref{fig:trueperf}). The loss from irrelevant columns shrinks as the sample grows: from 0 to 200 columns LR loses 0.075 AUC at $n=200$, 0.049 at $n=500$ and 0.037 at $n=1000$, XGBoost 0.059, 0.028 and 0.015, and TabPFN 0.016, 0.001 and 0.000. This agrees with the idea that a model needs more data to ignore irrelevant columns. LR does not profit from the construction of the rule: under the additive rule its true AUC (0.802) is below that of TabPFN (0.826).

| Model | All | $n=200$ | $n=1000$ | $k=0$ | $k=200$ |
|---|---|---|---|---|---|
| LR | 0.798 | 0.775 | 0.817 | 0.819 | 0.765 |
| XGBoost | 0.800 | 0.765 | 0.827 | 0.818 | 0.784 |
| TabPFN | 0.828 | 0.807 | 0.842 | 0.829 | 0.824 |

: True AUC of the final models (mean over replications; best possible 0.85). {#tbl:true}

![True AUC of the final models by number of irrelevant columns, one panel per sample size (mean over the other factors, 95% intervals; the dashed line is the best possible AUC of 0.85). TabPFN stays flat, LR and XGBoost fall, and the fall is smaller at larger $n$.](figures/fig_trueperf.pdf){#fig:trueperf}

## The gap between observed and true AUC {#sec:gap}

Observed AUC was on average below the true AUC for all three models (\tref{tbl:gap}, \fref{fig:gap}). The mean gaps lie between $-0.003$ and $-0.026$, that is mostly one to three AUC points. Nested CV was the most pessimistic estimator for LR and XGBoost, and for TabPFN the hold-out was less pessimistic than the 5-fold CV ($-0.011$ against $-0.017$). The gap is not the same in all conditions: for tuned XGBoost with naive CV it was close to zero at $n=200$ ($+0.0013$, standard error 0.003) and at a positive rate of 5% ($+0.0010$, 0.002).

| Model | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| LR | $-0.0079$ (0.0012) | $-0.0260$ (0.0011) | $-0.0128$ (0.0015) |
| XGBoost | $-0.0033$ (0.0011) | $-0.0205$ (0.0012) | $-0.0164$ (0.0015) |
| TabPFN | $-0.0166$ (0.0012) | $-0.0166$ (0.0012) | $-0.0105$ (0.0016) |

: Mean AUC gap (observed minus true), with standard errors clustered by seed in parentheses. {#tbl:gap}

![Mean AUC gap (observed minus true) by sample size for each model and estimator, pooled over the other factors. Bars are 95% intervals. TabPFN is not tuned, so its naive and nested CV coincide; the two are drawn side by side.](figures/fig_gap.pdf){#fig:gap}

The gaps shrink as the sample size grows and as the positive rate rises. For nested CV with LR, the gap goes from $-0.0386$ at $n=200$ to $-0.0120$ at $n=1000$, and from $-0.0456$ at a 5% positive rate to $-0.0146$ at 50%. The regression of the gap on the factors (\tref{tbl:reg}) confirms this. More irrelevant columns deepen the gap for all three estimators, and the effect is about two and a half times as large for the hold-out. Lower positive rates deepen it for all three estimators, most for nested CV. A larger $n$ reduces it clearly for nested CV, weakly for the hold-out and with no clear effect for naive CV, where the tuning effect and the training-size effect (\sref{sec:decomp}) both shrink with $n$ and offset each other. The rule changes the gap by at most 0.002.

| Term | Naive CV | Nested CV | Hold-out |
|-------------|-----------|-----------|-----------|
| Intercept | $-0.0061$ (0.0013) | $-0.0216$ (0.0014) | $-0.0087$ (0.0022) |
| TabPFN (vs LR) | $-0.0087$ (0.0006) | $+0.0094$ (0.0007) | $+0.0023$ (0.0008) |
| XGBoost (vs LR) | $+0.0046$ (0.0008) | $+0.0055$ (0.0008) | $-0.0036$ (0.0012) |
| Rule: interaction (vs additive) | $+0.0016$ (0.0011) | $+0.0013$ (0.0011) | $+0.0005$ (0.0019) |
| Rule: rules (vs additive) | $+0.0004$ (0.0015) | $+0.0016$ (0.0015) | $+0.0018$ (0.0025) |
| $\log(n/500)$ | $+0.0017$ (0.0019) | $+0.0112$ (0.0019) | $+0.0054$ (0.0024) |
| Irrelevant columns / 100 | $-0.0019$ (0.0005) | $-0.0018$ (0.0005) | $-0.0048$ (0.0008) |
| $\log(\mathrm{rate}/0.25)$ | $+0.0034$ (0.0011) | $+0.0111$ (0.0011) | $+0.0044$ (0.0016) |

: Regression of the AUC gap on the factors (OLS, standard errors clustered by seed in parentheses). The intercept is the gap of LR under the additive rule at $n=500$, a 25% rate and no irrelevant columns; where the gap is negative, a positive coefficient means less pessimism. {#tbl:reg .wide}

All estimators score the same samples, so the differences between estimators can be compared in pairs (\tref{tbl:paired}). Naive CV scores $+0.018$ AUC higher than nested CV for LR and $+0.017$ higher for XGBoost, with standard errors of 0.0004 and 0.0003, and the same as nested CV for TabPFN. The hold-out is more pessimistic than naive CV for LR ($-0.005$) and XGBoost ($-0.013$), and less pessimistic for TabPFN ($+0.006$); against nested CV it is less pessimistic for all three. The true AUC of TabPFN exceeds that of LR by $+0.0290$ (standard error 0.0003) and that of XGBoost by $+0.0276$ (0.0008), whereas XGBoost exceeds LR by only $+0.0014$ (0.0008), which is not clearly different from zero.

| Difference of the AUC gaps | LR | XGBoost | TabPFN |
|---|---|---|---|
| Naive CV $-$ nested CV | $+0.0181$ (0.0004) | $+0.0172$ (0.0003) | $0$ |
| Hold-out $-$ naive CV | $-0.0049$ (0.0011) | $-0.0131$ (0.0011) | $+0.0061$ (0.0012) |
| Hold-out $-$ nested CV | $+0.0133$ (0.0011) | $+0.0041$ (0.0011) | $+0.0061$ (0.0012) |

: Paired differences between the estimators in the AUC gap, per replication (mean, standard error clustered by seed in parentheses; 8,640 replications per model). {#tbl:paired .wide}

The grid averages hide how the gap changes from one condition to the next (\tref{tbl:bycond}). The pessimism is concentrated where data are scarce and positives are rare: for LR with nested CV the gap is $-0.063$ at $n=200$ and a 5% rate, and $-0.005$ at $n=1000$ and a 50% rate. At $n=1000$ all 24 mean gaps of the table lie between $-0.001$ and $-0.026$. The sign is not uniform. The one clearly optimistic cell is tuned XGBoost with naive CV at $n=200$ and a 5% rate ($+0.014$), where the inflation from tuning on the scoring folds exceeds the pessimism of the estimator. The averages near zero reported above for $n=200$ and for a 5% rate therefore come mostly from this one cell. Standard errors of a cell range from 0.0014 to 0.0084.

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

: Mean AUC gap (observed minus true) by sample size and positive rate, for each model and estimator, pooled over the noise columns and the three rules (960 replications per cell and model). For TabPFN, naive and nested CV coincide. {#tbl:bycond .wide}

## Training size and the effect of tuning {#sec:decomp}

The final model is trained on all $n$ customers, whereas the models scored by CV are trained on 80% and the hold-out model on 70% of them, so every gap mixes a training-size effect with the error of the estimator. To separate the two we reran all 108 conditions with seeds 0 to 19 for LR and XGBoost (2,160 replications per model) and scored the models that each estimator actually trained (the five fold models and the hold-out model) on the truth pool. The *training-size effect* is the true AUC of these models minus that of the final model; the *estimator error* is the observed AUC minus the true AUC of the same models. TabPFN was run on seeds 0 to 2 only (324 replications), because it filled the memory of the machine and a full run would have taken days; its numbers are therefore reported pooled over the grid and are indicative only. The observed values and the true values of the final models reproduce the main results exactly for LR and TabPFN; for XGBoost they agree on average (mean difference below 0.001) but not replication by replication (\sref{sec:validity}).

| Model | Estimator | Gap | Training size | Estimator error |
|---|---|---|---|---|
| LR | Naive CV | $-0.0061$ | $-0.0051$ | $-0.0010$ |
| LR | Nested CV | $-0.0243$ | $-0.0056$ | $-0.0187$ |
| LR | Hold-out | $-0.0111$ | $-0.0106$ | $-0.0005$ |
| XGBoost | Naive CV | $-0.0007$ | $-0.0073$ | $+0.0066$ |
| XGBoost | Nested CV | $-0.0177$ | $-0.0090$ | $-0.0087$ |
| XGBoost | Hold-out | $-0.0148$ | $-0.0160$ | $+0.0011$ |
| TabPFN (3 seeds) | CV | $-0.0064$ | $-0.0049$ | $-0.0015$ |
| TabPFN (3 seeds) | Hold-out | $-0.0010$ | $-0.0072$ | $+0.0061$ |

: Mean AUC gap split into the training-size effect and the estimator error (all 108 conditions; 2,160 replications per model for LR and XGBoost, 324 for TabPFN on 3 seeds). Standard errors, clustered by seed, are 0.002 to 0.003 for the gap and the error of LR and XGBoost, 0.0001 to 0.0008 for their size effect, and about 0.005 for TabPFN (only three seeds). {#tbl:split}

The training-size effect is negative in every condition and small in absolute terms: $-0.005$ (LR, naive CV) to $-0.016$ (XGBoost, hold-out model) AUC on average. It is larger for the hold-out model, which is trained on 70% of the sample, than for the CV fold models (80%), and it is larger at small samples ($-0.018$ for the hold-out model at $n=200$, $-0.007$ at $n=1000$), at low positive rates ($-0.021$ at 5%, $-0.009$ at 50%) and with many noise columns ($-0.009$ with none, $-0.020$ with 200). How much of a gap it explains depends on the estimator. It accounts for almost all of the gap of the hold-out ($-0.011$ of $-0.011$ for LR, $-0.016$ of $-0.015$ for XGBoost) and for most of the gap of naive CV for LR ($-0.005$ of $-0.006$), but only for a quarter of the gap of nested CV for LR ($-0.006$ of $-0.024$) and for half of it for XGBoost ($-0.009$ of $-0.018$). The pessimism of nested CV is therefore mostly error of the estimator itself ($-0.019$ for LR, $-0.009$ for XGBoost), and it is concentrated at low positive rates ($-0.025$ at 5% against $-0.006$ at 50%, LR and XGBoost pooled); we have not tested why.

The estimator error of naive CV is close to zero for LR ($-0.001$) and positive for XGBoost ($+0.007$): the models were tuned on the scoring folds, so naive CV overstates what they can do. For LR and XGBoost together this error is $+0.013$ at $n=200$, $-0.006$ at $n=500$ and $+0.002$ at $n=1000$ (standard errors 0.005, 0.003 and 0.002), which suggests that the sign of the naive-CV error depends on the sample size (\fref{fig:split}). The estimator error of the hold-out is close to zero for both models ($-0.001$ for LR, $+0.001$ for XGBoost), and the small hold-out is not systematically optimistic: at $n=200$ it is $+0.005$ (standard error 0.005), at $n=500$ $-0.004$ and at $n=1000$ $0.000$. The negative gap of the hold-out is therefore a training-size effect: the model it scores is trained on 70% of the sample, and the estimate shows no detectable bias for that model, but it is noisy (\sref{sec:spread}). For TabPFN, on three seeds, the CV error is $-0.002$ (standard error 0.004) and the hold-out error $+0.006$ (0.006), neither clearly different from zero. For PR-AUC the hold-out error is $+0.032$ for LR, $+0.035$ for XGBoost and $+0.043$ for TabPFN, which is the upward bias of average precision on few positives (\sref{sec:metrics-res}, \fref{fig:apbias}).

![Training-size effect and estimator error of the AUC gap by sample size and estimator (LR and XGBoost, all 108 conditions, seeds 0 to 19; bars: mean of the two parts, diamonds: the gap with 95% intervals). The hold-out error is close to zero at every $n$, nested CV has a large negative error, and the naive-CV error is positive at $n=200$.](figures/fig_split.pdf){#fig:split}

Tuning on the scoring folds inflated AUC by $+0.0181$ for LR and $+0.0172$ for XGBoost, and by nothing for TabPFN (\tref{tbl:decomp}, \fref{fig:tuning}). The two effects partly cancel in naive CV, which is why it looks almost unbiased for XGBoost ($-0.0033$) while nested CV looks pessimistic ($-0.0205$). The tuning effect is larger at small $n$ and at low positive rates: for LR it falls from $+0.0330$ at $n=200$ to $+0.0075$ at $n=1000$ and from $+0.0333$ at a 5% rate to $+0.0094$ at 50%, and the pattern for XGBoost is the same ($+0.0279$ to $+0.0081$; $+0.0342$ to $+0.0071$). LR, with one tuned hyperparameter, and XGBoost, with five, show almost the same effect in AUC (RQ2).

| Model | Nested-CV gap | Naive $-$ nested, AUC | Naive $-$ nested, PR-AUC |
|---|---|---|---|
| LR | $-0.0260$ | $+0.0181$ (0.0004) | $+0.0161$ |
| XGBoost | $-0.0205$ | $+0.0172$ (0.0003) | $+0.0111$ |
| TabPFN | $-0.0166$ | 0 | 0 |

: Nested-CV gap and tuning effect (naive minus nested) over the full grid. TabPFN is not tuned. {#tbl:decomp .wide}

![Tuning effect (naive minus nested AUC) by sample size and by positive rate, pooled over the other factors. Bars are 95% intervals. TabPFN is not tuned, so its effect is zero.](figures/fig_tuning.pdf){#fig:tuning}

## How far a single estimate is from the truth {#sec:spread}

The averages hide how much a single estimate can miss (\tref{tbl:spread}, \fref{fig:spread}, \fref{fig:misses}). At $n=200$ the standard deviation of the AUC gap is 0.072 for naive CV, 0.074 for nested CV and 0.102 for the hold-out, between two and eight times the mean gap of the same estimator. The share of estimates that are off by more than 0.05 AUC is 36%, 40% and 56%. At $n=500$ it is 14%, 18% and 29%, and at $n=1000$ it is 5%, 7% and 14%. The spread is replication noise and not a difference between conditions: the standard deviation within a single condition (0.039 for naive CV, 0.041 for nested CV and 0.060 for the hold-out, averaged over conditions) is 80% to 85% of the overall one (0.049, 0.052 and 0.071). The hold-out is the noisiest estimator, with a spread 1.4 to 1.7 times that of naive CV, and nested CV is close to naive CV (1.0 to 1.1 times). Low positive rates multiply the spread: at a 5% rate and $n=200$ the standard deviation is 0.11 for CV and 0.15 for the hold-out, and 62% to 75% of the estimates miss by more than 0.05 (RQ4).

| $n$ | Estimator | Mean gap | SD | % off by $>0.05$ |
|---|---|---|---|---|
| 200 | Naive CV | $-0.0092$ | 0.0718 | 35.7 |
| 200 | Nested CV | $-0.0295$ | 0.0739 | 40.2 |
| 200 | Hold-out | $-0.0166$ | 0.1022 | 55.6 |
| 500 | Naive CV | $-0.0126$ | 0.0373 | 14.1 |
| 500 | Nested CV | $-0.0225$ | 0.0413 | 18.2 |
| 500 | Hold-out | $-0.0156$ | 0.0581 | 29.4 |
| 1000 | Naive CV | $-0.0060$ | 0.0226 | 4.7 |
| 1000 | Nested CV | $-0.0112$ | 0.0257 | 7.1 |
| 1000 | Hold-out | $-0.0075$ | 0.0376 | 13.5 |

: Spread of the AUC gap by sample size and estimator (all models and conditions pooled): mean, standard deviation, and share of estimates with an absolute gap above 0.05. {#tbl:spread}

![AUC gap (observed minus true) of every single replication at $n=200$, by model and estimator. Thick bar: mean; thin line: 10th to 90th percentile; grey band: $\pm0.05$.](figures/fig_spread.pdf){#fig:spread}

![Share of AUC estimates that are off by more than 0.05, by sample size and positive rate (pooled over models, irrelevant columns and rules).](figures/fig_misses.pdf){#fig:misses}

## Choosing the wrong model {#sec:choice}

When the three models are ranked by an estimator, the observed best model is not the truly best one in 38.9% of the replications with naive CV, 35.7% with the hold-out and 25.3% with nested CV (\tref{tbl:choice}, \fref{fig:choice}); always choosing TabPFN would be wrong in only 10.9%. The wrong-choice rate of naive CV falls as the positive rate rises (51.5% at 5%, 34.5% at 25%, 30.8% at 50%) and is not monotone in $n$ (47.3%, 33.5% and 36.0% at $n=200$, 500 and 1000). Between TabPFN and LR, nested CV makes about half as many wrong choices as naive CV (10.1% against 20.7%). This is consistent with the tuning effect of \sref{sec:decomp}: tuned models receive about $+0.017$ to $+0.018$ AUC under naive CV and TabPFN does not, which narrows the true lead of TabPFN of about 0.03. XGBoost and LR are hard to tell apart under every estimator (wrong in 31% to 35% of replications), since their true difference is only about 0.001 AUC on average, small against the spread of one estimate. The order of the estimators does not depend on the shape of the rule (\tref{tbl:choice-rule}): nested CV is wrong least often and naive CV most often under each of the three rules; the margin between the hold-out and naive CV is largest under the third rule (RQ4).

| Comparison | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| Best of three is not the true best | 38.9 | 25.3 | 35.7 |
| TabPFN vs LR (TabPFN better in 95.8%) | 20.7 | 10.1 | 17.7 |
| TabPFN vs XGBoost (TabPFN better in 92.6%) | 27.7 | 18.4 | 25.1 |
| XGBoost vs LR (XGBoost better in 64.8%) | 30.9 | 31.4 | 34.8 |

: Percentage of replications in which the estimator picks the wrong model, by AUC. {#tbl:choice .wide}

| Rule | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| Additive | 40.9 | 26.2 | 38.4 |
| Interaction | 37.8 | 25.6 | 37.5 |
| Rules | 38.1 | 24.1 | 31.3 |

: Percentage of replications in which the observed best of the three models is not the true best, by rule (2,880 replications per rule). {#tbl:choice-rule}

![True difference in AUC between TabPFN and LR against the difference observed by each estimator, all 8,640 replications. Red: the estimator picks the wrong model (lower right and upper left quadrants).](figures/fig_choice.pdf){#fig:choice}

## PR-AUC and the other metrics {#sec:metrics-res}

PR-AUC tells a different story from ROC-AUC. Its mean gap is positive for the hold-out for all three models ($+0.0262$ for LR, $+0.0233$ for XGBoost, $+0.0293$ for TabPFN), whereas for naive CV it lies between $-0.0049$ and $+0.0098$ and for nested CV between $-0.0101$ and $-0.0013$. The optimism is concentrated at small $n$ and low positive rates (\tref{tbl:prauc}, \fref{fig:prauc}): at a 5% rate the hold-out gap is $+0.100$ at $n=200$, $+0.049$ at $n=500$ and $+0.032$ at $n=1000$, and the naive-CV gap is $+0.036$, $+0.011$ and $+0.006$. The samples have a positive rate of 5.0% in every condition, at $n=200$ because the number of positives is fixed at 10 (\sref{sec:design}), so the prevalence of the sample does not inflate these gaps. The hold-out is optimistic at all three sample sizes. All three models behave alike (RQ3).

| $n$ | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| 200 | $+0.0358$ | $+0.0225$ | $+0.0996$ |
| 500 | $+0.0109$ | $+0.0030$ | $+0.0490$ |
| 1000 | $+0.0062$ | $+0.0006$ | $+0.0315$ |

: Mean PR-AUC gap at a 5% positive rate (all models pooled). {#tbl:prauc}

![Mean PR-AUC gap by sample size, one panel per positive rate (all models pooled, 95% intervals); the dotted grey line is the AUC gap of the hold-out. The PR-AUC gap of the hold-out is positive and large where positives are rare and falls with $n$, whereas the AUC gap of the hold-out is negative.](figures/fig_prauc.pdf){#fig:prauc}

The optimism of the hold-out PR-AUC at small samples is the upward bias of average precision when the evaluation set has few positives, and it is as large as the observed gap (\fref{fig:apbias}). To isolate the effect of the evaluation set from the error of the model, we scored simulated evaluation sets of 60, 150 and 300 customers (the hold-out of $n=200$, 500 and 1000) with two scores of known quality: the true probability, and a degraded score with a population AUC of 0.78, like the fitted models, and compared the AP and the AUC of the set with the population value of the same score. With the degraded score the AP of the set is too high by $+0.097$ (standard error 0.004) when the set has 3 or 4 positives, $+0.070$ with 5 to 9, $+0.045$ with 10 to 19, $+0.026$ with 20 to 49 and $+0.002$ with 100 or more, whereas the AUC shows no bias beyond $-0.009$. A hold-out of $n=200$ at a 5% rate contains 3 positives, and its observed PR-AUC gap is $+0.100$; at $n=500$ and 1,000 the sets hold about 8 and 15 positives and the biases of $+0.070$ and $+0.045$ are of the same order as the observed $+0.049$ and $+0.032$. With the true probability as the score the bias is smaller ($+0.024$ with 3 or 4 positives, $+0.014$ with 10 to 19).

![Bias of the average precision and of the ROC-AUC of an evaluation set (sample minus population value) by the number of positives in the set, with the true probability as the score (left) and a degraded score with a population AUC of 0.78 (right); 95% intervals.](figures/fig_apbias.pdf){#fig:apbias}

The probability metrics show mostly positive gaps, that is observed scores worse than the true ones, as ROC-AUC does. The Brier-score gaps lie between $+0.000$ and $+0.004$ and the log-loss gaps between $-0.001$ and $+0.015$, with the hold-out the most pessimistic. The gaps of F1 and accuracy are small, below 0.015 in absolute value for every model and estimator.

The regression of the PR-AUC gap on the same factors as for AUC (\sref{sec:analysis}) shows that the optimism of PR-AUC is specific to the hold-out and to low positive rates. The intercept is $+0.017$ for the hold-out, $+0.002$ for naive CV and $-0.015$ for nested CV. The hold-out gap falls with the sample size ($-0.020$ per unit of $\log n$) and rises as the positive rate falls ($-0.027$ per unit of $\log$ rate, about $+0.043$ more at 5% than at 25%); for naive and nested CV the rate effect is $-0.010$, so that a low rate makes PR-AUC more optimistic, whereas it makes AUC more pessimistic. Irrelevant columns lower the optimism of the hold-out ($-0.005$ per 100 columns, as for AUC), and the rule has no clear effect. The Brier and log-loss gaps are positive for all estimators and are largest for the hold-out (intercepts $+0.006$ and $+0.017$, against $+0.001$ and $+0.001$ for naive CV); they rise with the positive rate and are lower for TabPFN than for LR under nested CV and the hold-out.

## Robustness {#sec:robust}

*Alternative truth.* Under a truth based on a logistic regression fitted to the churn labels, the findings of the main design are unchanged (\tref{tbl:robust}). The ranking of LR and XGBoost moves, as expected, because the truth is itself a logistic regression, and the order of naive CV and the hold-out in model choice flips, so the two should not be ranked against each other. What is robust is that both are wrong about 36% to 38% of the time, against about 24% for nested CV. The sign pattern of tuned XGBoost with naive CV also carries over: its gap is $+0.005$ at $n=200$, $-0.008$ at $n=500$ and $-0.004$ at $n=1000$ under the fitted truth (main design $+0.001$, $-0.007$ and $-0.005$).

| Finding | Main design | Alternative truth |
|----------------------|---------|---------|
| Range of the nine mean AUC gaps | $-0.003$ to $-0.026$ | $-0.002$ to $-0.026$ |
| Tuning effect, AUC (LR / XGBoost) | $+0.018$ / $+0.017$ | $+0.018$ / $+0.019$ |
| Nested CV: best of three wrong | 25.3% | 24.4% |
| Naive CV / hold-out: best of three wrong | 38.9% / 35.7% | 35.5% / 37.7% |
| Hold-out PR-AUC gap, range over models | $+0.023$ to $+0.029$ | $+0.019$ to $+0.024$ |
| True AUC of TabPFN | 0.828 | 0.823 |
| LR is the truly best model in | 3.9% | 12.7% |

: Main findings under the main design and under the alternative truth (a logistic regression fitted to the churn labels). Both designs fix the number of positives at 10 for $n=200$ at a 5% rate. {#tbl:robust .wide}

![Mean AUC gap of each model and estimator in the main design, under the fitted-LR truth and in the three variants of the rule (equal, reversed, sparse; 24 conditions, seeds 0 to 39). The signs agree across the designs except for naive CV: XGBoost is near zero or positive, and LR turns slightly positive with the reversed weights.](figures/fig_robust.pdf){#fig:robust}

*Alternative weights.* In the three variants of the rule (960 replications per model each, the same number as the main design in these conditions), TabPFN was the truly best model in 83% to 86% of replications (83% in the same conditions of the main design). The tuning effect was $+0.025$ to $+0.026$ for LR and $+0.020$ to $+0.021$ for XGBoost (main design $+0.026$ and $+0.021$). The best of three models was wrong in 31% to 37% of replications with nested CV, 48% to 52% with naive CV and 41% to 44% with the hold-out (main design 35%, 50% and 44%). The hold-out PR-AUC gap at a 5% rate was $+0.063$ to $+0.070$ (main design $+0.064$). In the $n=200$, 5% cell the hold-out AUC gap is negative for every model in every variant ($-0.011$ to $-0.037$), as in the main design ($-0.016$ to $-0.030$). The reversed variant, which gave the lowest true AUCs of the three, gave XGBoost its best showing: it was the truly best model in 12.5% of replications. These differences between variants are at the level of the sampling noise of the subset, about 0.002 to 0.003 for a hold-out gap, so only differences larger than about 0.005 should be interpreted (\fref{fig:robust}). The $n=200$, 5% cell of the variants was re-run with the number of positives fixed at 10, like the main design (\sref{sec:design}), so the variants and the main-design values quoted here use the same sampling rule.

\tref{tbl:variants} gives the three variants one by one, and \tref{tbl:robust-summary} summarizes which findings held under each check.

| Finding | Main | Equal | Reversed | Sparse |
|----------------------------|------|------|------|------|
| TabPFN is truly best (%) | 83.4 | 82.6 | 82.8 | 85.8 |
| Tuning effect, AUC, LR | $+0.026$ | $+0.025$ | $+0.026$ | $+0.026$ |
| Tuning effect, AUC, XGBoost | $+0.021$ | $+0.020$ | $+0.021$ | $+0.020$ |
| Wrong best model, naive CV (%) | 50.0 | 49.6 | 51.9 | 47.8 |
| Wrong best model, nested CV (%) | 35.1 | 35.0 | 37.2 | 31.3 |
| Wrong best model, hold-out (%) | 43.9 | 42.7 | 43.6 | 40.8 |
| Hold-out PR-AUC gap, 5% rate | $+0.064$ | $+0.070$ | $+0.063$ | $+0.063$ |

: The three weight variants against the main design, on the same 24 conditions and seeds 0 to 39 (960 replications per model and column). {#tbl:variants .wide}

| Finding | Weight variants | Fitted-LR truth | Real data |
|----------------------------|-------------|-------------|-------------|
| Tuning on the scoring folds inflates AUC | held | held | held |
| Nested CV picks the wrong model least often | held | held | held |
| Hold-out PR-AUC is optimistic | held | held | held |
| Mean AUC gaps are mostly negative | held | held | held on Telco only |
| Hold-out picks better than naive CV | held | reversed | mixed |
| Single estimates often miss by more than 0.05 | not computed | not computed | held |

: Main findings under the three checks. {#tbl:robust-summary .wide}

## Real data {#sec:real}

The real-data check (RQ5) uses the same models, estimators and metrics on the Taiwan credit default data (30,000 clients, 22.1% defaults) and, as a secondary check, on the Telco churn data (\sref{sec:real-methods}). The true performance is replaced by the reference score of the final model on a held-out 30% of the rows, which is itself noisy: its standard error is about 0.007 AUC for credit and 0.011 for Telco. A mean gap of that size cannot be interpreted on its own, and the check is one of direction, not a replication of the simulation numbers (\tref{tbl:real}).

| Finding | Simulation | Credit | Telco |
|---|---|---|---|
| Naive CV gap (LR / XGBoost / TabPFN) | $-0.008$ / $-0.003$ / $-0.017$ | $+0.011$ / $+0.008$ / $-0.007$ | $-0.001$ / $-0.005$ / $-0.009$ |
| Nested CV gap | $-0.026$ / $-0.021$ / $-0.017$ | $-0.001$ / $-0.004$ / $-0.007$ | $-0.017$ / $-0.012$ / $-0.009$ |
| Hold-out gap | $-0.013$ / $-0.016$ / $-0.011$ | $+0.007$ / $-0.004$ / $-0.005$ | $0.000$ / $-0.007$ / $-0.005$ |
| Tuning effect at $n=200$ (LR / XGBoost) | $+0.033$ / $+0.028$ | $+0.019$ / $+0.024$ | $+0.027$ / $+0.015$ |
| Tuning effect at $n=1000$ | $+0.008$ / $+0.008$ | $+0.004$ / $+0.006$ | $+0.007$ / $+0.002$ |
| SD of the AUC gap at $n=200$ (naive / nested / hold-out) | 0.072 / 0.074 / 0.102 | 0.059 / 0.059 / 0.087 | 0.038 / 0.040 / 0.069 |
| Off by more than 0.05 at $n=200$ (%) | 36 / 40 / 56 | 39 / 39 / 53 | 21 / 30 / 46 |
| Best of three wrong, all $n$ (%) | 38.9 / 25.3 / 35.7 | 45.8 / 32.1 / 47.7 | 65.0 / 34.2 / 56.7 |

: Main findings in the simulation and on the two real datasets (240 replications per model on each real dataset). The gaps are observed minus true (simulation) or minus reference score (real data). {#tbl:real .wide}

Three patterns of the simulation appear on both datasets. Tuning on the scoring folds inflates the estimate of LR and XGBoost at every sample size, and the inflation shrinks with $n$ (credit $+0.019$ and $+0.024$ at $n=200$, $+0.004$ and $+0.006$ at $n=1000$; \fref{fig:real-tuning}). A single estimate at $n=200$ is far from the reference: the standard deviation of the AUC gap is 0.06 for CV and 0.09 for the hold-out on credit, and 39% to 53% of the estimates miss by more than 0.05; at $n=1000$ the share is 1% for CV and 13% for the hold-out. And nested CV picks the wrong model least often (32% on credit and 34% on Telco, against 46% and 65% for naive CV; \fref{fig:real-spread}). The hold-out PR-AUC gap is positive and falls with the sample size (credit $+0.038$ at $n=200$, $+0.023$ at $n=500$, $+0.011$ at $n=1000$; Telco $+0.024$, $+0.015$, $+0.004$).

![Tuning effect (naive minus nested AUC) by sample size for LR and XGBoost in the simulation and on the two real datasets. Bars are 95% intervals.](figures/fig_real_tuning.pdf){#fig:real-tuning}

![Left: share of AUC estimates more than 0.05 from the truth (simulation) or from the reference score (real data) at $n=200$. Right: share of replications in which the observed best of the three models is not the best by the truth or the reference score, over all sample sizes.](figures/fig_real_spread.pdf){#fig:real-spread}

Two things differ. The mean AUC gaps are not mostly negative on credit: naive CV is optimistic for LR ($+0.011$) and XGBoost ($+0.008$), and nested CV is within 0.007 of zero, so the strong pessimism of nested CV in the simulation does not appear there. This is of the size of the noise of the reference score, so we cannot say whether it is a real difference. On Telco, whose covariates are those of the simulation, the signs agree: all nine mean gaps are negative or zero and nested CV is the most pessimistic for LR and XGBoost (\fref{fig:real-gap}). The rate of wrong model choice is higher on real data, 60% to 81% at $n=200$ on credit, partly because the three models are closer to each other there and the reference ranking is itself uncertain.

![Mean AUC gap by sample size and estimator in the simulation and on the two real datasets, all models pooled, with 95% intervals. On the real datasets the grey band is $\pm 1.96$ standard errors of the reference AUC, the noise that the reference score alone adds to a mean gap.](figures/fig_real_gap.pdf){#fig:real-gap}
