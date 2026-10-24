# Methods

## Design of the simulation experiment

*Status (2026-10-23).* The design below is fixed, and every design value lives in `config.toml` (a template is tracked as `config.example.toml`), which all programs read through one loader. The churn rule was changed after a first complete run (72 conditions × 80 replications, all three models) that used a logistic regression fitted to Telco as the truth. That run is superseded; the new rule (see "Data generator") has been implemented and tested but not yet run in full.

### Aim and logic

The study measures the gap between the *observed* performance of a classifier (cross-validation, nested cross-validation, hold-out) and its *true* performance on new customers. True performance requires a data-generating process whose probabilities are known, so the study uses a semi-synthetic design: the covariates are the real Telco customers (7,043 rows, 19 predictors; Kaggle Telco Customer Churn dataset) and only the outcome is simulated. The study is planned and reported following the ADEMP framework for simulation studies (Morris et al., 2019).

### Customers: a training pool and a truth pool

The 7,043 customers are split once, stratified on the original churn label with a fixed seed, into a **training pool** (70%, 4,930 customers) and a **truth pool** (30%, 2,113 customers). The split is the same for every condition, replication and model. Training samples are drawn only from the training pool and true performance is computed only on the truth pool, so true performance is always performance on customers the model has never seen.

### Data-generating process

1. **True churn probability.** A hand-written points rule built from five real Telco columns gives every customer a probability $p(x)$. Nothing is fitted to the churn labels; the construction and its justification are in "Data generator" below.
2. **Boundary.** Three versions of the rule: *additive*, *interaction* and *rules*.
3. **Positive rate and difficulty.** Two constants are set by bisection on the whole Telco pool: the shift gives the target mean of $p(x)$, and the strength gives a best possible AUC of 0.85 in every cell.
4. **Training data.** For each replication, $n$ distinct customers are drawn without replacement from the training pool, and $y \sim \text{Bernoulli}(p(x))$. $k$ independent $N(0,1)$ columns are appended as irrelevant variables. The seed fixes the customers and the labels; the noise columns are drawn afterwards, so the four noise levels of one seed share the same customers and labels.
5. **Replications with fewer than 10 positives are skipped.** This affects only $n=200$ at 5% positives: the number of positives per sample has mean 10.1 and SD 3.1, so about 45% of draws are skipped and about 55% kept (a simulation of 2,000 draws per cell). The kept samples have a positive rate of about 6.2% instead of 5%.

### Factors

| Factor | Levels |
|---|---|
| Sample size $n$ | 200, 500, 1000 (4%, 10%, 20% of the training pool) |
| Irrelevant variables $k$ | 0, 10, 50, 200 |
| Positive rate | 50%, 25%, 5% |
| True churn rule | additive, interaction, rules |

This gives 3 × 3 × 3 × 4 = 108 conditions, each replicated 80 times (seeds 0–79). In a given replication every model sees the same training data, the same hold-out split and the same truth sample.

### Models

| Model | Tuning | Selection criterion |
|---|---|---|
| Logistic regression (L2, standardised inputs) | grid over $C \in \{0.001, 0.01, 0.1, 1, 10\}$, 5-fold stratified CV | ROC-AUC |
| XGBoost (Chen and Guestrin, 2016) | random search, 8 draws from `max_depth` {2,3,4,6}, `learning_rate` {0.03,0.1,0.3}, `n_estimators` {100,300}, `subsample` {0.7,1}, `colsample_bytree` {0.5,1}; 5-fold stratified CV | ROC-AUC |
| TabPFN (Hollmann et al., 2025; package v9.2.0, default settings) | none | – |

All preprocessing for LR is fitted inside the training folds only.

### Observed estimates

All three use stratified folds and are computed on the $n$ training rows only.

- **Cross-validation (tuned on its own folds):** the configuration chosen by the 5-fold search is scored by 5-fold CV on the same folds that chose it. This is how CV is usually reported after tuning. TabPFN has nothing to select, so for it this is plain 5-fold CV.
- **Nested CV:** outer 5-fold stratified CV, with the whole tuning step (5-fold) repeated inside each outer training part. Because TabPFN is not tuned, its nested CV equals its CV. Nested CV is the recommended remedy for the optimism of scoring a tuned model on the folds that selected it (Varma and Simon, 2006; Cawley and Talbot, 2010; scikit-learn developers, n.d.). Wainer and Cawley (2021) report, on 115 binary datasets, that cheaper non-nested ("flat") CV generally selects an algorithm of similar quality to nested CV when the algorithms have few hyperparameters.
- **Hold-out:** stratified 70/30 split; the model is tuned (5-fold) and fitted on the 70% and scored once on the 30%.

For the CV estimates, the out-of-fold predictions of all $n$ rows are *pooled* and each metric is computed once on them, instead of averaging over folds.

### True performance

The final model, fitted on all $n$ training rows, predicts every customer of the truth pool. Each customer enters twice, as a positive with weight $p(x)$ and as a negative with weight $1-p(x)$. Every metric is therefore the exact expectation under the known $p(x)$ over the truth pool, and no sampled labels are involved. The same truth sample is used for all replications of a condition.

### Metrics

ROC-AUC, PR-AUC (average precision; Saito and Rehmsmeier, 2015, discuss its use under imbalance), Brier score, log loss, F1 and accuracy. F1 and accuracy use the threshold equal to the training prevalence. The quantity analysed is the gap *observed minus true*. ROC-AUC, PR-AUC, Brier and log loss are the primary metrics. F1 and accuracy depend on the threshold and are very noisy with few positives, so they are reported as secondary.

### Analysis plan

Within a single condition the gap is noisy (about 0.04–0.05 in AUC at small $n$ with a few replications), so single-condition tables are descriptive only. Conclusions rest on pooled effects of the factors (a regression of the gap on model, estimator, $n$, $k$, rate and boundary) and on paired contrasts between estimators or models computed on the same data. Standard errors are reported throughout.

### Known limitations of the design

- The customers come from one finite pool. At $n=1000$ a training sample is 20% of the training pool, which is above the usual 10% guideline for treating samples as independent, so the variability between replications is somewhat understated.
- The CV and nested CV models are trained on 80% of $n$, while the "true" model is trained on all $n$. Part of the gap is this difference in training size, not only estimator bias.
- The $n=200$, 5%-positive cell has about 55% usable replications (roughly 44 of 80) and an upward-shifted positive rate of about 6.2% (see above).
- $n=5000$ and the planned 50,000-row truth sample from the proposal were dropped, because the training pool has only 4,930 customers and TabPFN prediction cost grows with the size of the truth sample.
- Expected calibration error, named in the proposal, is not computed; Brier score and log loss measure probability quality instead.
- The churn rule uses five relevant ingredients, as in the proposal, but they are taken from real Telco columns, and the other 14 real columns and the noise columns carry no signal. The weights of the rule are our own design values, not estimates (see "Data generator").
- XGBoost tuning uses a small random-search budget (8 draws), which limits the amount of selection optimism it can show.
- The real-data check (RQ5) uses two datasets. The first (Telco) shares its covariates with the simulation: the same 7,043 customers define both the training pool and the truth pool of the simulator. Agreement between the simulation and Telco is therefore partly self-consistency, not external validation. The second, independent dataset is the only genuine external check. Two datasets are not sufficient to generalise the simulation findings to all tabular binary classification problems; the real-data arm is a plausibility check, not the source of the study's conclusions. Generalisability rests on the factorial simulation design, which spans a wide range of $n$, imbalance rates, noise levels and boundary shapes.

## Computing environment

All three models are run with the same code, configuration and package versions (pinned in `uv.lock`).

| Item | Value |
|---|---|
| Machine | MacBook Pro (Mac17,2) |
| Chip | Apple M5, 10 CPU cores (4 performance, 6 efficiency), 10-core GPU (Metal 4) |
| Memory | 32 GB unified |
| Operating system | macOS 26.6.2 |
| Python | 3.12.13 (environment managed with `uv`) |
| Libraries | scikit-learn 1.9.1, XGBoost 3.4.1, TabPFN 9.2.0, PyTorch 2.14.1, NumPy 2.5.4, pandas 3.0.6, SciPy 1.18.1 |

**Execution.**

- LR and XGBoost run on the CPU in parallel worker processes, each limited to one thread.
- TabPFN runs in one process on the Apple GPU through PyTorch's MPS backend, with single-threaded math libraries. It does not fall back to the CPU.
- Results are appended to a CSV after every replication, and an interrupted run resumes from the file. The wall time of each replication is stored in the `seconds` column.

**Cost.** From a pilot on a subset of conditions (seconds per replication, one process):

| Model | $n=200$ | $n=500$ | $n=1000$ | Note |
|---|---|---|---|---|
| TabPFN, 0 / 50 noise columns | 10 / 12 | 12 / 16 | 15 / 22 | cells with 200 noise columns cost about three times more |
| LR + XGBoost, 0 / 50 noise columns | 7 / 18 | 8 / 35 | 10 / 50 | measured with eight workers running together |

The full run of 5,760 replications per model is estimated at about 27–35 hours for TabPFN and about 7 hours for LR and XGBoost on this machine. Every random step is seeded; bit-for-bit reproducibility of TabPFN on the GPU has not been verified.
