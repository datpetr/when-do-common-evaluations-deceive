# Methods

## Design of the simulation experiment

*Status (2026-10-21).* Seeds 0–9 are finished for all three models. The design below is run with 80 replications (seeds 0–79); seeds 10–79 have not been run yet.

### Aim and logic

The study measures the gap between the *observed* performance of a classifier (naive cross-validation, nested cross-validation, hold-out) and its *true* performance. True performance requires a data-generating process whose probabilities are known, so the study uses a semi-synthetic design: the covariates are the real Telco customers (7,043 rows, 19 predictors) and only the outcome is simulated.

### Data-generating process

1. A L2-regularised logistic regression is fitted to the full Telco data (`TotalCharges` cube-rooted, all predictors z-scored). Its linear predictor is the *true logit* $\eta(x)$.
2. **Boundary.** *Linear*: $\eta(x)$ as fitted. *Curved*: $\eta(x) + 0.5\,(\text{tenure}_z^2 - 1) + 0.5\,\text{MonthlyCharges}_z \cdot \text{Contract(two year)}_z$.
3. **Positive rate.** The intercept is shifted by bisection until the mean of $p(x)=\operatorname{expit}(\eta(x)+\text{shift})$ over the 7,043 customers equals the target rate.
4. **Training data.** For each replication, $n$ distinct customers are drawn without replacement from the pool, and $y \sim \text{Bernoulli}(p(x))$. $k$ independent $N(0,1)$ columns are appended as irrelevant variables. The seed fixes the sample, the labels and the noise columns.
5. **Replications with fewer than 10 positives are skipped** (this mostly affects $n=200$ at 5% positives).

### Factors

| Factor | Levels |
|---|---|
| Sample size $n$ | 200, 1000 |
| Irrelevant variables $k$ | 0, 10, 50, 200 |
| Positive rate | 50%, 25%, 5% |
| True boundary | linear, curved |

This gives 2 × 3 × 2 × 4 = 48 conditions, each replicated 80 times (seeds 0–79). Every model sees the same training data, the same hold-out split and the same truth sample in a given replication.

### Models

| Model | Tuning | Selection criterion |
|---|---|---|
| Logistic regression (L2, standardised inputs) | grid over $C \in \{0.001, 0.01, 0.1, 1, 10\}$, 3-fold stratified CV | ROC-AUC |
| XGBoost | random search, 8 draws from `max_depth` {2,3,4,6}, `learning_rate` {0.03,0.1,0.3}, `n_estimators` {100,300}, `subsample` {0.7,1}, `colsample_bytree` {0.5,1}; 3-fold stratified CV | ROC-AUC |
| TabPFN (v9.2.0, default settings) | none | – |

All preprocessing for LR is fitted inside the training folds only.

### Observed estimates

- **Naive CV:** the selected configuration is scored by 3-fold CV on the same folds that selected it. TabPFN has nothing to select, so its naive and nested CV coincide.
- **Nested CV:** outer 5-fold stratified CV; the whole tuning step is repeated inside each outer training part.
- **Hold-out:** stratified 70/30 split; the model is tuned and fitted on the 70% and scored once on the 30%.

For the CV estimates, the out-of-fold predictions of all $n$ rows are *pooled* and each metric is computed once on them. It is not averaged over folds.

### True performance

The final model, fitted on all $n$ rows, predicts a *truth sample* of 5,000 customers drawn (with replacement) from the pool, once per condition and shared by all replications and models. Each truth row enters twice, as a positive with weight $p(x)$ and as a negative with weight $1-p(x)$. Every metric is therefore the exact expectation under the known $p(x)$, and no sampled labels are involved.

### Metrics

ROC-AUC, PR-AUC (average precision), Brier score, log loss, F1 and accuracy. F1 and accuracy use the threshold equal to the training prevalence. The quantity analysed is the gap *observed minus true*.

### Known limitations of the design

- The truth sample comes from the same 7,043-customer pool as the training data, so training customers can appear in it.
- $n=5000$ and the planned 50,000-row truth sample were dropped because TabPFN prediction cost grows with the size of the truth sample (about 4 minutes per replication at 50,000 rows).
- Expected calibration error, named in the proposal, is not computed; log loss is used instead.

## Computing environment

All three models were run on one machine, so that timing and numerical behaviour are comparable.

| Item | Value |
|---|---|
| Machine | MacBook Pro (Mac17,2) |
| Chip | Apple M5, 10 CPU cores (4 performance, 6 efficiency), 10-core GPU (Metal 4) |
| Memory | 32 GB unified |
| Operating system | macOS 26.6.2 |
| Python | 3.12.13 (environment managed with `uv`, versions pinned in `uv.lock`) |
| Libraries | scikit-learn 1.9.1, XGBoost 3.4.1, TabPFN 9.2.0, PyTorch 2.14.1, NumPy 2.5.4, pandas 3.0.6, SciPy 1.18.1 |

**Execution.**

- LR and XGBoost run on the CPU in 8 parallel worker processes, each limited to one thread.
- TabPFN runs in one process on the Apple GPU through PyTorch's MPS backend. It does not fall back to the CPU.
- The command lines are in `manage.py` / `scripts/sim.py`, and each replication's wall time is stored in the `seconds` column of the results files.

**Cost.** Mean time per replication in this design:

| Model | Seconds per replication | Basis |
|---|---|---|
| LR | 0.4 | one seed, 8 conditions, single process |
| XGBoost | 12.9 | same |
| TabPFN | 23.7 | mean of the 424 finished replications |

Time grows with $k$ and $n$; XGBoost at $n=1000$, $k=200$ takes 55 s. Estimated remaining cost of seeds 10–79: LR and XGBoost together about 2–3 hours on 8 workers, TabPFN about 20 hours on one worker.

Reproducibility: every random step is seeded. Bit-for-bit reproducibility of TabPFN on the GPU has not been verified.
