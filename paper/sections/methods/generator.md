## Data generator

### What is real and what is simulated

Each generated dataset keeps the **covariates of real Telco customers** (tenure, contract, charges and the other columns) and replaces the **churn label** with a simulated one. The real churn labels are never used to build the data. Their only role is to stratify the one-off split of the customers into a training pool and a truth pool (see "Design of the simulation experiment"). Because the label is simulated from a probability that we define, the true probability of churn is known for every customer, and the true performance of any model can be computed without error.

### How churn is generated

For every customer, the generator performs three steps.

1. **Score.** Five yes/no facts about the customer, taken from real columns, earn points. In the *additive* version:

   | Fact | Column | Points |
   |---|---|---|
   | Month-to-month contract | both contract dummies are 0 | 1.0 |
   | Short tenure | tenure under 12 months | 0.8 |
   | Fiber optic internet | InternetService_Fiber optic | 0.5 |
   | No tech support | TechSupport_Yes is 0 | 0.4 |
   | High monthly charges | above the median of the pool | 0.3 |

   The score is the sum of the points.
2. **Probability.** $p(x) = \operatorname{expit}(\text{strength} \cdot \text{score}(x) + \text{shift})$, where $\operatorname{expit}(t)=1/(1+e^{-t})$ turns any number into a probability between 0 and 1.
3. **Label.** Draw $u$ uniformly between 0 and 1 and set $y = 1$ if $u < p(x)$. This is a Bernoulli draw with probability exactly $p(x)$.

Two constants are set once per condition, by bisection on the whole Telco pool:
- the **shift** makes the mean of $p(x)$ equal to the target positive rate (50%, 25% or 5%);
- the **strength** multiplies all the points together, until the best possible AUC (the AUC of $p(x)$ itself, which no model can beat) equals 0.85. The ceiling is therefore the same in every cell, so differences between conditions do not come from signal strength.

**Worked example** (additive version, 25% positives, constants rounded: strength 1.89, shift $-4.48$). A customer with a month-to-month contract, 3 months of tenure, fiber optic, no tech support and high charges scores $1.0+0.8+0.5+0.4+0.3 = 3.0$. Its logit is $1.89 \times 3.0 - 4.48 = 1.19$, so $p = 0.77$. A customer with a two-year contract, 60 months, no fiber, with support and low charges scores 0, so $p = 0.011$. A customer with a month-to-month contract, 20 months, no fiber, no support and low charges scores 1.4, so $p = 0.14$. Each then gets a coin flip with its own $p$.

### Three versions of the rule

| Version | Score | What it tests |
|---|---|---|
| Additive | the points above, added up | effects that simply add |
| Interaction | additive, plus 0.8 for (month-to-month and short tenure) and 0.8 for (fiber and high charges) | effects that depend on each other |
| Rules | a small if-then table: month-to-month and short tenure 2.0; month-to-month and (fiber or no support) 1.0; other month-to-month 0.5; not month-to-month but fiber and no support 0.5; everyone else 0 | threshold-like, tree-shaped behaviour |

All other real columns (14 of them) and the noise columns do not enter any version.

### Why a hand-written rule, and not a fitted logistic regression

An earlier version fitted a logistic regression to the Telco churn labels and used it as the truth. We replaced it for three reasons.
1. **It built an advantage into one of the compared models.** When the truth is a logistic regression, a logistic regression is the correct model, and the comparison with XGBoost and TabPFN is tilted before any data is drawn.
2. **It tied the simulation to the real data.** The fitted truth reproduced Telco's own structure, so a later comparison with the real Telco data would not be independent.
3. **A fitted formula is not needed for the research question.** The study measures how well evaluation methods estimate performance, and that only requires that the true probability is known and that the settings cover a relevant range of cases. A transparent rule with controlled difficulty achieves this, and its weights are explicit design choices, not estimates.

No truth is neutral, because every model family matches some shapes better than others. The three versions are therefore designed so that no model family is the exact match for all of them, and results are reported by version.

### Checks performed

- **Positive rate:** in samples of 50,000 draws the observed rate is within 0.003 of the target in all nine combinations of rule and rate, and the mean of $p(x)$ is within 0.002.
- **Difficulty:** the best possible AUC is 0.849–0.850 in all nine combinations.
- **No model is favoured by construction:** in a short test (n=1000, 10 noise columns, 25% positives, 3 replications) LR reached a true AUC of 0.828–0.836 and XGBoost of 0.839–0.843 under the three rules, against a ceiling of 0.85. LR is not favoured even under the additive rule, because the rule uses cut-offs (tenure under 12 months, charges above the median), which a straight-line model can only approximate.

### Limitations of the generator

- The weights and cut-offs are arbitrary design values. They should be varied in a sensitivity check to confirm that conclusions about the gaps do not depend on them.
- The rule uses five ingredients and is much simpler than real churn. It supports conclusions about how evaluation behaves under controlled conditions, not about how Telco customers actually churn.
- The covariates come from one finite set of 7,043 real customers.
- The method is often called plasmode simulation (real covariates, simulated outcome); a proper citation still needs to be added.
