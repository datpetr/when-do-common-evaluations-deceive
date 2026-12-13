# Simulation Pre-Plan (Option B: semi-synthetic, Telco-based)

Project: *When Do Common Evaluations Deceive?* (STAT499). Status: pre-plan, not yet implemented.

> **Superseded (2026-12-13).** Kept as the record of the proposal stage. The study as run differs: churn comes from a hand-written rule, not a fitted logistic regression; samples are drawn without replacement from a 70% training pool and scored on a 30% truth pool; n is 200, 500 and 1000; there are 108 conditions with 80 replications. The current design is in `paper/sections/methods.md` and [data_preparation_and_generation.md](data_preparation_and_generation.md).

## 1. Goal

Measure the gap between **observed** performance (CV / hold-out) and **true** performance for LR, XGBoost and TabPFN, under controlled conditions. This needs data where the true performance is known exactly. Real Telco cannot provide that: each customer has one noisy label, and the true P(churn | x) is unknown.

Models are never transferred from simulation to Telco. Every model is refit from scratch on each dataset. What carries over is the **pattern** of the gap (e.g. "gap grows with tuning, shrinks with n").

## 2. Approach: semi-synthetic ("plasmode") simulation

Keep the real Telco covariates and simulate only the outcome from a model fitted to Telco.

### 2.1 Generator

1. **Prepare Telco** (see section 5): drop `customerID`, fix `TotalCharges`, encode the target. This gives a clean covariate matrix X (7,043 rows, 19 predictors).
2. **Fit the truth model.** Fit L2-regularised LR on the full Telco data. Its coefficients β (and intercept β0) define the **true logit**: `eta(x) = β0 + x·β`.
3. **Draw covariates.** Bootstrap rows of X from Telco. This keeps the real types, category frequencies and correlations.
4. **Draw outcomes.** `y ~ Bernoulli(sigmoid(eta(x)))`.
5. **Truth.** Because `p(x) = sigmoid(eta(x))` is known for every row, the true accuracy, ROC-AUC, PR-AUC, F1, Brier score and calibration error of any fitted model are computed exactly. Use a large fresh sample (about 50,000 rows) from the same generator, scoring against `p(x)` (or against freshly drawn y).

### 2.2 Design factors (unchanged from the proposal)

| Factor | Levels | How it is implemented |
|---|---|---|
| Sample size n | 200, 1000, 5000 | bootstrap n rows |
| Irrelevant variables | 0, 10, 50, 200 | append independent noise columns (not in `eta`) |
| Positive rate | 50%, 25%, 5% | shift the intercept β0 by bisection until mean(p) hits the target |
| True boundary | linear, curved | linear: `eta` as above. Curved: add terms to `eta` (see 2.3) |

3 x 4 x 3 x 2 = **72 conditions**, 100 replications each. If TabPFN or tuning is too slow, run a subset.

### 2.3 Curved boundary (to be fixed before coding)

Add to the linear `eta`: a squared term for `tenure` and an interaction between `Contract` and `MonthlyCharges`. Coefficients for the added terms are chosen so that the curved and linear variants have a similar true AUC, so that differences between them come from the shape of the boundary and not from signal strength.

### 2.4 Replication protocol

- Fixed seed per (condition, replication).
- Each replication: draw a training set of size n, fit and tune each model, record the observed estimates (nested CV and hold-out), then score the fitted model on the 50,000-row truth sample.
- The truth sample is drawn once per condition and shared across replications.
- All preprocessing is fitted **inside training folds only**.

## 3. Why we chose this design

1. **Known truth.** Exact true performance is what the research questions (RQ1 to RQ4) need.
2. **Same fields as Telco.** The same columns, types and preprocessing pipeline run on the simulated and the real arm, so the two are directly comparable and RQ5 has a clean answer.
3. **Realistic difficulty for free.** β comes from a Telco fit, so signal strength matches Telco and needs no hand-tuning. A purely synthetic Gaussian generator would need arbitrary choices (distributions, signal scale) and would not look like Telco: it has no categorical variables and no correlated features.
4. **Standard practice.** Semi-synthetic ("plasmode") simulation is an established method when realism matters, and the factorial design follows ADEMP (Morris et al. 2019, already cited in the proposal).

## 4. Known limitations

- **LR is the true model in the linear variant**, so it has an advantage there. The curved variant counters this, so it must stay in the design.
- **Finite x-space.** Bootstrapping 7,043 rows means training and truth samples share x-points, which slightly understates overfitting to the x-distribution.
- **Deviation from the proposal.** The proposal says "5 relevant predictors". This design uses all 19 Telco predictors as relevant, plus the noise columns. The factors and the number of conditions are the same. To be flagged to the supervisor.
- **Scope.** Conclusions are limited to Telco-like tabular data.
- **Degenerate cell.** n = 200 with 5% positives gives about 10 positives, so about 2 per validation fold. PR-AUC and F1 will be very unstable there. Keep the cell and report it as such, or drop it (decision pending).

## 5. Checking on the real data later (Telco arm)

Real Telco has no known truth, so true performance is replaced by performance on a held-out test set.

1. **Preparation** (same function used by the simulation):
   - drop `customerID`
   - convert `TotalCharges` to numeric (about 11 blank rows, tenure 0: drop or set to 0, decision pending)
   - `Churn` Yes/No to 1/0 (should give 26.5% positive)
   - make binary columns consistent (including `SeniorCitizen`)
   - decide whether to collapse the "No internet service" / "No phone service" levels (decision pending)
2. **Split.** A 30% stratified hold-out with a fixed seed is the **baseline test set**. It is never used for tuning or selection.
3. **Training draws.** From the remaining 70%, draw random training sets of sizes matching the simulation (200, 1000, 5000), with noise columns added if needed, repeated over many replications.
4. **Same protocol.** The same models, tuning (nested stratified CV, same search budget) and metrics as in the simulation. The gap is **observed (CV) minus hold-out performance**.
5. **Caveats.** The hold-out is itself a noisy estimate of truth. With about 2,100 rows and 26.5% positives, its standard error is about 0.01 in AUC, so gaps smaller than this cannot be told apart from noise. Report confidence intervals.
6. **Comparison.** Compare the direction and rough size of the gap per model and per factor with the simulation results (RQ5). Agreement supports the simulation findings. Disagreement is a result in itself and is reported honestly.

## 6. Open decisions

- [ ] Final definition of the curved terms (2.3)
- [ ] Keep or drop the n = 200, 5% positive cell
- [ ] `TotalCharges` blanks: drop or set to 0
- [ ] Collapse "No internet/phone service" levels or keep
- [ ] Tell the supervisor about the 19-predictor change

## 7. Preprocessing decisions (final)

Follows the STAT 411 lecture workflow. Code: `src/1_preprocessing/preprocessing.ipynb` (full walk-through with outputs), `telco.py` (loader), `*_check.py` (evidence).

**Order.** Clean (deterministic, learns nothing) -> split 70/30 stratified -> fit every data-dependent step on the training part only (inside each CV fold in the study).

### Cleaning (Telco)
- drop `customerID`; `TotalCharges` text -> numeric, 11 blanks (tenure 0) set to 0
- collapse "No internet service" / "No phone service" to "No"; `SeniorCitizen` 0/1 -> No/Yes; target -> 1/0
- no NaN, no duplicates, no IQR outliers. 40 identical rows appear after dropping the ID; kept (different customers).

### Continuous variables
- Rule: transform only variables with |skew| > 0.5 (only `TotalCharges`, skew 0.98). On the training data Tukey's ladder gives skew 0.98 (none), 0.31 (sqrt), **0.00 (cube root)**, -0.83 (log1p), so the cube root is used.
- Then z-score all three (`tenure`, `MonthlyCharges`, `TotalCharges`).
- Spikes (tenure 1 and 72, no-internet plans near $20, TotalCharges = 0) are real customers and are kept. Clipping at the 5th-95th percentiles was worse (AUC -0.0025, log loss +0.0041); rank-to-normal gave no gain (`spike_check.py`, paired repeated CV, LR).
- Cube root + z-score vs plain z-score: AUC 0.8464 vs 0.8441 (same folds).

### Categorical variables
- 13 Yes/No columns -> one 0/1 column each.
- `InternetService`, `PaymentMethod`, `Contract` -> dummy encoding (N-1 columns). Reference levels: DSL, Bank transfer (automatic), Month-to-month.
- `Contract` is ordered but not ordinal-coded: churn rates 42.5% / 10.5% / 3.1% are not equally spaced.
- Not used: label encoding (invents an order), frequency/count/target encoding (for high cardinality; max here is 4 levels).
- Result: 23 numeric columns (3 continuous + 13 binary + 2 + 3 + 2 dummies).

### Per model
- LR: cube root on `TotalCharges`, then z-score **every** column (continuous, dummies, noise). Reason: with an L2 penalty, unscaled 0/1 dummies (variance <= 0.25) are penalised harder than unit-variance noise; the truth fit already z-scores all columns. Code: `features.py`, fitted inside each fold.
- XGBoost, TabPFN: the same encoded columns without the cube root / z-score (monotone transforms and scaling do not affect trees; TabPFN preprocesses internally).
- Robustness check planned: final LR once with plain z-score (no cube root); optionally LR with binned tenure (lecture slide 79), since it gives LR extra help.

### Not applied
Binning, feature creation, PCA / feature selection (feature selection is studied separately, week 8).
