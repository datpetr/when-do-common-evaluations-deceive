# Proposal presentation prep
*2026-10-25 — STAT499*

---

## 5-minute talk script

---

"My project is called *When Do Common Evaluations Deceive?* — a simulation and real-data study of logistic regression, XGBoost and TabPFN for imbalanced binary classification.

**The problem.**
When you train a classifier and report its cross-validation score, that number is only an estimate of how the model will perform on new customers. The estimate can be wrong — and we do not know by how much, for which model, or under which conditions. That is what this study measures.

**Why these three models.**
LR has one hyperparameter to tune, XGBoost has many, and TabPFN has zero. That gradient in tuning effort is the design — we want to see whether more tuning leads to more misleading estimates.

**Why simulation.**
On real data you never know the true performance. A hold-out score is just another noisy estimate. Simulation gives us exact truth: we define a hand-written churn rule that assigns every customer a known probability p(x), so we can score any model against the exact truth and measure the real gap. No real dataset can do that.

**How the simulation works.**
We keep the real Telco customer table — 7,043 customers, 19 columns — but replace the real churn labels with labels simulated from our own rule. This is called plasmode simulation: real covariates, simulated outcome. We do not use a fitted logistic regression as the truth rule, because that would give LR a structural advantage — the true process would be exactly what LR assumes.

**The experimental design.**
We vary four factors: sample size n in 200, 500 and 1000; positive rate at 50%, 25% and 5%; irrelevant noise columns at 0, 10, 50 and 200; and three boundary shapes so no model family is the exact correct model for all conditions. That gives 108 conditions with 80 replications each — each replication is one fresh random draw of n customers and a full run of all models and estimators.

**The three estimators we compare.**
Naive CV scores the selected configuration on the same folds that selected it — this is how most people report results. Nested CV repeats the whole tuning step inside each outer fold — the textbook unbiased correction. Hold-out is a single 70/30 split. All three are compared against the exact true performance.

**The real-data check.**
We also run the same pipeline on two real datasets. Real data cannot answer our main questions — true performance is unknown there. The two datasets serve only as a plausibility check: do the patterns from simulation also appear in practice? Generalisability comes from the 108 controlled conditions, not from the number of real datasets.

**Preliminary results.**
LR and XGBoost are complete. The most striking finding so far is that PR-AUC overestimates true performance by up to 0.06 at 5% positive rate — evaluation is most misleading exactly where imbalance is most severe. TabPFN results are pending, which will complete the tuning comparison.

**What the study delivers.**
A map of when and how much common evaluation methods deceive, for three modern models, across controlled conditions — and practical guidance on which metric and estimator a practitioner can trust."

---

## Q&A sheet

---

**Q1. What is the core problem in one sentence?**
The performance score you report after training a classifier is only an estimate of true performance on new data — this study measures how wrong that estimate is, for LR, XGBoost and TabPFN, across conditions of small sample size, class imbalance, noise columns and boundary shape, for binary classification.

---

**Q2. Why simulation and not real datasets?**
Real datasets have no known true performance — a hold-out score is a noisy proxy, not truth. Simulation gives exact true p(x) for every customer, so we measure the real gap, not gap-minus-noise. That is a strictly stronger claim.

---

**Q3. Why real Telco covariates and not synthetic Gaussian data?**
Synthetic data requires hand-picking distributions, correlations and signal strength — all arbitrary choices a reviewer can challenge. Real Telco covariates give realistic correlations, mixed data types and natural signal strength for free. This is called plasmode simulation.

---

**Q4. Why a hand-written rule and not a fitted LR as truth?**
A fitted LR as truth makes LR the correct model by construction — any advantage LR shows is built in, not earned. The comparison with XGBoost and TabPFN would be meaningless before a single draw.

---

**Q5. What are the three boundary shapes and why do you need all three?**
Additive: five ingredients sum up — closest to a linear model.
Interaction: extra points when two conditions are true together — LR cannot model this without manual feature engineering.
Rules: a small if-then table — tree-shaped behaviour, closest to XGBoost.
All three are needed so no model family is the exact correct model for all conditions. Results are reported separately by boundary so readers can see whether the gap depends on model-truth alignment.

---

**Q6. What does 80 replications give you?**
One replication is too noisy — at small n the AUC can swing by 0.05 just from who ended up in the training sample. 80 replications give a stable mean gap and a standard error, so we can test whether the gap is significantly different from zero.

---

**Q7. Why 2 real datasets and not 10 or 20?**
Real datasets cannot answer RQ1–RQ4 — true performance is unknown there. They answer only RQ5: does the direction hold in practice? For that yes/no question, two datasets is enough. Telco is semi-independent since its covariates are also in the simulator, so the second dataset is the genuine external check. Generalisability comes from 108 controlled conditions, not dataset count.

---

**Q8. Why TabPFN and not Random Forest?**
TabPFN has zero hyperparameters — it is the cleanest control case for the tuning question. LR has one hyperparameter, XGBoost has many, TabPFN has none. That gradient is the design. XGBoost already represents the tree family and outperforms Random Forest on most benchmarks, so adding RF would not add a new angle.

---

**Q9. What is ADEMP?**
A framework for designing and reporting simulation studies (Morris et al. 2019).
A — Aims, D — Data-generating mechanism, E — Estimand, M — Methods, P — Performance measures.
Following it ensures every component is stated explicitly so the study is reproducible and reviewable.

---

**Q10. Why add noise columns?**
To simulate real practice where not every feature carries signal. Noise columns stress-test models and estimators — models that can overfit to noise (XGBoost) may show a larger gap between observed and true performance than models that resist it (regularised LR).

---

**Q11. Nested CV is the unbiased estimator — why does it show the largest negative gap in your results?**
Nested CV trains each fold model on 64% of n. The final model trains on 100% of n. The final model is simply better trained. So nested CV measures a slightly worse model and calls it the estimate of the final one — it is pessimistic by construction, not by error. Wainer & Cawley (2021) makes exactly this point: nested CV is often overly conservative in practice.

---

**Q12. Why does PR-AUC overestimate under imbalance but ROC-AUC does not?**
PR-AUC focuses on the minority class only. With 5% positives and small n, each fold contains only 2–3 positives — a single lucky prediction inflates precision on that fold. ROC-AUC also accounts for the majority class, so the many negatives stabilise the estimate even when positives are scarce. The flip side of PR-AUC's focus is instability when positives are rare.

---

**Q13. Which estimator would you recommend?**
Nested CV is the safest default — it does not inflate performance, so a practitioner will not mistake a bad model for a good one. But at small n it underestimates due to the training-size effect. The honest answer is that the right choice depends on n and the metric — mapping that dependence is one of the outputs of the study.

---

**Q14. What is the single most important preliminary finding?**
PR-AUC overestimates true performance by up to 0.06 at 5% positive rate for hold-out — evaluation is most misleading exactly where imbalance is most severe. Full conclusions wait for TabPFN.

---

**Q15. What does the study deliver for a practitioner?**
A map of when and how much common evaluation methods deceive, for three modern models — and practical guidance on which metric and estimator can be trusted under small sample size, class imbalance, noisy features and heavy tuning.
