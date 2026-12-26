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
