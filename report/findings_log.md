# Findings Log — *Beyond the Price Tag*

Running record of results, decisions and limitations, kept for writing the final report and slides.
Each entry notes where the evidence comes from (notebook · cell · figure).

---

## 1. Data source & provenance

- **Source:** WFP Food Prices for Pakistan, UN OCHA HDX — https://data.humdata.org/dataset/wfp-food-prices-for-pakistan
- **Files:** `wfp_food_prices_pak.csv` (prices), `wfp_markets_pak.csv` (market reference). Downloaded **17 Oct 2026**; SHA-256 fingerprints stored in `provenance.csv`.
- **HDX listing:** time period 15 Jan 2004 – 15 Aug 2026, expected update frequency monthly. Listed sources include FAO FPMA and the **Pakistan Bureau of Statistics** — i.e. WFP republishes official PBS-collected prices.
- **Platform:** Kaggle notebooks, CPU only (no GPU needed).

## 2. Data audit (Notebook 01)

| Check | Result |
|---|---|
| Raw rows | 13,823 |
| Period | Jan 2004 – Aug 2026 (monthly, all dated the 15th) |
| Price type / flag / currency | 100 % Retail, 100 % `actual` (observed), 100 % PKR |
| HXL tag row | none in this download |
| Duplicates, zero/negative, missing prices | 0 / 0 / 0 |
| Units | one unit per item (KG, L, Dozen, Day) |
| Cities with prices | **5** — Karachi, Lahore, Multan, Peshawar, Quetta |
| Markets in reference file | 234 (the other 229 have no price rows in this file) |
| Items | 18 = 15 foods + diesel, petrol, unskilled daily wage |

**Selection rules (pre-declared):** analysis window Jan 2014 – Aug 2026 (152 months); keep a series if ≥ 96 observed months and ≤ 20 % missing. Gaps are **never filled**.

**Result:** 62 food series kept (13 items × 5 cities, minus rejected), **96.9 % of panel cells observed**. Panel = 9,424 rows (62 × 152). Drivers table = 760 rows (5 cities × 152 months).

**Rejected:** Peshawar wheat flour, Quetta wheat flour, Lahore coarse rice (≈ 50–64 % missing, gaps scattered across every year → cannot be fixed honestly); Salt and Lentils (gram) (too short).

**Food items kept (13):** Beans (mash), Eggs, Ghee (artificial), Lentils (masur), Lentils (moong), Milk, Oil (cooking), Poultry, Rice (basmati, broken), Rice (coarse), Sugar, Wheat, Wheat flour.

Figures: `fig01_coverage_heatmap.png`, `fig02_wheat_flour_history.png`.

## 3. Deviations from the proposal (and why)

| Proposal said | What we do | Reason |
|---|---|---|
| 8–12 markets | 5 cities | only 5 cities carry prices in the WFP file |
| K-means on markets | K-means on **city × food series** (62) | clustering 5 points is meaningless |
| Forecast price level | Forecast **% change (log-return)**, convert back to PKR | prices reach levels never seen in training (e.g. atta doubled 2022→23); tree models cannot extrapolate beyond training range |
| — | Use diesel, petrol, wage from the same file as features / affordability measure | available at no extra cost |
| — (planned) | Optional external drivers: USD/PKR (SBP), World Bank Pink Sheet global prices | imported items (oil, ghee) track world prices + rupee |

## 4. Sharp-rise feasibility — Gate 3 (Notebook 01 · Cell 9)

Food month-on-month changes, 2014+ (9,420 consecutive-month changes, incl. salt/gram before selection):

| Threshold | Rises | Share |
|---|---|---|
| > 5 % | 1,423 | 15.1 % |
| > 10 % | **649** | 6.9 % |
| > 15 % | 302 | 3.2 % |

→ Enough real events to evaluate warning recall/precision. **Gate 3 feasible.**

Volatility (std of monthly % change) and > 10 % rises by item:

| Item | Volatility % | Rises > 10 % |
|---|---|---|
| Poultry | 14.9 | 210 |
| Eggs | 11.0 | 143 |
| Wheat flour | 6.7 | 37 (3 cities only) |
| Wheat | 6.4 | 48 |
| Lentils (moong) | 5.3 | 37 |
| Lentils (masur) | 4.9 | 32 |
| Beans (mash) | 4.8 | 27 |
| Sugar | 4.8 | 26 |
| Rice (coarse) | 4.1 | 19 |
| Rice (basmati) | 3.5 | 18 |
| Ghee | 3.1 | 20 |
| Oil (cooking) | 3.1 | 18 |
| Milk | 2.2 | 8 |

**Takeaway:** perishable protein (poultry, eggs) is the most unstable — poultry alone ≈ ⅓ of all sharp jumps; staples (wheat/atta) next; processed/imported items (oil, ghee) and milk most stable.

## 5. Exploratory findings (Notebook 02)

### Fig 3 — price small multiples (`fig03_prices_small_multiples.png`)
1. **Cities move together** — shocks are national, not local. Supports one pooled model across series; city differences are small relative to item differences.
2. **Cooking oil & ghee:** smooth, near-identical across all cities; steep rise 2020–2022. Consistent with import-driven pricing (global palm oil + rupee) → motivates exchange-rate / world-price features.
3. **Poultry & eggs:** constant up-and-down spikes that revert → mean-reverting behaviour the model may learn.
4. **Wheat & wheat flour:** boom-and-bust — huge spike 2023, crash 2024, renewed rise 2025–26 (wheat 2026 near its 2023 peak) → current relevance.
5. **Basmati rice:** step jump in 2023 that **stays** high — a permanent level shift (illustrates why we model % change).
6. **Karachi atta** priced higher than other cities and rose earlier (2019–21).
7. Grey band 2022-06 → 2023-12 marks the 2022 floods and 2023 atta/inflation crisis.

### Fig 4 — prices vs wages (`fig04_prices_vs_wage.png`, `tables/price_vs_wage_increase.csv`)
Increase from 2015 average to last-12-months average (Sep 2025 – Aug 2026), nominal PKR, mean across cities:

| Item | 2015 avg | Last 12 m avg | Increase |
|---|---|---|---|
| Petrol (L) | 75.4 | 307.4 | **+308 %** |
| Diesel (L) | 84.2 | 323.3 | +284 % |
| Rice (coarse) | 44.2 | 152.1 | +244 % |
| Ghee (artificial) | 185.1 | 611.2 | +230 % |
| Rice (basmati) | 72.8 | 239.9 | +230 % |
| Wheat | 34.4 | 110.2 | +220 % |
| Oil (cooking) | 189.3 | 598.9 | +216 % |
| Eggs | 94.2 | 286.0 | +204 % |
| Wheat flour | 39.0 | 108.1 | +177 % |
| Sugar | 59.8 | 164.1 | +175 % |
| Milk | 80.8 | 216.3 | +168 % |
| **Daily unskilled wage** | 544.5 | 1,368.3 | **+151 %** |
| Poultry | 151.7 | 377.3 | +149 % |
| Lentils (moong) | 162.8 | 391.8 | +141 % |
| Beans (mash) | 206.7 | 460.1 | +123 % |
| Lentils (masur) | 142.1 | 281.4 | +98 % |

**Headline:** 9 of 13 foods (and both fuels) rose faster than the unskilled daily wage → staples (rice, wheat, atta, cooking oil, ghee, sugar, milk) became *less affordable* for daily-wage workers. Fuel rose fastest of all (≈ 4×). Only poultry, pulses and beans kept pace with or lagged wages.

### Fig 5 — atta affordability (`fig05_atta_affordability.png`)
kg of wheat flour bought by one day of unskilled labour wage (Karachi, Lahore, Multan — the 3 cities with kept atta series):
- **Best: 22.8 kg (Lahore, Mar 2020). Worst: 6.3 kg (Multan, Apr 2023)** — at the 2023 crisis low a day's wage bought roughly **one-third** of what it bought in good years.
- 2018–2021: ~15–22 kg. Collapse in 2023 to ~6–10 kg in all three cities; recovery in 2024–25 after the wheat price crash.
- **Aug 2026: falling again** — Karachi ≈ 10 kg, Multan ≈ 8.7 kg, close to 2023 crisis levels (Lahore ≈ 15.5 kg). Current-relevance point for the presentation.
- Multan consistently lowest affordability; Lahore highest.
- Lahore line shows long flat steps (both wage and atta price flat) — consistent with **officially notified/administered atta prices in Punjab**; see stale-price flag in §6.

### Fig 6 — volatility heatmap (`fig06_volatility_heatmap.png`, `tables/volatility_food_city.csv`)
Volatility = std. dev. of monthly % change, 2014–2026.
- By food: Poultry 14.9, Eggs 11.0, Wheat flour 6.6, Wheat 6.3, Lentils moong 5.3, Lentils masur 4.9, Sugar 4.8, Beans 4.8, Rice coarse 3.9, Rice basmati 3.4, Oil 3.1, Ghee 3.1, Milk 2.1.
- By city: Multan 6.0, Lahore 5.8, Peshawar 5.7, Karachi 5.5, Quetta 5.5.
- **Answer to RQ1:** *what* you buy matters far more than *where* you live — volatility differs ~7× across foods (14.9 vs 2.1) but only ~1.1× across cities (5.5–6.0). Multan is the most volatile city (highest wheat volatility, 8.3); Quetta and Karachi least.
- Notable cells: Multan wheat 8.3 (highest wheat); milk more volatile in Karachi & Quetta (2.9) than Punjab cities (1.4–1.8); oil & ghee identical across cities (≈ 3.1) → nationally/import-determined prices.
- Low basmati volatility in Karachi/Multan (2.3) may partly reflect flat (stale) price stretches.

### Fig 7 — seasonality (`fig07_seasonality.png`, `tables/seasonality.csv`)
Average monthly % change by calendar month — patterns match known agricultural cycles (a credibility check on the data):
- **Wheat:** falls Apr–May (−4.6, −3.5) = **harvest season**; rises Sep–Jan (+2 to +5) = lean season before the next harvest.
- **Sugar:** falls Oct–Dec (−1.9 to −3.6) = **cane-crushing season** starts; rises Jul–Aug (+3).
- **Eggs:** strong winter cycle — falls Feb–Apr (−9.6, −8.2), rises Jul–Nov (+6 to +9.6).
- **Poultry:** rises Jan–May (up to +7.5 in Mar), falls Jun & Aug (−6.9, −5.1).
- Oil, ghee, milk, rice: little seasonality (|change| mostly < 2 %).
- → Month-of-year is a justified forecasting feature, especially for eggs, poultry, wheat and sugar.

### Fig 8 — sharp rises by year (`fig08_sharp_rises_by_year.png`, `tables/sharp_rises_by_year.csv`)
Share of city-food months with a > 10 % one-month rise:

| Year | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sharp rises | 11 | 37 | 31 | 27 | 36 | 45 | 88 | 48 | 109 | 104 | 34 | 46 | 24 |
| % of months | 2.4 | 5.6 | 4.2 | 3.6 | 4.8 | 6.0 | 11.8 | 6.5 | **14.7** | **14.0** | 4.6 | 6.2 | 4.8 |

*2026 = Jan–Aug.
- Crisis years (2020 COVID-19; 2022 floods + fuel hike; 2023 atta crisis / inflation peak) have **2–3× the normal frequency** of sharp rises (normal ≈ 4–6 %).
- Implication: model evaluation must include crisis periods (rolling-origin backtests covering 2020–2026); a model trained only on calm years will under-predict shocks (regime shift).

### Diesel → food lead correlation (`tables/diesel_lead_correlation.csv`)
Correlation of national-average monthly food % change with diesel % change k months earlier:

| Lag k | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Correlation | **0.275** | 0.088 | 0.077 | 0.160 |

- Diesel and food move mostly **in the same month** (0.275); diesel is only a **weak early signal** (lags 1–2 ≈ 0.08). With ≈ 150 months, |r| ≈ 0.16 is roughly the 5 % significance boundary → lag 3 borderline, lags 1–2 not significant.
- Honest conclusion: fuel is not a strong leading indicator on its own; lagged diesel will still be offered to the models and SHAP will show whether it helps. Correlation ≠ causation.

## 5b. Price-behaviour profiles — PCA + K-means (Notebook 03, RQ2)

**Units:** 62 city × food series. **Features (9 "traits", full period 2014–2026, descriptive use only):** volatility, avg monthly change, sharp-rise freq (> 10 %), sharp-fall freq (< −10 %), skewness, momentum (lag-1 autocorrelation of monthly change), seasonal amplitude (max − min calendar-month mean change), stickiness (% months with zero change), crisis avg change (mean monthly change Jun 2022 – Dec 2023). Standardised before PCA.
*Leakage note:* profiles use the full period because they are descriptive; if cluster labels are ever used as a forecasting feature they must be refit on training data only.

### Feature correlations (Cell 3)
- Volatility, avg monthly change, sharp-rise freq, sharp-fall freq and seasonal amplitude are almost the same thing (r = 0.78–0.98) → one dominant **"instability"** dimension.
- Stickiness is negatively related to volatility (−0.66) but **positively to skewness (+0.68)** → prices that rarely change move in **upward jumps** when they do change ("staircase" pricing, consistent with administered/notified prices).
- **Crisis behaviour is nearly unrelated to normal-time behaviour** (|r| ≤ 0.27 with every other trait).

### PCA (Cell 4, `fig09_pca_scree_loadings.png`)
| PC | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Explained % | 66.3 | 13.6 | 9.2 | 4.4 | 3.1 | 1.7 | 1.2 | 0.3 | 0.1 |
| Cumulative % | 66.3 | 79.9 | 89.1 | 93.6 | 96.7 | 98.3 | 99.5 | 99.9 | 100 |

3 components kept (89 %). Interpretation of loadings:
- **PC1 (66 %) = general instability:** + volatility (0.40), sharp falls (0.40), sharp rises (0.39), seasonal amplitude (0.38), avg change (0.36); − momentum (−0.32), stickiness (−0.29), skewness (−0.26).
- **PC2 (14 %) = crisis exposure:** + crisis avg change (0.77); − skewness (−0.37), stickiness (−0.34).
- **PC3 (9 %) = staircase pricing:** + skewness (0.60), crisis change (0.51), stickiness (0.42).

### Choosing k (Cell 5, `fig10_choose_k.png`)
| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Silhouette | **0.638** | 0.448 | 0.475 | 0.493 | 0.474 | 0.465 | 0.449 |
| Inertia | 187.7 | 115.3 | 85.9 | 57.8 | 44.8 | 38.3 | 33.5 |

Silhouette best at k = 2; secondary peak at k = 5; elbow bends around k = 5.

### Final clustering, k = 2 (Cell 6)
- Sizes: Cluster 1 = 10 series, Cluster 2 = 52 series.
- **Silhouette 0.638** (strong structure); **bootstrap stability mean ARI = 1.00** (worst 5 % = 1.00, 200 × 80 % subsamples); **agreement with Ward hierarchical clustering ARI = 0.92**. → Very strong, stable, method-independent separation.

### Cluster profiles (Cell 8, `fig12_cluster_profiles.png`, `fig13_cluster_membership.png`)
| | n | Volatility | Avg change | Sharp rise % | Sharp fall % | Skew | Momentum | Seasonal amp. | Stickiness % | Crisis avg change |
|---|---|---|---|---|---|---|---|---|---|---|
| **1 · Volatile perishables** (eggs, poultry) | 10 | 12.95 | 1.35 | 24.1 | 18.3 | 0.15 | 0.02 | 17.3 | 0.8 | 3.01 |
| **2 · Sticky, trending staples** (all other foods) | 52 | 4.32 | 0.80 | 3.8 | 1.1 | 1.52 | 0.29 | 4.9 | 30.0 | 2.87 |

- **Cluster 1 = eggs + poultry in all 5 cities.** A > 10 % jump in ~1 of every 4 months and a > 10 % drop in ~1 of 5; strong seasonal cycle; prices almost never stay unchanged; zero momentum → **boom-and-bust, mean-reverting**.
- **Cluster 2 = all grains, pulses, sugar, oil, ghee, milk.** Price unchanged in ~30 % of months, changes are mostly upward jumps (skew 1.5), positive momentum (0.29) → **sticky, trending, ratchet-up** behaviour.
- **Every food falls in the same cluster in all 5 cities** → confirms RQ1: behaviour is determined by *what* the food is, not *where* it is sold.
- **Key insight:** in the 2022–23 crisis the "stable" staples rose almost as fast as the volatile perishables (2.87 vs 3.01 % per month) → **normal-time stability did not protect consumers in the crisis.** Crisis exposure is a separate dimension (PC2), not explained by normal volatility.
- **Forecasting implication:** cluster 1 needs mean-reversion (last month's jump tends to reverse); cluster 2 has momentum and stickiness (last change, months since last change are informative).
- Honest caveat: the k = 2 split is strong but partly "obvious" (eggs/poultry are outliers on PC1) → second-level analysis within Cluster 2 below.

### Level 2 — sub-structure among the 52 staples (Cells 10–12, `fig14_group_profiles.png`, `fig15_group_membership.png`)
Re-standardised and re-PCA'd without eggs/poultry: 4 components explain 85 %. Staples PC1 = instability (volatility 0.44, sharp falls 0.42, seasonal amp. 0.42, sharp rises 0.37; stickiness −0.34); PC2 = trend & crisis (avg change 0.51, skewness 0.49, crisis 0.47, momentum 0.43); PC3 = momentum (0.73).

| k | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| Silhouette | **0.362** | 0.338 | 0.351 | 0.347 | 0.350 |

k = 2 chosen: sizes 27 / 25; **silhouette 0.362** (moderate), **bootstrap ARI 0.90** (worst 5 % = 0.56), **Ward agreement ARI 0.65**. → Moderate, reasonably stable structure — weaker than level 1; interpret with care.

**Final three price-behaviour groups:**

| Group | n | Members | Volatility | Sharp rise % | Sharp fall % | Skew | Seasonal amp. | Stickiness % | Crisis avg change %/month |
|---|---|---|---|---|---|---|---|---|---|
| **1 · Volatile perishables** | 10 | Eggs, poultry (all cities) | 12.95 | 24.1 | 18.3 | 0.15 | 17.3 | 0.8 | 3.01 |
| **2 · Crisis-sensitive grains & pulses** | 27 | Wheat, wheat flour, sugar, lentils (masur, moong), beans (mash) — except Lahore pulses; + coarse rice Peshawar, basmati Quetta | 5.39 | 5.3 | 1.9 | 0.96 | 6.5 | 15.1 | **3.53** |
| **3 · Sticky, slow-moving staples** | 25 | Cooking oil, ghee, milk, rice (most cities); + Lahore pulses (masur, moong, mash) | 3.16 | 2.2 | 0.3 | 2.13 | 3.1 | **46.1** | 2.17 |

**Interpretation:**
- **Group 2 rose fastest in the 2022–23 crisis — 3.53 %/month, faster even than eggs & poultry (3.01).** The everyday staples (atta, wheat, sugar, pulses) — not the famously volatile items — were hit hardest when it mattered most. Connects to atta affordability collapse (Fig 5).
- **Group 3 prices are unchanged in ~46 % of months**; when they move it is a jump upward (skew 2.1), and they rose least in the crisis (2.17 %/month). Consistent with import-linked smooth trends (oil, ghee) and administered/notified prices (milk).
- **City almost never matters** — 59 of 62 series follow their food's group. Exceptions: **Lahore pulses** (all three in sticky group 3 — Lahore masur also had an 18-month flat run → possibly price-control effects in Punjab's capital), Peshawar coarse rice, Quetta basmati.
- **RQ2 answer:** Yes — markets' price behaviour forms distinct profiles, but profiles are defined by *food type*, not city. Level 1 (perishables vs staples) is very strong and stable; level 2 (crisis-sensitive vs sticky staples) is moderate (silhouette 0.36) but economically coherent.
- Group labels are used later **only to slice forecast evaluation** (not as model features) → no leakage.

## 5c. Forecasting — next-month price (Notebook 04, RQ3)

### Design
- **Target:** next-month log % change, `100·(ln p(t+1) − ln p(t))`; converted back to PKR as `p(t)·exp(ŷ/100)`.
- **Features (36, all known at end of month t):** last 3 monthly changes (r0, r1, r2); 3/6/12-month trend; 6-month volatility; deviation from 12-month mean; months since last price change; target-month sin/cos; seasonal history (mean change into target calendar month in *previous years only*); same-food national change (all cities) now and 3-month; all-food national change; diesel & petrol change (national); 13 food + 5 city indicators. Missing feature values filled with 0 (fixed rule, nothing fitted).
- **Rows:** 8,967 (need observed price at t−1, t, t+1).
- **Split:** train 2014–2019 (4,010 rows) → **tune on 2020–21** (1,488 rows) → **untouched test Jan 2022 – Aug 2026** (56 months, 3,469 forecasts), **walk-forward / rolling-origin, expanding window, refit every month**, training only on targets realised before the forecast month. Runtime 5.8 min on Kaggle CPU.
- **Models:** naive (no change), seasonal naive (same month's change last year), Elastic Net (ElasticNetCV, TimeSeriesSplit), Random Forest (300 trees), XGBoost (400 trees).

### Tuning (validation 2020–21, MAE in % pts)
- RF grid (min_samples_leaf × max_features): 4.566, 4.618, 4.558, **4.543 (20, 0.66)** ← chosen.
- XGB grid (max_depth × learning_rate): 4.698, 4.870, **4.681 (5, 0.03)** ← chosen, 4.762.
- Validation scorecard: naive 4.645; seasonal naive 6.250 (−34.6 %); Elastic Net 4.601 (+0.9 %); **RF 4.543 (+2.2 %)**; XGB 4.681 (−0.8 %). Direction accuracy: EN 61.1 %, RF 67.0 %, XGB 63.8 %.

### Test scorecard (Jan 2022 – Aug 2026, 3,469 forecasts) — `tables/test_scorecard.csv`
| Model | MAE (PKR) | RMSE (PKR) | MAE (% pts) | RMSE (% pts) | Direction acc. % | Skill vs naive % |
|---|---|---|---|---|---|---|
| Naive | 11.58 | 20.64 | 4.198 | 6.893 | — | 0.0 |
| Seasonal naive | 17.24 | 28.47 | 6.123 | 9.299 | 48.2 | −45.8 |
| Elastic Net | 11.91 | 20.42 | 4.267 | 6.718 | 56.8 | −1.6 |
| **Random Forest** | **11.22** | **19.47** | **4.081** | **6.462** | **66.6** | **+2.8** |
| XGBoost | 11.66 | 20.02 | 4.255 | 6.671 | 64.4 | −1.3 |

Direction baseline ("always predict a rise"): **57.9 %**.

**Diebold–Mariano tests vs naive** (monthly-averaged absolute-error differential, 56 months): seasonal naive worse (t = −9.52, p < 0.001); Elastic Net t = −1.36, p = 0.18; **Random Forest t = +1.37, p = 0.18**; XGBoost t = −0.60, p = 0.55. → **No model beats naive significantly on error size.**

### Where models win and lose (MAE, % pts) — `tables/mae_by_period.csv`, `mae_by_group.csv`, `mae_by_food.csv`
| Slice | Naive | Seas. naive | EN | RF | XGB |
|---|---|---|---|---|---|
| Calm (2022 H1, 2024–26) | 3.697 | 5.667 | 3.842 | **3.626** | 3.793 |
| Crisis (Jun 2022 – Dec 2023) | 5.173 | 7.010 | 5.093 | **4.968** | 5.153 |
| Volatile perishables | 9.503 | 12.009 | 9.137 | **8.753** | 9.065 |
| Crisis-sensitive grains & pulses | 4.171 | 6.468 | 4.253 | **4.164** | 4.320 |
| Sticky staples | **2.106** | 3.396 | 2.334 | 2.124 | 2.260 |

Skill vs naive by food (Fig 16, `fig16_skill_by_food.png`): RF best on beans (+10 %), eggs (+9 %), cooking oil (+8 %), poultry (+7 %); worst on **milk (EN −15 %, RF −18 %, XGB −24 %)**, lentils, wheat flour (XGB −14 %). Seasonal naive worse than naive for every food (−25 % to −80 %).

### Interpretation (RQ3)
1. **Gate 2 outcome:** ML does **not** significantly beat the naive "no change" forecast on error size. Best model (RF) improves MAE by only 2.8 % (p = 0.18). Consistent with the proposal's pre-stated position that this is a valid, informative result.
2. **But ML does predict direction:** RF gets the direction of next month's move right **66.6 %** of the time vs **57.9 %** for "always predict a rise" (and 50 % for seasonal naive) → real directional information exists in the history even when magnitudes are hard.
3. **Where ML helps:** volatile perishables (RF −7.9 % error vs naive) and the crisis period (RF −4.0 %) — i.e. where prices actually move. Mean-reverting boom-bust behaviour of eggs/poultry is learnable.
4. **Where ML hurts:** sticky/administered items (milk, sticky staples): the best guess is "no change", which naive gives exactly; MSE-trained models predict small average drifts and lose. Links directly to the stickiness finding (§5b).
5. **Seasonal naive fails badly** — seasonal patterns (Fig 7) are averages; a single previous year is too noisy to copy.
6. **Fig 17 (`fig17_example_forecast.png`, Lahore atta):** all models essentially track last month's price and **lag turning points by one month** — the Mar 2023 surge and the Apr 2024 crash were not anticipated. Sharp moves are largely unpredictable from price history alone → motivates RQ4 (intervals, sharp-rise test).

### Improvement: aligning the training loss with the metric (Notebook 04 · Cell 9)
**Rationale:** we evaluate with MAE (optimal forecast = conditional *median*), but models were trained on squared error (optimal = conditional *mean*). For sticky series the median next change is 0 while the mean is a small positive drift (~0.8 %), so MSE-trained models systematically lose to "no change". Two principled fixes: (1) XGBoost with absolute-error loss (`reg:absoluteerror`); (2) **shrinkage toward the naive forecast** — final forecast = w × model, w chosen on 2020–21 validation only (forecast combination with the no-change forecast).
*Transparency:* designed after the first test results; all settings selected on validation only; original results kept.

Validation MAE (% pts) by shrinkage weight w:

| w | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RF | 4.645 | 4.609 | 4.579 | 4.557 | 4.540 | 4.528 | 4.520 | **4.518** | 4.521 | 4.529 | 4.543 |
| XGB-L1 | 4.645 | 4.613 | 4.590 | 4.576 | 4.570 | **4.569** | 4.575 | 4.590 | 4.613 | 4.642 | 4.682 |

Chosen: RF w = 0.7, XGB-L1 w = 0.5.

Test (Jan 2022 – Aug 2026):

| Model | MAE (PKR) | RMSE (PKR) | MAE (% pts) | Direction % | Skill vs naive % | DM t | DM p | Direction p vs always-up |
|---|---|---|---|---|---|---|---|---|
| Naive | 11.58 | 20.64 | 4.198 | — | 0.0 | | | |
| Random Forest | 11.22 | 19.47 | 4.081 | 66.6 | +2.8 | 1.37 | 0.175 | < 0.001 |
| XGB-L1 | 10.99 | 19.42 | 4.015 | 68.0 | +4.4 | 2.41 | 0.019 | < 0.001 |
| **RF shrunk (w 0.7) — FINAL** | **11.03** | **19.43** | **4.024** | **66.6** | **+4.2** | **2.87** | **0.006** | **< 0.001** |
| XGB-L1 shrunk (w 0.5) | 10.98 | 19.58 | 4.005 | 68.0 | +4.6 | 4.94 | < 0.001 | < 0.001 |

(EN, XGB-MSE and seasonal naive as before: −1.6 %, −1.3 %, −45.8 %.)

**Final model choice by a pre-set rule:** among all candidates, the lowest *validation* MAE is RF shrunk (4.518) → **RF shrunk is the final model.** Test result: **+4.2 % lower error than naive, statistically significant (DM p = 0.006); direction correct 66.6 % vs 57.9 % baseline (binomial p < 0.001).** XGB-L1 shrunk is slightly better on test (+4.6 %, p < 0.001) but was not the validation winner, so it is reported as a robustness check, not cherry-picked.

MAE (% pts) by group:

| Group | Naive | RF | XGB-L1 | RF shrunk | XGB-L1 shrunk |
|---|---|---|---|---|---|
| Volatile perishables | 9.503 | **8.753** | 8.765 | 8.770 | 8.845 |
| Crisis-sensitive grains & pulses | 4.171 | 4.164 | 4.080 | 4.097 | **4.059** |
| Sticky staples | 2.106 | 2.124 | 2.045 | 2.047 | **2.011** |

→ After loss alignment and shrinkage, **ML beats naive in all three behaviour groups**, including sticky staples where plain MSE models lost (RF shrunk −7.7 % / −1.8 % / −2.8 % error vs naive in groups 1/2/3).

**Updated RQ3 answer:** Yes, ML improves next-month forecasts beyond the naive benchmark, modestly but significantly (~4 % lower MAE, DM p = 0.006), and predicts direction substantially better than chance-level baselines (67 % vs 58 %). The improvement depends on matching the training loss to the evaluation metric and shrinking toward the no-change forecast — plain MSE-trained XGBoost/Elastic Net did not beat naive. Average one-month error ≈ 4 % of price (≈ PKR 11).

## 5d. Trust — prediction intervals (Notebook 05 · Cells 2–3, RQ4)

**Method:** split conformal prediction, walk-forward. For each test month, the interval half-width is the finite-sample-corrected (1−α) quantile of the final model's (RF shrunk) absolute out-of-sample errors over the **previous 24 months**, computed **separately for each behaviour group** (calibration pool = 2020–21 validation errors + earlier test errors; nothing from the future). Interval in % change, converted to PKR.

| Slice | n | Coverage 80 % | Avg width (% pts) | Coverage 90 % | Avg width (% pts) |
|---|---|---|---|---|---|
| **Overall** | 3,469 | **82.6** | 14.0 | **91.0** | 20.2 |
| Volatile perishables | 560 | 82.7 | 30.5 | 90.5 | 40.0 |
| Crisis-sensitive grains & pulses | 1,509 | 81.2 | 14.1 | 90.4 | 20.7 |
| Sticky staples | 1,400 | 84.1 | 7.4 | 91.9 | 11.6 |
| Calm (2022 H1, 2024–26) | 2,291 | 85.0 | 13.3 | 92.4 | 19.4 |
| Crisis (Jun 2022 – Dec 2023) | 1,178 | 77.9 | 15.5 | 88.4 | 21.7 |

- **Intervals are honest:** achieved coverage 82.6 % / 91.0 % vs nominal 80 % / 90 %, and calibrated within every group.
- **Width reflects real risk:** an 80 % range is roughly ±15 % for eggs/poultry, ±7 % for grains & pulses, ±3.7 % for sticky staples.
- **Crisis stress:** coverage dips to 77.9 % (80 % nominal) in the crisis. Fig 19 (`fig19_coverage_over_time.png`): 3-month coverage fell to **~58 % in mid-2022** (floods + fuel shock) and **~65 % in early 2023** (atta crisis), then recovered above 80 % as the rolling 24-month calibration absorbed the new volatility. → Uncertainty estimates lag sudden regime shifts by a few months; adaptive calibration self-corrects.
- Fig 18 (`fig18_fan_chart.png`, Lahore atta): range widens automatically after the 2023 shock (±~10 Rs) and narrows again in stable 2025.
- Practical example for slides: Lahore atta, Aug 2026 forecast ≈ Rs 112, 80 % range roughly Rs 105–119 (read off Fig 18 — take exact values from `test_predictions_with_intervals.csv` before quoting).

## 5e. Early-warning system — will the price jump > 10 % next month? (Notebook 05 · Cells 4–9, RQ4)

**Event:** next-month simple % change > 10 % (computed automatically from observed prices). 636 events overall (7.1 %); **test 2022–26: 316 of 3,469 (9.1 %)**.
**Models:** logistic regression (balanced, C = 0.1), Random Forest classifier (balanced_subsample, min leaf 20), XGBoost classifier (scale_pos_weight); same 36 features + series' past jump frequency. **Baselines:** persistence ("it just jumped > 10 %, so warn"); history rate (series' past jump frequency). Walk-forward monthly refit, same as forecasting (4.8 min). Warning threshold = F1-optimal on 2020–21 validation (trained ≤ 2019).

Validation (2020–21): ROC-AUC logistic 0.716, RF 0.740, XGB 0.710, history baseline 0.685. Thresholds: logistic 0.795, RF 0.473, XGB 0.191, history 0.197.

**Test scorecard (2022 – Aug 2026)** — `tables/warning_scorecard.csv`:

| Model | ROC-AUC | PR-AUC | Recall % | Precision % | False alarm % | Warnings / 100 |
|---|---|---|---|---|---|---|
| Persistence (baseline) | — | — | 20.9 | 20.6 | 8.1 | 9.2 |
| History rate (baseline) | 0.658 | 0.179 | 34.5 | 24.5 | 10.7 | 12.8 |
| Logistic | 0.739 | 0.232 | 25.3 | 24.0 | 8.0 | 9.6 |
| **Random Forest** | **0.780** | **0.254** | **40.8** | 23.0 | 13.7 | 16.1 |
| XGBoost | 0.712 | 0.216 | 64.9 | 16.6 | 32.6 | 35.6 |

Random-guess PR-AUC = base rate 9.1 %.

- **RF warning system: ROC-AUC 0.78** (vs 0.66 history baseline, 0.5 random); PR-AUC 0.254 = **2.8× random**. At the validation-chosen threshold it **catches 41 % of > 10 % jumps one month ahead — about twice as many as the persistence rule (21 %)** at similar precision (23 % vs 21 %), with ~16 warnings per 100 forecasts.
- XGBoost's validation threshold transferred poorly (35.6 warnings per 100) — threshold choice matters as much as the model.

RF by group and period:

| Slice | Events | ROC-AUC | Recall % | Precision % | False alarm % | Warnings / 100 |
|---|---|---|---|---|---|---|
| Volatile perishables | 135 | 0.64 | 71.1 | 27.5 | 59.5 | 62.3 |
| Crisis-sensitive grains & pulses | 128 | 0.70 | 20.3 | 16.7 | 9.4 | 10.3 |
| Sticky staples | 53 | 0.79 | 13.2 | 12.7 | 3.6 | 3.9 |
| Calm | 138 | **0.84** | **58.7** | 23.0 | 12.6 | 15.4 |
| Crisis (Jun 2022 – Dec 2023) | 178 | 0.65 | 27.0 | 23.2 | 15.9 | 17.6 |

- **Warnings work far better in normal times (AUC 0.84, 59 % of jumps caught) than in the crisis (AUC 0.65, 27 %).** Crisis jumps are driven by outside shocks (floods, fuel-price decisions, wheat policy) that are not visible in past prices → honest limit of a price-only system; motivates external drivers.
- **Perishables: over-warning** — a single global threshold flags eggs/poultry in 62 of 100 months (Fig 21, `fig21_warning_timeline.png`, Poultry Karachi: warnings almost every month in 2024–26). Base rates differ strongly between groups → group-specific thresholds (chosen on validation) were tried as a fix (below).
- **Group-specific thresholds — tried, rejected (negative result).** F1-optimal thresholds per group on 2020–21 validation: perishables 0.473, grains & pulses 0.201, sticky staples 0.148. On test: recall rose to 81.7 % but precision fell to 14.0 %, false alarms to 50.1 % and warnings to 53 per 100 forecasts (vs 40.8 / 23.0 / 13.7 / 16.1 with one threshold). By group under group thresholds (recall / precision / false alarm / warnings per 100): perishables 71.1 / 27.5 / 59.5 / 62.3 (unchanged — same threshold); grains & pulses 89.8 / 12.8 / 56.7 / 59.5; sticky staples 88.7 / 8.0 / 40.3 / 42.1 (precision at or below base rate → no real skill). Thresholds tuned in the COVID-era validation years (frequent jumps) did not transfer to 2022–26. **Final rule = one threshold for all groups (0.473), as originally pre-declared.** No further threshold tuning on test results, to avoid test-set snooping.
- For perishables, precision (27.5 %) is only slightly above their own high base rate (~24 %) and AUC is 0.64 → the useful message for eggs/poultry is "permanently high jump risk", not month-specific warnings. The warning system adds most value for grains, pulses and staples, and in calm periods.
- Fig 20 (`fig20_warning_roc_pr.png`): RF curve dominates; all models above the history baseline across most of the ROC range.

## 5f. Explanations — SHAP (Notebook 06 · Cells 2–6)

Final models refit on **all** 8,967 rows (RF regressor, best settings; RF classifier as in NB05). SHAP (TreeExplainer) on a random sample of 1,000 test-period rows. Indicator columns summed into "food type" / "city" (sum of mean |SHAP| — an upper-bound approximation).

**Price-forecast model — mean |SHAP| (% pts), `fig22_shap_importance_forecast.png`:**
same food: national change 1.189 · usual change in this calendar month 0.518 · food type 0.321 · all foods: national change 0.318 · same food: national 3-month trend 0.247 · change this month 0.232 · change last month 0.219 · gap from 12-month average 0.208 · petrol change 0.166 · diesel change 0.151 · … · **city ≈ 0** · months since price last changed ≈ 0.

Interpretation (`fig23_shap_beeswarm.png`, `fig24_shap_dependence.png`):
1. **National movement of the same food is by far the strongest predictor** (≈ 2.3× the next feature) — when a food's price moves across the country this month, each city's price tends to follow next month (spill-over / catch-up). Local prices adjust to national shocks with a lag.
2. **Seasonality matters:** "usual change in this calendar month" is #2; low (negative) seasonal history pushes forecasts down strongly (up to −8 % pts) — known seasonal falls (wheat harvest Apr–May, eggs Feb–Apr) are captured.
3. **Mean reversion:** "gap from 12-month average" has a clear negative relationship — prices ~30–40 % above their 12-month average are pushed down (≈ −1 to −1.8 % pts), prices 15–25 % below are pushed up (up to +3 % pts, strongest for perishables). "Change last month" high → pushed down (reversal).
4. **Short-run momentum:** small positive changes this month (0–3 %) push next month up; very large moves do not continue (bounce-back for perishables after big drops).
5. **Fuel has a modest, real role:** petrol and diesel rank 9–10; a high diesel 3-month change pushes forecasts up (pass-through of transport costs).
6. **City contributes ≈ nothing** — third independent confirmation (after Fig 6 and clustering) that *what* the food is matters, not *where*.
7. Poultry indicator has visible effects in both directions (perishable-specific dynamics).
*Caveat:* SHAP explains the model, not causality.

**Early-warning model — mean |SHAP|, `fig25_shap_importance_warning.png`:** past jump frequency 0.082 · recent volatility (6 m) 0.073 · same food: national change 0.062 · all foods: national change 0.046 · food type 0.029 · change this month 0.025 · gap from 12-month average 0.024 · diesel 0.017 · petrol 0.016 · … → jump risk is driven by **persistent riskiness** (history, recent volatility) plus **current national momentum**.

## 5g. Robustness — excluding the 4 "stuck price" series (Notebook 06 · Cell 7, `tables/robustness_sticky.csv`)

| Sample | Forecasts | MAE naive | MAE RF | MAE RF shrunk | MAE XGB-L1 shrunk | RF-shrunk skill % | DM p | 80 % coverage |
|---|---|---|---|---|---|---|---|---|
| All 62 series | 3,469 | 4.198 | 4.081 | 4.024 | 4.005 | 4.15 | 0.006 | 82.6 |
| Without Milk Quetta, Rice (coarse) Quetta, Milk Lahore, Wheat Quetta | 3,245 | 4.330 | 4.191 | 4.138 | 4.124 | **4.44** | **0.004** | 82.4 |

→ Conclusions do **not** depend on the suspicious flat series; skill and significance are slightly stronger without them.

## 5h. Forecast for September 2026 + demo (Notebook 06 · Cells 8–9, `tables/forecast_sep_2026.csv`)

Final models trained on all data through Aug 2026; 80 % range from conformal quantiles of the last 24 months of errors per group; risk light: RED if jump-risk score ≥ 0.473 (final threshold), AMBER if ≥ 0.237, else GREEN. *The risk score is a ranking score from a class-balanced model, not a calibrated probability.*

- **Lights: 44 GREEN, 11 AMBER, 7 RED.**
- Top risk (all RED, volatile perishables): Poultry Karachi (Rs 347 → 363.5, +4.7 %, range 309–427, score 0.67); Poultry Quetta (375 → 391.9, +4.5 %, 333–461, 0.63); Eggs Quetta (263 → 270.0, +2.7 %, 230–317, 0.61); Eggs Peshawar (268 → 275.1, +2.6 %, 234–323, 0.60); Eggs Karachi (267 → 274.2, +2.7 %, 233–322, 0.59).
- **Lahore wheat flour: Rs 116 forecast (80 % range Rs 110–122), jump-risk 0.38 → AMBER** (Aug 2026 price ≈ Rs 113; atta has been rising since Apr 2026).
- All RED / AMBER rows (jump-risk score; forecast change):

  | # | Series | Aug 2026 | Sep 2026 forecast | Change % | 80 % range | Score | Light |
  |---|---|---|---|---|---|---|---|
  | 1 | Poultry · Karachi | 347 | 363.5 | +4.7 | 309.2–427.2 | 0.67 | RED |
  | 2 | Poultry · Quetta | 375 | 391.9 | +4.5 | 333.4–460.6 | 0.63 | RED |
  | 3 | Eggs · Quetta | 263 | 270.0 | +2.7 | 229.7–317.3 | 0.61 | RED |
  | 4 | Eggs · Peshawar | 268 | 275.1 | +2.6 | 234.0–323.3 | 0.60 | RED |
  | 5 | Eggs · Karachi | 267 | 274.2 | +2.7 | 233.3–322.3 | 0.59 | RED |
  | 6 | Eggs · Multan | 242 | 247.9 | +2.4 | 210.9–291.3 | 0.57 | RED |
  | 7 | Eggs · Lahore | 253 | 259.5 | +2.6 | 220.8–305.0 | 0.57 | RED |
  | 8 | Poultry · Multan | 360 | 371.6 | +3.2 | 316.1–436.7 | 0.46 | AMBER |
  | 9 | Poultry · Lahore | 344 | 354.4 | +3.0 | 301.5–416.5 | 0.45 | AMBER |
  | 10 | Wheat · Quetta | 120 | 123.1 | +2.6 | 117.0–129.5 | 0.44 | AMBER |
  | 11 | Wheat flour · Lahore | 113 | 115.8 | +2.5 | 110.0–121.8 | 0.38 | AMBER |
  | 12 | Wheat · Multan | 121 | 123.3 | +1.9 | 117.2–129.8 | 0.37 | AMBER |
  | 13 | Poultry · Peshawar | 385 | 393.3 | +2.1 | 334.6–462.2 | 0.35 | AMBER |
  | 14 | Wheat flour · Karachi | 146 | 148.9 | +2.0 | 141.5–156.7 | 0.35 | AMBER |
  | 15 | Wheat flour · Multan | 118 | 120.3 | +1.9 | 114.3–126.5 | 0.35 | AMBER |
  | 16 | Wheat · Karachi | 125 | 127.4 | +1.9 | 121.0–134.0 | 0.33 | AMBER |
  | 17 | Wheat · Peshawar | 140 | 142.9 | +2.1 | 135.8–150.4 | 0.33 | AMBER |
  | 18 | Wheat · Lahore | 125 | 127.2 | +1.8 | 120.9–133.8 | 0.32 | AMBER |

- **Key reading: every one of the 8 wheat & wheat-flour series is AMBER** (all cities) with forecast rises of +1.8 to +2.6 % → a **nationwide wheat/atta pressure signal for Sep 2026**, consistent with the rise since Apr 2026 (Fig 3) and with atta affordability falling back toward 2023 levels (Fig 5). Eggs RED in all 5 cities, poultry RED/AMBER in all 5. All other foods (pulses, rice, sugar, oil, ghee, milk) GREEN.
- Karachi atta (Rs 146) is ~29 % dearer than Lahore (Rs 113) in Aug 2026.
- Lowest risk: sugar (all cities, ≈ 0 % change, score 0.00), cooking oil Karachi (Rs 613 → 617, range 605–629).
- Interactive demo (ipywidgets dropdown: food | city → last 36 months + next-month forecast with 80 % range + risk light) works in a live Kaggle session.
- **Live validation opportunity:** HDX updates monthly; when Sep 2026 prices are published they can be compared with these forecasts (made before the data existed).

## 6. Data-quality flags & limitations (open list)

- **Sticky / possibly stale prices (Notebook 02 · Cell 10).** Longest run of identical consecutive monthly prices per series (top 15):

  | Series | Flat run (months) |
  |---|---|
  | Milk · Quetta | 37 |
  | Rice (coarse) · Quetta | 33 |
  | Milk · Lahore | 32 |
  | Wheat · Quetta | 30 |
  | Milk · Karachi | 21 |
  | Milk · Peshawar | 20 |
  | Oil (cooking) · Quetta | 19 |
  | Lentils (masur) · Lahore | 18 |
  | Rice (basmati) · Multan | 17 |
  | Rice (coarse) · Multan | 16 |
  | Ghee · Quetta / Ghee · Karachi | 16 / 16 |
  | Rice (basmati) · Karachi | 15 |
  | Milk · Multan | 13 |
  | Oil (cooking) · Peshawar | 13 |

  Interpretation: **milk** flat runs are plausible — milk prices are officially notified by city/district administrations and change rarely. **Quetta** appears most often (milk, coarse rice, wheat, oil, ghee) → possibly less frequent price updating there; a 30-month flat run for wheat (a volatile item) is suspicious. Lahore wheat flour and wage also show flat steps (Fig 5), consistent with Punjab's notified atta prices.
  **Decision:** keep all series (administered prices are real prices consumers face; no proof of error), but (1) add **stickiness** (% of months with zero change) as a clustering feature and **months since last price change** as a forecasting feature; (2) run a **sensitivity check** excluding the 4 series with flat runs ≥ 24 months (Milk Quetta, Rice coarse Quetta, Milk Lahore, Wheat Quetta); (3) state as a limitation.
- Only 5 cities → findings describe major urban markets, not rural Pakistan.
- Ramadan/Eid move ~11 days earlier each year → calendar-month seasonality blurs religious-festival effects.
- Forecasting ≠ causal inference; SHAP and correlations do not prove why prices rose.
