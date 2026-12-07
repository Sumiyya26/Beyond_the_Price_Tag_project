# Beyond the Price Tag — The Whole Project as a Story

*A plain-language walkthrough of what we did, why we did it, what every method means, what we found, and what it is worth. Read this once from top to bottom and you will be able to explain any part of the project in the viva.*

---

## Contents

1. [The problem: food prices and ordinary Pakistanis](#1-the-problem-food-prices-and-ordinary-pakistanis)
2. [Our four questions](#2-our-four-questions)
3. [Chapter 1 — Finding trustworthy data](#3-chapter-1--finding-trustworthy-data-notebook-01)
4. [Chapter 2 — Looking at the data before modelling](#4-chapter-2--looking-at-the-data-before-modelling-notebook-02)
5. [Chapter 3 — Do foods have "personalities"? (PCA + K-means)](#5-chapter-3--do-foods-have-personalities-notebook-03)
6. [Chapter 4 — Forecasting next month's price](#6-chapter-4--forecasting-next-months-price-notebook-04)
7. [Chapter 5 — Can we trust the forecast? Ranges and early warnings](#7-chapter-5--can-we-trust-the-forecast-notebook-05)
8. [Chapter 6 — Opening the black box, double-checking, and forecasting the real future](#8-chapter-6--opening-the-black-box-and-forecasting-the-real-future-notebook-06)
9. [The impact: who this helps and how](#9-the-impact-who-this-helps-and-how)
10. [Limitations — what this project cannot do](#10-limitations--what-this-project-cannot-do)
11. [What we would do next](#11-what-we-would-do-next)
12. [The whole project in one minute](#12-the-whole-project-in-one-minute)
13. [Viva questions and answers](#13-viva-questions-and-answers)
14. [Glossary](#14-glossary)

---

## 1. The problem: food prices and ordinary Pakistanis

Imagine Akram, a daily-wage labourer in Multan. He does not get a salary; he gets paid for each day of work. Every evening he buys atta (wheat flour), some daal, maybe eggs or chicken once a week. For families like his, **food is the biggest part of the budget**, and there are no savings to absorb a shock.

Now look at what actually happened (these numbers come from our own analysis of the data):

- In **2019–2021**, one day of Akram's wage could buy roughly **15–22 kg of atta**.
- In **April 2023**, during the atta crisis, one day's wage in Multan bought only **6.3 kg** — about **one-third** of what it bought in good years.
- That crisis came after **COVID-19 (2020)**, the **2022 floods** (huge parts of Sindh and Balochistan under water), a big **fuel-price hike** (diesel jumped ~60 % in one month in June 2022), and national inflation reaching its highest level in decades (around 38 % in May 2023). People queued for hours for subsidised flour; distribution points saw deadly stampedes.
- Since 2015, the daily wage of an unskilled worker rose **+151 %**, but **9 of our 13 foods rose faster** — rice +244 %, ghee +230 %, wheat +220 %, cooking oil +216 %, atta +177 %.
- And in **August 2026** (the latest data), atta affordability is **falling again** — about 10 kg per day's wage in Karachi and 8.7 kg in Multan, close to crisis levels.

**The gap we target:** Pakistan already publishes prices (PBS weekly SPI, monthly CPI). But those reports tell you **what already happened**. Nobody tells a price-control committee, an NGO planning food aid, or a journalist:

> *"Next month, atta in Karachi will probably be around Rs X, the realistic range is Rs Y–Z, and the risk of a sudden jump is high."*

That is what we built: a **one-month-ahead forecasting and early-warning system** for essential food prices in five major Pakistani cities — tested honestly, with its uncertainty shown, and with its limits stated.

What we do **not** claim: we do not stop inflation, we do not prove *why* prices rise (that is causal inference, a different field), and we do not measure poverty directly.

---

## 2. Our four questions

| # | Question in plain words | Chapter |
|---|---|---|
| **RQ1** | Which foods and which cities have the most unstable prices? | 2 |
| **RQ2** | Do foods/markets fall into natural "behaviour groups"? | 3 |
| **RQ3** | Can machine learning forecast next month's price better than the simplest guess? | 4 |
| **RQ4** | How far can we trust those forecasts — especially when prices suddenly jump? | 5–6 |

---

## 3. Chapter 1 — Finding trustworthy data (Notebook 01)

### Which data did we choose, and why?

We used **WFP Food Prices for Pakistan**, published on **HDX** (the UN's Humanitarian Data Exchange).

**Why this one:**
- **Trustworthy source.** WFP (World Food Programme, a UN agency) collects and publishes it; the HDX page lists the **Pakistan Bureau of Statistics** among its sources. So we are effectively using **official government prices, cleaned and published by the UN**. That answers "where did your data come from?" in one sentence.
- **Long history.** January 2004 to August 2026 — 22 years, monthly.
- **Ready to use.** A clean CSV file (a table), not PDFs.
- **Still updated** every month — so the project is about *today*, not the past.

**Alternatives we rejected:**

| Source | Why not as our main data |
|---|---|
| PBS weekly SPI (51 items, 17 cities) | Excellent and official, but published only as **PDF reports** — we would need to extract tables from hundreds of PDFs. Also WFP already uses PBS prices. |
| FAO price tool | Few Pakistan series; useful as background only. |
| Random Kaggle datasets | Unknown origin — we could not defend them in front of an examiner. |

### Checking the data (the "quality gate")

Before any modelling, we checked the data like an auditor. Key ideas:

- **Provenance + fingerprint (SHA-256).** We recorded the source URL and download date, and computed a *digital fingerprint* of each file. If anyone downloads the file later and the fingerprint differs, they know the data changed. This makes the work **reproducible**.
- **HXL row.** HDX files sometimes have a second header row of tags like `#date`. We checked and removed it if present (there was none).
- **Retail vs wholesale; "actual" vs estimated.** We kept only **retail** prices (what households pay) that were **actually observed** (not WFP estimates).

**What we found:**
- 13,823 rows; all retail, all observed, all in PKR; **no duplicates, no zero/negative or missing prices**. Unusually clean data.
- **Only 5 cities have prices:** Karachi, Lahore, Multan, Peshawar, Quetta. (The markets file lists 234 markets, but 229 of them have no price rows.) Our proposal had hoped for 8–12 — we adjusted.
- **18 items:** 15 foods + **diesel, petrol, and the daily wage of unskilled labour**. The last three became a bonus: fuel as a possible driver, wage to measure affordability.

### Decisions and why

| Decision | Why |
|---|---|
| **Analysis window: Jan 2014 – Aug 2026 (152 months)** | Most items only start in 2013/14; starting in 2014 lets every food be compared fairly. (The 2004+ history of atta and rice was kept for charts.) |
| **Keep a series only if ≥ 96 observed months and ≤ 20 % missing** | Rules decided *before* modelling so we cannot be accused of picking series that make results look good. 96 months = 8 years, enough to learn seasonality and test fairly. |
| **Never fill missing prices** | Inventing values (e.g. drawing a straight line through gaps) creates fake data that models then "learn". We left gaps empty. |
| **Rejected 5 series** | Peshawar & Quetta atta and Lahore coarse rice had gaps scattered *every year* (50–64 % missing); salt and gram lentils were too short. |

**Result:** **62 series** (13 foods × 5 cities, minus rejects), **96.9 % of months observed**. This "panel" (a table of series × months) is the foundation of everything after.

**Why this is better than typical student projects:** most projects download a dataset and start modelling. We can show a **coverage heatmap** (Fig 1) and a filtering log that prove what we kept and why.

---

## 4. Chapter 2 — Looking at the data before modelling (Notebook 02)

This is **exploratory data analysis (EDA)**: understanding the data with charts and simple statistics before using any model. It answers **RQ1** and gives the presentation its human story.

### Concepts used

- **Monthly % change:** how much the price moved from one month to the next. We use changes rather than raw prices because Rs 10 means a lot for salt and little for chicken; percentages are comparable.
- **Volatility = standard deviation of monthly % changes.** "How much does this price usually swing?" A food that goes +1, −1, +1 has low volatility; one that goes +20, −15, +25 has high volatility.
- **Seasonality:** a pattern that repeats every year (e.g. wheat is cheap at harvest).
- **Sharp rise:** a jump of **more than 10 % in one month** — calculated automatically from the data, never labelled by hand.
- **Correlation:** a number from −1 to +1 showing whether two things move together. **Lagged** correlation checks whether one thing moves *before* the other.

### What we found

1. **All five cities move together** (Fig 3). Shocks in Pakistan are **national**, not local.
2. **Food prices beat wages** (Fig 4): wage +151 % since 2015, but rice, ghee, wheat, oil, eggs, atta, sugar and milk all rose faster. Fuel rose fastest of all (~4×).
3. **Atta affordability** (Fig 5): best 22.8 kg per day's wage (Lahore, Mar 2020), worst **6.3 kg (Multan, Apr 2023)**, and falling again in 2026.
4. **What you buy matters far more than where you live** (Fig 6): volatility differs **~7×** between foods (poultry 14.9 vs milk 2.1) but only **~1.1×** between cities (5.5–6.0). → **RQ1 answer.**
5. **The data follows real farming cycles** (Fig 7): wheat falls in **April–May (harvest)** and rises Sep–Jan; sugar falls **Oct–Dec (cane-crushing season)**; eggs are cheap in spring, expensive in winter. This is also a *credibility check* — real data should show real seasons.
6. **Crisis years had 2–3× more sharp jumps** (Fig 8): normally 4–6 % of months; **11.8 % in 2020, 14.7 % in 2022, 14.0 % in 2023**.
7. **Diesel is only a weak early signal:** diesel and food move together in the *same* month (correlation 0.28), but diesel change does not predict food one or two months later (≈ 0.08). With ~150 months, correlations below ~0.16 are not statistically meaningful. Honest result.
8. **"Stuck" prices** — some series stayed exactly the same for 1–3 years (Milk Quetta 37 months, Wheat Quetta 30). Milk is plausible (city administrations officially fix milk prices); Quetta wheat is suspicious. **Decision:** keep them (they are real prices people face), but measure "stickiness", and later re-check results without the 4 most suspicious series.

---

## 5. Chapter 3 — Do foods have "personalities"? (Notebook 03)

**Question (RQ2):** if we describe each of the 62 series by its behaviour, do natural groups appear?

### Step 1 — Describe each series with 9 "personality traits"

For each series we calculated: volatility, average monthly change (inflation speed), how often it jumps > 10 %, how often it drops > 10 %, **skewness** (are rises bigger than falls?), **momentum** (does a rise tend to be followed by another rise?), **seasonal strength**, **stickiness** (% of months with no change at all), and **crisis behaviour** (average change during Jun 2022 – Dec 2023).

### Step 2 — Standardise

Traits are on different scales (stickiness up to 46 %, momentum around 0.3). **Standardising** rescales each trait to mean 0 and spread 1, so no trait dominates just because of its units.

### Step 3 — PCA (Principal Component Analysis)

**The problem it solves:** many traits say the same thing. Volatility, jump frequency, drop frequency and seasonal strength were 0.8–0.98 correlated — basically one trait measured four times. If we cluster on all nine, that one idea counts four times.

**How PCA works (simple):** imagine the 62 series as points in a 9-dimensional space. PCA finds a new set of directions (called **principal components**). The first direction is the one along which the points are most spread out; the second captures the most remaining spread, at right angles to the first; and so on. Each component is a weighted mix of the original traits; the weights are called **loadings** and tell you what the component "means".

**Our result:** 3 components keep **89 %** of the information:
- **PC1 (66 %) = "how unstable is it?"**
- **PC2 (14 %) = "how hard did the 2022–23 crisis hit it?"**
- **PC3 (9 %) = "staircase pricing"** — stays fixed for months, then jumps up.

**Why PCA and not alternatives?** t-SNE/UMAP make pretty 2-D pictures but their axes have no meaning and cannot be interpreted; factor analysis needs more assumptions. PCA is simple, fast, deterministic and **interpretable through loadings** — exactly what we need to *explain* groups.

### Step 4 — K-means clustering

**How it works:** pick *k* (number of groups). Place *k* centre points. Assign every series to its nearest centre. Move each centre to the average of its members. Repeat until nothing changes. Result: *k* groups of similar series.

**Choosing k:**
- **Silhouette score** (−1 to 1): for each point, "how close am I to my own group compared with the nearest other group?" Higher = clearer groups. Above ~0.5 is strong, ~0.25–0.5 moderate.
- **Elbow plot:** total within-group spread for each k; look for the bend where adding groups stops helping much.

**Testing whether the groups are real (not luck):**
- **Bootstrap stability:** cluster 200 random 80 % subsets of the data and compare each result with the full result using the **Adjusted Rand Index (ARI)** — 1 = identical grouping, 0 = no better than chance.
- **Second method:** **Ward hierarchical clustering** (starts with every series alone and repeatedly merges the two groups that add least spread). If two different methods agree, the groups are not an artefact of K-means.

**Why K-means and not alternatives?** With only 62 points, K-means is simple and explainable. DBSCAN needs density settings that are unreliable on so few points; Gaussian mixtures need many more parameters than 62 points can support. We used hierarchical clustering as the cross-check.

### Results — two levels

**Level 1 (k = 2):** silhouette **0.64**, stability ARI **1.00**, agreement with Ward **0.92** — extremely strong.
- **Volatile perishables:** eggs and poultry in all 5 cities — a > 10 % jump in ~1 of every 4 months, almost never unchanged; boom and bust.
- **Everything else (52 series).**

This split is strong but a bit obvious, so we went **one level deeper** (clustering the 52 staples on their own, re-standardised so eggs/poultry no longer dominate). **Level 2 (k = 2):** silhouette **0.36**, ARI **0.90**, Ward agreement **0.65** — moderate but economically sensible:

| Final group | Foods | Personality |
|---|---|---|
| 1 · Volatile perishables (10) | Eggs, poultry | Boom-and-bust, strong seasons |
| 2 · Crisis-sensitive grains & pulses (27) | Wheat, atta, sugar, lentils, beans | Moderate swings; **rose fastest in the crisis** |
| 3 · Sticky staples (25) | Cooking oil, ghee, milk, rice | Unchanged in **46 %** of months; when they move, they jump up |

**Big findings:**
- **In the 2022–23 crisis, Group 2 rose 3.53 % per month — faster even than eggs and chicken (3.01 %).** The foods people cannot skip — atta, sugar, daal — were hit hardest exactly when it mattered. Normal-time stability did **not** protect people.
- **59 of 62 series follow their food's group regardless of city** → again: *what*, not *where*. Interesting exception: all three pulses in **Lahore** behave "sticky" (possibly price-control effects — we say "possibly", we cannot prove it).

**RQ2 answer:** yes — clear behaviour groups exist, defined by the **type of food**, not the city.

---

## 6. Chapter 4 — Forecasting next month's price (Notebook 04)

This is the core: **RQ3**.

### Decision 1 — Predict the % change, not the price itself

Tree models (Random Forest, XGBoost) predict by averaging prices they have *seen in training*. They **cannot predict a value higher than anything in the training data**. Pakistani prices keep reaching new records (atta doubled from 2022 to 2023), so a tree model predicting raw prices would be stuck below the new levels. Percentage changes, however, stay in a similar range over time (−20 % to +30 %). So we predict next month's change and convert back to rupees.

Technically we use the **log change**, `100 × ln(next price / this price)`, which is almost the same as % change for normal sizes but behaves better mathematically (ups and downs are symmetric and add up over months).

### Decision 2 — Only use information known at the time (no "leakage")

**Leakage** = accidentally letting the model see the future. It is the #1 reason student projects report fake 95 % accuracy. Every input at month *t* uses only data up to the end of month *t*.

**The 36 inputs ("features"):**
- last three monthly changes; 3/6/12-month trends; recent 6-month volatility; how far the price is from its 12-month average; months since the price last changed;
- the calendar month (as sin/cos so December and January are "close"); the **usual change in this calendar month from previous years only**;
- the same food's change **across all cities** this month and over 3 months; the change of **all foods** nationally;
- diesel and petrol changes;
- indicators for which food and which city.

### Decision 3 — Split by time, never randomly

A random train/test split mixes 2025 rows into training and 2018 rows into testing — the model would learn from the future. We used:

```
2014 ────────── 2019 | 2020 ─── 2021 | 2022 ──────────────── Aug 2026
     TRAIN             TUNE settings    TEST (untouched, includes the crisis)
```

And in the test period we did **walk-forward (rolling-origin) evaluation**: for each month from Jan 2022 to Aug 2026, retrain the model on everything before that month, forecast that month, then move one month forward. **56 retrainings, 3,469 forecasts.** This is exactly how the system would be used in real life.

### The models — from simplest to most complex

| Model | How it works (simple) | Why include it |
|---|---|---|
| **Naive** | "Next month = this month" | The benchmark every forecaster must beat. Surprisingly hard to beat for prices. |
| **Seasonal naive** | "Next month's change = the same month's change last year" | Tests whether simply copying last year's season works. |
| **Elastic Net** | A linear regression with a penalty that shrinks unhelpful inputs toward zero (mix of Lasso and Ridge). Handles many correlated inputs. | Simple, interpretable statistical baseline. |
| **Random Forest** | Hundreds of decision trees, each trained on a random sample of rows and inputs; the forecast is their average. Averaging cancels individual trees' mistakes. | Captures non-linear patterns and interactions; robust, hard to overfit. |
| **XGBoost** | Trees built one after another; each new tree focuses on correcting the errors of the previous ones (gradient boosting). | Usually the strongest tabular ML method. |

**Why not ARIMA, Prophet or LSTM?**
- **ARIMA/SARIMA** fits a separate model per series (62 models, ~150 points each); it cannot share learning across foods and cities, and struggles with sudden jumps. Our "global" models learn from all 62 series at once (e.g. "when the same food rises nationally, local prices follow").
- **Prophet** is designed for daily business data with holidays; monthly food prices with shocks are not its strength.
- **LSTM / deep learning** needs far more data, a GPU, is hard to validate fairly, and on small tabular datasets usually does not beat tree models. Simpler models are also easier to explain.

**Tuning:** we tried 4 settings for Random Forest and 4 for XGBoost, trained on 2014–2019, and picked the best on 2020–21 — never on the test.

### How we measured success

- **MAE** (mean absolute error): average size of the mistake — in rupees and in % points.
- **RMSE:** like MAE but punishes big mistakes more.
- **Direction accuracy:** did we predict up/down correctly? Compared with the baseline "always predict a rise" (57.9 %, because prices rise more often than they fall).
- **Skill vs naive:** % reduction in error compared with "no change".
- **Diebold–Mariano (DM) test:** a statistical test of whether one model's errors are *really* smaller than another's or just lucky. p < 0.05 means "real".

### Round 1 results — the honest surprise

| Model | Skill vs naive | Significant? | Direction |
|---|---|---|---|
| Seasonal naive | −46 % | much worse | 48 % |
| Elastic Net | −1.6 % | no | 57 % |
| Random Forest | **+2.8 %** | no (p = 0.18) | **67 %** |
| XGBoost | −1.3 % | no | 64 % |

So ML barely beat the simple guess on error size — but Random Forest **got the direction right 67 % of the time vs 58 %**, a real signal. Fig 17 (Lahore atta) shows why errors stay high: **every model is one month late at the big turns** (missed the March 2023 surge and April 2024 crash). Sudden shocks are not visible in past prices.

Where ML helped: eggs/poultry (−8 % error), beans, cooking oil, and the crisis period. Where it hurt: **milk and sticky staples** — prices that rarely change, where "no change" is the perfect guess.

### Round 2 — finding the reason and fixing it

**The insight:** we judge models by **MAE**, but trained them to minimise **squared error**. These target different things:
- minimising squared error → the model predicts the **average** next change;
- minimising absolute error → the model predicts the **median** next change.

For a sticky item that is unchanged in most months, the median change is **0**, but the average is about **+0.8 %**. So the squared-error models kept predicting small rises for prices that did not move — and lost to naive.

**Two principled fixes:**
1. **XGBoost with absolute-error loss** (`reg:absoluteerror`) — trains on the same thing we score.
2. **Shrinkage toward "no change":** final forecast = *w* × model forecast. When the model is unsure, this pulls it toward the safe naive guess. It is a classic **forecast combination** technique. *w* was chosen on 2020–21 only (RF: 0.7).

**Avoiding cheating:** we designed this after seeing round-1 test results, so (a) every setting was chosen on validation only, (b) we kept and report round-1 results too, and (c) we chose the final model with a fixed rule: **lowest validation error wins**. That was **RF shrunk** — not the model that happened to be best on the test (that would be "test-set snooping").

### Final RQ3 result

| Final model: Random Forest, shrunk (w = 0.7) | |
|---|---|
| Error vs naive | **4.2 % lower** (MAE 4.02 vs 4.20 % pts; Rs 11.0 vs 11.6) |
| Statistically real? | **Yes — DM p = 0.006** |
| Direction correct | **66.6 %** vs 57.9 % baseline (p < 0.001) |
| Beats naive in all 3 food groups? | **Yes** (perishables −7.7 %, grains −1.8 %, sticky −2.8 %) |
| Typical error | ≈ **4 % of the price** (≈ Rs 11) one month ahead |

**What this means:** one-month food prices in Pakistan are *close* to unpredictable in size (they behave almost like a "random walk"), but there is real, statistically significant signal — especially in **direction** and in **volatile foods** — and capturing it required understanding the data (stickiness) and the metric, not just running a fancier algorithm.

---

## 7. Chapter 5 — Can we trust the forecast? (Notebook 05)

**RQ4.** A single number ("Rs 116") hides how uncertain it is. We added two trust tools.

### Tool 1 — Prediction ranges with conformal prediction

**How it works (simple):** look at how wrong the model has been recently. If, over the last 24 months, 80 % of its mistakes for grains were smaller than ±7 %, then the 80 % range for a new grain forecast is *forecast ± 7 %*. We did this **separately for each food group** (eggs need wider ranges than milk) and using only **past** errors.

**Why conformal and not alternatives?**
- It needs **no assumption** about the error distribution (no "errors are normal" assumption, which fails for spiky prices).
- It works on top of **any** model.
- It comes with a coverage guarantee under mild conditions; using a rolling 24-month window lets it adapt when the world changes.
- Alternatives: quantile regression (needs extra models and is often mis-calibrated), bootstrap intervals (assume the model is correct).

**Results:**
- Promised 80 % → achieved **82.6 %**; promised 90 % → **91.0 %**. Honest ranges, and true within every food group.
- Range width matches real risk: about **±15 %** for eggs/chicken, **±7 %** for grains & pulses, **±3.7 %** for sticky staples.
- **Stress test (Fig 19):** in mid-2022 (floods + fuel shock) coverage dropped to ~**58 %**, in early 2023 (atta crisis) to ~**65 %** — then **recovered on its own** as the 24-month window learned the new volatility. Message: *every model is surprised by sudden shocks, but ours adapts within a few months.*

### Tool 2 — The early-warning system (will the price jump > 10 % next month?)

Forecasting the exact price is hard, so we asked a simpler, more useful question: **"Is a big jump coming?"** This is a **classification** problem (yes/no) instead of regression (a number).

**Challenge — rare events (class imbalance):** only ~7 % of months have a > 10 % jump. A lazy model that always says "no jump" would be 93 % "accurate" and completely useless. So:
- we used **class weighting** (mistakes on the rare "jump" class count more);
- we judged models with **ROC-AUC** and **PR-AUC**, not accuracy.

**Concepts:**
- **ROC-AUC:** if you pick one month that had a jump and one that did not, ROC-AUC is the probability the model gives the jump month a higher risk score. 0.5 = coin toss, 0.7+ useful, 0.8+ strong.
- **Precision:** of all warnings issued, how many were correct. **Recall:** of all real jumps, how many we warned about. There is always a trade-off.
- **Threshold:** the risk score above which we issue a warning — chosen on 2020–21 to balance precision and recall (the **F1** score).

**Models:** logistic regression (simple statistical classifier), Random Forest classifier, XGBoost classifier — walk-forward exactly like the forecasts. **Baselines:** "warn if the price just jumped" (persistence) and "warn based on how often this series jumped before" (history rate).

**Results (2022–2026, 316 real jumps):**

| | ROC-AUC | Jumps caught | Warnings correct |
|---|---|---|---|
| Persistence baseline | — | 21 % | 21 % |
| History-rate baseline | 0.66 | 34 % | 24 % |
| **Random Forest** | **0.78** | **41 %** | 23 % |

- **Random Forest catches twice as many jumps as the simple rule, one month in advance, with the same precision.**
- **Calm times: AUC 0.84, 59 % of jumps caught. Crisis: AUC 0.65, 27 %.** Crisis jumps come from outside shocks (floods, fuel decisions, wheat policy) that past prices cannot see.
- For eggs/chicken the warning is barely better than "they are always risky" — the useful message for perishables is *permanent high risk*; the system adds most value for **atta, sugar, pulses and staples**.

**An attempted improvement that failed (and why we report it):** we tried separate thresholds for each food group (chosen on 2020–21). On the test it fired warnings in **53 of every 100** forecasts — useless. Thresholds learned in the COVID years (frequent jumps) did not transfer. We **kept the original single threshold** and **stopped tuning**, because adjusting until the test looks good is secretly training on the test set. Reporting a failed attempt honestly is a sign of good science.

---

## 8. Chapter 6 — Opening the black box, and forecasting the real future (Notebook 06)

### SHAP — what does the model rely on?

**How SHAP works (simple):** it comes from game theory (Shapley values). Think of the inputs as team members who together produced a forecast; SHAP gives each one its **fair share of the credit**, considering every possible combination of team members. For each forecast, the SHAP values of all inputs add up to "this forecast minus the average forecast". So we can say *"the national atta trend pushed this forecast up by 1.2 %, the harvest season pushed it down by 0.8 %"*.

**Why SHAP instead of the model's built-in "feature importance"?** Built-in tree importance is biased toward inputs with many possible values and only says *how much*, never *which direction*. SHAP shows direction, size, and works per individual forecast.

**What we found (Figs 22–25):**
1. **#1 by far: the same food's national change.** When a food rises across the country this month, each city tends to follow next month — **local prices catch up with national shocks with about a one-month delay.**
2. **#2: the usual seasonal change** — the model learned harvest and winter cycles.
3. **Mean reversion:** prices far above their 12-month average get pushed down; far below get pushed up (very clear in Fig 24).
4. **Fuel has a modest, real effect** (ranks 9–10); rising diesel pushes forecasts up.
5. **City contributes almost nothing** — the **third independent confirmation** (after the volatility map and clustering) that *what* you buy matters, not *where*.
6. The warning model relies on **how often the series jumped before, recent volatility, and national momentum.**

*Important:* SHAP explains **the model**, not the economy. "The model uses diesel" ≠ "diesel causes food inflation."

### Robustness check — are the results caused by bad data?

We removed the 4 suspicious "stuck price" series and re-scored. Skill went from **4.2 % → 4.4 %**, significance from p = 0.006 → **0.004**, coverage unchanged. **Conclusions do not depend on questionable data.**

### Forecasting the real future — September 2026

We retrained the final models on **all** data up to August 2026 and forecast **September 2026** for all 62 series, with an 80 % range and a traffic light (🔴 high jump risk / 🟠 elevated / 🟢 low):

- **44 🟢, 11 🟠, 7 🔴.**
- 🔴: eggs in all 5 cities, poultry in Karachi and Quetta.
- 🟠: **every one of the 8 wheat and atta series, in every city**, with forecast rises of +1.8 % to +2.6 % → a **nationwide pressure signal on wheat/atta** — consistent with the rise since April 2026 and falling affordability.
- Example: **Lahore atta Rs 113 → Rs 116 forecast (80 % range Rs 110–122), 🟠 AMBER.**
- Karachi atta (Rs 146) is ~29 % dearer than Lahore (Rs 113).

**The interactive demo:** a dropdown in the notebook — choose any food and city, see the last 3 years, next month's forecast with its range, and the risk light. HDX updates monthly, so when real September 2026 prices are published, we can compare live: *"we forecast this before it happened."*

---

## 9. The impact: who this helps and how

| Who | How they would use it |
|---|---|
| **District/provincial price-control committees** | Get a monthly list of foods and cities at elevated jump risk (e.g. "atta 🟠 in all cities") and act *before* the jump — check supply, monitor hoarding, plan releases from stocks. |
| **WFP, NGOs, social-protection programmes (e.g. cash transfers)** | Budget aid using forecast **ranges**, not single numbers ("plan for up to Rs 122/kg, not Rs 116"). Prioritise volatile foods/cities. |
| **Journalists and researchers** | Evidence that staples — not eggs and chicken — were hit hardest in the crisis; that prices outran wages; that shocks spread nationally within a month. |
| **Households (indirectly)** | Better-targeted support when it is needed most. |

**Key evidence-based messages:**
1. A daily-wage worker can buy **far less food** than in 2015; atta affordability fell to **one-third** in the 2023 crisis and is **falling again in 2026**.
2. Volatility depends on the **type of food**, not the city → policy can be designed per food, nationally.
3. **Staples (atta, sugar, daal) rose fastest in the crisis** — "normally stable" foods need monitoring too.
4. Local prices follow national movements with ~1 month delay → **national signals give early warning for cities**.
5. Our system **catches ~2× more price jumps** a month ahead than a simple rule, and its uncertainty ranges are honest.

---

## 10. Limitations — what this project cannot do

1. **Only 5 big cities.** Results describe major urban markets, not rural Pakistan or small towns.
2. **Only price history and fuel as inputs.** Floods, government decisions (wheat support price, import bans, taxes), exchange-rate crashes and global prices are not in the model — that is why crisis jumps are hard to catch.
3. **Modest forecast gains.** ~4 % better than naive; good and statistically significant, but one-month price changes remain largely unpredictable in size.
4. **Warnings are weaker in crises** (AUC 0.65 vs 0.84 in calm times) — exactly when they are needed most.
5. **Some prices may be stale or administered** (flat for months, e.g. Quetta wheat, milk). We checked robustness, but cannot verify the raw collection.
6. **Monthly data** — weekly movements inside a month are invisible.
7. **Calendar months cannot capture Ramadan/Eid**, which move ~11 days earlier each year.
8. **Prediction, not causation.** SHAP and correlations show what the model uses, not why prices rose.
9. **The risk score is a ranking, not an exact probability** (the model was trained with class weighting).
10. **Only 13 foods**; no vegetables (onions, tomatoes — often the most volatile) because they are not in this file.

---

## 11. What we would do next

- Add **USD/PKR exchange rate** and **world prices** (World Bank "Pink Sheet": wheat, rice, palm oil, sugar) — likely to help oil, ghee and rice, and crisis detection.
- Add **policy and weather events** (floods, support-price announcements) as indicators.
- Extract **PBS weekly SPI** (17 cities, 51 items incl. vegetables) for wider and faster coverage.
- **Validate live** against September/October 2026 prices as HDX publishes them.
- Turn the demo into a small public **dashboard** that updates monthly.

---

## 12. The whole project in one minute

> Food prices in Pakistan have outrun wages; during the 2023 crisis a day's labour bought only a third of the atta it used to. Using 22 years of official prices (PBS via the UN's World Food Programme) for 13 foods in 5 cities, we found that **what you buy matters far more than where you live**: foods fall into three behaviour groups, and the everyday staples — atta, sugar, daal — rose fastest in the crisis. We built a one-month-ahead forecasting system, tested it honestly with walk-forward evaluation on 2022–2026 including the crisis, and found that plain XGBoost could not beat a naive forecast — until we aligned the training loss with the evaluation metric and accounted for sticky prices. The final model beats the benchmark significantly (DM p = 0.006), predicts direction correctly two times out of three, provides uncertainty ranges that hold their promised coverage, and an early-warning classifier catches about twice as many > 10 % price jumps a month in advance as a simple rule (ROC-AUC 0.78). For September 2026 it flags **nationwide pressure on wheat and atta**. Its main limit: sudden shocks driven by floods or policy remain hard to foresee from prices alone.

---

## 13. Viva questions and answers

**Q: Why this dataset?**
A: It is official PBS-collected prices published by the UN's WFP on HDX — 22 years, monthly, machine-readable, still updated. PBS SPI is only in PDFs.

**Q: Why only 5 cities when you proposed 8–12?**
A: Only 5 cities have price data in the file. We adjusted and documented it rather than inventing data.

**Q: Why did you predict % change instead of price?**
A: Tree models cannot predict beyond the range they were trained on, and prices kept setting new records. Changes stay in a stable range. We convert back to rupees afterwards.

**Q: Why not a random train/test split?**
A: It would let the model learn from the future (leakage). We split by time and used walk-forward evaluation — retrain every month on the past only.

**Q: Why didn't you use LSTM / deep learning?**
A: Small tabular dataset (~9,000 rows), no GPU needed or justified, harder to validate fairly, and trees usually win on such data. Interpretability mattered too.

**Q: Your model is only 4 % better than naive. Is that useful?**
A: For one-month food prices, naive is a famously hard benchmark. The improvement is statistically significant (DM p = 0.006), holds in every food group, survives removing questionable data, and comes with 67 % direction accuracy. The bigger practical value is the early-warning system (AUC 0.78) and honest uncertainty ranges.

**Q: You changed the model after seeing test results — isn't that cheating?**
A: We were transparent: the fix had a theoretical reason (MAE vs squared-error mismatch), all settings were chosen on 2020–21 validation only, the final model was selected by a fixed rule (lowest validation error) rather than test performance, and we report the original results too. When a later idea (group thresholds) failed on test, we reported it and did not tune further.

**Q: What is PCA doing here? Does PCA forecast prices?**
A: No. PCA summarises 9 overlapping behaviour traits into 3 meaningful dimensions (instability, crisis exposure, staircase pricing) so clustering is not dominated by duplicated traits.

**Q: How do you know your clusters are real?**
A: Silhouette 0.64, bootstrap stability ARI 1.00, and a different method (Ward) agrees at 0.92 for the main split. The second-level split is moderate (silhouette 0.36) and we say so.

**Q: How do you know your uncertainty ranges are right?**
A: We measured it: 82.6 % of real prices fell inside the 80 % ranges and 91.0 % inside the 90 % ranges over 3,469 test forecasts. Coverage dipped in the crisis and recovered.

**Q: Why ROC-AUC and not accuracy for warnings?**
A: Only ~7–9 % of months have jumps; "never warn" would be > 90 % accurate and useless. ROC-AUC and precision/recall measure ranking and detection of the rare event.

**Q: Does SHAP show that diesel causes food inflation?**
A: No — SHAP explains the model's use of inputs, not causality.

**Q: What is the real-world impact?**
A: A monthly early-warning list for price committees and aid planners, evidence that staples need monitoring in crises, and evidence that national signals give early warning for cities — all with honest uncertainty.

**Q: What is the biggest limitation?**
A: Price history alone cannot foresee shocks driven by floods or policy; warnings are weaker in crises. Adding exchange-rate, world-price and event data is the next step.

---

## 14. Glossary

| Term | Meaning in one line |
|---|---|
| **HDX** | UN Humanitarian Data Exchange — the website hosting the WFP data. |
| **Panel** | Table of many series (food × city) over many months. |
| **Leakage** | Accidentally letting a model see information from the future. |
| **Log change** | `100·ln(new/old)` — almost the same as % change, but symmetric and additive. |
| **Volatility** | Standard deviation of monthly % changes — how much a price swings. |
| **Seasonality** | A pattern that repeats every year. |
| **Stickiness** | Share of months in which the price did not change at all. |
| **Standardisation** | Rescaling a variable to mean 0, spread 1. |
| **PCA** | Finds a few new combined directions that keep most of the information. |
| **Loadings** | Weights showing what each PCA component is made of. |
| **K-means** | Groups points around k centres, repeatedly moving centres to group averages. |
| **Silhouette** | −1 to 1; how clearly a point belongs to its own group. |
| **ARI** | Agreement between two groupings, corrected for chance (1 = identical). |
| **Ward clustering** | Hierarchical method merging groups that add least spread. |
| **Naive forecast** | "Next month = this month." |
| **Elastic Net** | Linear regression with a penalty that shrinks unhelpful inputs. |
| **Random Forest** | Average of many decision trees trained on random samples. |
| **XGBoost** | Trees built in sequence, each correcting the previous errors. |
| **Walk-forward evaluation** | Retrain on the past, forecast the next month, move forward, repeat. |
| **MAE / RMSE** | Average absolute error / root of average squared error (punishes big errors). |
| **Skill vs naive** | % reduction in error compared with the naive forecast. |
| **Diebold–Mariano test** | Tests whether one forecast's errors are significantly smaller than another's. |
| **Shrinkage** | Pulling forecasts toward a safe default (here "no change") to reduce risky errors. |
| **Conformal prediction** | Builds ranges from the model's own recent errors; no distribution assumptions. |
| **Coverage** | % of real values that fell inside the promised range. |
| **Classification** | Predicting a yes/no outcome (jump or no jump). |
| **Class imbalance** | One outcome is rare (jumps ≈ 7 %), so accuracy is misleading. |
| **ROC-AUC** | Probability the model ranks a real jump above a non-jump (0.5 = coin toss). |
| **Precision / Recall** | Share of warnings that were right / share of real jumps that were warned. |
| **Threshold** | Risk score above which a warning is issued. |
| **SHAP** | Fair share of each input in a single prediction (from game theory). |
| **Test-set snooping** | Tuning a model by repeatedly looking at test results — makes results look better than they are. |

---

*All numbers in this story come from our notebooks; full details, tables and figure file names are in `report/findings_log.md`.*
