# Cheat sheet: 30 November 2026 (English)

Deck: https://claude.ai/artifact/6kJL4BMALPGbLbztCkDKSk · 23 slides, about 27 minutes with all of them, about 19 minutes without the backup figure slides (5, 10, 12, 13, 16, 18, 19, 20; marked "fig."). Every content slide has two clicks (→ or space): 1 = text or claim and figure, 2 = chart, table or one-line takeaway.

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
| 1 | Cover | Second progress meeting: what changed and where the paper stands. |  |
| 2 | What changed in two weeks | Six things: cell fixed, side checks re-run, size split on all 108 conditions, real data, regression of other metrics, paper draft. | 15 pages · 13 figures · 16 tables |
| 3 | Recap: design | 108 conditions × 80 runs; n=200, 5%: 10 positives fixed. | 8,640 runs per model |
| 4 | The n = 200, 5% cell | Skipping draws biased the sample (6.2% positives); count now fixed at 10; everything re-run. Conclusions unchanged. | PR-AUC hold-out gap +0.151 → +0.100 · LR hold-out AUC gap +0.027 → −0.016 · hold-out error +0.022 → −0.003 |
| 5 | TabPFN ignores irrelevant columns (fig.) | True AUC vs noise columns by n: TabPFN flat, LR and XGBoost fall, less at larger n. | 0→200 columns: LR −0.075 / −0.049 / −0.037 · XGB −0.059 / −0.028 / −0.015 · TabPFN −0.016 / −0.001 / 0.000 (n=200/500/1000) |
| 6 | Estimates are below the true value | Nine mean gaps all negative; nested CV lowest. | −0.003 to −0.026 |
| 7 | One estimate can miss by a lot | Hold-out noisiest; at n=200 about half of estimates miss by more than 0.05. | 36 / 40 / 56% at n=200 |
| 8 | Tuning adds about +0.018 AUC | Naive minus nested; 1 or 5 settings give the same; TabPFN none. | LR +0.0181 · XGB +0.0172 |
| 9 | Less training data explains only part of it | Gap = size effect + estimator error, whole grid. | size effect −0.005 to −0.016 · hold-out error ≈ 0 · nested error −0.019 (LR), −0.009 (XGB) |
| 10 | Size effect and error by n (fig.) | Same split by n: hold-out error ≈ 0; naive error +0.013 at n=200. |  |
| 11 | PR-AUC is above the true value | Rare positives inflate PR-AUC; ROC-AUC is below truth. | hold-out +0.100 / +0.049 / +0.032 (5%, n=200/500/1000) |
| 12 | PR-AUC: hold-out optimism at low rates (fig.) | PR-AUC gap by n and rate; dotted line = AUC gap of the hold-out (negative). | regression: hold-out intercept +0.017; +0.043 more at 5% than 25% |
| 13 | Few positives bias average precision (fig.) | Test with known-quality scores: AP too high with few positives; AUC unbiased. | 3–4 positives: AP +0.097 (AUC 0.78 score), observed gap +0.100 |
| 14 | Picking the wrong model | Rank the three models by each estimator; nested CV least wrong. | 38.9 / 35.7 / 25.3% · TabPFN truly best 89.1% |
| 15 | Same story under other truths | Fitted-LR truth and three reweighted rules give the same conclusions. | nested wrong 24–25% · naive 36–39% · tuning +0.017 to +0.019 |
| 16 | Same order and sign under every design (fig.) | Nine gaps under five designs keep their order and sign. | XGB naive near zero or positive in all |
| 17 | Real data | Taiwan credit + Telco, 30% reference set, reference noise ±0.007 / ±0.011. | tuning +0.019 / +0.024 at n=200 · nested wrong 32% vs naive 46% |
| 18 | Real data: gaps inside the reference noise (fig.) | Grey band = ±1.96 SE of the reference score; Telco agrees with the simulation, credit does not. | band ±0.014 credit, ±0.022 Telco |
| 19 | The tuning bonus on real data (fig.) | Naive minus nested positive on all three sources and shrinking with n. | n=200: LR 0.033 / 0.019 / 0.027 · XGB 0.028 / 0.024 / 0.015 |
| 20 | Spread and model choice on real data (fig.) | Hold-out highest; nested CV wrong least often. | off by >0.05 at n=200: 36/40/56 · 39/39/53 · 21/30/46 · wrong: 25 / 32 / 34% (nested) |
| 21 | Where we stand | Found / Limits / Done since 16 Nov. |  |
| 22 | The paper | All sections drafted; real-data section added; draft due 7 December. | 15 pages · 13 figures · 16 tables |
| 23 | Next steps and your input | Ask the three questions; schedule 7 Dec, 14 Dec, 28 Dec, 4–11 Jan. |  |

## Limits (say them before they are asked)
- Results depend on the simulated rules and one covariate set (Telco).
- n = 200 at 5% positives: the number of positives is fixed at 10 (no draws skipped). All side checks (sensitivity, same-size, alternative truth) were re-run with the fixed count on 2026-11-22; no analysis uses the skip rule any more.
- Real-data check (RQ5) not done; Taiwan credit default data is prepared.
- The hold-out's estimator error is about zero (same-size experiment, re-run): its negative gap is a training-size effect (the model is trained on 70% of the sample). The earlier positive error (+0.022 at n = 200) was caused by the skip rule. No open question remains here.
- Part of the XGBoost results ran on a second machine.
- Descriptive analysis only, no significance tests.

## Questions to ask the supervisor (last slide)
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
