# Results {#sec:results}

All three models completed 8640 replications over the 108 conditions, and the replications are the same for every model, so the models can be compared on identical data. Gaps are *observed minus true*, averaged with equal weight per replication (\sref{sec:analysis}). "Naive CV" is the cross-validation in which tuning and scoring share the same folds; for TabPFN, which is not tuned, it equals nested CV.

## True performance of the models {#sec:true-perf}

| Model | All | $n=200$ | $n=1000$ | $k=0$ | $k=200$ |
|---|---|---|---|---|---|
| LR | 0.798 | 0.775 | 0.817 | 0.819 | 0.765 |
| XGBoost | 0.800 | 0.765 | 0.827 | 0.818 | 0.784 |
| TabPFN | **0.828** | **0.807** | **0.842** | **0.829** | **0.824** |

: True AUC of the final models (mean over replications; best possible 0.85). Bold: highest in the column. {#tbl:true}

![True AUC of the final models by number of irrelevant columns, one panel per sample size (mean over the other factors; the dashed line is the best possible AUC of 0.85). TabPFN stays flat, LR and XGBoost fall, and the fall is smaller at larger $n$.](figures/fig_trueperf.pdf){#fig:trueperf}

TabPFN has the highest true AUC, 0.828, against 0.800 for XGBoost and 0.798 for LR, with a best possible AUC of 0.85 (\tref{tbl:true}). It is the best of the three models in 89% of the replications. Irrelevant columns hurt LR and XGBoost but hardly TabPFN (\fref{fig:trueperf}). From 0 to 200 columns, the average AUC falls from 0.819 to 0.765 for LR and from 0.818 to 0.784 for XGBoost, but only from 0.829 to 0.824 for TabPFN. The loss shrinks as the sample grows.

## The gap between observed and true AUC {#sec:gap}

| Model | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| LR | $-0.0079$ | $\mathbf{-0.0260}$ | $-0.0128$ |
| XGBoost | $-0.0033$ | $\mathbf{-0.0205}$ | $-0.0164$ |
| TabPFN | $\mathbf{-0.0166}$ | $\mathbf{-0.0166}$ | $-0.0105$ |

: Mean AUC gap (observed minus true). All standard errors (clustered by seed) are at most 0.0016. Bold: most pessimistic in the row. {#tbl:gap}

![Mean AUC gap (observed minus true) by sample size for each model and estimator, averaged over the other factors. TabPFN is not tuned, so its naive and nested CV coincide; the two are drawn side by side. Standard errors of the overall means are in \tref{tbl:gap}.](figures/fig_gap.pdf){#fig:gap}

On average, all three models look slightly worse than they are. All nine mean gaps are negative, between $-0.003$ and $-0.026$ (\tref{tbl:gap}, \fref{fig:gap}). Nested CV is the most pessimistic estimator for LR and XGBoost. For TabPFN, the hold-out is less pessimistic than CV. The gap is close to zero for XGBoost with naive CV at $n=200$ and at a 5% positive rate.

The gap of nested CV shrinks as the sample grows and as positives become more common, and that of the hold-out shrinks as the sample grows (\tref{tbl:bycond}). For nested CV with LR it goes from $-0.039$ at $n=200$ to $-0.012$ at $n=1000$, and it is $-0.063$ at $n=200$ and a 5% rate. Only one combination of sample size and rate is clearly optimistic: XGBoost with naive CV at $n=200$ and a 5% rate ($+0.014$), where the tuning effect is larger than the pessimism of the estimator. A regression of the gap on the factors and the model (\sref{sec:analysis}, \tref{tbl:reg}) shows which factors matter:

- **Irrelevant columns** make the gap more negative, about two and a half times as much for the hold-out.
- **Rare positives** also make it more negative, most of all for nested CV.
- **Sample size** reduces the gap clearly for nested CV, weakly for the hold-out and not clearly for naive CV. For naive CV, the tuning effect and the training-size effect (\sref{sec:decomp}) both shrink with $n$ and cancel each other.
- **The shape of the rule** changes the gap by at most 0.002.

All estimators score the same samples, so they can be compared in pairs (\tref{tbl:paired}). Naive CV is higher than nested CV by $0.018$ for LR and $0.017$ for XGBoost. The hold-out is lower than naive CV for these two models and higher for TabPFN. The true AUC of TabPFN is about 0.03 higher than that of LR and of XGBoost, while XGBoost is higher than LR by only 0.0014 (standard error 0.0008), which is not clearly different from zero.

## Training size and the effect of tuning {#sec:decomp}

Two effects pull in opposite directions: training on less data lowers an estimate, and tuning on the scoring folds raises it. The final model is trained on all $n$ customers, the models scored by CV on 80% of them and the hold-out model on 70%, so every gap mixes a *training-size effect* with the bias of the estimator. To separate the two, all 108 conditions were rerun with seeds 0 to 19 for LR and XGBoost (2160 replications per model) and the models that each estimator actually trained (the five fold models and the hold-out model) were scored on the truth pool. The training-size effect is the true AUC of these models minus that of the final model; the *estimator bias* is the observed AUC minus the true AUC of the same models. TabPFN was run on seeds 0 to 2 only (324 replications), because a full run would have taken days, so its numbers are indicative only (\sref{sec:validity}).

| Estimator | Gap | Training size | Estimator bias |
|---|---|---|---|
| LR |  |  |  |
| Naive CV | $-0.0061$ | $-0.0051$ | $-0.0010$ |
| Nested CV | $-0.0243$ | $-0.0056$ | $\mathbf{-0.0187}$ |
| Hold-out | $-0.0111$ | $-0.0106$ | $-0.0005$ |
| XGBoost |  |  |  |
| Naive CV | $-0.0007$ | $-0.0073$ | $\mathbf{+0.0066}$ |
| Nested CV | $-0.0177$ | $-0.0090$ | $\mathbf{-0.0087}$ |
| Hold-out | $-0.0148$ | $-0.0160$ | $+0.0011$ |
| TabPFN (3 seeds) |  |  |  |
| CV | $-0.0064$ | $-0.0049$ | $-0.0015$ |
| Hold-out | $-0.0010$ | $-0.0072$ | $+0.0061$ |

: Mean AUC gap split into the training-size effect and the estimator bias (all 108 conditions; 2160 replications per model for LR and XGBoost, 324 for TabPFN on 3 seeds). Standard errors, clustered by seed, are 0.002 to 0.003 for the gap and the estimator bias of LR and XGBoost, 0.0001 to 0.0008 for their training-size effect, and about 0.005 for TabPFN (only three seeds). Bold: estimator biases of LR and XGBoost more than two standard errors from zero. {#tbl:split}

Training on less data always lowers the true AUC, by 0.005 to 0.016 on average (\tref{tbl:split}). The loss is larger for the hold-out model (70% of the sample) than for the CV fold models (80%), and larger with small samples, rare positives and many irrelevant columns; for the hold-out model it is $-0.018$ at $n=200$ and $-0.007$ at $n=1000$. How much of the gap this loss explains depends on the estimator. Compare the columns *Gap* and *Training size* in \tref{tbl:split}:

- **Hold-out:** the loss explains the whole gap.
- **Naive CV:** it explains most of the gap for LR. For XGBoost it is larger than the gap itself, because a positive estimator bias cancels part of it.
- **Nested CV:** it explains only a quarter of the gap for LR and half of it for XGBoost.

So the own bias of nested CV accounts for about three quarters of its gap for LR and about half for XGBoost. This bias is largest when positives are rare ($-0.025$ at a 5% rate against $-0.006$ at 50%, LR and XGBoost together). Much of it comes from pooling predictions of five separately fitted models, which need not be on the same scale (\sref{sec:pooled}).

![The total AUC gap (left) is the sum of the training-size effect (middle) and the estimator bias (right), shown by sample size and estimator (LR and XGBoost, all 108 conditions, seeds 0 to 19; standard errors are given under \tref{tbl:split}). The hold-out bias is close to zero at every $n$, nested CV has a negative bias, and the naive-CV bias is positive at $n=200$.](figures/fig_split.pdf){#fig:split}

The last column of \tref{tbl:split} gives the estimator bias. For the hold-out it is close to zero for LR and XGBoost at every sample size, so the hold-out is pessimistic only because its model is trained on 70% of the data; its single estimates still vary a lot (\sref{sec:spread}). For naive CV the bias is close to zero for LR but positive for XGBoost ($+0.007$), because the models were tuned on the scoring folds. For the two together it is $+0.013$ at $n=200$ (standard error 0.005), $-0.006$ at $n=500$ and $+0.002$ at $n=1000$, which is why the gap of naive CV can be positive at small $n$ (\fref{fig:split}). For TabPFN, with only three seeds, neither bias is clearly different from zero: $-0.002$ for CV (standard error 0.004) and $+0.006$ for the hold-out (standard error 0.006). For PR-AUC, the hold-out bias is positive for all three models, from $+0.032$ to $+0.043$ (\sref{sec:metrics-res}).

![Tuning effect (naive minus nested AUC) of LR and XGBoost by sample size and by positive rate, averaged over the other factors. TabPFN is not tuned, so its effect is zero and it is not drawn.](figures/fig_tuning.pdf){#fig:tuning}

The *tuning effect* is the naive-CV estimate minus the nested-CV estimate. It is $+0.018$ AUC for LR, $+0.017$ for XGBoost and zero for TabPFN, which is not tuned. In PR-AUC it is $+0.016$ for LR and $+0.011$ for XGBoost. It is three to four and a half times as large at $n=200$ as at $n=1000$, and it is larger when positives are rare (\fref{fig:tuning}). LR tunes one setting and XGBoost five, yet their effects are almost the same (RQ2). In naive CV the tuning effect partly cancels the training-size effect, which is why naive CV looks almost unbiased for XGBoost (gap $-0.003$) while nested CV looks pessimistic (gap $-0.021$). The split agrees: the estimator bias of naive CV is higher than that of nested CV by 0.018 for LR and 0.015 for XGBoost, close to the tuning effect.

## How far a single estimate is from the truth {#sec:spread}

| Estimator | Mean gap | SD | % off by $>0.05$ |
|---|---|---|---|
| $n=200$ |  |  |  |
| Naive CV | $-0.0092$ | 0.0718 | 35.7 |
| Nested CV | $-0.0295$ | 0.0739 | 40.2 |
| Hold-out | $-0.0166$ | **0.1022** | **55.6** |
| $n=500$ |  |  |  |
| Naive CV | $-0.0126$ | 0.0373 | 14.1 |
| Nested CV | $-0.0225$ | 0.0413 | 18.2 |
| Hold-out | $-0.0156$ | **0.0581** | **29.4** |
| $n=1000$ |  |  |  |
| Naive CV | $-0.0060$ | 0.0226 | 4.7 |
| Nested CV | $-0.0112$ | 0.0257 | 7.1 |
| Hold-out | $-0.0075$ | **0.0376** | **13.5** |

: Spread of the AUC gap by sample size and estimator (over all models and conditions together): mean, standard deviation, and share of estimates with an absolute gap above 0.05. Bold: highest SD and share at each $n$. The standard errors of the shares (clustered by seed) are at most 1.4 percentage points. {#tbl:spread}

![AUC gap (observed minus true) of single estimates at $n=200$, by model and estimator. Box: middle half of the estimates; line: median; white dot: mean; whiskers: 5th to 95th percentile; grey band: $\pm0.05$.](figures/fig_spread.pdf){#fig:spread}

The average gap is small, but a single estimate can be far off (\tref{tbl:spread}, \fref{fig:spread}). At $n=200$, the standard deviation of the AUC gap is about 0.07 for naive and nested CV and 0.10 for the hold-out. This is much larger than the mean gap. The share of estimates that are off by more than 0.05 is 36% for naive CV, 40% for nested CV and 56% for the hold-out. More data helps: at $n=1000$ these shares are 5%, 7% and 14%.

This spread is mostly random variation between replications, not a difference between conditions. The spread within one condition is already at least 94% of the total spread. The hold-out varies the most, 1.4 to 1.7 times as much as naive CV. Rare positives make every estimator much less precise: at a 5% rate and $n=200$, 62% to 75% of the estimates are off by more than 0.05 (RQ4).

## Choosing the wrong model {#sec:choice}

| Wrong choice | Naive CV | Nested CV | Hold-out |
|---|---|---|---|
| All three models |  |  |  |
| Best of 3 models | 38.9% | **25.3%** | 35.7% |
| Two models at a time |  |  |  |
| TabPFN vs LR | 20.7% | **10.1%** | 17.7% |
| TabPFN vs XGBoost | 27.7% | **18.4%** | 25.1% |
| XGBoost vs LR | 30.9% | 31.4% | 34.8% |

: How often each estimator chooses wrongly by AUC, in percent of replications: the winner among all three models (first row), or the order of two models (other rows). Lower is better. The truly better model is TabPFN over LR in 95.8% of replications, TabPFN over XGBoost in 92.6% and XGBoost over LR in 64.8%. Bold: clearly the lowest in the row. All standard errors (clustered by seed) are at most 1.1 percentage points. {#tbl:choice .tight}

Nested CV picks the wrong winner least often. The three models are ranked with each estimator, and the winner is compared with the truly best model. The winner is wrong in 25% of the replications with nested CV, 36% with the hold-out and 39% with naive CV (\tref{tbl:choice}). Always choosing TabPFN would be wrong in only 11%.

![How often the best of the 3 models is missed, by sample size (left) and by positive rate (right). Lower is better. Nested CV is wrong least often at every level.](figures/fig_choice.pdf){#fig:choice}

Rare positives make wrong choices more frequent (\fref{fig:choice}), and a larger sample does not always help: naive CV is wrong less often at $n=500$ than at $n=1000$. The order of the estimators does not depend on the shape of the rule: nested CV is wrong least often (24% to 26% under the three rules) and naive CV most often (38% to 41%, against 31% to 38% for the hold-out) (RQ4).

## Pooled and fold-wise AUC {#sec:pooled}

| Quantity | Pooled AUC | Fold-wise AUC |
|---|---|---|
| Mean AUC gap of nested CV |  |  |
| LR | $-0.024$ | $-0.006$ |
| XGBoost | $-0.019$ | $-0.010$ |
| TabPFN | $-0.015$ | $-0.006$ |
| Tuning effect |  |  |
| LR | $+0.019$ | $+0.006$ |
| XGBoost | $+0.017$ | $+0.013$ |
| Wrong choice among 3 models (%) |  |  |
| Naive CV | 39.6 | 34.0 |
| Nested CV | 24.5 | 23.7 |
| Hold-out | 38.8 | 38.8 |

: Pooled against fold-wise AUC on seeds 0 to 9 (1080 replications per model). Standard errors (clustered by seed) are at most 0.005 for the AUC rows and 2.5 percentage points for the wrong choices. The hold-out has no folds, so its value is the same in both columns. {#tbl:pooled}

The main results pool the out-of-fold predictions of the five folds and compute one AUC. Pooling predictions across folds is known to bias the estimated AUC (Forman and Scholz, 2010; Airola et al., 2011). To measure the effect of this choice, seeds 0 to 9 were rerun for all three models (1080 replications per model), and the pooled AUC was compared with the mean of the five fold AUCs (\tref{tbl:pooled}). Fold-wise averaging moved the mean gap of nested CV from $-0.024$ to $-0.006$ for LR, from $-0.019$ to $-0.010$ for XGBoost and from $-0.015$ to $-0.006$ for TabPFN. Nested CV still picked the wrong winner least often (23.7%, against 34.0% for naive CV and 38.8% for the hold-out), but its advantage over naive CV fell from 15.0 to 10.3 percentage points.

## PR-AUC and the other metrics {#sec:metrics-res}

![Mean PR-AUC gap by sample size, one panel per positive rate (averaged over models). The gap of the hold-out is positive and large where positives are rare, and it falls as $n$ grows.](figures/fig_prauc.pdf){#fig:prauc}

Unlike ROC-AUC, PR-AUC is overstated by the hold-out, for all three models (mean gap $+0.023$ to $+0.029$). The mean gaps of naive and nested CV are close to zero. The optimism of the hold-out is largest with small samples and rare positives. At a 5% rate it is $+0.100$ at $n=200$ and $+0.032$ at $n=1000$ (\fref{fig:prauc}). The samples in these conditions have a positive rate of exactly 5% (\sref{sec:design}), so the sample's positive rate is not the cause. All three models behave alike (RQ3).

![Bias (sample minus population value) of the average precision (left) and of the ROC-AUC (right) of an evaluation set, by the number of positives in the set, for two scores: the true probability and a weaker score with a population AUC of 0.78.](figures/fig_apbias.pdf){#fig:apbias}

A likely cause is that average precision is biased upwards when the evaluation set has few positives. To show this without any model error, simulated evaluation sets of 60, 150 and 300 customers, which are the hold-out sizes for $n=200$, 500 and 1000, were scored with two scores of known quality: the true probability, and a weaker score with an AUC of 0.78, similar to the fitted models. For the weaker score, the bias is about $+0.10$ with 3 or 4 positives and almost zero with 100 or more (\fref{fig:apbias}); ROC-AUC shows no such bias. This matches the observed gaps: a hold-out at $n=200$ and a 5% rate has 3 positives and a gap of $+0.100$. With the true probability as the score, the bias is smaller.

The probability metrics show mostly positive gaps, that is observed scores worse than the true ones, as ROC-AUC does. The Brier-score gaps lie between $+0.000$ and $+0.004$ and the log-loss gaps between $-0.001$ and $+0.015$, with the hold-out the most pessimistic. The gaps of F1 and accuracy are small, below 0.015 in absolute value for every model and estimator.

A regression of the PR-AUC gap on the same factors (\sref{sec:analysis}, \tref{tbl:regpr}) confirms that the optimism comes mainly from the hold-out and from rare positives: the hold-out gap is about 0.04 higher at a 5% rate than at 25%, and it falls as the sample grows.

## Robustness {#sec:robust}

**Alternative truth.** The main design uses a hand-written rule and not a logistic regression, because a logistic regression that generates the labels favors LR by construction: LR then has the same form as the truth. For this reason the logistic truth is only a secondary check, and its advantage for LR is a limitation (\sref{sec:validity}). In it, the rule was replaced with a logistic regression fitted to the churn labels. As expected, LR is then truly best more often (13% of the replications, against 4% in the main design). The main findings still held: the nine mean AUC gaps range from $-0.002$ to $-0.026$ (main design $-0.003$ to $-0.026$), the tuning effect is $+0.018$ for LR and $+0.019$ for XGBoost, and nested CV picks the wrong winner in 24% of the replications (main design 25%). Naive CV and the hold-out swap places in model choice, so these two should not be ranked against each other; both remain clearly worse than nested CV.

**Alternative weights.** The weights of the rule were changed in three ways and 24 conditions were repeated, each compared with the main design on the same conditions (\tref{tbl:variants}). The findings held: nested CV picks the wrong winner in 31% to 37% of the replications (35% in the main design), the tuning effect stays between $+0.020$ and $+0.026$, and at $n=200$ the share of estimates off by more than 0.05 is 41% to 46% for the CV estimators and 58% to 62% for the hold-out. Differences smaller than about 0.005 should not be interpreted, because this subset is small.

**Weaker signal.** The best possible AUC was lowered from 0.85 to 0.75 and the same 24 conditions were repeated. The true AUC falls to 0.70 for LR, 0.67 for XGBoost and 0.71 for TabPFN. The findings held and the mean gaps hardly change, but a single estimate becomes less reliable: at $n=200$ the share of estimates off by more than 0.05 rises from 44% to 54% for naive CV, from 47% to 55% for nested CV and from 62% to 67% for the hold-out. Model choice is also harder: nested CV picks the wrong winner in 44% of the replications instead of 35%. Naive CV for XGBoost turns positive ($+0.009$), in line with the unstable sign of naive CV noted above.

| Check | Largest change | Same sign |
|-----------------|----------|----------|
| Fitted-LR truth | 0.002 | 8 of 8 |
| Equal weights | 0.006 | 7 of 8 |
| Reversed weights | 0.008 | 6 of 8 |
| Sparse weights | 0.003 | 8 of 8 |
| Weaker signal | 0.010 | 7 of 8 |

: Largest change in a mean AUC gap and the number of gaps (of 8) that keep their sign under each check, compared with the main design on the same conditions (all conditions for the fitted-LR truth, the same 24 conditions and seeds 0 to 39 for the others). {#tbl:robust-change .tight}

| Finding | Weights | Weak signal | Fitted truth | Real data |
|----------------------|-----------|-----------|-----------|-----------|
| Tuning effect positive | held | held | held | held |
| Nested CV wrong least often | held | held | held | held |
| Hold-out PR-AUC optimistic | held | held | held | held |
| Mean AUC gaps negative | **mostly** | **mostly** | held | **Telco only** |
| Hold-out picks wrong less often than naive CV | held | held | **reversed** | **mixed** |
| Often off by $>0.05$ | held | held | held | held |

: Which findings held under the four checks: other rule weights, a weaker signal, the fitted-LR truth and real data. Bold: findings that did not fully hold. {#tbl:robust-summary .tight}

\tref{tbl:robust-change} shows how far each check moves the eight mean AUC gaps (three models, with nested CV counted once for TabPFN), and \tref{tbl:robust-summary} summarizes which findings held under each check. The signs agree except where the gap is close to zero: naive CV for XGBoost under the equal weights, the reversed weights and the weaker signal, and naive CV for LR under the reversed weights.

| Estimator | LR | XGBoost | TabPFN |
|---|---|---|---|
| Simulation |  |  |  |
| Naive CV | $-0.008$ | $-0.003$ | $-0.017$ |
| Nested CV | $-0.026$ | $-0.021$ | $-0.017$ |
| Hold-out | $-0.013$ | $-0.016$ | $-0.011$ |
| Credit |  |  |  |
| Naive CV | $\mathbf{+0.011}$ | $\mathbf{+0.008}$ | $-0.007$ |
| Nested CV | $-0.001$ | $-0.004$ | $-0.007$ |
| Hold-out | $\mathbf{+0.007}$ | $-0.004$ | $-0.005$ |
| Telco |  |  |  |
| Naive CV | $-0.001$ | $-0.005$ | $-0.009$ |
| Nested CV | $-0.017$ | $-0.012$ | $-0.009$ |
| Hold-out | $0.000$ | $-0.007$ | $-0.005$ |

: Mean AUC gap in the simulation and on the two real datasets (240 replications per model on each real dataset): observed minus true (simulation) or minus reference score (real data). Bold: positive gaps. {#tbl:real-gap .tight}

| Model and $n$ | Simulation | Credit | Telco |
|---|---|---|---|
| LR |  |  |  |
| $n=200$ | $+0.033$ | $+0.019$ | $+0.027$ |
| $n=1000$ | $+0.008$ | $+0.004$ | $+0.007$ |
| XGBoost |  |  |  |
| $n=200$ | $+0.028$ | $+0.024$ | $+0.015$ |
| $n=1000$ | $+0.008$ | $+0.006$ | $+0.002$ |

: Tuning effect (naive minus nested AUC) by model and sample size. {#tbl:real-tuning .tight}

| Estimator | Simulation | Credit | Telco |
|---|---|---|---|
| SD of the AUC gap, $n=200$ |  |  |  |
| Naive CV | 0.072 | 0.059 | 0.038 |
| Nested CV | 0.074 | 0.059 | 0.040 |
| Hold-out | 0.102 | 0.087 | 0.069 |
| Off by more than 0.05, $n=200$ (%) |  |  |  |
| Naive CV | 36 | 39 | 21 |
| Nested CV | 40 | 39 | 30 |
| Hold-out | 56 | 53 | 46 |
| Wrong choice among 3 models, all $n$ (%) |  |  |  |
| Naive CV | 38.9 | 45.8 | 65.0 |
| Nested CV | **25.3** | **32.1** | **34.2** |
| Hold-out | 35.7 | 47.7 | 56.7 |

: Reliability of single estimates and of model choice. Bold: lowest rate of wrong choice for each dataset. {#tbl:real-single .tight}

## Real data {#sec:real}

Most findings reappear on real data, but the values of the mean gaps do not. The real-data check (RQ5) uses the same models, estimators and metrics on the Taiwan credit default data (30,000 clients, 22.1% defaults) and, as a secondary check, on the Telco churn data (\sref{sec:real-methods}). The true performance is replaced by the reference score of the final model on a held-out 30% of the rows, which is itself uncertain: its standard error is about 0.007 AUC for credit and 0.011 for Telco. A mean gap of that size cannot be interpreted on its own, and the check is one of direction, not a replication of the simulation numbers (\tref{tbl:real-gap}, \tref{tbl:real-tuning} and \tref{tbl:real-single}).

Several patterns of the simulation appear on both datasets. The tuning effect is positive for LR and XGBoost at every sample size and shrinks with $n$ (credit $+0.019$ and $+0.024$ at $n=200$, $+0.004$ and $+0.006$ at $n=1000$; \fref{fig:real-tuning}).

![Share of AUC estimates more than 0.05 from the truth (simulation) or from the reference score (real data) at $n=200$.](figures/fig_real_misses.pdf){#fig:real-misses}

A single estimate at $n=200$ is far from the reference: the standard deviation of the AUC gap is 0.06 for CV and 0.09 for the hold-out on credit, and 39% to 53% of the estimates miss by more than 0.05 (\fref{fig:real-misses}); at $n=1000$ the share is 1% for the CV estimators and 13% for the hold-out.

Nested CV also picks the wrong model least often (32% on credit and 34% on Telco, against 46% and 65% for naive CV; \fref{fig:real-choice}). The hold-out PR-AUC gap is positive and falls with the sample size (credit $+0.038$ at $n=200$, $+0.023$ at $n=500$, $+0.011$ at $n=1000$; Telco $+0.024$, $+0.015$, $+0.004$).

![Mean AUC gap by sample size and estimator in the simulation and on the two real datasets, averaged over models. On the real datasets, differences smaller than the uncertainty of the reference score cannot be interpreted: about $\pm0.014$ (credit) and $\pm0.022$ (Telco) (1.96 standard errors of the reference AUC).](figures/fig_real_gap.pdf){#fig:real-gap}

Two things differ. Not all mean AUC gaps are negative on credit: naive CV is optimistic for LR ($+0.011$) and XGBoost ($+0.008$), and nested CV is within 0.007 of zero, so the strong pessimism of nested CV in the simulation does not appear there. This is no larger than the uncertainty of the reference score, so it cannot be said whether it is a real difference. On Telco, whose covariates are those of the simulation, the signs agree: all nine mean gaps are negative or zero and nested CV is the most pessimistic for LR and XGBoost (\fref{fig:real-gap}). The rate of wrong model choice is higher on real data, 60% to 81% at $n=200$ on credit, partly because the three models are closer to each other there and the reference ranking is itself uncertain.
