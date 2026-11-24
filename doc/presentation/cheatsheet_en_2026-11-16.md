# Cheat sheet: 16 November 2026 (English)

Deck: https://claude.ai/artifact/Qdrczf8DYDb7buQ7PrjCCc · 19 slides, about 17 minutes. Every slide has exactly 2 clicks (→ or space): 1 = text on the left, 2 = chart or table on the right. If short on time, skip slides 4, 6, 10, 13, 15 and 17.

## The 4 ideas to remember if you forget everything else
1. **A reported score is only an estimate.** On real data the truth is unknown. In our simulation the truth is exact, so we can measure the gap = observed − true.
2. **Naive CV chooses the setting and scores on the same data, so its score is about 0.018 AUC higher than nested CV's.** Nested CV and hold-out keep the scoring data out of the choice, so they are honest about tuning. Compared with the true value, all three estimates are on average below it (models train on less data than the final model). Hold-out is noisy (small test set).
3. **One estimate on a small sample can be far off.** At n = 200, 36% / 40% / 56% of estimates (naive / nested / hold-out) miss by more than 0.05.
4. **Nested CV picks the wrong model least often** (25% vs 39% for naive CV).

## Simple explanations (if you get lost)
- **C** = the strength dial of logistic regression. Small C squeezes the weights toward zero (cautious). Large C lets them grow (flexible, can memorize noise). We try 5 values (0.001, 0.01, 0.1, 1, 10) and keep the best by 5-fold CV.
- **Exam analogy.** If you pick the best study method using a practice test and then report that same practice score as your real level, it is too high. To know the truth, grade on questions that did not help the choice.
- **Naive CV:** choose C and score on the same folds. **Nested CV:** lock a fold away, choose C on the other 400, train on them, predict the locked fold, repeat 5 times, compute AUC once. **Hold-out:** one 70/30 split; choose C on the 70, score once on the 30.
- **expit** = the logistic function 1 / (1 + e^(−z)). It turns a score into a probability.

## Slide by slide

| # | Slide | Say (1–3 short points) | Numbers |
|---|---|---|---|
| 1 | Cover | Who you are. Today: data analysis, methodology, preliminary results. | |
| 2 | How wrong is a reported score? | A score is only an estimate. Truth is unknown on real data, so we simulate. Gap = observed − true. Four questions RQ1–RQ4; RQ5 (real data) is next. | |
| 3 | Telco data at a glance | Real customers are the covariates. Only missing values: 11 blank TotalCharges (tenure 0), set to 0. Real churn is imbalanced. | 7,043 customers · 19 predictors (3 numeric, 16 categorical) · 26.5% churn |
| 4 | Each rule fact raises churn | We checked the five facts of our churn rule against real churn. All raise it. The rule's weights are our own, not fitted. | tenure < 12 mo 48.3% · month-to-month 42.7% · fiber 41.9% · charges > median 35.2% · no tech support 31.2% · all 26.5% |
| 5 | Real customers, simulated churn | Keep real customers, simulate churn from a hand-written rule, so p(x) is exact. A fitted LR as truth would favour LR. Best possible AUC = 0.85 everywhere. | 70% training pool, 30% truth pool |
| 6 | 108 conditions × 80 runs | Four factors: n, noise columns, positive rate, rule shape. Same data for all models in a run. | 3×4×3×3 = 108 · 80 reps · 8,640 per model |
| 7 | 3 models × 3 estimators | Tuning gradient: LR 1 setting, XGBoost 5, TabPFN 0. Naive CV, nested CV, hold-out. True score = final model on the truth pool with exact p(x). | |
| 8 | TabPFN is the truly best model | Before the gaps: how good the models really are. TabPFN is best and flat with noise columns. | true AUC: TabPFN **0.828**, XGBoost 0.800, LR 0.798 (ceiling 0.85) · best in 89% / 7% / 4% of runs |
| 9 | Estimates are below the true value | On average observed AUC is below the truth by 1–3 points. TabPFN is truly best. | gaps −0.003 to −0.026 · TabPFN 0.828, XGBoost 0.800, LR 0.798 |
| 10 | Gap depends on the condition | Worst at small n and 5% rate. The sign flips: XGBoost naive is above the true value in one cell. | LR nested −0.063 · XGBoost naive +0.014 (n=200, 5%) |
| 11 | One estimate can miss by a lot | The average bias is small, the scatter is big. Hold-out is the noisiest. | n=200: 36 / 40 / 56% · n=1000: 5 / 7 / 14% · 5% rate: 62–75% |
| 12 | Tuning adds about +0.018 AUC | Naive minus nested isolates tuning on the scoring folds. 1 or 5 settings give the same inflation. TabPFN has none. | LR +0.0181 · XGBoost +0.0172 · TabPFN 0 |
| 13 | PR-AUC is above the true value | With rare positives PR-AUC is above the true value, mostly on hold-out. ROC-AUC is below it. At 5% rate the sample has 5% positives everywhere (n=200: count fixed at 10). | hold-out at 5% rate: +0.10 / +0.05 / +0.03 |
| 14 | Picking the wrong model | Rank the three models by each estimator and compare with the true ranking. Nested picks best. XGBoost vs LR is a coin flip. | naive 38.9 · hold-out 35.7 · nested 25.3 · always TabPFN 10.9 (%) |
| 15 | Close models are hard to tell apart | Same question for two models at a time. XGBoost vs LR is a coin flip; nested helps vs TabPFN. | wrong pair, naive / nested: TabPFN vs LR 20.7 / 10.1 · TabPFN vs XGBoost 27.7 / 18.4 · XGBoost vs LR 30.9 / 31.4 |
| 16 | Same story under other truths | A fitted-LR truth and three reweighted rules give the same conclusions. | nested wrong 24–25% · naive 36–39% · tuning +0.017 to +0.019 |
| 17 | Where the gap comes from | Part of each gap is a smaller training set. Size effect −0.005 to −0.016; hold-out error about 0; nested-CV gap mostly estimator error. | LR nested −0.024 = −0.006 + −0.019 · XGB naive error +0.007 |
| 18 | Real data | Taiwan credit (and Telco): same direction, not the same size. Reference noise ±0.007. | tuning +0.019 / +0.024 at n=200 · nested wrong 32% vs naive 46% |
| 19 | Where we stand | Found / Limits / Your input. Ask the three questions. | |

## Limits (say them before they are asked)
- Results depend on the simulated rules and one covariate set (Telco).
- n = 200 at 5% positives: the number of positives is fixed at 10 (no draws skipped). All side checks (sensitivity, same-size, alternative truth) were re-run with the fixed count on 2026-11-22; no analysis uses the skip rule any more.
- Real-data check (RQ5) not done; Taiwan credit default data is prepared.
- The hold-out's estimator error is about zero (same-size experiment, re-run): its negative gap is a training-size effect (the model is trained on 70% of the sample). The earlier positive error (+0.022 at n = 200) was caused by the skip rule. No open question remains here.
- Part of the XGBoost results ran on a second machine.
- Descriptive analysis only, no significance tests.

## Questions to ask the supervisor (slide 15)
1. Add more real datasets and reference splits (RQ5 is done on credit and Telco)?
2. Run the training-size split for TabPFN on all seeds (it has 3), and add more real datasets or reference splits?
3. What should I prioritise next?

## Terms in plain words
- **TabPFN** (Tabular Prior-data Fitted Network) is a pretrained transformer model for small tables (Hollmann et al., Nature 2025). It was trained once on millions of synthetic datasets, so it predicts directly from your training table in a single pass, with **no tuning**. That is why it is our zero-tuning control case: naive and nested CV give the same score for it.
- **Optimistic / pessimistic: always compared with the true value.** Gap = observed − true. Pessimistic = the estimate is **below** the truth. Optimistic = **above** it. "Naive CV is inflated" means higher than nested CV (the honest procedure), not higher than the truth.
- **Positive rate** is the share of customers who **churned** (left). 5% means 5 out of 100 leave. The "positive" class is the one we predict.
- **Noise columns** are extra **columns** of random numbers unrelated to churn (0, 10, 50 or 200 of them). They test whether a model can ignore junk. At n = 200 with 200 noise columns there are more columns than customers.
- **The four design factors:** sample size n (200, 500, 1,000); noise columns (0, 10, 50, 200); positive rate (50, 25, 5%); rule shape (3). 3×4×3×3 = 108 conditions. Models and estimators are not factors; they run inside each condition.
- **Why three rules, not one:** so that no model is the "correct" one everywhere. Additive is close to LR, interaction (two facts together) is hard for LR, rules (an if-then table) is close to trees. The rule changes the gap by at most 0.002.
- **Why the AUC ceiling is 0.85, not 1.0:** a customer's label is a coin flip with probability p(x), so it cannot be predicted perfectly even if you know p(x). The ceiling is the AUC of p(x) itself; the constant s sets it. 1.0 is unrealistic, and with a ceiling near 1 all models would be almost perfect and the estimates could not differ. 0.85 is the same in every condition, so differences between conditions do not come from signal strength. It is a design choice.
- **Why the number of positives is fixed at n = 200, 5%:** every one of the 5 CV folds and the 30% hold-out needs positives, so a sample needs at least 10. A random sample has about 10 on average, so 45% of draws are below. Skipping them would keep only samples with 12.4 positives on average (6.2%), selected by their outcome, which inflates PR-AUC. So the count is fixed at 10 by redrawing (only in this cell; all other cells are unchanged) and the cell was re-run.
- **Where 26.5% churn comes from:** the share of customers with `Churn = Yes` in the real Telco data: 1,869 of 7,043. The real labels are not used in the simulation; we set our own rate (50, 25, 5%) with the constant b.

## Likely questions and short answers
- **Why simulation?** On real data the true performance is unknown.
- **Why 80 replications?** One replication swings AUC by about 0.05 at small n.
- **Why a hand-written rule?** A fitted LR would make LR the correct model by construction. Weights are design values. Three rule shapes and two robustness checks cover this.
- **Why these three models?** Tuning gradient 1 / 5 / 0; linear, trees, pretrained.
- **Why 0.05?** A round threshold; the paper can show 0.02 and 0.10 too.
- **Nested is pessimistic but best at choosing. Why?** The level of an estimate and the ranking of models are different questions. An estimator that is pessimistic by a similar amount for every model ranks them better than one that favours tuned models.
- **Is the +0.018 purely tuning?** Mostly, but naive and nested also differ in training size.
- **Do you know why the hold-out error is positive?** No tested explanation yet.
- **Don't know an answer?** "Good question. The exact number is in the paper; I will check and send it."
