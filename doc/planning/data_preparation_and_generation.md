# How the Telco data was prepared and how the simulated data is generated

Code: `src/1_preprocessing/telco.py` (cleaning, encoding), `src/1_preprocessing/features.py` (LR scaling), `src/2_simulation/sim.py` (generator).

## 1. Preparing the original Telco data

The raw file is `data/telco/raw.csv` (7,043 customers, 21 columns). Preparation has two parts. The first is deterministic and learns nothing from the data, so it is safe before any split. The second learns from the data, so it is fitted only on training parts.

### 1.1 Cleaning (`clean_telco`)

| Step | What | Why |
|---|---|---|
| Drop `customerID` | removed | an identifier carries no signal |
| `TotalCharges` | text converted to a number | the column was stored as text |
| 11 blank `TotalCharges` | set to 0 | all 11 are customers with tenure 0, not billed yet (asserted in code) |
| "No internet service", "No phone service" | merged into "No" | they repeat information already in `InternetService` and `PhoneService` |
| `SeniorCitizen` | 0/1 changed to No/Yes | makes all binary columns look alike |
| `Churn` | Yes/No changed to 1/0 | the target, 26.5% positive |

No missing values, no IQR outliers and no duplicate customers remain. 40 identical rows appear after the ID is dropped. They are kept, as they are different customers.

Result: `data/telco/clean.csv` (7,043 rows, labels kept as text).

### 1.2 Encoding (`load_telco`)

- 13 Yes/No columns become one 0/1 column each.
- `InternetService`, `PaymentMethod` and `Contract` become dummy columns with one level dropped (N-1 columns). Reference levels are DSL, Bank transfer (automatic) and Month-to-month.
- `Contract` is ordered but not coded as 1, 2, 3, because its churn rates (42.5%, 10.5%, 3.1%) are not equally spaced.
- Not used: label encoding (invents an order), frequency, count or target encoding (meant for many levels, and the maximum here is 4).

Result: 23 numeric columns (3 continuous, 13 binary, 7 dummies), saved with the target in `data/telco/encoded.csv`. The values are on their original scale.

### 1.3 Scaling (done per model, inside each training fold, not stored in the files)

- **Logistic regression** (`lr_preprocessor`): take the cube root of `TotalCharges`, then z-score every column. The cube root is used because `TotalCharges` is the only variable with |skew| > 0.5 (0.98). On the training data, Tukey's ladder gives skew 0.98 (none), 0.31 (sqrt), 0.00 (cube root) and -0.83 (log1p). Dummies are z-scored too, so that an L2 penalty treats them like unit-variance noise columns.
- **XGBoost and TabPFN**: the 23 encoded columns as they are. Trees do not care about monotone transforms or scale, and TabPFN preprocesses internally.

Not applied: binning, feature creation, PCA and feature selection.

## 2. Generating simulated data

The method is semi-synthetic (plasmode). Real covariates are kept, and only the outcome is simulated from a hand-written rule, so the true probability of churn is known. Nothing in the rule is fitted to the real labels. The values below are in `config.toml` (`[design]`, `[truth]`).

### 2.1 Pools

The 7,043 customers are split once, stratified on the real churn label with a fixed seed, into a training pool (70%, 4,930) and a truth pool (30%, 2,113). Training samples come only from the training pool.

### 2.2 The churn rule

| Fact | Points |
|---|---|
| Month-to-month contract | 1.0 |
| Tenure under 12 months | 0.8 |
| Fiber optic internet | 0.5 |
| No tech support | 0.4 |
| Monthly charges above the median | 0.3 |

`p(x) = expit(strength * score(x) + shift)`. Both constants are found by bisection on the whole pool: `shift` sets the positive rate (50%, 25%, 5%), `strength` sets the best possible AUC to 0.85.

Three versions: `additive` (points add up), `interaction` (0.8 extra for month-to-month with short tenure, and for fiber with high charges), `rules` (an if-then table).

### 2.3 Drawing one dataset (`Generator.draw`)

1. Draw `n` (200, 500, 1000) distinct customers from the training pool.
2. Draw `y ~ Bernoulli(p(x))`.
3. At n = 200 with a 5% rate, redraw until there are exactly 10 positives.
4. Append 0, 10, 50 or 200 independent standard normal noise columns.

### 2.4 True performance

The final model is scored on every customer of the truth pool, each as a positive with weight `p(x)` and a negative with weight `1 - p(x)`. No sampled labels are used.

## 3. Saved example dataset

`data/sim/sim_linear_n10000_rate25_noise10.csv` comes from the earlier generator (a fitted logistic regression as truth, sampling with replacement). The study does not use it.

## 4. Known limits

- The rule is sparse and simple and is not a model of real churn.
- One set of covariates and one split into pools.
- Conclusions are limited to Telco-like tabular data.
