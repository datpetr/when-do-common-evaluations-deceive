# Transcript (English): what to say, slide by slide

Total: about 15 minutes. `[click]` = press → once. Short sentences on purpose, so they are easy to say. Numbers in **bold** are the ones to say clearly.

---

## 1. Cover (20 s)
Good afternoon. My name is Petr. Today I will show the data analysis, the methodology and the first results of my project. The title is "When Do Common Evaluations Deceive?". In one sentence: when we report a score for a model, how wrong can that score be?

## 2. How wrong is a reported score? (1 min)
When we train a model, we report a score, for example AUC. This score is only an **estimate**.
[click] On real data we cannot check it, because the true performance is unknown. So we measure the **gap**: the observed score minus the true score.
[click] The problem is that on real data the truth is unknown. So we simulate data where the truth is known exactly.
[click] I have four research questions. RQ1: how big is the gap. RQ2: what does tuning do. RQ3: which metric can we trust. RQ4: how often do we choose the wrong model. RQ5, a check on real data, is the next step.

## 3. The Telco data at a glance (1 min)
First, the data analysis. I use the Telco customer data.
[click] **7,043** customers.
[click] **19** predictors: 3 numeric and 16 categorical.
[click] Real churn is **26.5%**, so the data are imbalanced.
[click] There are only **11** missing values. They are blank TotalCharges for customers with tenure zero, so I set them to zero.
[click] There are no other missing values, and tenure and charges are not skewed.
[click] The data were cleaned once: I removed the ID and coded binary columns as zero and one.

## 4. Each rule fact raises real churn (1 min)
I will simulate churn with a rule made of five facts. Let me check that these facts are real drivers.
[click] Five facts make my churn rule, and all five raise real churn.
[click] Here is the real churn rate for customers where the fact is true. Tenure under 12 months: **48%**. Month-to-month contract: **43%**. Fiber optic: **42%**. Charges above the median: **35%**. No tech support: **31%**. The average for all customers is **26.5%**.
Important: the real labels are not used to fit anything. The weights of the rule are my own design values.

## 5. Real customers, simulated churn (2 min)
This is the main idea of the method. It is called plasmode simulation.
[click] Step 1: I keep the real customers as inputs.
[click] Step 2: I write a churn rule. It gives an exact probability of churn for every customer.
[click] Step 3: I draw a sample of n customers, I draw their labels from these probabilities, and I fit the models.
[click] Step 4: I score the models on a separate group of customers where I know the exact probabilities. That gives the true performance. Gap equals observed minus true.
[click] Here is the formula. The score of the five facts goes through the logistic function, and gives the probability p of x. Then the label is a coin flip with that probability.
[click] The constant s is set so that the best possible AUC is **0.85** in every condition. The constant b sets the share of churners.
Why not use a fitted logistic regression as the truth? Because then logistic regression would be the correct model by construction, and the comparison would not be fair.

## 6. 108 conditions × 80 runs (1 min)
[click] I change **four** factors.
[click] That gives **108** conditions.
[click] Each condition is repeated **80** times, with new random samples.
[click] The factors are: sample size 200, 500 and 1,000; noise columns 0 to 200.
[click] And: positive rate 50, 25 and 5 percent; and three shapes of the rule.
One detail: at n equal 200 and 5 percent, many samples have fewer than 10 positives. I skip them. This is an open decision, and I will ask about it at the end.

## 7. Three models, three estimators (1.5 min)
[click] Three models. Logistic regression has **one** setting to tune. XGBoost has **five**. TabPFN has **none**. So I can see whether more tuning gives more misleading scores.
[click] Three estimators. **Naive CV** chooses the setting and scores the model on the same folds. **Nested CV** chooses the setting inside each fold, so the scoring data never help the choice. **Hold-out** uses one split, 70 percent to train and 30 percent to test.
The idea in one line: if the same data choose the setting and give the score, the score is too optimistic.

## 8. Estimates are below the true value (1.5 min)
Now the results, for RQ1.
[click] This table shows the average gap in AUC. All numbers are negative. So the scores are on average **lower** than the truth, by about one to three points.
[click] Also, TabPFN is the truly best model, with true AUC **0.832**.
But these are averages. The next slide shows the conditions.

## 9. The gap depends on the condition (1 min)
[click] This is the gap in six conditions. Most cells are small.
[click] The red cell is the furthest **below** the true value: logistic regression with nested CV, at 200 customers and 5 percent churners. The gap is **minus 0.073**. The blue cell is the only one **above** the true value: XGBoost with naive CV, **plus 0.025**. So the sign of the error is not always the same.

## 10. One estimate can miss by a lot (1.5 min)
[click] Naive CV: **31 percent** of estimates are more than 0.05 AUC away from the true AUC, when n is 200. (The true AUC is the exact truth, which we know because the data are simulated.)
[click] Nested CV: **35 percent**.
[click] Hold-out: **51 percent**. It is the noisiest, because it tests on few customers.
[click] With 1,000 customers it is much better: 5, 7 and 14 percent.
[click] And with 5 percent churners at n equal 200, 62 to 71 percent of estimates miss by more than 0.05.
So the average bias is small, but one single estimate can be far from the truth.

## 11. Tuning adds about +0.015 AUC (1.5 min)
This is RQ2.
[click] Naive CV gives a **higher** score than nested CV, by about 0.015 AUC. Naive CV tunes and scores on the same folds. Nested CV does not.
[click] Here is the difference. For logistic regression **0.0144**. For XGBoost **0.0150**. For TabPFN **zero**, because there is nothing to tune. So one setting or five settings give the same increase. It is larger when the data are small.

## 12. PR-AUC is above the true value (1 min)
This is RQ3.
[click] With 5 percent churners, hold-out PR-AUC is higher than the true PR-AUC by **0.15** at n equal 200.
[click] By **0.05** at 500.
[click] And by **0.03** at 1,000.
[click] So with rare positives PR-AUC is above the true value, while ROC-AUC is below it. Part of the 0.15 comes from my skipping rule.

## 13. Picking the wrong model (1.5 min)
This is RQ4. In each run, an estimator picks the best of the three models. I compare this pick with the truly best model.
[click] Each estimator picks the best of three models. A pick is wrong if it is not the truly best model. Nested CV is wrong the least.
[click] Here are the numbers. Naive CV is wrong **36.9 percent** of the time. Hold-out: **34.1 percent**. Nested CV: **23.4 percent**. The dashed box is only a baseline, not an estimator: if I ignore the estimates and always choose TabPFN, I am wrong only **9.9 percent**, because TabPFN is truly best in about 90 percent of runs.
Nested CV wins because it does not give a bonus to tuned models. And XGBoost against logistic regression is almost a coin flip.

## 14. Same story under other truths (45 s)
[click] I repeated the study with a fitted logistic regression as the truth, over 72 conditions.
[click] And with three different weightings of the rule, over 24 conditions.
[click] The conclusions are the same: nested CV is wrong about 23 percent, naive CV 34 to 37 percent, and tuning adds about 0.015.
[click] Differences below 0.005 are noise.

## 15. Where we stand (1.5 min)
[click] What I found: estimates are below the true value on average, tuning raises the score by about 0.015 compared with nested CV, one estimate is noisy, and the wrong model is chosen in 23 to 37 percent of cases.
[click] Limits: simulated rules only, one data set, and the n equal 200, 5 percent cell keeps only 55 percent of samples.
[click] And now I need your input. First: should I add the real-data check? Second: should I keep the 200, 5 percent cell? Third: what should I do first? Thank you. I am happy to take questions.

---

## If you lose the thread
- Say: "The main message is: if the same data choose the setting and score the model, the score is too optimistic."
- Pause, look at the slide title, and read it. Every title is the message of the slide.
- If you do not know an answer: "Good question. The exact number is in the paper. I will check and send it to you."
