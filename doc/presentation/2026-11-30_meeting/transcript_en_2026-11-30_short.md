# Script (English): 30 November, 9 slides

**Slides:** https://claude.ai/artifact/3VmstjBwG8Sqmoeb4wvvUG (private) · offline copy: [slides_2026-11-30_short.pdf](slides_2026-11-30_short.pdf)

About 12 minutes, then discussion. Every slide except the cover has two clicks: **[1]** the text on the left, then **[2]** the table, chart or boxes. Numbers in **bold** are the ones to say clearly.

---

## 1. Cover (20 s)
Good afternoon. Today I will show what I changed since our last meeting, what I found, and where I stand. At the end I would like to hear your suggestions.

## 2. Fixed, re-checked and extended (1 min)
**[1]** Since the last meeting I **fixed** one problem, **repeated** the checks, and **extended** the study.

**[2]** I fixed how samples are drawn in one setting. I re-ran all the side checks with the same rule. I added real data. I split each gap into its causes. I tested why PR-AUC looks too good. And I wrote a draft of the paper.

## 3. Numbers moved, conclusions held (1.5 min)
**[1]** My old rule gave **biased** data. Now the number of positives is fixed at **10**. The conclusions are the **same**.

**[2]** The problem was in one setting: **200** customers with **5 percent** positives. Such a sample has 10 positives on average, and five-fold cross-validation needs at least 10. I skipped the samples with fewer. That happened in **45 percent** of draws. The samples I kept had **6.2 percent** positives instead of 5.

The table shows what changed. The tuning bonus went from 0.014 and 0.015 to **0.018 and 0.017**. Naive CV picks the wrong model **39** percent of the time, not 37. Nested CV **25**, not 23. With 200 customers, the hold-out misses by more than 0.05 in **56** percent of cases, not 51. And the hold-out PR-AUC gap fell from 0.151 to **0.100**.

## 4. On average, scores are too low (1.5 min)
**[1]** On average, all scores are **below** the truth. Tuning adds **0.018**. TabPFN gets **no lift**.

**[2]** The table shows the **reported score minus the true score**. All nine numbers are **negative**, so every method is a little too low. The **red** ones are the lowest in each row. In the LR row, naive CV is **0.018** higher than nested CV: that is the tuning lift. TabPFN has no tuning, so those two numbers are the same.

## 5. Noisy scores; nested CV ranks best (1.5 min)
**[1]** One score from a small sample is **unreliable**. With 200 customers, **36 to 56 percent** of estimates miss by more than 0.05. Nested CV makes the **fewest** errors when choosing a model.

**[2]** Each method chooses the best of the three models. I compare its choice with the truly best model. Naive CV is wrong **38.9** percent of the time, the hold-out **35.7**, and nested CV **25.3**. So nested CV chooses best, even though its scores are often the lowest. Getting the score right and getting the ranking right are different questions.

## 6. Nested CV has the largest own error (1.5 min)
**[1]** Training on less data is only **one cause** of the gap. The rest is the estimate's **own error**. It is largest for **nested CV**.

**[2]** Cross-validation and the hold-out score models trained on only 80 or 70 percent of the data. These models are usually weaker than the final model. I measured that part and removed it. The bars show the size of what is left. Nested CV: **0.014**, and its score is too low. Naive CV: **0.003**, slightly too high. Hold-out: **zero**, so its whole gap comes from training on less data. This is for logistic regression and XGBoost together. I have not tested why nested CV keeps this error.

## 7. Few positives inflate PR-AUC (1.5 min)
**[1]** With few positives, PR-AUC is **too high**. With many positives it is **almost exact**. In my study, with 3 positives in the test part, the gap was **0.100**.

**[2]** To find the reason, I made a separate test with an artificial score. I know its true quality, and it is similar to my models. With 3 or 4 positives, PR-AUC is too high by **0.097**. With 5 to 9, by 0.070. With 10 to 19, by 0.045. With 100 or more, by almost nothing. The value 0.097 is very close to the 0.100 in my study. This strongly supports the explanation, but the test did not use my fitted models.

## 8. Main patterns repeat on real data (1.5 min)
**[1]** For real data I used **Taiwan credit**. The main patterns **repeat**. The sizes of the gaps are **different**.

**[2]** On real data the truth is unknown. So I use the score on a large held-out set as a reference. The top boxes show what is the same as in my simulation. The tuning bonus is there again: **0.019** for logistic regression and **0.024** for XGBoost with 200 customers. Single scores are noisy: with 200 customers, **39 to 53 percent** are off by more than 0.05. And nested CV chooses the model best.

Two things are different. The average gaps are near zero, about the size of the noise in the reference score. And wrong choices are more frequent. So this check supports the direction of the patterns, not their exact size.

## 9. Conclusions held (1.5 min)
**[1]** My main findings **still stand**. I **corrected** two claims. And the scope is **limited**.

**[2]** First correction: last time I had a positive hold-out error of 0.022 that I could not explain. It came from the old sampling rule. Now it is about **zero**. Second: I said that training on less data explains only a small part of the gap. That is not true for every method. For the hold-out it explains **all** of it.

There are three limits. First, churn comes from **rules I made**, not from real customer behaviour. Second, on the real data I used only **one test set** as the truth. Third, when I looked at where the gap comes from, I repeated TabPFN only **3 times** instead of 20, because it was very slow. So that part is less certain for TabPFN. Thank you. I would be glad to hear your suggestions.

---

## Discussion: questions to ask
1. "Should I add more real datasets or reference splits, or is this enough?"
2. "In one part of the study I repeated TabPFN only 3 times instead of 20. Doing all 20 takes days. Is it worth it?"
3. "What should I do first before the final report?"

**When you get a suggestion:** write it down, then repeat it: "So you suggest that I..., is that right?" Do not promise right away: "Thank you. I will check how much work it is and tell you."

## Likely questions and short answers
- **Why simulated data?** "Only in a simulation do I know the true score exactly."
- **Why a hand-written rule?** "A truth based on a fitted logistic regression could favor logistic regression. I still ran it as a check, and the main findings held."
- **Why does nested CV have its own error?** "I measured it, but I have not tested the reason."
- **Did you check another real dataset?** "I also checked Telco with its real labels. The main patterns were similar, but it is not independent, because my simulation uses the same customers."
- **Why is TabPFN best?** "My rules are simple, with few useful columns. That is close to what TabPFN was trained on, so its lead may be partly due to my simulation."
- **Any significance tests?** "No. I report means and standard errors. The analysis is descriptive."
- **Why only up to 1,000 customers?** "The training pool has 4,930 customers, so larger samples would overlap too much."
- **Was XGBoost tuned enough?** "It tries 8 of 96 settings. A larger search could change its tuning bonus. I have not tested that."

## If you lose the thread
- Say: "The main message is: one score from a small sample can be far from the truth."
- Read the slide title. Every title is the message of the slide.
- If you do not know an answer: "Good question. I will check and send you the exact answer."
