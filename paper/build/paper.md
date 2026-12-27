---
title: 'When Do Common Evaluations Deceive?'
subtitle: 'A Simulation Study and Real-Data Check of Performance Estimation for Logistic Regression, XGBoost and TabPFN on Imbalanced Binary Data'
running-title: 'When Do Common Evaluations Deceive?'
running-right: 'Petr Datsenko · December 2026'
author-block: 'Petr Datsenko\textsuperscript{1}'
affiliation-block: '\textsuperscript{1}Middle East Technical University'
keywords: ['performance estimation', 'cross-validation', 'nested cross-validation', 'imbalanced classification', 'simulation study']
abstract: |
  A model's observed performance is only an estimate. This study asks how far it is from the true performance (on new data) for logistic regression (LR), XGBoost and TabPFN (a pretrained model that needs no tuning). Churn labels are simulated for real customers, so the true performance is known exactly. Over 108 conditions with 200 to 1000 customers per sample, three estimators are compared: naive cross-validation (CV), which tunes and scores on the same folds; nested CV, which repeats the tuning inside each training part; and a 70/30 hold-out.

  First, the average error is small: observed AUC was 0.003 to 0.026 below the true AUC, although naive CV scored 0.017 to 0.018 higher than nested CV for the tuned models. A large part of the shortfall of nested CV came from pooling the predictions of the folds before the AUC was computed. Second, a single estimate is often far off: with 200 customers, 36% to 56% of the estimates were wrong by more than 0.05 AUC. Third, nested CV picked the wrong winner least often (25%, against 39% for naive CV and 36% for the hold-out), mainly in comparisons with the untuned TabPFN. With 5% positives, the hold-out overstated PR-AUC by 0.03 to 0.10.

  These patterns reappeared on two real datasets, with some sign differences. The results rest on simulated rules and a limited real-data check.
---

# Introduction {#sec:intro}

Models for binary classification are developed in a competition for the best one. Companies and research groups compare candidate models, and claims that one of them is the best usually rest on a single estimate of its performance, computed from the data at hand. In practical situations, with small samples, imbalanced classes and hyperparameters tuned on the same data, it is rarely examined how reliable such a result is. This paper examines whether the results reported for binary classification can be trusted.

This study was motivated by an earlier course project, in which crashes reported for vehicles with automated driving systems were analyzed and the circumstances associated with reported injury were examined. Injury was rarely observed: it was recorded in 178 of 1,716 modelling rows, or about 10%. With so few positive cases, it was unclear how far results obtained from such data could be relied on. A more general question was thereby raised: under which conditions is a reliable result given by the evaluation of a binary classifier on imbalanced data? Because the true performance cannot be observed for real outcomes such as these, the question is examined here with simulated labels.

A classifier is evaluated before it is used. The number that is reported, whether the accuracy, the area under the ROC curve (AUC) or another metric, is not the performance of the model on future data but an estimate of it, computed from the data at hand. The most common estimators are a single hold-out split, $k$-fold cross-validation (CV) and, when hyperparameters are tuned, CV in which the same folds select the settings and score the result. How far such an estimate can be from the truth, and under which conditions, matters well beyond the report: it decides which model is deployed and whether a reported improvement is real.

Several features of practical problems make the estimate unreliable. Samples are often small, classes are imbalanced, many candidate variables carry no signal, and models differ in how many settings the analyst must choose: one for regularized logistic regression (LR), several for gradient-boosted trees such as XGBoost (Chen and Guestrin, 2016), and none for TabPFN, a pretrained transformer that predicts directly from the training table (Hollmann et al., 2025). Every chosen setting is a place where an estimate can become optimistic (higher than the true value), because scoring a model on the folds that selected its hyperparameters gives a biased estimate (Varma and Simon, 2006; Cawley and Talbot, 2010). Under class imbalance, accuracy and the ROC curve can look favorable while the minority class is poorly predicted (Saito and Rehmsmeier, 2015).

These errors are hard to study on real data, because the true performance of a model is unknown there: a hold-out score is only another variable estimate. They can be measured when the data-generating process is known. In a simulation, the exact performance of a fitted model on new data can be computed from the known probabilities, and the distance between an estimate and that value can be studied directly, for each estimator and each condition. Existing work does not cover this setting (\sref{sec:bg-gap}).

This is studied here in a semi-synthetic simulation. The covariates are the 7043 real customers of the Telco churn data, and the outcome is simulated from a hand-written probability rule, so that the true probability of churn is known for every customer. True performance is computed on customers that the model never saw. The sample size, the number of irrelevant columns, the positive rate and the shape of the rule are varied, each model is evaluated with cross-validation, nested CV and a hold-out split, and each estimate is compared with the exact true value. A check on two real datasets, where the truth is replaced by a large reference set, shows which patterns survive outside the simulation. Five research questions are addressed:

- **RQ1** How large is the gap (observed minus true performance) for each model and estimator, and how does it depend on the sample size, the number of irrelevant columns, the positive rate and the shape of the true rule?
- **RQ2** How much of the gap is due to tuning on the scoring folds, and does it differ between a model with one tuned hyperparameter (LR), several (XGBoost) and none (TabPFN)?
- **RQ3** How do the gaps differ between metrics, in particular ROC-AUC, PR-AUC and the probability metrics under imbalance?
- **RQ4** How far is a single estimate typically from the truth, and how often does an estimator pick the wrong model?
- **RQ5** Do the main patterns appear on real data, where the truth is replaced by the score on a large reference set?

## Hypotheses {#sec:hyp}

The literature suggests the following expectations, one for each research question. The study is descriptive: it reports the size and direction of each effect and does not test the hypotheses with significance tests (\sref{sec:analysis}).

- **H1** Naive CV is optimistic for the tuned models, so its gap is positive. The hold-out is pessimistic, because it trains on only 70% of the sample. Gaps are larger with smaller samples, more irrelevant columns and fewer positives.
- **H2** The tuning effect is positive for LR and XGBoost, larger for XGBoost because it has more settings to tune, and zero for TabPFN.
- **H3** PR-AUC and the threshold-based metrics are biased more and vary more than ROC-AUC when positives are rare.
- **H4** At small sample sizes a single estimate is often far from the truth, the hold-out varies the most, and nested CV picks the wrong model least often.
- **H5** The same patterns appear on real data, in the same direction.

## Scope {#sec:scope}

The study covers binary classification with three models (LR, XGBoost, TabPFN), three estimators (naive CV, nested CV, hold-out) and six metrics. The sample sizes are 200, 500 and 1000 customers, the positive rates 50%, 25% and 5%, and all simulated customers come from one dataset (Telco churn). The real-data check adds the Taiwan credit default data. It does not cover other kinds of data, other tuning or splitting schemes (for example repeated CV), regression or more than two classes, and sample sizes beyond 1000.

## Contributions and outline

The study makes the following contributions:

1. A simulation design with exactly known true performance: real covariates, hand-written churn rules with a fixed best possible AUC of 0.85, a truth pool (customers set aside to compute true performance) disjoint from the training customers, and 8640 replications for each of the three models (\sref{sec:methods}).
2. A measurement of the gap for three estimators and six metrics, including the tuning effect (naive CV minus nested CV): about $+0.017$ to $+0.018$ AUC for LR and XGBoost and none for TabPFN, and a split of the gap into a training-size effect (the loss from training on less than all the data) and an estimator bias (the average error that remains), on all 108 conditions (Sections \ref{sec:gap} and \ref{sec:decomp}).
3. Evidence that a single estimate misses by much more than the average bias, that the hold-out varies the most, and that nested CV picks the wrong model least often among the estimators compared (Sections \ref{sec:spread} and \ref{sec:choice}).
4. Robustness checks against three alternative weightings of the rule, a weaker signal (best possible AUC 0.75) and a truth based on a fitted logistic regression (\sref{sec:robust}).
5. A check of the main patterns on two real datasets, Taiwan credit default and Telco churn, against a held-out reference set (\sref{sec:real}).

The remainder of the paper is organized as follows. \sref{sec:background} introduces the estimators, the metrics and the related work. \sref{sec:methods} describes the data, the design and the analysis. \sref{sec:results} presents the results, \sref{sec:discussion} discusses their implications, and \sref{sec:validity} examines threats to validity. \sref{sec:conclusion} concludes.


# Background and related work {#sec:background}

This section introduces the estimators of performance (\sref{sec:bg-est}), the metrics and why imbalance matters for them (\sref{sec:bg-metrics}), the three models (\sref{sec:bg-models}), the use of simulation with known truth (\sref{sec:bg-sim}), and the gap in related work that the study addresses (\sref{sec:bg-gap}).

## Estimating performance {#sec:bg-est}

The performance of a fitted model on new data can be estimated by holding out part of the data (hold-out), or by cross-validation, which rotates the held-out part so that every observation is predicted by a model that did not see it (Arlot and Celisse, 2010; Raschka, 2020). Each fold model is trained on a fraction of the data, so CV estimates the performance of models trained on that fraction rather than of the final model fitted to all the data; what exactly cross-validation estimates is itself subtle (Bates et al., 2024). The fraction makes CV pessimistic (below the true value) when the final model uses all the data.

When hyperparameters are tuned on the same folds that score the result, the best of several variable scores is reported, and the estimate is optimistic. Varma and Simon (2006) showed that this bias can be large, and Cawley and Talbot (2010) described it as over-fitting in model selection. Nested CV, in which the whole tuning step is repeated inside each outer training part, is the recommended remedy (Varma and Simon, 2006; Raschka, 2020; scikit-learn developers, n.d.). Wainer and Cawley (2021) qualify this on 115 binary datasets. Nested CV is often more than is needed to select a classifier: cheaper flat CV (here called naive CV) usually selects an algorithm of similar quality when the algorithms have few hyperparameters. The two effects work in opposite directions: training on a fraction of the data makes CV pessimistic, and selection makes it optimistic.

Variability is a separate problem. Dietterich (1998) and Nadeau and Bengio (2003) showed that naive tests on CV results are over-confident, because folds overlap and estimates are correlated. Kapoor and Narayanan (2023) document how leakage, for example preprocessing fitted before the split, produces unreliable results in machine-learning-based science; all preprocessing is therefore fitted inside the training folds.

## Metrics under imbalance {#sec:bg-metrics}

Under class imbalance, accuracy and ROC curves can look favorable while the minority class is poorly predicted; Saito and Rehmsmeier (2015) argue that the precision-recall plot is more informative than the ROC plot in this case. Metrics that need a threshold, such as accuracy and F1, also depend on where the threshold is set. The Brier score and the log loss measure the quality of the predicted probabilities and need no threshold. ROC-AUC and PR-AUC are therefore reported as ranking metrics, the Brier score and the log loss as probability metrics, and F1 and accuracy as threshold metrics.

## The models {#sec:bg-models}

Logistic regression is the standard linear baseline for binary classification; with an L2 penalty it has one setting to choose, the penalty strength. Gradient-boosted trees such as XGBoost (Chen and Guestrin, 2016) are usually regarded as the strongest models for tabular data (Grinsztajn et al., 2022) and have several settings to choose. TabPFN is a pretrained transformer that predicts directly from the training table and needs no tuning (Hollmann et al., 2025). The three models therefore differ mainly in how many settings the analyst must choose.

They also differ in what they assume. Logistic regression assumes that the log-odds are linear in the features; the assumption is strong but explicit and can be checked. XGBoost assumes almost nothing about the shape of the relation and can learn interactions, but it needs enough data and tuning to avoid overfitting. TabPFN assumes no functional form either, but its predictions approximate a Bayesian posterior under the synthetic prior it was pretrained on, which favors small tables with few relevant and many irrelevant features and simple structure. Its assumption is therefore implicit: it holds when the data resemble that prior, and it cannot be tested directly. In computation, TabPFN keeps the whole training table as context, so a single fit is more expensive than for the other two and grows with the table, and it needs a GPU for larger tables; but it requires no tuning, which removes the repeated fits of a search.

## Simulation with known truth {#sec:bg-sim}

Exact true performance is available only when the data-generating process is known. Morris et al. (2019) give the ADEMP framework for planning and reporting simulation studies, which this study follows. A common way to keep realistic covariates is to resample real covariates and simulate only the outcome, often called plasmode simulation; Stolte et al. (2025) compare it with fully parametric simulation for comparing classification methods.

## Related work and gap {#sec:bg-gap}

The studies above examine estimators on real datasets, where true performance is unknown, or in narrow settings. As far as a limited search shows, none has measured the distance between observed and exact true performance for LR, XGBoost and TabPFN together, across several estimators (CV, nested CV, hold-out) and controlled conditions (sample size, irrelevant variables, imbalance, shape of the true rule). This is the gap the present study addresses.


# Data and methods {#sec:methods}

The experiment simulates churn labels for real customers, fits three models to samples of these customers, estimates the performance of each fitted model in three ways, and compares each estimate with the exact performance of the same model on customers it never saw. \sref{sec:pools} describes the customers, \sref{sec:rule} the rule that generates churn, \sref{sec:design} the design, \sref{sec:models} the models, \sref{sec:estimators} the three estimators, \sref{sec:truth-metrics} the true performance and the metrics, \sref{sec:real-methods} the check on real data, \sref{sec:analysis} the analysis and \sref{sec:compute} the computing environment.

## Customers and pools {#sec:pools}

The covariates are the 7043 customers of the Kaggle Telco Customer Churn dataset (Telco Customer Churn, n.d.). The data were cleaned once: the customer identifier was dropped, TotalCharges was converted to a number (11 blank values, all for customers with tenure 0, were set to 0), the levels "No internet service" and "No phone service" were merged into "No", and binary columns were coded 0/1. Encoding gives 23 numeric columns from 19 predictors.

The customers are split once, stratified on the original churn label and with a fixed seed, into a *training pool* (70%: 4930 customers) and a *truth pool* (30%: 2113 customers). The split is the same for every condition, replication and model. Training samples are drawn only from the training pool, and true performance is computed only on the truth pool, so true performance is always the performance on customers the model has never seen.

## The churn rule {#sec:rule}

Only the covariates of the real data are used; churn is simulated. For every customer a hand-written rule computes a score from five facts about the customer, taken from real columns (\tref{tbl:rule}). Nothing is fitted to the real churn labels, which serve only to stratify the pool split.

| Fact | Column | Points |
|---|---|---|
| Month-to-month contract | both contract indicators are 0 | 1.0 |
| Short tenure | tenure under 12 months | 0.8 |
| Fiber optic internet | InternetService = Fiber optic | 0.5 |
| No tech support | TechSupport_Yes = 0 | 0.4 |
| High monthly charges | above the median | 0.3 |

: Facts and points of the additive churn rule. {#tbl:rule}

The score is passed through the logistic function, and the label is drawn from the resulting probability:

$$p(x)=\operatorname{expit}(s\cdot\mathrm{score}(x)+b),\qquad y\sim\text{Bernoulli}(p(x)).$$

The logistic function is the usual link for binary outcomes and lets the points be read on the log-odds scale. A probit link has a very similar shape and would be expected to change little. The complementary log-log link is asymmetric and might give different results, especially at low positive rates. Neither was tested. Because LR uses the same link, this choice may favor LR slightly.

Two constants are set once per condition by bisection on the whole Telco pool: the *shift* $b$ gives the target mean of $p(x)$, which is the *positive rate*, and the *strength* $s$ multiplies all points until the best possible AUC, the AUC of $p(x)$ itself, which no model can exceed, equals 0.85. The best possible AUC is therefore the same in every condition, so differences between conditions do not come from signal strength. The code stops with an error if the target rate and the best possible AUC are not reached within 0.001.

Three versions of the rule are used. In the *additive* version the points just add up. The *interaction* version adds 0.8 points for month-to-month contracts with short tenure and 0.8 points for fiber optic with high charges. The *if-then* version is a small table with points 2.0 for a month-to-month contract with short tenure, 1.0 for a month-to-month contract with fiber optic or no tech support, 0.5 for any other month-to-month contract, 0.5 for fiber optic without tech support under another contract, and 0 for everyone else. The other 17 of the 23 real columns, and the irrelevant columns introduced below, carry no signal in any version.

A logistic regression fitted to the Telco churn labels is not used as the main truth, for three reasons. When the truth is a logistic regression, a logistic regression is the correct model and the comparison with XGBoost and TabPFN is tilted before any data are drawn. A fitted truth also ties the simulation to the real data, which weakens any later comparison with them. And a fitted formula is not needed for the research questions: they require only that the true probability is known and that the settings cover a relevant range. The weights of the hand-written rule are design values, not estimates. No truth is neutral between model families, so three versions are used and the results under the fitted truth are reported separately (\sref{sec:robust}).

## Design {#sec:design}

Four factors are varied (\tref{tbl:factors}), which gives $3\times 4\times 3\times 3=108$ conditions, each replicated 80 times (seeds 0 to 79).

| Factor | Levels |
|---|---|
| Sample size $n$ | 200, 500, 1000 (4%, 10%, 20% of the training pool) |
| Irrelevant columns $k$ | 0, 10, 50, 200 |
| Positive rate | 50%, 25%, 5% |
| Churn rule | additive, interaction, if-then |

: Experimental factors. {#tbl:factors}

In a replication, $n$ distinct customers are drawn without replacement from the training pool, and their labels are drawn from the rule. $k$ independent standard normal columns are then appended as *irrelevant columns*. The seed fixes the customers and the labels, and the irrelevant columns are drawn afterwards, so the four values of $k$ for one seed share the same customers and labels. Within a replication every model sees the same training data, the same folds and the same hold-out split.

The number of positives of a sample is random, with one exception. Five-fold cross-validation needs about two positives per fold, so a sample must have at least 10. The folds used for tuning are smaller: at $n=200$ and a 5% rate, each outer training part of nested CV holds 8 positives and the training part of the hold-out holds 7, so some inner folds hold only one positive. At $n=200$ and a 5% positive rate the number of positives has mean 10.0 and standard deviation about 3, so 45% of the random draws would fall below 10 (at $n=500$ and 5% the share is 0.02%, and in every other condition it is below 0.01%). Skipping those draws would keep only samples with 12.4 positives on average, a positive rate of 6.2% instead of 5%, because the samples would be selected on their outcome; this inflates metrics that depend on the positive rate, such as PR-AUC, which is computed against the truth at the population rate. In a condition where a random draw would fall below 10 positives in more than 1% of the cases, the number of positives is therefore fixed at its expected value, the nearest integer to $n$ times the rate, by repeating the draw on the same random stream until that count is reached. This samples the natural distribution of the data given the count. Only $n=200$ at 5% qualifies, with exactly 10 positives (5.0%) in every sample. In every other condition the draw is unchanged, and no replication is skipped, so all 8640 planned replications are available for each model.

## Models and tuning {#sec:models}

The three models differ in the number of settings that are tuned (\tref{tbl:models}). The inputs of LR are the cube root of TotalCharges and then standardized columns, with all preprocessing fitted inside the training folds only. XGBoost and TabPFN receive the encoded columns without these transforms. All other settings of the models keep their library defaults.

| Model | Tuned setting | Values tried |
|----------------|------------------|:---------------------|
| LR (L2) | penalty strength $C$ | 0.001, 0.01, 0.1, 1, 10 |
| XGBoost | max_depth | 2, 3, 4, 6 |
| | learning_rate | 0.03, 0.1, 0.3 |
| | n_estimators | 100, 300 |
| | subsample | 0.7, 1 |
| | colsample_bytree | 0.5, 1 |
| TabPFN | none (defaults) | -- |

: Models and tuned settings. LR tries all 5 values and XGBoost 8 random draws of 96 combinations; both select by ROC-AUC in 5-fold stratified CV. {#tbl:models .here .grouped}

**Choice of the tuning settings.** The settings were fixed by design and were not optimised for these data. For LR, the L2 penalty, the scikit-learn default, is used: it shrinks coefficients without removing columns, and only its strength $C$ is tuned. Some penalty is needed because with 200 irrelevant columns there are more columns (223) than customers at $n=200$. The values of $C$ are spaced by factors of ten around the default of 1, with more room towards stronger penalties, which suit small samples with many irrelevant columns. For XGBoost, the five tuned settings control the size of each tree, the step size, the number of trees and the sampling of rows and columns. The library defaults are among the values tried. Eight random combinations are drawn to limit computing time, since each one is refitted in every inner and outer fold. Configurations are selected by ROC-AUC because it is the main metric of the study and needs no classification threshold. Average precision was not used for selection, as it is biased when a fold holds very few positives (\sref{sec:metrics-res}). Five folds leave about two positives per fold in the smallest samples. TabPFN is used without tuning, as its authors intend (Hollmann et al., 2025).

These choices limit the results. An L1 penalty, which can remove irrelevant columns, a larger XGBoost search or selection by log loss might give different tuning effects and model rankings; none of these was tested.

## Estimators of performance {#sec:estimators}

*Observed performance* is what a practitioner would compute from the $n$ training customers. Three estimators are compared, all with stratified folds:

- **Naive CV.** The configuration chosen by the 5-fold search is scored by 5-fold CV on the same folds that chose it, which is how CV is usually reported after tuning. For TabPFN, which has nothing to select, it is plain 5-fold CV.
- **Nested CV.** An outer 5-fold CV, with the whole tuning step (itself 5-fold) repeated inside each outer training part. After tuning, the model of each outer fold is refit on the whole outer training part, that is on 80% of $n$. For TabPFN it equals naive CV.
- **Hold-out.** A stratified 70/30 split: the model is tuned (5-fold) and fitted on the 70% and scored once on the remaining 30%.

For both CV estimators, the out-of-fold predictions of all $n$ customers are pooled and each metric is computed once on them, instead of averaging over folds. The models in naive and nested CV are thus trained on 80% of $n$, and the hold-out model on 70%.

## True performance and metrics {#sec:truth-metrics}

The *true performance* of a model is that of the final model, fitted on all $n$ training customers with the same tuning, on the customers of the truth pool. Each truth customer enters twice, as a positive with weight $p(x)$ and as a negative with weight $1-p(x)$. Every metric is therefore the exact expectation under the known $p(x)$ over the truth pool, and no sampled labels are involved.

Six metrics are computed: ROC-AUC, PR-AUC (average precision), the Brier score, the log loss, F1 and accuracy. F1 and accuracy use the positive rate of the training sample as the threshold. ROC-AUC, PR-AUC, the Brier score and the log loss are primary; F1 and accuracy depend on a threshold, so they are secondary. The *gap* of an estimate is *observed minus true*: for a metric $M$, replication $r$ and estimator $e$,

$$g_{r,e}=\hat{M}_{r,e}-M_r,$$

where $\hat{M}_{r,e}$ is the estimate from the $n$ training customers and $M_r$ the true performance of the final model. For AUC, PR-AUC, F1 and accuracy a negative gap means that the evaluation is pessimistic; for the Brier score and the log loss, where lower is better, a positive gap means that it is pessimistic.

## Real-data check {#sec:real-methods}

To see whether the patterns appear when the truth is not known, the protocol is repeated on the Taiwan credit default data (Yeh and Lien, 2009; Default of Credit Card Clients, n.d.; 30,000 clients; 22.1% defaults; cleaned and dummy-coded) and, as a secondary check, on the Telco churn data. A stratified 30% of the rows is held out once as a reference set (9000 rows for credit and 2113 for Telco; one seed), and the remaining 70% is the pool. In each of 80 replications, three disjoint training samples of $n=200$, 500 and 1000 rows are drawn at random from the pool with their natural number of positives, which is never below 10 at these rates. The same three models, tuning, estimators and metrics are applied as in the simulation. The *reference score* of a model is the score of the final model, trained on all $n$ rows, on the reference set, and the gap is the observed estimate minus this score. The reference score is itself an estimate: its standard error (Hanley and McNeil, 1982) is about 0.007 AUC for credit and 0.011 for Telco, and the same reference error is shared by all replications of a model and sample size, so it shifts the mean gaps but adds little to their spread. Samples of different seeds overlap, because the pools are small (21,000 and 4930 rows, of which one seed uses 1700, that is 8% and 34%), so the 80 replications are not independent and the standard errors are too small, more so for Telco. There are 240 replications per model on each dataset. The reference ranking of the models, and hence the rate of wrong model choice, is uncertain for the same reason. The training-size effect and the estimator bias cannot be separated on real data, since the true performance of the fold models is unknown.

## Analysis {#sec:analysis}

The gap is computed per replication and averaged with equal weight per replication, over replications. The runs of one seed share customers, so the standard errors and 95% intervals of the main, split, robustness and real-data results are clustered by seed (the two small experiments on mechanisms described below use simple standard errors): for a mean over $N$ replications from $G$ seeds,

$$\mathrm{SE}^2=\frac{G}{G-1}\sum_{s=1}^{G}\left(\sum_{r\in s}(g_r-\bar{g})\right)^2/N^2.$$

To see which factors move the AUC gap, it is regressed by ordinary least squares on the model, $\log(n/500)$, the number of irrelevant columns, $\log(\text{rate}/0.25)$ and the rule, main effects only, again with standard errors clustered by seed; the same regression is run for the PR-AUC, Brier-score and log-loss gaps. The spread of a single estimate is described by the standard deviation of the gap and the share of estimates with an absolute gap above 0.05. For model choice, the three models are ranked by AUC under each estimator and by true AUC in every replication, and it is reported how often the observed best model is not the true best one; ties are broken at random.

Two robustness analyses follow the same procedure. In the *sensitivity check*, three variants of the rule change its weights while keeping the same rates and best possible AUC: *equal* (all points equal to 1), *reversed* (the order of importance reversed) and *sparse* (no tech support and high charges removed). A fourth variant, *weak signal*, keeps the main weights and lowers the best possible AUC from 0.85 to 0.75. All four are run on 24 conditions (three rules, positive rates of 5% and 25%, $n\in\{200,1000\}$, $k\in\{0,50\}$) with seeds 0 to 39 (960 replications per model and variant). In the *alternative truth*, the churn probability is a logistic regression fitted to the Telco churn labels, in a linear version and in a curved version with a squared tenure term and a contract-by-monthly-charges interaction. It uses the same pools, estimators and 80 seeds, over 72 conditions ($n\in\{200,500,1000\}$, four values of $k$, three positive rates, two versions) with 5760 replications per model. Two small experiments isolate mechanisms: one scores simulated evaluation sets with a score of known quality to measure the bias of average precision and AUC by the number of positives, and one compares the pooled and the fold-wise AUC of plain LR in 5-fold CV (\sref{sec:metrics-res}, \sref{sec:validity}). The analysis is descriptive, and no significance tests are reported; a difference is called clear when it is more than two standard errors from zero. The meaning of bold is given in each table caption.

## Computing environment {#sec:compute}

All runs used the same code and configuration, with package versions pinned in a lock file: scikit-learn 1.9.1, XGBoost 3.4.1, TabPFN 9.2.0 and PyTorch 2.14.1 (Python 3.12.13 on the MacBook). The XGBoost results of the main run were produced on a Lenovo Legion 5 laptop (Ryzen 5 4600H, GTX 1650 Ti); all other runs, including TabPFN and the same-size and real-data checks, used a MacBook Pro with an Apple M5 chip (10 CPU cores, 10-core GPU) and 32 GB of memory. LR and XGBoost ran on the CPU in parallel single-threaded processes. Rerunning the same replications on the MacBook reproduced LR and TabPFN exactly, whereas XGBoost agreed only on average (mean difference below 0.001 AUC), so the results of the two machines are statistically but not bitwise equivalent. TabPFN ran in one process on the GPU through the PyTorch MPS backend. The logged wall-clock time of a replication, with all three estimators, averaged about 100 s for LR and XGBoost together (52, 103 and 139 s at $n=200$, 500 and 1000) and about 17 s for TabPFN (12, 16 and 23 s). TabPFN was therefore faster in total here, although a single fit is more expensive, because it has no tuning step and used the GPU, whereas the tuning of LR and XGBoost multiplies the number of fits inside naive CV, nested CV and the hold-out. The times come from different machines and hardware, and LR and XGBoost are timed together, so they describe this study and are not a benchmark of the three models; the ranking would not hold for larger tables. Every replication was appended to a results file as soon as it finished, and a manifest of the result files, with hashes and provenance, is kept with the data.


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


# Discussion {#sec:discussion}

**Evaluation errs in both directions.** The familiar statement that cross-validation is optimistic is incomplete. Training on less data than the final model makes an estimate pessimistic, tuning on the scoring folds raises it, and pooling the predictions of the folds lowers the AUC further, most for nested CV with LR (\sref{sec:decomp}, \sref{sec:pooled}). The hold-out shows no detectable bias for the model it scores, but its single estimates vary a lot. Under imbalance, PR-AUC errs in the other direction and is overstated, particularly by the hold-out. The direction of the error therefore depends on the metric, on the estimator and on the conditions: for tuned XGBoost with naive CV even the sign changes with the sample size and the positive rate (RQ1, RQ2).

**Nested CV and the choice of a model.** Nested CV was the most pessimistic estimator of AUC for LR and XGBoost, yet it picked the wrong model least often (25.3% of the replications, against 38.9% for naive CV and 35.7% for the hold-out). The level of an estimate and the ranking of candidates are different questions. Nested CV underrates the tuned models more than the untuned TabPFN, which is usually the truly best model; this explains at least part of its advantage. Between the two tuned models nested CV was not better: XGBoost and LR were ranked wrongly in about 31% to 35% of the replications under all three estimators, which agrees with Wainer and Cawley (2021). The advantage of nested CV therefore depends on which candidates are compared (RQ4).

**How large the lead of TabPFN is.** TabPFN was the best model on average, but only by about 0.03 AUC. Without irrelevant columns, the lead was only about 0.01 (\sref{sec:true-perf}). With few customers, the lead is smaller than the random error of the comparison, so one test often misses it. TabPFN also has a cost: one fit needs more computing power than one fit of LR or XGBoost, and it was run on a GPU. In total it still took less time, because it needs no tuning (\sref{sec:compute}).

**Why TabPFN is best, and what that does not show.** TabPFN has the highest true AUC (0.828, against 0.800 for XGBoost and 0.798 for LR) and, unlike the other two, does not lose accuracy as irrelevant columns are added. The difference to the other two models is small but consistent, about 0.03 AUC, with TabPFN better in 93% to 96% of the replications, whereas XGBoost and LR are practically tied (+0.001). A likely reason for its robustness to irrelevant columns is that sparse relevance is built into its pretraining. The same fact limits the conclusion: the simulated rule is sparse and simple, which is close to what TabPFN was pretrained on, so its lead may be partly a property of the simulation and may be smaller on real data. Its assumption, similarity to the pretraining prior, is implicit and hard to verify, in contrast to the linearity of LR, which is strong but explicit.

**A single estimate is a weak guide at small sample sizes.** The mean gaps are small, but the estimates scatter widely around them. The standard deviation of the error in the estimated difference between TabPFN and LR is about 0.05 to 0.065 at $n=200$ and 0.026 to 0.036 at $n=500$, which is about as large as the true advantage of TabPFN (about 0.03) or larger, and is consistent with the high rates of wrong model choice. The hold-out has the largest spread, 1.4 to 1.7 times that of naive CV, which is consistent with its scoring only 30% of $n$ (RQ4).

**Tuning and the number of hyperparameters.** The tuning effect is clearly positive for the tuned models and zero for the untuned TabPFN. LR and XGBoost, however, show almost the same tuning effect although XGBoost has five tuned settings and LR one. The two searches evaluate a similar number of candidates (5 and 8), so the study separates tuned from untuned models, but not the number of hyperparameters from the size of the search (RQ2).

**Metrics under imbalance.** PR-AUC is optimistic for the hold-out at low positive rates, and the effect is largest at $n=200$, where the hold-out contains only a handful of positives. A likely reason is that average precision computed from few positives is biased upwards: for a chosen score weaker than the truth the bias is of a similar size to the observed gap, and it is much smaller for the true probability, whereas ROC-AUC shows almost none (\fref{fig:apbias}). The probability metrics show the same pessimism as ROC-AUC, and F1 and accuracy have small gaps (RQ3).

**Do the patterns appear on real data?** Partly (RQ5, \sref{sec:real}). The findings that reappear (the tuning effect, the spread of single estimates, the advantage of nested CV in model choice and the hold-out PR-AUC optimism) probably depend on the mechanism (selection on the scoring folds, few observations, few positives) and not on the particular rule. The levels of the mean gaps do not carry over, and the reference score is too uncertain to interpret them, so the real-data check supports the direction of the findings, not their size. The magnitudes found in the simulation hold for the simulated rules only.

**Implications for practice.** The simulation suggests four cautions. First, a point estimate should be accompanied by its likely error: at $n\le 500$, differences of a few AUC points between models cannot be resolved by a single estimate. Second, when tuned and untuned models are compared, naive CV favors the tuned model; nested CV does not, and in this study, where the untuned model was usually the best, it picked the wrong model least often. Third, a small hold-out should not be relied on when positives are rare. Fourth, under imbalance the choice of metric matters, and PR-AUC and probability metrics should be examined next to ROC-AUC. These suggestions follow from simulated settings and from two real datasets with one reference split each, and should be checked on more data before they are used as guidance.


# Threats to validity {#sec:validity}

**Construct validity.** The gap compares an estimate with the performance of the final model fitted on all $n$ customers, whereas the estimators score models trained on 70% or 80% of them. Every gap therefore mixes a training-size effect with the bias of the estimator. The two parts were separated on all 108 conditions with 20 seeds for LR and XGBoost and 3 seeds for TabPFN (\sref{sec:decomp}), so the split is less precise than the main results, and for TabPFN it can only be read as an average over all conditions. The truth is a hand-written rule of five facts whose weights and cut-offs are design values chosen by the author; it is much simpler than real churn and supports conclusions about estimators under controlled conditions, not about how customers churn. The alternative truth, a logistic regression fitted to the churn labels, is closer to the real data but favors LR by construction. It is therefore used only as a secondary check, and it cannot show how the three models would compare under a realistic truth that favors none of them. The threshold of F1 and accuracy is the positive rate of the whole training sample, which includes the held-out labels, a small leak that affects only these two secondary metrics. The configuration is selected by ROC-AUC for every metric, so the effect of tuning is measured for AUC; for other metrics the selected configuration is not optimized for the metric. Finally, pooling the predictions of five fold models lowers the pooled AUC compared with the average of the five fold AUCs: for plain LR without tuning (1080 samples) by $0.0044$ (standard error 0.0002), by 0.007 at $n=200$ and 0.0065 at a 5% positive rate. In the rerun with tuning (\sref{sec:pooled}), the loss for nested CV was larger and accounted for much of its pessimism, so the sizes of the CV gaps and of the tuning effect depend on the pooled AUC.

**Internal validity.** All results come from one version of the code and one set of package versions, with TabPFN at its default settings. XGBoost is tuned by a small random search (8 of 96 combinations), which limits the tuning effect it can show. LR and XGBoost evaluate a similar number of candidates, so the number of tuned hyperparameters is not separated from the size of the search. The customers are split into training and truth pools once, with one seed, so all replications share the same 2113 truth customers and any peculiarity of that pool affects every gap alike; other splits were not examined. Two machines were used (\sref{sec:compute}). LR and TabPFN reproduce exactly between them, but XGBoost does not: in single replications AUC differs by up to 0.22. The 960 replications of $n=200$ at 5% come from the MacBook and the XGBoost replications of the other conditions from the Legion. On 96 replications of one condition run on both machines, the median absolute difference of XGBoost is 0.010 AUC and the 90th percentile 0.064, with mean differences between $-0.005$ and $+0.001$ AUC (standard errors 0.002 to 0.008), so no bias between the machines is seen.

**External validity.** The study uses one set of covariates (7043 telecom customers), one family of rules, sample sizes up to 1000 and positive rates from 5% to 50%. The training pool has 4930 customers, so at $n=1000$ a sample is 20% of it, above the usual 10% guideline for treating samples as independent, and the variability between replications is somewhat understated. The hand-written rule is sparse and simple, which may favor TabPFN, whose pretraining prior has the same character, so its lead over LR and XGBoost may not carry over to real data; the same applies to its robustness to irrelevant columns, which are independent standard normal columns here, whereas real irrelevant variables may be correlated or discrete. The comparison of run times (\sref{sec:compute}) is not like for like and holds only for tables of this size. The real-data check (\sref{sec:real}) covers two datasets and one reference split each, with a reference score whose standard error (0.007 to 0.011 AUC) is as large as the differences it is used to detect, with samples that overlap across seeds, and without the possibility to separate the training-size effect from the estimator bias. On Telco, agreement with the simulation is partly self-consistency, because the covariates are shared. Other datasets, other reference splits and other models were not examined.

**Statistical conclusion validity.** Replications are draws from one finite pool and are not independent: the runs of one seed share customers across conditions and models. Standard errors are therefore clustered by seed; treating all replications as independent would make those of the main table about half as large. Clustering does not capture the dependence that comes from the shared finite pools, so the standard errors may still be somewhat too small. For TabPFN in the split of the gap, three seeds are too few for a reliable standard error. No significance tests are reported and no correction is made for the number of comparisons. The sensitivity check covers 24 of the 108 conditions with 40 of the 80 seeds, so only differences above about 0.005 can be interpreted. At $n=200$ and a 5% positive rate the number of positives is fixed at 10 instead of random (\sref{sec:design}). In the eight conditions with random counts, the mean gap of samples whose count is near its mean differs from the mean over all samples by less than 0.005 AUC (all 95% intervals include zero) and, for PR-AUC, by $-0.003$ to $+0.005$ except in one condition ($+0.013$), so fixing the count is unlikely to bias the gaps; the spread at this condition may be slightly understated because the count does not vary.


# Conclusion {#sec:conclusion}

This study measured how far common estimates of classifier performance are from the exact truth, for logistic regression, XGBoost and TabPFN, in a simulation with real covariates and known churn probabilities. Whether a reported result can be trusted depends on what is meant: on average the estimates are close to the truth, with mean AUC gaps of 0.003 to 0.026, but a single estimate is often far from it. At $n=200$, the share of AUC estimates that were off by more than 0.05 was 36% for naive cross-validation, 40% for nested cross-validation and 56% for the hold-out. At $n=1000$ the share is still 5% to 14%.

Naive cross-validation, which tunes on the scoring folds, scored 0.017 to 0.018 AUC higher than nested cross-validation for LR and XGBoost; for the untuned TabPFN the two give the same value. This favors tuned models in comparisons, and naive cross-validation named the wrong winner in 39% of the replications, the hold-out in 36% and nested cross-validation in 25%; the advantage of nested CV did not extend to the choice between the two tuned models. Scoring the models actually trained showed that training on less data lowers the true AUC by 0.005 to 0.016. For LR and XGBoost, this loss is about as large as the whole gap of the hold-out, or larger, but only a quarter to a half of the gap of nested CV, and the hold-out shows no detectable estimator bias. When the AUC was averaged over folds instead, the gap of nested CV fell to about the size of this loss for LR and XGBoost, and about two thirds of the tuning effect of LR disappeared. PR-AUC was overstated under imbalance, mostly by the hold-out and at small samples. The main conclusions held under alternative weightings of the rule and under a truth based on a fitted logistic regression. On two real datasets the tuning effect, the large spread of single estimates and the advantage of nested CV in model choice reappeared, whereas the values of the mean gaps did not carry over.

\tref{tbl:hyp} compares the hypotheses of \sref{sec:hyp} with the results. One was supported and four only partly. The main reasons are that naive CV was not optimistic on average and that the tuning effect was not larger for XGBoost than for LR.

| | Result | Supported? |
|----|----------------------------------|----------|
| H1 | Naive CV was not optimistic on average: its mean gap was $-0.0033$ to $-0.0166$, and all nine mean gaps were negative. The hold-out was pessimistic ($-0.0105$ to $-0.0164$). Gaps were larger with smaller samples, more irrelevant columns and rarer positives, but the effect of sample size was not clear for naive CV. | Partly |
| H2 | The tuning effect was positive for LR ($+0.018$) and XGBoost ($+0.017$) and zero for TabPFN. It was not larger for XGBoost. | Partly |
| H3 | The hold-out overstated PR-AUC, by $+0.100$ at $n=200$ and a 5% positive rate, and ROC-AUC showed no such bias. The gaps of F1 and accuracy were small (below 0.015), and at $n=200$ and a 5% positive rate they varied less than ROC-AUC. At a 5% positive rate and $n=200$, the gap of PR-AUC varied less than that of ROC-AUC for both CV estimators (standard deviation 0.08 to 0.09 against 0.11) and about as much for the hold-out (0.15); at $n=1000$ it varied more (0.04 to 0.07 against 0.03 to 0.05). | Partly |
| H4 | At $n=200$, 36% (naive CV), 40% (nested CV) and 56% (hold-out) of the estimates were off by more than 0.05. The standard deviation of the gap was 0.10 for the hold-out and 0.07 for CV. Nested CV picked the wrong winner least often (25%, against 39% and 36%). | Yes |
| H5 | The tuning effect, the large spread of single estimates and the advantage of nested CV in model choice reappeared. The mean gaps did not: naive CV was optimistic for LR and XGBoost on the credit data. | Partly |

: The hypotheses of \sref{sec:hyp} and what the results show. {#tbl:hyp}

The study has clear limits: simulated rules, covariates from one dataset, sample sizes up to 1000, and a real-data check on two datasets with one reference split each. The next steps are to run the split of the gap for TabPFN on all seeds, to add more real datasets and reference splits, and to extend the range of rules and sample sizes.

# Data availability {-}

The simulation code, the configuration, the analysis scripts, the per-replication results with a manifest of hashes and provenance, and the figures are kept in the project repository, <https://github.com/datpetr/when-do-common-evaluations-deceive>. The repository is public, and an archive of the code and results, without the Telco data, is kept on Zenodo, <https://doi.org/10.5281/zenodo.25626401>. The simulation uses the Telco Customer Churn data from Kaggle (Telco Customer Churn, n.d.) under the licence of its provider, and the real-data check also uses the Taiwan credit default data from the UCI Machine Learning Repository (Default of Credit Card Clients, n.d.; licence CC BY 4.0).


# References {-}

```{=latex}
\begingroup\small\raggedright\setlength{\leftskip}{1.1em}\setlength{\parindent}{-1.1em}\setlength{\parskip}{2pt}\makeatletter\@afterindenttrue\makeatother
```

A. Airola, T. Pahikkala, W. Waegeman, B. De Baets, and T. Salakoski. An experimental comparison of cross-validation techniques for estimating the area under the ROC curve. *Computational Statistics & Data Analysis*, 55(4):1828–1844, 2011. doi: 10.1016/j.csda.2010.11.018.

S. Arlot and A. Celisse. A survey of cross-validation procedures for model selection. *Statistics Surveys*, 4:40–79, 2010. doi: 10.1214/09-SS054.

S. Bates, T. Hastie, and R. Tibshirani. Cross-validation: what does it estimate and how well does it do it? *Journal of the American Statistical Association*, 119(546):1434–1445, 2024. doi: 10.1080/01621459.2023.2197686. arXiv:2104.00673.

G. C. Cawley and N. L. C. Talbot. On over-fitting in model selection and subsequent selection bias in performance evaluation. *Journal of Machine Learning Research*, 11:2079–2107, 2010.

T. Chen and C. Guestrin. XGBoost: a scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD Conference*, pages 785–794, 2016.

Default of Credit Card Clients. UCI Machine Learning Repository, n.d. URL <https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients>. Licence CC BY 4.0; obtained through OpenML (data id 42477).

T. G. Dietterich. Approximate statistical tests for comparing supervised classification learning algorithms. *Neural Computation*, 10:1895–1923, 1998.

G. Forman and M. Scholz. Apples-to-apples in cross-validation studies: pitfalls in classifier performance measurement. *ACM SIGKDD Explorations Newsletter*, 12(1):49–57, 2010. doi: 10.1145/1882471.1882479.

L. Grinsztajn, E. Oyallon, and G. Varoquaux. Why do tree-based models still outperform deep learning on typical tabular data? In *Advances in Neural Information Processing Systems*, volume 35, 2022.

J. A. Hanley and B. J. McNeil. The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology*, 143(1):29–36, 1982.

N. Hollmann et al. Accurate predictions on small data with a tabular foundation model. *Nature*, 637(8045):319–326, 2025.

S. Kapoor and A. Narayanan. Leakage and the reproducibility crisis in machine-learning-based science. *Patterns*, 4(9):100804, 2023. doi: 10.1016/j.patter.2023.100804.

T. P. Morris, I. R. White, and M. J. Crowther. Using simulation studies to evaluate statistical methods. *Statistics in Medicine*, 38(11):2074–2102, 2019. doi: 10.1002/sim.8086.

C. Nadeau and Y. Bengio. Inference for the generalization error. *Machine Learning*, 52(3):239–281, 2003.

S. Raschka. Model evaluation, model selection, and algorithm selection in machine learning. arXiv:1811.12808, 2020.

T. Saito and M. Rehmsmeier. The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE*, 10(3):e0118432, 2015.

scikit-learn developers. Nested versus non-nested cross-validation. scikit-learn documentation, n.d. URL <https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html>.

M. Stolte, N. Schreck, A. Slynko, M. Saadati, A. Benner, J. Rahnenführer, and A. Bommert. Simulation study to evaluate when plasmode simulation is superior to parametric simulation in comparing classification methods on high-dimensional data. *PLOS ONE*, 20(6):e0322887, 2025. doi: 10.1371/journal.pone.0322887.

Telco Customer Churn. Kaggle dataset uploaded by BlastChar, n.d. URL <https://www.kaggle.com/datasets/blastchar/telco-customer-churn>. Accessed 10 October 2026.

S. Varma and R. Simon. Bias in error estimation when using cross-validation for model selection. *BMC Bioinformatics*, 7:91, 2006. doi: 10.1186/1471-2105-7-91.

J. Wainer and G. Cawley. Nested cross-validation when selecting classifiers is overzealous for most practical applications. *Expert Systems with Applications*, 182:115222, 2021. doi: 10.1016/j.eswa.2021.115222. arXiv:1809.09446.

I.-C. Yeh and C. Lien. The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients. *Expert Systems with Applications*, 36(2):2473–2480, 2009.

```{=latex}
\endgroup
```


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
| Naive CV $-$ nested CV | $+0.0181$ | $+0.0172$ | $0$ |
| Hold-out $-$ naive CV | $-0.0049$ | $-0.0131$ | $+0.0061$ |
| Hold-out $-$ nested CV | $+0.0133$ | $+0.0041$ | $+0.0061$ |

: Paired differences between the estimators in the AUC gap, per replication (mean over 8640 replications per model; standard errors, clustered by seed, are at most 0.0012). {#tbl:paired .tight .here}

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
| Truly best model (%) |  |  |  |  |  |
| TabPFN | 83.4 | 82.6 | 82.8 | 85.8 | 73.6 |
| Tuning effect, AUC |  |  |  |  |  |
| LR | $+0.026$ | $+0.025$ | $+0.026$ | $+0.026$ | $+0.022$ |
| XGBoost | $+0.021$ | $+0.020$ | $+0.021$ | $+0.020$ | $+0.027$ |
| Wrong choice among 3 models (%) |  |  |  |  |  |
| Naive CV | 50.0 | 49.6 | 51.9 | 47.8 | 52.1 |
| Nested CV | 35.1 | 35.0 | 37.2 | 31.3 | 43.5 |
| Hold-out | 43.9 | 42.7 | 43.6 | 40.8 | 48.0 |
| Hold-out PR-AUC gap |  |  |  |  |  |
| 5% positive rate | $+0.064$ | $+0.070$ | $+0.063$ | $+0.063$ | $+0.063$ |
| Off by $>0.05$ at $n=200$ (%) |  |  |  |  |  |
| Naive CV | 44.1 | 40.8 | 41.0 | 40.6 | 53.7 |
| Nested CV | 46.7 | 45.5 | 42.6 | 43.3 | 54.7 |
| Hold-out | 61.9 | 59.7 | 58.1 | 62.3 | 67.3 |

: The three weight variants and the weaker signal (best possible AUC 0.75) against the main design, on the same 24 conditions and seeds 0 to 39 (960 replications per model and column). {#tbl:variants .tight .here}

## A.5 Real data: tuning effect {-}

\fref{fig:real-tuning} compares the tuning effect (naive CV minus nested CV) of LR and XGBoost in the simulation and on the two real datasets (\sref{sec:real}).

![Tuning effect (naive minus nested AUC) of LR and XGBoost by sample size, in the simulation and on the two real datasets.](figures/fig_real_tuning.pdf){#fig:real-tuning}

## A.6 Real data: choice of the wrong model {-}

\fref{fig:real-choice} compares how often each estimator picks the wrong winner in the simulation and on the two real datasets (\sref{sec:real}).

![Share of replications in which the observed best of the three models is not the best by the truth or the reference score, over all sample sizes.](figures/fig_real_choice.pdf){#fig:real-choice}
