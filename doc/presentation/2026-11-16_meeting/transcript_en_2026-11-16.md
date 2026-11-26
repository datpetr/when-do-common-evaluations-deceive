# Transcript (English): what to say, slide by slide

Total: about 14 minutes. **Every content slide has exactly two clicks:** **[1]** the short text on the left, **[2]** the chart or table on the right (everything at once). The cover has no clicks. Short sentences on purpose. Numbers in **bold** are the ones to say clearly.

---

## 1. Cover (20 s)
Good afternoon. My name is Petr. Today I will show the data analysis, the methodology and the first results of my project. The title is "When Do Common Evaluations Deceive?". In one sentence: when we report a score for a model, how wrong can that score be?

## 2. How wrong is a reported score? (1 min)
**[1]** When we train a model, we report a score, for example AUC. This score is only an **estimate**. On real data we cannot check it, because the true performance is **unknown**. So I use a simulation, where the truth is **known**.
**[2]** I measure the **gap**: the observed score minus the true score. I have four research questions. RQ1: how big is the gap. RQ2: what does tuning do. RQ3: which metric can we trust. RQ4: how often do we choose the wrong model. RQ5, a check on real data, is the next step.

## 3. The Telco data at a glance (1 min)
**[1]** First, the data analysis. The inputs are real customers. There are only **11** blank values, and I fixed them. The real churn is imbalanced.
**[2]** The data have **7,043** customers and **19** predictors: 3 numeric and 16 categorical. Real churn is **26.5%**: 1,869 customers left. The 11 blank values are TotalCharges for customers with tenure zero, so I set them to zero. There are no other missing values.

## 4. Each rule fact raises real churn (1 min)
**[1]** I simulate churn with a rule of five facts. Let me check that these facts are real drivers. All five raise real churn.
**[2]** This is the real churn rate for customers where the fact is true. Tenure under 12 months: **48%**. Month-to-month contract: **43%**. Fiber optic: **42%**. Charges above the median: **35%**. No tech support: **31%**. The average is **26.5%**. Important: the real labels are not used to fit anything. The weights of the rule are my own design values.

## 5. Real customers, simulated churn (2 min)
**[1]** This is the main idea. It is called plasmode simulation. I keep **real** customers as inputs and I **simulate** the churn. The rule gives an exact probability p of x for every customer, and the best possible AUC is **0.85**.
**[2]** Four steps. One: real customers. Two: the churn rule gives the exact probability. Three: I draw n customers, draw their labels, and fit the models. Four: I score the models on a separate group of customers where I know the exact probabilities. That is the true performance. The formula: the score of the five facts goes through the logistic function, and gives p of x. The label is a coin flip with that probability. The constant s sets the best AUC to 0.85, and b sets the share of churners.
Why not a fitted logistic regression as the truth? Because then logistic regression would be the correct model by construction, and the comparison would not be fair.

## 6. 108 conditions × 80 runs (1 min)
**[1]** I change **four** factors. That gives **108** conditions. Each condition is repeated **80** times. All models see the same data.
**[2]** The factors: sample size 200, 500 and 1,000; noise columns from 0 to 200; positive rate 50, 25 and 5 percent; and three shapes of the rule. 3 times 4 times 3 times 3 is 108. Noise columns are extra random columns with no link to churn. The three shapes: **additive**, where the five facts just add up, so logistic regression's assumption is exactly true; **interaction**, where two combinations add extra risk; and **rules**, a small if-then table. In the last two, a linear model is wrong by design. All 8,640 runs are available per model. One detail: at n equal 200 and 5 percent, a random sample has about 10 positives, and in 45 percent of the draws fewer than the 10 that five-fold CV needs. Skipping those would select samples by their outcome, so there I fix the number of positives at 10 by redrawing, and I re-ran that cell.

## 7. Three models, three estimators (1.5 min)
**[1]** There is a tuning gradient. I compare naive and nested cross-validation, and a 70/30 hold-out. Six metrics, with AUC first.
**[2]** Models: logistic regression has **one** setting to tune, XGBoost has **five**, TabPFN has **none**. Logistic regression assumes a linear shape. XGBoost assumes almost nothing about the shape, but must be tuned. TabPFN assumes that the data look like the synthetic tables it was pretrained on. Estimators: **naive CV** chooses the setting and scores on the same folds. **Nested CV** chooses the setting inside each fold, so the scoring data never help the choice. **Hold-out** uses one split, 70 percent to train and 30 percent to test. The idea in one line: if the same data choose the setting and give the score, the score is higher than an honest score.

## 8. TabPFN is the truly best model (1 min)
**[1]** Before the gaps, let me show how good the models really are. TabPFN is the best, and it is flat when I add noise columns. Logistic regression falls from 0.82 to 0.77.
**[2]** This is the true AUC of the final models, measured on the truth pool. The bars start at 0.5, which is random guessing. TabPFN reaches **0.828**, XGBoost **0.800**, logistic regression **0.798**. The dashed bar is the ceiling, the best possible AUC of 0.85. And TabPFN is the truly best of the three in about **89 percent** of the runs. XGBoost is best in 7 percent, logistic regression in 4 percent. Why is TabPFN flat in noise? It was pretrained on tables with many irrelevant features. But my rule is sparse and simple, which is close to that pretraining, so its lead on real data may be smaller.

## 9. Estimates are below the true value (1.5 min)
Now the results, RQ1.
**[1]** All gaps are **negative**. The estimates are one to three AUC points **below** the truth.
**[2]** The table is the average gap, observed minus true. All nine numbers are negative, from minus 0.003 to minus 0.026. But these are averages. The next slide shows the conditions.

## 10. The gap depends on the condition (1 min)
**[1]** The worst cases are small samples with 5 percent churners. For logistic regression with nested CV the gap is **minus 0.063**. For XGBoost with naive CV it is **plus 0.014**.
**[2]** Here are six conditions. Most cells are small. The red cell is the furthest below the truth. The blue cell is the only one above the truth. So the sign of the error is not always the same.

## 11. One estimate can miss by a lot (1.5 min)
**[1]** The spread is much larger than the average bias. At n equal 200, **36 to 56 percent** of estimates are more than 0.05 AUC away from the true AUC. The hold-out is the noisiest.
**[2]** Naive CV: **36 percent**. Nested CV: **40 percent**. Hold-out: **56 percent**, because it tests on few customers. With 1,000 customers it is much better: 5, 7 and 14 percent. And with 5 percent churners at n equal 200, 62 to 75 percent of estimates miss by more than 0.05. So one single estimate can be far from the truth.

## 12. Tuning adds about +0.018 AUC (1.5 min)
This is RQ2.
**[1]** Naive CV scores **higher** than nested CV, by about **0.017 to 0.018** AUC. Naive CV tunes and scores on the same folds. Nested CV does not. One setting or five settings give the same increase. TabPFN has none, because there is nothing to tune.
**[2]** The chart is naive minus nested. Logistic regression **0.0181**. XGBoost **0.0172**. TabPFN **zero**. The increase is larger when the data are small.

## 13. PR-AUC is above the true value (1 min)
This is RQ3.
**[1]** With rare positives, PR-AUC is **above** the true value. It is worst at a 5 percent rate and small n. ROC-AUC is below the truth.
**[2]** This is the hold-out PR-AUC minus the true PR-AUC, with 5 percent churners. **0.10** at n equal 200. **0.05** at 500. **0.03** at 1,000. Every sample has 5 percent positives, because at n equal 200 I fixed the count at 10. An earlier version that skipped samples gave 0.15.

## 14. Picking the wrong model (1.5 min)
This is RQ4. In each run, an estimator picks the best of the three models. I compare this pick with the truly best model.
**[1]** Each estimator picks the best of three models. A pick is wrong if it is not the truly best model. Nested CV is wrong the **least**.
**[2]** Naive CV is wrong **38.9 percent** of the time. Hold-out: **35.7 percent**. Nested CV: **25.3 percent**. Nested CV wins because it does not give a bonus to tuned models. Below, you can see the truly best model: TabPFN in **89 percent** of the runs, XGBoost in 7 and logistic regression in 4. That is why always choosing TabPFN is wrong only 10.9 percent. XGBoost against logistic regression is almost a coin flip.

## 15. Close models are hard to tell apart (1 min)
Same question, but for two models at a time.
**[1]** XGBoost against logistic regression is a **coin flip**. Their true gap is only **0.001** AUC. And naive CV is **worse** than nested CV.
**[2]** The bars show how often nested CV picks the wrong one of the two models. TabPFN against logistic regression: only **10.1 percent**. TabPFN against XGBoost: **18.4**. XGBoost against logistic regression: **31.4**, a coin flip. Naive CV is worse in the first two pairs, 20.7 and 27.7 percent. The true difference is small compared with the noise of one estimate. Nested CV helps most when one model is tuned and the other is not.

## 16. Same story under other truths (45 s)
**[1]** I repeated the study with a fitted logistic regression as the truth, and with three different weightings of the rule. The conclusions are the **same**. Differences below 0.005 are noise.
**[2]** The fitted logistic regression truth: 72 conditions. The three reweighted rules: 24 conditions, re-run with the count fixed at 10 as well. With the fitted truth, nested CV is wrong about 24 to 25 percent, naive CV 36 to 39 percent, and tuning adds about 0.018. The reweighted rules use a harder subset of small samples: nested CV is wrong 31 to 37 percent against 35 in the main design, naive CV 48 to 52 against 50, and tuning adds 0.020 to 0.026 against 0.021 to 0.026. Same order, same sizes.

## 17. Where the gap comes from (1.5 min)
**[1]** Part of every gap is just a smaller training set. The size effect is always negative, **0.005 to 0.016**. The hold-out error is **about zero**.
**[2]** The final model uses all n customers, but cross-validation trains on 80 percent and the hold-out on 70. So I also scored the models each estimator actually trained, on all 108 conditions. The size effect explains almost all of the hold-out gap and of naive CV for LR, but only a quarter of the nested-CV gap for LR and half for XGBoost. The rest of nested CV is error of the estimator. Naive CV for XGBoost has a positive error of 0.007, the tuning bonus, and 0.013 at n equal 200. TabPFN was run on only three seeds, so I do not show it. An earlier positive hold-out error disappeared after I fixed the number of positives.

## 18. Real data (1.5 min)
**[1]** I repeated the protocol on the Taiwan credit default data, with Telco as a second check. A stratified **30 percent** of the rows is held out as a reference, and its noise is about **0.007** AUC.
**[2]** What carries over: the tuning bonus is positive and shrinks with n, 0.019 and 0.024 at n equal 200 on credit; one estimate at n equal 200 is far off, 39 to 53 percent miss by more than 0.05; and nested CV picks the wrong model least often, 32 percent against 46 for naive CV. What differs: on credit the mean gaps are not negative, and wrong choices are more frequent. The reference noise is as large as these differences, so this checks the direction, not the size.

## 19. Where we stand (1.5 min)
**[1]** What I found: estimates are **below** the truth on average, tuning raises the score by **0.018** compared with nested CV, one estimate is **noisy**, and the wrong model is chosen in **25 to 39 percent** of cases.
**[2]** The limits: simulated rules only, two real data sets with one reference split each, TabPFN's lead may be partly because the simulation is close to its pretraining, and at n equal 200 and 5 percent the number of positives is fixed at 10. And now I need your input. First: should I add more real datasets and reference splits? Second: should I run the training-size split for TabPFN on all seeds, not three? Third: what should I do first? Thank you. I am happy to take questions.

---

## If you lose the thread
- Say: "The main message is: if the same data choose the setting and score the model, the score is higher than an honest score."
- Pause, look at the slide title, and read it. Every title is the message of the slide.
- If you do not know an answer: "Good question. The exact number is in the paper. I will check and send it to you."
