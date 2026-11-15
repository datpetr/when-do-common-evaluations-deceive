# Cheat sheet: 16 November 2026 (English)

Deck: https://claude.ai/artifact/Qdrczf8DYDb7buQ7PrjCCc · 15 slides, about 15 minutes. Press → or space to reveal each item. If short on time, skip slides 4, 6, 9, 12 and 14.

## The 4 ideas to remember if you forget everything else
1. **A reported score is only an estimate.** On real data the truth is unknown. In our simulation the truth is exact, so we can measure the gap = observed − true.
2. **Naive CV chooses the setting and scores on the same data, so it is optimistic** (+0.015 AUC). Nested CV and hold-out keep the scoring data out of the choice, so they are honest. Nested is slightly pessimistic (less training data). Hold-out is noisy (small test set).
3. **One estimate on a small sample can be far off.** At n = 200, 31% / 35% / 51% of estimates (naive / nested / hold-out) miss by more than 0.05.
4. **Nested CV picks the wrong model least often** (23% vs 37% for naive CV).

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
| 6 | 108 conditions × 80 runs | Four factors: n, noise columns, positive rate, rule shape. Same data for all models in a run. | 3×4×3×3 = 108 · 80 reps · 8,220 usable per model |
| 7 | 3 models × 3 estimators | Tuning gradient: LR 1 setting, XGBoost 5, TabPFN 0. Naive CV, nested CV, hold-out. True score = final model on the truth pool with exact p(x). | |
| 8 | Estimates run pessimistic | On average observed AUC is below the truth by 1–3 points. TabPFN is truly best. | gaps −0.004 to −0.025 · TabPFN 0.832, XGBoost 0.806, LR 0.803 |
| 9 | Gap depends on the condition | Worst at small n and 5% rate. The sign flips: XGBoost naive is optimistic in one cell. | LR nested −0.073 · XGBoost naive +0.025 (n=200, 5%) |
| 10 | One estimate can miss by a lot | The average bias is small, the scatter is big. Hold-out is the noisiest. | n=200: 31 / 35 / 51% · n=1000: 5 / 7 / 14% · 5% rate: 62–71% |
| 11 | Tuning adds about +0.015 AUC | Naive minus nested isolates tuning on the scoring folds. 1 or 5 settings give the same inflation. TabPFN has none. | LR +0.0144 · XGBoost +0.0150 · TabPFN 0 |
| 12 | PR-AUC is too optimistic | With rare positives PR-AUC over-estimates, mostly on hold-out. ROC-AUC is pessimistic. n=200 is partly inflated by our skipping rule. | hold-out at 5% rate: +0.15 / +0.05 / +0.03 |
| 13 | Picking the wrong model | Rank the three models by each estimator and compare with the true ranking. Nested picks best. XGBoost vs LR is a coin flip. | naive 36.9 · hold-out 34.1 · nested 23.4 · always TabPFN 9.9 (%) |
| 14 | Same story under other truths | A fitted-LR truth and three reweighted rules give the same conclusions. | nested wrong 23% · naive 34–37% · tuning +0.015 |
| 15 | Where we stand | Found / Limits / Your input. Ask the three questions. | |

## Limits (say them before they are asked)
- Results depend on the simulated rules and one covariate set (Telco).
- n = 200 at 5% positives: draws with fewer than 10 positives are skipped; about 55% kept, kept rate 6.2%. Undecided.
- Real-data check (RQ5) not done; Taiwan credit default data is prepared.
- Positive hold-out error has no tested explanation.
- Part of the XGBoost results ran on a second machine.
- Descriptive analysis only, no significance tests.

## Questions to ask the supervisor (slide 15)
1. Add the real-data check (RQ5)?
2. Keep or drop the n = 200, 5% cell?
3. What should I prioritise next?

## Likely questions and short answers
- **Why simulation?** On real data the true performance is unknown.
- **Why 80 replications?** One replication swings AUC by about 0.05 at small n.
- **Why a hand-written rule?** A fitted LR would make LR the correct model by construction. Weights are design values. Three rule shapes and two robustness checks cover this.
- **Why these three models?** Tuning gradient 1 / 5 / 0; linear, trees, pretrained.
- **Why 0.05?** A round threshold; the paper can show 0.02 and 0.10 too.
- **Nested is pessimistic but best at choosing. Why?** The level of an estimate and the ranking of models are different questions. An estimator that is pessimistic by a similar amount for every model ranks them better than one that favours tuned models.
- **Is the +0.015 purely tuning?** Mostly, but naive and nested also differ in training size.
- **Do you know why the hold-out error is positive?** No tested explanation yet.
- **Don't know an answer?** "Good question. The exact number is in the paper; I will check and send it."
