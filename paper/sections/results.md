# Results {#sec:results}

All three models completed 8640 replications over the 108 conditions, and the replications are the same for every model, so the models can be compared on identical data. Gaps are *observed minus true*, averaged with equal weight per replication (\sref{sec:analysis}). "Naive CV" is the cross-validation in which tuning and scoring share the same folds; for TabPFN, which is not tuned, it equals nested CV.

## True performance of the models {#sec:true-perf}

TabPFN has the highest true AUC, and irrelevant columns barely affect it. Its average is 0.828, against 0.800 for XGBoost and 0.798 for LR, with a best possible AUC of 0.85 (\tref{tbl:true}). It is the best of the three models in 89% of the replications.

Irrelevant columns hurt LR and XGBoost but hardly TabPFN (\fref{fig:trueperf}). From 0 to 200 columns, the average AUC falls from 0.819 to 0.765 for LR and from 0.818 to 0.784 for XGBoost. For TabPFN it only moves from 0.829 to 0.824. The loss shrinks as the sample grows, which agrees with the idea that a model needs more data to ignore irrelevant columns. The additive rule has the same form as LR, but LR still does worse than TabPFN under it (0.802 against 0.826).

| Model | All | $n=200$ | $n=1000$ | $k=0$ | $k=200$ |
|---|---|---|---|---|---|
| LR | 0.798 | 0.775 | 0.817 | 0.819 | 0.765 |
| XGBoost | 0.800 | 0.765 | 0.827 | 0.818 | 0.784 |
| TabPFN | **0.828** | **0.807** | **0.842** | **0.829** | **0.824** |

: True AUC of the final models (mean over replications; best possible 0.85). Bold: highest in the column. {#tbl:true}

![True AUC of the final models by number of irrelevant columns, one panel per sample size (mean over the other factors; the dashed line is the best possible AUC of 0.85). TabPFN stays flat, LR and XGBoost fall, and the fall is smaller at larger $n$.](figures/fig_trueperf.pdf){#fig:trueperf}

## The gap between observed and true AUC {#sec:gap}

On average, all three models look slightly worse than they are. All nine mean gaps are negative, between $-0.003$ and $-0.026$ (\tref{tbl:gap}, \fref{fig:gap}). Nested CV is the most pessimistic estimator for LR and XGBoost. For TabPFN, the hold-out is less pessimistic than CV. The gap is close to zero for XGBoost with naive CV at $n=200$ and at a 5% positive rate.

| Model | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| LR | $-0.0079$ (0.0012) | $-0.0260$ (0.0011) | $-0.0128$ (0.0015) |
| XGBoost | $-0.0033$ (0.0011) | $-0.0205$ (0.0012) | $-0.0164$ (0.0015) |
| TabPFN | $-0.0166$ (0.0012) | $-0.0166$ (0.0012) | $-0.0105$ (0.0016) |

: Mean AUC gap (observed minus true), with standard errors clustered by seed in parentheses. {#tbl:gap}

![Mean AUC gap (observed minus true) by sample size for each model and estimator, averaged over the other factors. TabPFN is not tuned, so its naive and nested CV coincide; the two are drawn side by side. Standard errors of the overall means are in \tref{tbl:gap}.](figures/fig_gap.pdf){#fig:gap}

The gap shrinks as the sample grows and as positives become more common. For nested CV with LR, for example, it goes from $-0.039$ at $n=200$ to $-0.012$ at $n=1000$. The regression in \tref{tbl:reg} shows which factors matter:

- **Irrelevant columns** make the gap more negative, about two and a half times as much for the hold-out.
- **Rare positives** also make it more negative, most of all for nested CV.
- **Sample size** reduces the gap clearly for nested CV, weakly for the hold-out and not clearly for naive CV. For naive CV, the tuning effect and the training-size effect (\sref{sec:decomp}) both shrink with $n$ and cancel each other.
- **The shape of the rule** changes the gap by at most 0.002.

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

: Regression of the AUC gap on the factors (OLS, standard errors clustered by seed in parentheses). The intercept is the gap of LR under the additive rule at $n=500$, a 25% rate and no irrelevant columns; where the gap is negative, a positive coefficient means less pessimism. {#tbl:reg}

All estimators score the same samples, so we can compare them in pairs (\tref{tbl:paired}). Naive CV gives higher values than nested CV for LR and XGBoost. The hold-out gives lower values than naive CV for these two models and higher values for TabPFN. It gives higher values than nested CV for all three.

The models can be compared in the same way. The true AUC of TabPFN is about 0.03 higher than that of LR and of XGBoost. XGBoost is higher than LR by only 0.0014 (standard error 0.0008), which is not clearly different from zero.

| Difference | LR | XGBoost | TabPFN |
|---|---|---|---|
| Naive CV $-$ nested CV | $+0.0181$ (0.0004) | $+0.0172$ (0.0003) | $0$ |
| Hold-out $-$ naive CV | $-0.0049$ (0.0011) | $-0.0131$ (0.0011) | $+0.0061$ (0.0012) |
| Hold-out $-$ nested CV | $+0.0133$ (0.0011) | $+0.0041$ (0.0011) | $+0.0061$ (0.0012) |

: Paired differences between the estimators in the AUC gap, per replication (mean, standard error clustered by seed in parentheses; 8640 replications per model). {#tbl:paired .tight}

\tref{tbl:bycond} shows the gap for each sample size and positive rate. The pessimism is strongest with little data and rare positives. For LR with nested CV it is $-0.063$ at $n=200$ and a 5% rate, against $-0.005$ at $n=1000$ and a 50% rate. Only one entry is clearly optimistic: XGBoost with naive CV at $n=200$ and a 5% rate ($+0.014$). There the tuning effect is larger than the pessimism of the estimator. Standard errors of an entry range from 0.0014 to 0.0084.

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

## Training size and the effect of tuning {#sec:decomp}

Two effects pull in opposite directions: training on less data lowers an estimate, and tuning on the scoring folds raises it. The final model is trained on all $n$ customers, whereas the models scored by CV are trained on 80% and the hold-out model on 70% of them, so every gap mixes a training-size effect with the bias of the estimator. To separate the two we reran all 108 conditions with seeds 0 to 19 for LR and XGBoost (2160 replications per model) and scored the models that each estimator actually trained (the five fold models and the hold-out model) on the truth pool. The *training-size effect* is the true AUC of these models minus that of the final model; the *estimator bias* is the observed AUC minus the true AUC of the same models. TabPFN was run on seeds 0 to 2 only (324 replications), because it filled the memory of the machine and a full run would have taken days; its numbers are therefore reported as averages over all 108 conditions and are indicative only. The observed values and the true values of the final models reproduce the main results exactly for LR and TabPFN; for XGBoost they agree on average (mean difference below 0.001) but not replication by replication (\sref{sec:validity}).

| Model | Estimator | Gap | Training size | Estimator bias |
|---|---|---|---|---|
| LR | Naive CV | $-0.0061$ | $-0.0051$ | $-0.0010$ |
| LR | Nested CV | $-0.0243$ | $-0.0056$ | $-0.0187$ |
| LR | Hold-out | $-0.0111$ | $-0.0106$ | $-0.0005$ |
| XGBoost | Naive CV | $-0.0007$ | $-0.0073$ | $+0.0066$ |
| XGBoost | Nested CV | $-0.0177$ | $-0.0090$ | $-0.0087$ |
| XGBoost | Hold-out | $-0.0148$ | $-0.0160$ | $+0.0011$ |
| TabPFN (3 seeds) | CV | $-0.0064$ | $-0.0049$ | $-0.0015$ |
| TabPFN (3 seeds) | Hold-out | $-0.0010$ | $-0.0072$ | $+0.0061$ |

: Mean AUC gap split into the training-size effect and the estimator bias (all 108 conditions; 2160 replications per model for LR and XGBoost, 324 for TabPFN on 3 seeds). Standard errors, clustered by seed, are 0.002 to 0.003 for the gap and the estimator bias of LR and XGBoost, 0.0001 to 0.0008 for their training-size effect, and about 0.005 for TabPFN (only three seeds). {#tbl:split}

Training on less data always lowers the true AUC, by 0.005 to 0.016 on average (\tref{tbl:split}). The loss is larger when less data is left for training. It is therefore larger for the hold-out model (70% of the sample) than for the CV fold models (80%). It is also larger with small samples, rare positives and many irrelevant columns. For the hold-out model, for example, it is $-0.018$ at $n=200$ and $-0.007$ at $n=1000$.

How much of the gap this loss explains depends on the estimator. Compare the columns *Gap* and *Training size* in \tref{tbl:split}:

- **Hold-out:** the loss explains the whole gap.
- **Naive CV:** it explains most of the gap for LR. For XGBoost it is larger than the gap itself, because a positive estimator bias cancels part of it.
- **Nested CV:** it explains only a quarter of the gap for LR and half of it for XGBoost.

So nested CV is pessimistic mainly because of its own bias. This bias is largest when positives are rare ($-0.025$ at a 5% rate against $-0.006$ at 50%, LR and XGBoost together). We have not tested why.

The last column of \tref{tbl:split} gives the estimator bias. For the hold-out it is close to zero for LR and XGBoost at every sample size. The hold-out is therefore pessimistic only because its model is trained on 70% of the data. Its single estimates still vary a lot (\sref{sec:spread}).

For naive CV the bias is close to zero for LR but positive for XGBoost ($+0.007$), because the models were tuned on the scoring folds. It also depends on the sample size. For LR and XGBoost together it is $+0.013$ at $n=200$ (standard error 0.005), $-0.006$ at $n=500$ and $+0.002$ at $n=1000$. This is why the gap of naive CV can be positive at small $n$ (\fref{fig:split}).

For TabPFN, with only three seeds, neither bias is clearly different from zero: $-0.002$ for CV (standard error 0.004) and $+0.006$ for the hold-out (standard error 0.006). For PR-AUC, the hold-out bias is positive for all three models, from $+0.032$ to $+0.043$ (\sref{sec:metrics-res}).

![The total AUC gap (left) is the sum of the training-size effect (middle) and the estimator bias (right), shown by sample size and estimator (LR and XGBoost, all 108 conditions, seeds 0 to 19; standard errors are given under \tref{tbl:split}). The hold-out bias is close to zero at every $n$, nested CV has a negative bias, and the naive-CV bias is positive at $n=200$.](figures/fig_split.pdf){#fig:split}

The *tuning effect* is the naive-CV estimate minus the nested-CV estimate. It is $+0.018$ AUC for LR, $+0.017$ for XGBoost and zero for TabPFN, which is not tuned (\tref{tbl:paired}). In PR-AUC it is $+0.016$ for LR and $+0.011$ for XGBoost. It is three to four times as large at $n=200$ as at $n=1000$, and it is larger when positives are rare (\fref{fig:tuning}). LR tunes one setting and XGBoost five, yet their effects are almost the same (RQ2).

In naive CV, the tuning effect and the training-size effect partly cancel. This is why naive CV looks almost unbiased for XGBoost (gap $-0.003$), while nested CV looks pessimistic (gap $-0.021$).

The split of the gap agrees with this. The estimator bias of naive CV is higher than that of nested CV by 0.018 for LR and 0.015 for XGBoost. This is close to the tuning effect, as expected, because both estimators train their fold models on 80% of the data.

![Tuning effect (naive minus nested AUC) of LR and XGBoost by sample size and by positive rate, averaged over the other factors. TabPFN is not tuned, so its effect is zero and it is not drawn.](figures/fig_tuning.pdf){#fig:tuning}

## How far a single estimate is from the truth {#sec:spread}

The average gap is small, but a single estimate can be far off (\tref{tbl:spread}, \fref{fig:spread}, \fref{fig:misses}). At $n=200$, the standard deviation of the AUC gap is about 0.07 for naive and nested CV and 0.10 for the hold-out. This is much larger than the mean gap. The share of estimates that are off by more than 0.05 is 36% for naive CV, 40% for nested CV and 56% for the hold-out. More data helps: at $n=1000$ these shares are 5%, 7% and 14%.

This spread is mostly random variation between replications, not a difference between conditions. The spread within one condition is already 80% to 85% of the total spread. The hold-out varies the most, 1.4 to 1.7 times as much as naive CV. Rare positives make every estimator much less precise: at a 5% rate and $n=200$, 62% to 75% of the estimates are off by more than 0.05 (RQ4).

![Share of AUC estimates that are off by more than 0.05, by sample size and positive rate (over all models, irrelevant columns and rules).](figures/fig_misses.pdf){#fig:misses}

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

: Spread of the AUC gap by sample size and estimator (over all models and conditions together): mean, standard deviation, and share of estimates with an absolute gap above 0.05. {#tbl:spread}

![AUC gap (observed minus true) of single estimates at $n=200$, by model and estimator. Box: middle half of the estimates; line: median; white dot: mean; whiskers: 5th to 95th percentile; grey band: $\pm0.05$.](figures/fig_spread.pdf){#fig:spread}

## Choosing the wrong model {#sec:choice}

Nested CV picks the wrong best model least often. We rank the three models with each estimator and compare the winner with the truly best model. The winner is wrong in 25% of the replications with nested CV, 36% with the hold-out and 39% with naive CV (\tref{tbl:choice}). Always choosing TabPFN would be wrong in only 11%.

The difference is clearest for TabPFN against LR, where nested CV is wrong about half as often as naive CV. The reason is the tuning effect. Naive CV adds about 0.018 AUC to the tuned models and nothing to TabPFN, which hides much of the true lead of TabPFN (about 0.03). XGBoost and LR are hard to tell apart with any estimator, because their true difference is very small.

Rare positives make wrong choices more frequent (\fref{fig:choice}). A larger sample does not always help: naive CV is wrong less often at $n=500$ than at $n=1000$.

The order of the estimators does not depend on the shape of the rule (\tref{tbl:choice-rule}): nested CV is wrong least often and naive CV most often under each of the three rules; the margin between the hold-out and naive CV is largest under the if-then rule (RQ4).

| Comparison | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| Best of three wrong | 38.9 | **25.3** | 35.7 |
| TabPFN vs LR (95.8%) | 20.7 | **10.1** | 17.7 |
| TabPFN vs XGBoost (92.6%) | 27.7 | **18.4** | 25.1 |
| XGBoost vs LR (64.8%) | **30.9** | 31.4 | 34.8 |

: Percentage of replications in which the estimator picks the wrong model, by AUC. In brackets: how often the first model of the pair is truly better. Bold: lowest in the row. {#tbl:choice .tight}

| Rule | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| Additive | 40.9 | **26.2** | 38.4 |
| Interaction | 37.8 | **25.6** | 37.5 |
| If-then | 38.1 | **24.1** | 31.3 |

: Percentage of replications in which the observed best of the three models is not the true best, by rule (2880 replications per rule). Bold: lowest in the row. {#tbl:choice-rule}

![Share of replications in which the observed best of the three models is not the truly best one, by sample size (left) and by positive rate (right). Nested CV is wrong least often at every level.](figures/fig_choice.pdf){#fig:choice}

## PR-AUC and the other metrics {#sec:metrics-res}

Unlike ROC-AUC, PR-AUC is overstated by the hold-out, for all three models (mean gap $+0.023$ to $+0.029$). The mean gaps of naive and nested CV are close to zero. The optimism of the hold-out is largest with small samples and rare positives. At a 5% rate it is $+0.100$ at $n=200$ and $+0.032$ at $n=1000$ (\tref{tbl:prauc}, \fref{fig:prauc}). The samples in these conditions have a positive rate of exactly 5% (\sref{sec:design}), so the sample's positive rate is not the cause. All three models behave alike (RQ3).

| $n$ | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| 200 | $+0.0358$ | $+0.0225$ | $+0.0996$ |
| 500 | $+0.0109$ | $+0.0030$ | $+0.0490$ |
| 1000 | $+0.0062$ | $+0.0006$ | $+0.0315$ |

: Mean PR-AUC gap at a 5% positive rate (averaged over models). {#tbl:prauc}

![Mean PR-AUC gap by sample size, one panel per positive rate (averaged over models). The gap of the hold-out is positive and large where positives are rare, and it falls as $n$ grows.](figures/fig_prauc.pdf){#fig:prauc}

The cause is that average precision is biased upwards when the evaluation set has few positives. To show this without any model error, we scored simulated evaluation sets of 60, 150 and 300 customers, which are the hold-out sizes for $n=200$, 500 and 1000. We used two scores of known quality: the true probability, and a weaker score with an AUC of 0.78, similar to the fitted models.

For the weaker score, the bias is about $+0.10$ with 3 or 4 positives and almost zero with 100 or more (\fref{fig:apbias}). ROC-AUC shows no such bias. The sizes match the observed gaps. For example, a hold-out at $n=200$ and a 5% rate has 3 positives and a gap of $+0.100$. With the true probability as the score, the bias is smaller.

![Bias (sample minus population value) of the average precision (left) and of the ROC-AUC (right) of an evaluation set, by the number of positives in the set, for two scores: the true probability and a weaker score with a population AUC of 0.78.](figures/fig_apbias.pdf){#fig:apbias}

The probability metrics show mostly positive gaps, that is observed scores worse than the true ones, as ROC-AUC does. The Brier-score gaps lie between $+0.000$ and $+0.004$ and the log-loss gaps between $-0.001$ and $+0.015$, with the hold-out the most pessimistic. The gaps of F1 and accuracy are small, below 0.015 in absolute value for every model and estimator.

A regression of the PR-AUC gap on the same factors (\sref{sec:analysis}) confirms that the optimism comes mainly from the hold-out and from rare positives. The hold-out gap is about 0.04 higher at a 5% rate than at 25%, and it falls as the sample grows. The Brier-score and log-loss gaps are positive for all estimators and largest for the hold-out.

## Robustness {#sec:robust}

*Alternative truth.* We replaced the hand-written rule with a logistic regression fitted to the churn labels. The main findings held (\tref{tbl:robust}). LR is truly best more often, which is expected when the truth is a logistic regression. One thing changed: naive CV and the hold-out swap places in model choice, so these two should not be ranked against each other. Both remain clearly worse than nested CV.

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

: Main findings under the main design and under the alternative truth (a logistic regression fitted to the churn labels). Both designs fix the number of positives at 10 for $n=200$ at a 5% rate. {#tbl:robust}

![Mean AUC gap of each model and estimator in the main design (coloured dot) and under one check per panel (black square). The first panel uses the fitted-LR truth on all conditions; the other four use the same 24 conditions and seeds 0 to 39 as the main design. The dot and the square of a row are shifted up and down only to keep them apart. The signs agree except for naive CV: XGBoost is near zero or positive, and LR turns slightly positive with the reversed weights.](figures/fig_robust.pdf){#fig:robust}

*Alternative weights.* We changed the weights of the rule in three ways and repeated 24 conditions. Each variant is compared with the main design on the same 24 conditions (\tref{tbl:variants}, \fref{fig:robust}). The findings held. Differences smaller than about 0.005 should not be interpreted, because this subset is small.

*Weaker signal.* We lowered the best possible AUC from 0.85 to 0.75 and repeated the same 24 conditions. The mean true AUC falls to 0.70 for LR, 0.67 for XGBoost and 0.71 for TabPFN (0.80, 0.79 and 0.82 in the main design). The findings held. The mean gaps hardly change, but a single estimate becomes less reliable. At $n=200$, the share of estimates off by more than 0.05 rises from 44% to 54% for naive CV, from 47% to 55% for nested CV and from 62% to 67% for the hold-out; at $n=1000$ it rises from 6%, 9% and 17% to 12%, 16% and 27%. Model choice is also harder: nested CV picks the wrong best model in 44% of the replications instead of 35%, and TabPFN is truly best in 74% instead of 83%. Naive CV for XGBoost turns positive ($+0.009$), in line with the unstable sign of naive CV noted above.

\tref{tbl:variants} gives the three weight variants and the weaker signal one by one, and \tref{tbl:robust-summary} summarizes which findings held under each check.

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

: The three weight variants and the weaker signal (best possible AUC 0.75) against the main design, on the same 24 conditions and seeds 0 to 39 (960 replications per model and column). {#tbl:variants .tight}

| Finding | Weights | Weak signal | Fitted truth | Real data |
|----------------------|-----------|-----------|-----------|-----------|
| Tuning effect positive | held | held | held | held |
| Nested CV wrong least often | held | held | held | held |
| Hold-out PR-AUC optimistic | held | held | held | held |
| Mean AUC gaps negative | held | held | held | Telco only |
| Hold-out beats naive CV | held | held | reversed | mixed |
| Often off by $>0.05$ | held | held | held | held |

: Which findings held under the four checks: other rule weights, a weaker signal, the fitted-LR truth and real data. {#tbl:robust-summary .tight}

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

## Real data {#sec:real}

Most findings reappear on real data, but the values of the mean gaps do not. The real-data check (RQ5) uses the same models, estimators and metrics on the Taiwan credit default data (30,000 clients, 22.1% defaults) and, as a secondary check, on the Telco churn data (\sref{sec:real-methods}). The true performance is replaced by the reference score of the final model on a held-out 30% of the rows, which is itself uncertain: its standard error is about 0.007 AUC for credit and 0.011 for Telco. A mean gap of that size cannot be interpreted on its own, and the check is one of direction, not a replication of the simulation numbers (\tref{tbl:real}).

Several patterns of the simulation appear on both datasets. The tuning effect is positive for LR and XGBoost at every sample size and shrinks with $n$ (credit $+0.019$ and $+0.024$ at $n=200$, $+0.004$ and $+0.006$ at $n=1000$; \fref{fig:real-tuning}).

![Tuning effect (naive minus nested AUC) of LR and XGBoost by sample size, in the simulation and on the two real datasets.](figures/fig_real_tuning.pdf){#fig:real-tuning}

A single estimate at $n=200$ is far from the reference: the standard deviation of the AUC gap is 0.06 for CV and 0.09 for the hold-out on credit, and 39% to 53% of the estimates miss by more than 0.05 (\fref{fig:real-misses}); at $n=1000$ the share is 1% for the CV estimators and 13% for the hold-out.

![Share of AUC estimates more than 0.05 from the truth (simulation) or from the reference score (real data) at $n=200$.](figures/fig_real_misses.pdf){#fig:real-misses}

Nested CV also picks the wrong model least often (32% on credit and 34% on Telco, against 46% and 65% for naive CV; \fref{fig:real-choice}). The hold-out PR-AUC gap is positive and falls with the sample size (credit $+0.038$ at $n=200$, $+0.023$ at $n=500$, $+0.011$ at $n=1000$; Telco $+0.024$, $+0.015$, $+0.004$).

![Share of replications in which the observed best of the three models is not the best by the truth or the reference score, over all sample sizes.](figures/fig_real_choice.pdf){#fig:real-choice}

Two things differ. The mean AUC gaps are not mostly negative on credit: naive CV is optimistic for LR ($+0.011$) and XGBoost ($+0.008$), and nested CV is within 0.007 of zero, so the strong pessimism of nested CV in the simulation does not appear there. This is no larger than the uncertainty of the reference score, so we cannot say whether it is a real difference. On Telco, whose covariates are those of the simulation, the signs agree: all nine mean gaps are negative or zero and nested CV is the most pessimistic for LR and XGBoost (\fref{fig:real-gap}). The rate of wrong model choice is higher on real data, 60% to 81% at $n=200$ on credit, partly because the three models are closer to each other there and the reference ranking is itself uncertain.

![Mean AUC gap by sample size and estimator in the simulation and on the two real datasets, averaged over models. On the real datasets, differences smaller than the uncertainty of the reference score cannot be interpreted: about $\pm0.014$ (credit) and $\pm0.022$ (Telco) (1.96 standard errors of the reference AUC).](figures/fig_real_gap.pdf){#fig:real-gap}
