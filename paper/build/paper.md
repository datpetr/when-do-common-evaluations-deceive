---
title: 'When Do Common Evaluations Deceive?'
subtitle: 'A Simulation Study and Real-Data Check of Performance Estimation for Logistic Regression, XGBoost and TabPFN on Imbalanced Binary Data'
running-title: 'When Do Common Evaluations Deceive?'
running-right: 'STAT499 research project · December 2026 – draft'
author-block: 'Petr Datsenko\textsuperscript{1}'
affiliation-block: '\textsuperscript{1}Middle East Technical University'
keywords: ['performance estimation', 'cross-validation', 'nested cross-validation', 'hold-out', 'imbalanced classification', 'simulation study']
abstract: |
  A model's observed performance is an estimate obtained from limited data. We ask how far common estimates are from the true performance for logistic regression (LR), XGBoost and TabPFN on imbalanced binary data. In a simulation with real Telco variables and churn drawn from hand-written probability rules, the true performance is known exactly. We compare cross-validation that tunes and scores on the same folds (naive CV), nested CV and a 70/30 hold-out over 108 conditions (sample sizes of 200 to 1,000, 0 to 200 irrelevant columns, positive rates of 5% to 50%; 80 replications each). Observed AUC was on average below the true AUC, mostly by one to three points, and tuning on the scoring folds added about 0.017 to 0.018 AUC for LR and XGBoost. A single estimate missed by far more than the average bias: at $n=200$, 36% of CV, 40% of nested CV and 56% of hold-out AUC estimates were off by more than 0.05. The observed best of three models was not the truly best one in 39% of replications with naive CV, 36% with the hold-out and 25% with nested CV. Training on less data costs 0.005 to 0.016 AUC, which explains most of the pessimism of naive CV and of the hold-out but only a quarter to a half of that of nested CV; the estimator error of the hold-out is about zero. PR-AUC was optimistic at low positive rates and small $n$. The conclusions held under other weightings of the rule and under a truth based on a fitted logistic regression. On two real datasets (Taiwan credit default and Telco churn) the tuning inflation, the spread of single estimates and the advantage of nested CV in model choice reappeared, while the signs of the mean gaps agreed only on Telco. The simulation results are conditional on the simulated rules, and the real-data check rests on one reference split per dataset.
---

# Introduction {#sec:intro}

Models for binary classification are developed in a competition for the best one. Companies and research groups compare candidate models, and claims that one of them is the best usually rest on a single estimate of its performance, computed from the data at hand. In practical situations, with small samples, imbalanced classes and hyperparameters tuned on the same data, it is rarely examined how reliable such a result is. This paper examines whether the results reported for binary classification can be trusted.

A classifier is evaluated before it is used. The number that is reported, whether the accuracy, the area under the ROC curve (AUC) or another metric, is not the performance of the model on future data but an estimate of it, computed from the data at hand. The most common estimators are a single hold-out split, $k$-fold cross-validation (CV) and, when hyperparameters are tuned, CV in which the same folds select the settings and score the result. How far such an estimate can be from the truth, and under which conditions, matters well beyond the report: it decides which model is deployed and whether a reported improvement is real.

Several features of practical problems make the estimate unreliable. Samples are often small, classes are imbalanced, many candidate variables carry no signal, and models differ in how many settings the analyst must choose: one for regularized logistic regression (LR), several for gradient-boosted trees such as XGBoost (Chen and Guestrin, 2016), and none for TabPFN, a pretrained transformer that predicts directly from the training table (Hollmann et al., 2025). Every chosen setting is a place where an estimate can become optimistic, because scoring a model on the folds that selected its hyperparameters gives a biased estimate (Varma and Simon, 2006; Cawley and Talbot, 2010). Under class imbalance, accuracy and the ROC curve can look favorable while the minority class is poorly predicted (Saito and Rehmsmeier, 2015), and threshold-based metrics are very noisy when positives are few.

These errors are hard to study on real data, because the true performance of a model is unknown there: a hold-out score is only another noisy estimate. They can be measured when the data-generating process is known. In a simulation, the exact performance of a fitted model on new data can be computed from the known probabilities, and the distance between an estimate and that value can be studied directly, for each estimator and each condition. Existing work examines estimators on real datasets, or in narrow settings (\sref{sec:background}). To our knowledge, and after a limited search, none has measured the distance between observed and exact true performance for LR, XGBoost and TabPFN together, across several estimators and controlled conditions.

We study this in a semi-synthetic simulation. The covariates are the 7,043 real customers of the Telco churn data, and the outcome is simulated from a hand-written probability rule, so that the true probability of churn is known for every customer. True performance is computed on customers that the model never saw. We vary the sample size, the number of irrelevant columns, the positive rate and the shape of the rule, evaluate each model with cross-validation, nested CV and a hold-out split, and compare each estimate with the exact true value. A check on two real datasets, where the truth is replaced by a large reference set, shows which patterns survive outside the simulation. We address five research questions:

- **RQ1** How large is the gap between observed and true performance for each model and estimator, and how does it depend on the sample size, the number of irrelevant columns, the positive rate and the shape of the true rule?
- **RQ2** How much of the gap is due to tuning on the scoring folds, and does it differ between a model with one tuned hyperparameter (LR), several (XGBoost) and none (TabPFN)?
- **RQ3** How do the gaps differ between metrics, in particular ROC-AUC, PR-AUC and the probability metrics under imbalance?
- **RQ4** How far is a single estimate typically from the truth, and how often does an estimator pick the wrong model?
- **RQ5** Do the main patterns appear on real data, where the truth is replaced by the score on a large reference set?

We make the following contributions:

1. A simulation design with exactly known true performance: real covariates, hand-written churn rules with a fixed best possible AUC of 0.85, a truth pool disjoint from the training customers, and 8,640 replications for each of the three models (\sref{sec:methods}).
2. A measurement of the gap for three estimators and six metrics, including the part that is due to tuning on the scoring folds: about $+0.017$ to $+0.018$ AUC for LR and XGBoost and none for TabPFN, and a split of the gap into a training-size effect and the error of the estimator, on the whole grid (Sections \ref{sec:gap} and \ref{sec:decomp}).
3. Evidence that a single estimate misses by much more than the average bias, that the hold-out is the noisiest estimator, and that naive CV picks the wrong model most often among the estimators compared (Sections \ref{sec:spread} and \ref{sec:choice}).
4. Robustness checks against three alternative weightings of the rule and against a truth based on a fitted logistic regression (\sref{sec:robust}).
5. A check of the main patterns on two real datasets, Taiwan credit default and Telco churn, against a held-out reference set (\sref{sec:real}).

The remainder of the paper is organized as follows. \sref{sec:background} introduces the estimators, the metrics and the related work. \sref{sec:methods} describes the data, the design and the analysis. \sref{sec:results} presents the results, \sref{sec:discussion} discusses their implications, and \sref{sec:validity} examines threats to validity. \sref{sec:conclusion} concludes.


# Background and related work {#sec:background}

This section introduces the estimators of performance (\sref{sec:bg-est}), the metrics and why imbalance matters for them (\sref{sec:bg-metrics}), the three models (\sref{sec:bg-models}), the use of simulation with known truth (\sref{sec:bg-sim}), and the gap in related work that the study addresses (\sref{sec:bg-gap}).

## Estimating performance {#sec:bg-est}

The performance of a fitted model on new data can be estimated by holding out part of the data (hold-out), or by cross-validation, which rotates the held-out part so that every observation is predicted by a model that did not see it (Arlot and Celisse, 2010; Raschka, 2020). Each fold model is trained on a fraction of the data, so CV estimates the performance of models trained on that fraction rather than of the final model fitted to all the data; what exactly cross-validation estimates is itself subtle (Bates et al., 2024). The fraction makes CV pessimistic when the final model uses all the data.

When hyperparameters are tuned on the same folds that score the result, the best of several noisy scores is reported, and the estimate is optimistic. Varma and Simon (2006) showed that this bias can be large, and Cawley and Talbot (2010) described it as over-fitting in model selection. Nested CV, in which the whole tuning step is repeated inside each outer training part, is the recommended remedy (Varma and Simon, 2006; Raschka, 2020; scikit-learn developers, n.d.). Wainer and Cawley (2021) qualify this on 115 binary datasets: nested CV is often overly conservative, and cheaper flat CV usually selects an algorithm of similar quality when the algorithms have few hyperparameters. The two effects work in opposite directions: training on a fraction of the data makes CV pessimistic, and selection makes it optimistic.

Variability is a separate problem. Dietterich (1998) and Nadeau and Bengio (2003) showed that naive tests on CV results are over-confident, because folds overlap and estimates are correlated. Kapoor and Narayanan (2023) document how leakage, for example preprocessing fitted before the split, produces unreliable results in machine-learning-based science; we therefore fit all preprocessing inside the training folds.

## Metrics under imbalance {#sec:bg-metrics}

Under class imbalance, accuracy and ROC curves can look favorable while the minority class is poorly predicted; Saito and Rehmsmeier (2015) argue that the precision-recall plot is more informative than the ROC plot in this case. Metrics that need a threshold, such as accuracy and F1, are also very noisy when positives are few. The Brier score and the log loss measure the quality of the predicted probabilities and need no threshold. We therefore report ROC-AUC and PR-AUC as ranking metrics, the Brier score and the log loss as probability metrics, and F1 and accuracy as threshold metrics.

## The models {#sec:bg-models}

Logistic regression is the standard linear baseline for binary classification; with an L2 penalty it has one setting to choose, the penalty strength. Gradient-boosted trees such as XGBoost (Chen and Guestrin, 2016) are usually regarded as the strongest models for tabular data (Grinsztajn et al., 2022) and have several settings to choose. TabPFN is a pretrained transformer that predicts directly from the training table and needs no tuning (Hollmann et al., 2025). The three models therefore differ mainly in how many settings the analyst must choose, which matters for evaluation, because every chosen setting is a place where an estimate can become optimistic.

They also differ in what they assume. Logistic regression assumes that the log-odds are linear in the features; the assumption is strong but explicit and can be checked. XGBoost assumes almost nothing about the shape of the relation and can learn interactions, but it needs enough data and tuning to avoid overfitting. TabPFN assumes no functional form either, but its predictions approximate a Bayesian posterior under the synthetic prior it was pretrained on, which favors small tables with few relevant and many irrelevant features and simple structure. Its assumption is therefore implicit: it holds when the data resemble that prior, and it cannot be tested directly. In computation, TabPFN keeps the whole training table as context, so a single fit is more expensive than for the other two and grows with the table, and it needs a GPU for larger tables; but it requires no tuning, which removes the repeated fits of a search.

## Simulation with known truth {#sec:bg-sim}

Exact true performance is available only when the data-generating process is known. Morris et al. (2019) give the ADEMP framework for planning and reporting simulation studies, which this study follows. A common way to keep realistic covariates is to resample real covariates and simulate only the outcome, often called plasmode simulation; Stolte et al. (2025) compare it with fully parametric simulation for comparing classification methods.

## Related work and gap {#sec:bg-gap}

The studies above examine estimators on real datasets, where true performance is unknown, or in narrow settings. To our knowledge, and after a limited search, none has measured the distance between observed and exact true performance for LR, XGBoost and TabPFN together, across several estimators (CV, nested CV, hold-out) and controlled conditions (sample size, irrelevant variables, imbalance, shape of the true rule). This is the gap the present study addresses.


# Data and methods {#sec:methods}

The experiment simulates churn labels for real customers, fits three models to samples of these customers, estimates the performance of each fitted model in three ways, and compares each estimate with the exact performance of the same model on customers it never saw. \sref{sec:pools} describes the customers, \sref{sec:rule} the rule that generates churn, \sref{sec:design} the design, \sref{sec:models} the models, \sref{sec:estimators} the three estimators, \sref{sec:truth-metrics} the true performance and the metrics, \sref{sec:real-methods} the check on real data, \sref{sec:analysis} the analysis and \sref{sec:compute} the computing environment.

## Customers and pools {#sec:pools}

The covariates are the 7,043 customers of the Kaggle Telco Customer Churn dataset (Telco Customer Churn, n.d.). The data were cleaned once: the customer identifier was dropped, TotalCharges was converted to a number (11 blank values, all for customers with tenure 0, were set to 0), the levels "No internet service" and "No phone service" were merged into "No", and binary columns were coded 0/1. Encoding gives 23 numeric columns from 19 predictors.

The customers are split once, stratified on the original churn label and with a fixed seed, into a *training pool* (70%, 4,930 customers) and a *truth pool* (30%, 2,113 customers). The split is the same for every condition, replication and model. Training samples are drawn only from the training pool, and true performance is computed only on the truth pool, so true performance is always the performance on customers the model has never seen.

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

The score is passed through the logistic function, $p(x)=\operatorname{expit}(s\cdot\mathrm{score}(x)+b)$, and the label is drawn as $y\sim\text{Bernoulli}(p(x))$. Two constants are set once per condition by bisection on the whole Telco pool: the *shift* $b$ gives the target mean of $p(x)$, which is the positive rate, and the *strength* $s$ multiplies all points until the best possible AUC, the AUC of $p(x)$ itself, which no model can exceed, equals 0.85. The ceiling is therefore the same in every cell, so differences between conditions do not come from signal strength. The code stops with an error if the target rate and the ceiling are not reached within 0.001.

We use three versions of the rule. In the *additive* version the points just add up. The *interaction* version adds 0.8 points for month-to-month contracts with short tenure and 0.8 points for fiber optic with high charges. The *rules* version is a small if-then table with points 2.0 for a month-to-month contract with short tenure, 1.0 for a month-to-month contract with fiber optic or no tech support, 0.5 for any other month-to-month contract, 0.5 for fiber optic without tech support under another contract, and 0 for everyone else. The other 17 of the 23 real columns, and the noise columns introduced below, carry no signal in any version.

We do not use a logistic regression fitted to the Telco churn labels as the main truth, for three reasons. When the truth is a logistic regression, a logistic regression is the correct model and the comparison with XGBoost and TabPFN is tilted before any data are drawn. A fitted truth also ties the simulation to the real data, which weakens any later comparison with them. And a fitted formula is not needed for the research questions: they require only that the true probability is known and that the settings cover a relevant range. The weights of the hand-written rule are design values, not estimates. No truth is neutral between model families, so we use three versions and report the results under the fitted truth separately (\sref{sec:robust}).

## Design {#sec:design}

We vary four factors (\tref{tbl:factors}), which gives $3\times 4\times 3\times 3=108$ conditions, each replicated 80 times (seeds 0 to 79).

| Factor | Levels |
|---|---|
| Sample size $n$ | 200, 500, 1000 (4%, 10%, 20% of the training pool) |
| Irrelevant columns $k$ | 0, 10, 50, 200 |
| Positive rate | 50%, 25%, 5% |
| Churn rule | additive, interaction, rules |

: Experimental factors. {#tbl:factors}

In a replication, $n$ distinct customers are drawn without replacement from the training pool, and their labels are drawn from the rule. $k$ independent standard normal columns are then appended as irrelevant variables. The seed fixes the customers and the labels, and the noise columns are drawn afterwards, so the four noise levels of one seed share the same customers and labels. Within a replication every model sees the same training data, the same folds and the same hold-out split.

The number of positives of a sample is random, with one exception. Five-fold cross-validation needs about two positives per fold, so a sample must have at least 10. At $n=200$ and a 5% positive rate the number of positives has mean 10.0 and standard deviation about 3, so 45% of the random draws would fall below 10 (at $n=500$ and 5% the share is 0.02%, and in every other condition it is below 0.01%). Skipping those draws would keep only samples with 12.4 positives on average, a positive rate of 6.2% instead of 5%, because the samples would be selected on their outcome; this inflates metrics that depend on the prevalence, such as PR-AUC, which is computed against the truth at the population rate. In a condition where a random draw would fall below 10 positives in more than 1% of the cases, the number of positives is therefore fixed at its expected value, the nearest integer to $n$ times the rate, by repeating the draw on the same random stream until that count is reached. This samples the natural distribution of the data given the count. Only $n=200$ at 5% qualifies, with exactly 10 positives (5.0%) in every sample. In every other condition the draw is unchanged, and no replication is skipped, so all 8,640 planned replications are available for each model.

## Models and tuning {#sec:models}

The three models differ in the number of settings that are tuned (\tref{tbl:models}). The inputs of LR are the cube root of TotalCharges and then standardized columns, with all preprocessing fitted inside the training folds only. XGBoost and TabPFN receive the encoded columns without these transforms. All other settings of the models keep their library defaults.

| Model | Tuned settings | Search and selection |
|---|---|---|
| Logistic regression (L2 penalty) | penalty strength $C\in\{0.001,0.01,0.1,1,10\}$ | all 5 values; 5-fold stratified CV, ROC-AUC |
| XGBoost (Chen and Guestrin, 2016) | max_depth $\{2,3,4,6\}$, learning_rate $\{0.03,0.1,0.3\}$, n_estimators $\{100,300\}$, subsample $\{0.7,1\}$, colsample_bytree $\{0.5,1\}$ (96 combinations) | random search, 8 draws; 5-fold stratified CV, ROC-AUC |
| TabPFN (Hollmann et al., 2025; package version 9.2.0) | none (default settings) | none |

: Models, tuned settings and search. {#tbl:models .wide}

## Estimators of performance {#sec:estimators}

*Observed performance* is what a practitioner would compute from the $n$ training customers. We compare three estimators, all with stratified folds:

- **Naive CV.** The configuration chosen by the 5-fold search is scored by 5-fold CV on the same folds that chose it, which is how CV is usually reported after tuning. For TabPFN, which has nothing to select, it is plain 5-fold CV.
- **Nested CV.** An outer 5-fold CV, with the whole tuning step (itself 5-fold) repeated inside each outer training part. After tuning, the model of each outer fold is refit on the whole outer training part, that is on 80% of $n$. For TabPFN it equals naive CV.
- **Hold-out.** A stratified 70/30 split: the model is tuned (5-fold) and fitted on the 70% and scored once on the remaining 30%.

For both CV estimators, the out-of-fold predictions of all $n$ customers are pooled and each metric is computed once on them, instead of averaging over folds. The models in naive and nested CV are thus trained on 80% of $n$, and the hold-out model on 70%.

## True performance and metrics {#sec:truth-metrics}

The *true performance* of a model is that of the final model, fitted on all $n$ training customers with the same tuning, on the customers of the truth pool. Each truth customer enters twice, as a positive with weight $p(x)$ and as a negative with weight $1-p(x)$. Every metric is therefore the exact expectation under the known $p(x)$ over the truth pool, and no sampled labels are involved.

We compute six metrics: ROC-AUC, PR-AUC (average precision), the Brier score, the log loss, F1 and accuracy. F1 and accuracy use the training prevalence as the threshold. ROC-AUC, PR-AUC, the Brier score and the log loss are primary; F1 and accuracy depend on a threshold and are very noisy when positives are few, so they are secondary. The *gap* of an estimate is *observed minus true*: for a metric $M$, replication $r$ and estimator $e$,

$$g_{r,e}=\hat{M}_{r,e}-M_r,$$

where $\hat{M}_{r,e}$ is the estimate from the $n$ training customers and $M_r$ the true performance of the final model. One *AUC point* is 0.01. For AUC, PR-AUC, F1 and accuracy a negative gap means that the evaluation is pessimistic; for the Brier score and the log loss, where lower is better, a positive gap means that it is pessimistic.

## Real-data check {#sec:real-methods}

To see whether the patterns appear when the truth is not known, we repeat the protocol on the Taiwan credit default data (Yeh and Lien, 2009; Default of Credit Card Clients, n.d.; 30,000 clients, 22.1% defaults, cleaned and dummy-coded) and, as a secondary check, on the Telco churn data. A stratified 30% of the rows is held out once as a reference set (9,000 rows for credit, 2,113 for Telco; one seed), and the remaining 70% is the pool. In each of 80 replications, three disjoint training samples of $n=200$, 500 and 1,000 rows are drawn at random from the pool with their natural number of positives, which is never below 10 at these rates. The same three models, tuning, estimators and metrics are applied as in the simulation. The *reference score* of a model is the score of the final model, trained on all $n$ rows, on the reference set, and the gap is the observed estimate minus this score. The reference score is itself an estimate: its standard error (Hanley and McNeil, 1982) is about 0.007 AUC for credit and 0.011 for Telco, and the same reference noise is shared by all replications of a model and sample size, so it shifts the mean gaps but adds little to their spread. Samples of different seeds overlap, because the pools are small (21,000 and 4,930 rows, of which one seed uses 1,700, that is 8% and 34%), so the 80 replications are not independent and the standard errors are too small, more so for Telco. There are 240 replications per model on each dataset. The reference ranking of the models, and hence the rate of wrong model choice, is noisy for the same reason. The size effect and the estimator error cannot be separated on real data, since the true performance of the fold models is unknown.

## Analysis {#sec:analysis}

The gap is computed per replication and averaged with equal weight per replication, over replications. The runs of one seed share customers, so the standard errors and 95% intervals of the main, split, robustness and real-data results are clustered by seed (the two small experiments on mechanisms described below use simple standard errors): for a mean over $N$ replications from $G$ seeds, $\mathrm{SE}^2=\frac{G}{G-1}\sum_{s=1}^{G}\left(\sum_{r\in s}(g_r-\bar{g})\right)^2/N^2$. To see which factors move the AUC gap, we regress it by ordinary least squares on the model, $\log(n/500)$, the number of noise columns, $\log(\text{rate}/0.25)$ and the rule, main effects only, again with standard errors clustered by seed; the same regression is run for the PR-AUC, Brier-score and log-loss gaps. To describe the spread of a single estimate we report the standard deviation of the gap and the share of estimates with an absolute gap above 0.05. For model choice, the three models are ranked by AUC under each estimator and by true AUC in every replication, and we report how often the observed best model is not the true best one; ties are broken at random.

Two robustness analyses follow the same procedure. In the *sensitivity check*, three variants of the rule change its weights while keeping the same rates and best possible AUC: *equal* (all points equal to 1), *reversed* (the order of importance reversed) and *sparse* (no tech support and high charges removed). They are run on 24 conditions (three rules, positive rates of 5% and 25%, $n\in\{200,1000\}$, $k\in\{0,50\}$) with seeds 0 to 39 (960 replications per model and variant). In the *alternative truth*, the churn probability is a logistic regression fitted to the Telco churn labels, in a linear version and in a curved version with a squared tenure term and a contract-by-monthly-charges interaction. It uses the same pools, estimators and 80 seeds, over 72 conditions ($n\in\{200,500,1000\}$, four noise levels, three positive rates, two versions) with 5,760 replications per model. Two small experiments isolate mechanisms: one scores simulated evaluation sets with a score of known quality to measure the bias of average precision and AUC by the number of positives, and one compares the pooled and the fold-wise AUC of plain LR in 5-fold CV (\sref{sec:metrics-res}, \sref{sec:validity}). The analysis is descriptive, and we report no significance tests.

## Computing environment {#sec:compute}

All runs used the same code and configuration, with package versions pinned in a lock file: scikit-learn 1.9.1, XGBoost 3.4.1, TabPFN 9.2.0 and PyTorch 2.14.1 (Python 3.12.13 on the MacBook). The XGBoost results of the main run were produced on a Lenovo Legion 5 laptop (Ryzen 5 4600H, GTX 1650 Ti); all other runs, including TabPFN and the same-size and real-data checks, used a MacBook Pro with an Apple M5 chip (10 CPU cores, 10-core GPU) and 32 GB of memory. LR and XGBoost ran on the CPU in parallel single-threaded processes. Rerunning the same replications on the MacBook reproduced LR and TabPFN exactly, whereas XGBoost agreed only on average (mean difference below 0.001 AUC), so the results of the two machines are statistically but not bitwise equivalent. TabPFN ran in one process on the GPU through the PyTorch MPS backend. The logged wall-clock time of a replication, with all three estimators, averaged about 100 s for LR and XGBoost together (52, 103 and 139 s at $n=200$, 500 and 1000) and about 17 s for TabPFN (12, 16 and 23 s). TabPFN was therefore faster in total here, although a single fit is more expensive, because it has no tuning step and used the GPU, whereas the tuning of LR and XGBoost multiplies the number of fits inside naive CV, nested CV and the hold-out. The times come from different machines and hardware, and LR and XGBoost are timed together, so they describe this study and are not a benchmark of the three models; the ranking would not hold for larger tables. Every replication was appended to a results file as soon as it finished, and a manifest of the result files, with hashes and provenance, is kept with the data.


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


# Discussion {#sec:discussion}

**Evaluation errs in both directions.** Observed AUC was on average below the true AUC for all three models, but the evaluated models being trained on less data than the final model explains only part of it, $-0.005$ to $-0.016$ AUC (\sref{sec:decomp}): most of the pessimism of naive CV and of the hold-out, but only a quarter to a half of that of nested CV, whose rest is error of the estimator. Tuning on the scoring folds pushes the estimate the other way by about 0.017 to 0.018 AUC for LR and XGBoost. The estimator error of the hold-out is about zero: it shows no detectable bias for the model it scores, which is trained on 70% of the sample, but noisy (\tref{tbl:split}). PR-AUC under imbalance is optimistic, particularly for the hold-out. The familiar statement that cross-validation is optimistic is therefore incomplete. The direction of the error depends on the metric, on the estimator and on the conditions: for tuned XGBoost with naive CV the sign even changes with the sample size and the positive rate (RQ1, RQ2).

**Nested CV and the choice of a model.** Nested CV was the most pessimistic estimator of AUC for LR and XGBoost, yet it picked the wrong model least often (25.3% of the replications, against 38.9% for naive CV and 35.7% for the hold-out). The level of an estimate and the ranking of candidates are different questions. An estimator that is pessimistic by a similar amount for every candidate ranks them better than one whose optimism differs between candidates, as it does when tuned models are compared with an untuned one. This agrees with Wainer and Cawley (2021) in that XGBoost and LR, which are both tuned, are separated no better by nested CV than by the other estimators (about 31% to 35% wrong under all three). It suggests, however, that the choice of estimator matters when one candidate is not tuned, as TabPFN is here (RQ4).

**Why TabPFN is best, and what that does not show.** TabPFN has the highest true AUC (0.828, against 0.800 for XGBoost and 0.798 for LR) and, unlike the other two, does not lose accuracy as irrelevant columns are added. The difference to the other two models is small but consistent, about 0.03 AUC, with TabPFN better in 93% to 96% of the replications, whereas XGBoost and LR are practically tied (+0.001). A likely reason for its robustness to noise is that sparse relevance is built into its pretraining. The same fact limits the conclusion: our rule is sparse and simple, which is close to what TabPFN was pretrained on, so its lead may be partly a property of the simulation and may be smaller on real data. Its assumption, similarity to the pretraining prior, is implicit and hard to verify, in contrast to the linearity of LR, which is strong but explicit. Computationally it costs more per fit but needs no tuning, so in this study, with tables of at most 1,000 rows, its total cost per replication was lower than that of tuned LR and XGBoost (\sref{sec:compute}).

**A single estimate is a weak guide at small sample sizes.** The mean gaps are small, but the estimates scatter widely around them. At $n\le 500$ the standard deviation of one AUC estimate (0.04 to 0.10) is larger than the true advantage of TabPFN over LR (about 0.03), which is consistent with the high rates of wrong model choice. The hold-out has the largest spread, 1.4 to 1.7 times that of cross-validation, which is consistent with its scoring only 30% of $n$ (RQ4).

**Tuning and the number of hyperparameters.** Tuning on the scoring folds clearly inflates the estimate of tuned models relative to the untuned TabPFN. LR and XGBoost, however, show almost the same inflation although XGBoost has five tuned settings and LR one. The two searches evaluate a similar number of candidates (5 and 8), so the study separates tuned from untuned models, but not the number of hyperparameters from the size of the search (RQ2).

**Metrics under imbalance.** PR-AUC is optimistic for the hold-out at low positive rates, and the effect is largest at $n=200$, where the hold-out contains only a handful of positives. The reason is that average precision computed from few positives is biased upwards: with a score of known quality the bias is as large as the observed gap, whereas the ROC-AUC shows none (\fref{fig:apbias}). The probability metrics show the same pessimism as ROC-AUC, and F1 and accuracy have small gaps but are noisy when positives are few (RQ3).

**Do the patterns appear on real data?** Partly (RQ5, \sref{sec:real}). Three of the simulation findings reappear on both real datasets: tuning on the scoring folds inflates the estimate of LR and XGBoost and the inflation shrinks with $n$, a single estimate at $n=200$ is far from the reference, and nested CV picks the wrong model least often. The hold-out PR-AUC optimism also reappears and falls with $n$. They are the findings that depend on the mechanism (selection on the scoring folds, few observations, few positives) and not on the particular rule. The levels of the gaps do not carry over: on credit the mean AUC gaps are not mostly negative and nested CV is not pessimistic, and wrong model choices are more frequent. The reference score has a standard error of 0.007 to 0.011, as large as these differences, so the mean gaps of real data are not interpretable on their own, and the real-data check supports the direction of the findings, not their size. The sizes of the simulation results are conditional on the rules.

**Consistency of the decomposition with the other results.** The split of the gap into a training-size effect and an estimator error agrees with the main results. The error of naive CV exceeds that of nested CV by $+0.018$ for LR and $+0.015$ for XGBoost, close to the tuning effect measured as the difference of the two estimators ($+0.018$ and $+0.017$), as expected, since their fold models are trained on the same share of the data. The error of naive CV for LR and XGBoost together is positive at $n=200$ ($+0.013$, standard error 0.005), which is why the gap of naive CV can be positive at small $n$ (\fref{fig:split}). The error of the hold-out is about zero, so its gap is a size effect plus the large spread found in \sref{sec:spread}: it does not have a bias to explain beyond the training size. The negative gaps of the main grid are therefore a mix of three things: a training-size effect that is always negative, a tuning effect that is positive for tuned models, and, for nested CV, an estimator error that is negative.

**Implications for practice.** The simulation suggests four cautions. First, a point estimate should be accompanied by its likely error: at $n\le 500$, differences of a few AUC points between models cannot be resolved by a single estimate. Second, when tuned and untuned models are compared, an estimator that does not favor the tuned model, such as nested CV, is less likely to pick the wrong one. Third, a small hold-out should not be relied on when positives are rare. Fourth, under imbalance the choice of metric matters, and PR-AUC and probability metrics should be examined next to ROC-AUC. These suggestions follow from simulated settings and from two real datasets with one reference split each, and should be checked on more data before they are used as guidance.


# Threats to validity {#sec:validity}

**Construct validity.** The gap compares an estimate with the performance of the final model fitted on all $n$ customers, whereas the estimators score models trained on 70% or 80% of them. Every gap therefore mixes a training-size effect with the error of the estimator. We separated the two parts on the whole grid with 20 seeds for LR and XGBoost and 3 seeds for TabPFN (\sref{sec:decomp}), so the split is less precise than the main results, and for TabPFN it can only be read pooled over the grid. The truth is a hand-written rule of five facts whose weights and cut-offs are our own design values; it is much simpler than real churn and supports conclusions about estimators under controlled conditions, not about how customers churn. The threshold of F1 and accuracy is the prevalence of the whole training sample, which includes the held-out labels, a small leak that affects only these two secondary metrics. The configuration is selected by ROC-AUC for every metric, so the effect of tuning is measured for AUC; for other metrics the selected configuration is not optimized for the metric. Finally, pooling the predictions of five fold models lowers the pooled AUC compared with the average of the five fold AUCs: for plain LR without tuning (1,080 samples) by $0.0044$ (standard error 0.0002), by 0.007 at $n=200$ and 0.0065 at a 5% positive rate, so pooling explains a small part of the pessimism of CV and none of the differences between the estimators.

**Internal validity.** All results come from one version of the code and one set of package versions, with TabPFN at its default settings. XGBoost is tuned by a small random search (8 of 96 combinations), which limits the selection optimism it can show. LR and XGBoost evaluate a similar number of candidates, so the number of tuned hyperparameters is not separated from the size of the search. The customers are split into training and truth pools once, with one seed, so all replications share the same 2,113 truth customers and any peculiarity of that pool affects every gap alike; other splits were not examined. Two machines were used (\sref{sec:compute}). LR and TabPFN reproduce exactly between them, but XGBoost does not: in single replications AUC differs by up to 0.22. The 960 replications of $n=200$ at 5% come from the MacBook and the XGBoost replications of the other conditions from the Legion. On 96 replications of one condition run on both machines, the median absolute difference of XGBoost is 0.010 AUC and the 90th percentile 0.064, with mean differences between $-0.005$ and $+0.001$ AUC (standard errors 0.002 to 0.008), so we see no bias between the machines.

**External validity.** The study uses one set of covariates (7,043 telecom customers), one family of rules, sample sizes up to 1,000 and positive rates from 5% to 50%. The training pool has 4,930 customers, so at $n=1000$ a sample is 20% of it, above the usual 10% guideline for treating samples as independent, and the variability between replications is somewhat understated. The hand-written rule is sparse and simple, which may favor TabPFN, whose pretraining prior has the same character, so its lead over LR and XGBoost may not carry over to real data; the same applies to its robustness to irrelevant columns, which are independent standard normal columns here, whereas real irrelevant variables may be correlated or discrete. The comparison of run times (\sref{sec:compute}) is not like for like and holds only for tables of this size. The real-data check (\sref{sec:real}) covers two datasets and one reference split each, with a reference score whose standard error (0.007 to 0.011 AUC) is as large as the differences it is used to detect, with samples that overlap across seeds, and without the possibility to separate the size effect from the estimator error. On Telco, agreement with the simulation is partly self-consistency, because the covariates are shared. Other datasets, other reference splits and other models were not examined.

**Statistical conclusion validity.** Replications are draws from one finite pool and are not independent: the runs of one seed share customers across conditions and models. Standard errors are therefore clustered by seed; treating all replications as independent would make those of the main table about half as large. Clustering does not capture the dependence that comes from the shared finite pools, so the standard errors may still be somewhat too small. For TabPFN in the split of the gap, three seeds are too few for a reliable standard error. We report no significance tests and make no correction for the number of comparisons. The sensitivity check covers 24 of the 108 conditions with 40 of the 80 seeds, so only differences above about 0.005 can be interpreted. At $n=200$ and a 5% positive rate the number of positives is fixed at 10 instead of random (\sref{sec:design}). In the eight conditions with random counts, the mean gap of samples whose count is near its mean differs from the mean over all samples by less than 0.005 AUC (all 95% intervals include zero) and, for PR-AUC, by $-0.003$ to $+0.005$ except in one condition ($+0.013$), so fixing the count is unlikely to bias the gaps; the spread at this condition may be slightly understated because the count does not vary.


# Conclusion {#sec:conclusion}

We measured how far common estimates of classifier performance are from the exact truth, for logistic regression, XGBoost and TabPFN, in a simulation with real covariates and known churn probabilities. The answer to whether reported results can be trusted is conditional: on average the estimates are close to the truth, with gaps of mostly one to three AUC points, but a single estimate often is not. At $n=200$, 36% of the cross-validation, 40% of the nested cross-validation and 56% of the hold-out AUC estimates were off by more than 0.05, and the share is still 5% to 14% at $n=1000$.

Tuning on the scoring folds inflated AUC by about 0.017 to 0.018 for LR and XGBoost, and by nothing for the untuned TabPFN. This favors tuned models in comparisons, and naive cross-validation named the wrong best model in 39% of the replications, the hold-out in 36% and nested cross-validation in 25%. Scoring the models actually trained showed that the training-size effect, 0.005 to 0.016 AUC, accounts for most of the pessimism of naive CV and of the hold-out but only for a quarter to a half of that of nested CV, and that the hold-out has an estimator error of about zero. PR-AUC was optimistic under imbalance, mostly at small samples and for the hold-out. The main conclusions held under alternative weightings of the rule and under a truth based on a fitted logistic regression. On two real datasets the tuning inflation, the large spread of single estimates and the advantage of nested CV in model choice reappeared, whereas the size of the mean gaps did not carry over.

The study has clear limits: simulated rules, covariates from one dataset, sample sizes up to 1,000, and a real-data check on two datasets with one reference split each. The next steps are to run the split of the gap for TabPFN on all seeds, to add more real datasets and reference splits, and to extend the range of rules and sample sizes.

# Data availability {-}

The simulation code, the configuration, the analysis scripts, the per-replication results with a manifest of hashes and provenance, and the figures are kept in the project repository, https://github.com/datpetr/studying (the project folder is university/METU/sem_7/STAT499). The repository is private at the time of writing and is available on request; an archive with a DOI will be added with the final report. The simulation uses the Telco Customer Churn data from Kaggle (Telco Customer Churn, n.d.) under the licence of its provider, and the real-data check also uses the Taiwan credit default data from the UCI Machine Learning Repository (Default of Credit Card Clients, n.d.; licence CC BY 4.0).


# References {-}

```{=latex}
\begingroup\small\raggedright\setlength{\leftskip}{1.1em}\setlength{\parindent}{-1.1em}\setlength{\parskip}{2pt}\makeatletter\@afterindenttrue\makeatother
```

S. Arlot and A. Celisse. A survey of cross-validation procedures for model selection. *Statistics Surveys*, 4:40–79, 2010. doi: 10.1214/09-SS054.

S. Bates, T. Hastie, and R. Tibshirani. Cross-validation: what does it estimate and how well does it do it? *Journal of the American Statistical Association*, 119(546):1434–1445, 2024. doi: 10.1080/01621459.2023.2197686. arXiv:2104.00673.

G. C. Cawley and N. L. C. Talbot. On over-fitting in model selection and subsequent selection bias in performance evaluation. *Journal of Machine Learning Research*, 11:2079–2107, 2010.

T. Chen and C. Guestrin. XGBoost: a scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD Conference*, pages 785–794, 2016.

Default of Credit Card Clients. UCI Machine Learning Repository, n.d. URL <https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients>. Licence CC BY 4.0; obtained through OpenML (data id 42477).

T. G. Dietterich. Approximate statistical tests for comparing supervised classification learning algorithms. *Neural Computation*, 10:1895–1923, 1998.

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
