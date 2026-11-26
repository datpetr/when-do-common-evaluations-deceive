# Transcript (English): what to say, slide by slide

Total: about 19 minutes if you skip the backup figure slides 5, 10, 12, 13, 16, 18, 19 and 20; about 27 minutes with all 23. **Every content slide has two clicks:** **[1]** the short text on the left (or the claim and the figure), **[2]** the chart, table or one-line takeaway (everything at once). The cover has no clicks. Short sentences on purpose. Numbers in **bold** are the ones to say clearly.

---

## 1. Cover (20 s)
Good afternoon. This is the second progress meeting. Two weeks ago I showed the method and the first results. Today I show what changed and where the paper stands.

## 2. What changed in two weeks (1 min)
**[1]** Since the last meeting: one **design** for all cells, **real data** added, and a **15-page** paper draft.
**[2]** Six things are done. One: the cell n equal 200 with 5 percent positives now has a fixed count of 10 positives. Two: all side checks were re-run with the same rule. Three: the split of each gap into a training-size effect and an estimator error covers all 108 conditions. Four: a real-data check on Taiwan credit default and Telco. Five: a regression for PR-AUC, Brier score and log loss. Six: the paper draft, with 13 figures and 16 tables.

## 3. 108 conditions × 80 runs (1 min)
**[1]** I change **four** factors. That gives **108** conditions. Each condition is repeated **80** times. All models see the same data.
**[2]** The factors: sample size 200, 500 and 1,000; noise columns from 0 to 200; positive rate 50, 25 and 5 percent; and three shapes of the rule. 3 times 4 times 3 times 3 is 108. Noise columns are extra random columns with no link to churn. The three shapes: **additive**, where the five facts just add up, so logistic regression's assumption is exactly true; **interaction**, where two combinations add extra risk; and **rules**, a small if-then table. In the last two, a linear model is wrong by design. All 8,640 runs are available per model. One detail: at n equal 200 and 5 percent, a random sample has about 10 positives, and in 45 percent of the draws fewer than the 10 that five-fold CV needs. Skipping those would select samples by their outcome, so there I fix the number of positives at 10 by redrawing, and I re-ran that cell.

## 4. The n = 200, 5% cell (1.5 min)
**[1]** One cell had a sampling problem. Skipping samples with too few positives **biased** them. Now the count is **fixed** at 10 and everything is **re-run**.
**[2]** At n equal 200 and 5 percent a random sample has 10 positives on average, and five-fold CV needs at least 10. In **45 percent** of draws the count was lower, and skipping them kept samples with **12.4** positives, 6.2 percent, selected by their outcome. Now the count is fixed at 10, only in this cell. The hold-out PR-AUC gap went from **0.151** to **0.100**. The hold-out AUC gap for LR went from plus 0.027 to **minus 0.016**. The positive hold-out error of 0.022 that I could not explain last time was an artefact of the skipping: it is now **minus 0.003**. The conclusions are unchanged.

## 5. TabPFN ignores irrelevant columns (1 min)
**[1]** True AUC by the number of irrelevant columns. **TabPFN** stays flat. LR and XGBoost fall.
**[2]** Look at n equal 200. From 0 to 200 columns LR loses **0.075** AUC, XGBoost 0.059, TabPFN only **0.016**. At n equal 1,000 the losses are 0.037, 0.015 and **zero**. So the loss shrinks with n: a model needs more data to ignore irrelevant columns. One caveat: our rule is sparse, close to what TabPFN was pretrained on.

## 6. Estimates are below the true value (1.5 min)
Now the results, RQ1.
**[1]** All gaps are **negative**. The estimates are one to three AUC points **below** the truth.
**[2]** The table is the average gap, observed minus true. All nine numbers are negative, from minus 0.003 to minus 0.026. But these are averages. The next slide shows the conditions.

## 7. One estimate can miss by a lot (1.5 min)
**[1]** The spread is much larger than the average bias. At n equal 200, **36 to 56 percent** of estimates are more than 0.05 AUC away from the true AUC. The hold-out is the noisiest.
**[2]** Naive CV: **36 percent**. Nested CV: **40 percent**. Hold-out: **56 percent**, because it tests on few customers. With 1,000 customers it is much better: 5, 7 and 14 percent. And with 5 percent churners at n equal 200, 62 to 75 percent of estimates miss by more than 0.05. So one single estimate can be far from the truth.

## 8. Tuning adds about +0.018 AUC (1.5 min)
This is RQ2.
**[1]** Naive CV scores **higher** than nested CV, by about **0.017 to 0.018** AUC. Naive CV tunes and scores on the same folds. Nested CV does not. One setting or five settings give the same increase. TabPFN has none, because there is nothing to tune.
**[2]** The chart is naive minus nested. Logistic regression **0.0181**. XGBoost **0.0172**. TabPFN **zero**. The increase is larger when the data are small.

## 9. Where the gap comes from (1.5 min)
**[1]** Part of every gap is just a smaller training set. The size effect is always negative, **0.005 to 0.016**. The hold-out error is **about zero**.
**[2]** The final model uses all n customers, but cross-validation trains on 80 percent and the hold-out on 70. So I also scored the models each estimator actually trained, on all 108 conditions. The size effect explains almost all of the hold-out gap and of naive CV for LR, but only a quarter of the nested-CV gap for LR and half for XGBoost. The rest of nested CV is error of the estimator. Naive CV for XGBoost has a positive error of 0.007, the tuning bonus, and 0.013 at n equal 200. TabPFN was run on only three seeds, so I do not show it. An earlier positive hold-out error disappeared after I fixed the number of positives.

## 10. The size effect and the error, by sample size (1 min)
**[1]** The same split, by sample size. The hold-out error is **about zero** at every n.
**[2]** Grey bars are the size effect, coloured bars the estimator error, diamonds the gap. The hold-out error is close to zero at every n. Nested CV has a large negative error. Naive CV has a **positive** error of 0.013 at n equal 200, which is the tuning bonus, and that is why its gap changes sign with n. TabPFN is not shown, because it was run on only three seeds.

## 11. PR-AUC is above the true value (1 min)
This is RQ3.
**[1]** With rare positives, PR-AUC is **above** the true value. It is worst at a 5 percent rate and small n. ROC-AUC is below the truth.
**[2]** This is the hold-out PR-AUC minus the true PR-AUC, with 5 percent churners. **0.10** at n equal 200. **0.05** at 500. **0.03** at 1,000. Every sample has 5 percent positives, because at n equal 200 I fixed the count at 10. An earlier version that skipped samples gave 0.15.

## 12. PR-AUC: hold-out optimism at low rates (1 min)
**[1]** PR-AUC by sample size and positive rate. The hold-out is optimistic where positives are **rare**.
**[2]** At 5 percent positives the hold-out PR-AUC gap is plus **0.100** at n equal 200, 0.049 at 500 and 0.032 at 1,000. The dotted line is the AUC gap of the hold-out, and it is **negative**. So a low rate makes PR-AUC more optimistic and AUC more pessimistic. The regression says the same: the hold-out intercept is plus 0.017, and about 0.043 higher at 5 percent than at 25.

## 13. Few positives bias average precision (1.5 min)
**[1]** Why is it optimistic? Average precision is **biased** when the evaluation set has few positives.
**[2]** I scored simulated evaluation sets with scores of known quality. With a score of AUC 0.78, like the fitted models, the AP of a set with 3 or 4 positives is too high by **0.097**. A hold-out of n equal 200 at 5 percent has 3 positives, and its observed gap is 0.100: the **same size**. The ROC-AUC shows no such bias. So this is a property of the metric on small sets, not an error of the model.

## 14. Picking the wrong model (1.5 min)
This is RQ4. In each run, an estimator picks the best of the three models. I compare this pick with the truly best model.
**[1]** Each estimator picks the best of three models. A pick is wrong if it is not the truly best model. Nested CV is wrong the **least**.
**[2]** Naive CV is wrong **38.9 percent** of the time. Hold-out: **35.7 percent**. Nested CV: **25.3 percent**. Nested CV wins because it does not give a bonus to tuned models. Below, you can see the truly best model: TabPFN in **89 percent** of the runs, XGBoost in 7 and logistic regression in 4. That is why always choosing TabPFN is wrong only 10.9 percent. XGBoost against logistic regression is almost a coin flip.

## 15. Same story under other truths (45 s)
**[1]** I repeated the study with a fitted logistic regression as the truth, and with three different weightings of the rule. The conclusions are the **same**. Differences below 0.005 are noise.
**[2]** The fitted logistic regression truth: 72 conditions. The three reweighted rules: 24 conditions, re-run with the count fixed at 10 as well. With the fitted truth, nested CV is wrong about 24 to 25 percent, naive CV 36 to 39 percent, and tuning adds about 0.018. The reweighted rules use a harder subset of small samples: nested CV is wrong 31 to 37 percent against 35 in the main design, naive CV 48 to 52 against 50, and tuning adds 0.020 to 0.026 against 0.021 to 0.026. Same order, same sizes.

## 16. Same order and sign under every design (1 min)
**[1]** The **same order** and sign under every design.
**[2]** Nine cells under five designs: the main design, the fitted logistic regression truth, and three reweighted rules. Nested CV is the lowest for LR and XGBoost, TabPFN is pessimistic, and naive CV of XGBoost is near zero or positive in all designs. The differences between designs are mostly below the noise of about 0.005.

## 17. Real data (1.5 min)
**[1]** I repeated the protocol on the Taiwan credit default data, with Telco as a second check. A stratified **30 percent** of the rows is held out as a reference, and its noise is about **0.007** AUC.
**[2]** What carries over: the tuning bonus is positive and shrinks with n, 0.019 and 0.024 at n equal 200 on credit; one estimate at n equal 200 is far off, 39 to 53 percent miss by more than 0.05; and nested CV picks the wrong model least often, 32 percent against 46 for naive CV. What differs: on credit the mean gaps are not negative, and wrong choices are more frequent. The reference noise is as large as these differences, so this checks the direction, not the size.

## 18. Real data: gaps inside the reference noise (1 min)
**[1]** On real data the gaps are **inside** the reference noise.
**[2]** The grey band is the noise of the reference score: plus or minus **0.014** AUC for credit and **0.022** for Telco. On Telco the signs agree with the simulation. On credit the lines sit around zero, mostly inside the band, so I cannot say whether the difference is real. The check supports the **direction** of the findings, not their size.

## 19. The tuning bonus on real data (45 s)
**[1]** The tuning bonus appears on real data **too**.
**[2]** Naive minus nested AUC is positive for LR and XGBoost on all three data sources, and it shrinks with n. At n equal 200: LR 0.033 in the simulation, 0.019 on credit, 0.027 on Telco; XGBoost 0.028, 0.024 and 0.015. At n equal 1,000 it is below 0.01 everywhere.

## 20. Spread and model choice on real data (45 s)
**[1]** Noisy estimates and model choice on real data: the same picture.
**[2]** At n equal 200 the hold-out is off by more than 0.05 in 56, 53 and 46 percent of cases for the simulation, credit and Telco. Nested CV picks the wrong model **least often**: 25, 32 and 34 percent, against 39, 46 and 65 percent for naive CV.

## 21. Where we stand (1.5 min)
**[1]** What I found: estimates are **below** the truth on average, tuning raises the score by **0.018** compared with nested CV, one estimate is **noisy**, and the wrong model is chosen in **25 to 39 percent** of cases.
**[2]** The limits: simulated rules only, two real data sets with one reference split each, TabPFN's lead may be partly because the simulation is close to its pretraining, and at n equal 200 and 5 percent the number of positives is fixed at 10. Since the last meeting: the cell was fixed and everything re-run, real data was added, and the size split covers all 108 conditions. The open questions are on the last slide.

## 22. The paper (1 min)
**[1]** The draft has **all sections**. The real-data section is **added**. The draft is due on **7 December**.
**[2]** 15 pages, 13 figures, 16 tables. Still open: the split for TabPFN has only three seeds, because TabPFN filled the memory of the machine; more real data sets would strengthen the real-data section; and the author block, the repository address and the DOI are not final.

## 23. Next steps and your input (1.5 min)
**[1]** Next: **finish** the TabPFN split, more **real data**, **polish** the paper.
**[2]** Three questions. First: should I add more real data sets or reference splits, or is this enough for the paper? Second: should I run the TabPFN split on all seeds, which takes days, or keep it as an indicative pooled result? Third: what should I do first? The schedule: draft report 7 December, revision meeting 14 December, final report 28 December, seminars 4 to 11 January. Thank you. I am happy to take questions.

---
## If you lose the thread
- Say: "The main message is: if the same data choose the setting and score the model, the score is higher than an honest score."
- Pause, look at the slide title, and read it. Every title is the message of the slide.
- If you do not know an answer: "Good question. The exact number is in the paper. I will check and send it to you."
