# R4 — Demand Forecasting for the New Product With No History

**Saffron Retail Group** is a fictional Indian omnichannel retailer (it sells both in stores and online). Its fashion & home division sells apparel, footwear, home textiles and kitchenware. It has about 120 stores, grouped into 6 store clusters across India.

Every season the buyers launch new SKUs (stock-keeping units; one SKU is one specific product). These SKUs have **never been sold before**. If the buyers order too many, the extra stock ends up marked down (sold at a discount) at the end of the season. If they order too few, the launch sells out in week two.

**Your problem:** forecast the **first 8 weeks of demand** for 150 new SKUs that have **no sales history at all**. You get their attributes and the behaviour of about 1,200 past launches. You decide what "similar" means.

> **In short**
>
> - **You get:** the attributes of the 150 new SKUs, plus the attributes and weekly sales of 1,200 past SKUs. You also get the store clusters, a weekly holiday calendar and a practice truth file (`data/dev_truth.csv`).
> - **You build:** for each new SKU and each week 1–8, a low, middle and high forecast (`p10`, `p50`, `p90`). For your presentation, you also prepare buy quantities, explanations and your 10 least-confident SKUs.
> - **You submit:** `teamID_R4.zip` → `submission/R4_predictions.csv`. It has 1,200 rows (150 SKUs × 8 weeks). The forecast is **national**: all 6 clusters added together. You also include all your code and a `README.md` (see **What to submit**).
> - **You are scored by** `evaluate.py` on the test data. `primary_score` runs from 0 (worst) to 1 (best). It mixes how close `p50` is to the actual units (60%), how close your [p10, p90] coverage is to 80% (25%), and how narrow and accurate those ranges are (15%).
> - **Main scoring point:** aim for [p10, p90] ranges that contain the actual units about 80% of the time. Covering more than 80% loses points, just like covering less.
> - **First step:** run the commands in the **Hour Zero quick start** section below.

## What the problem asks you to deliver

The problem statement asks for these 5 things:

1. A **weekly forecast with a prediction interval** (p10 / p50 / p90) for each new SKU. A prediction interval is a range that should contain the actual value most of the time. Buyers need the range, not just one number.
2. A score from `evaluate.py`. It measures WAPE on the test data plus a calibration check on your intervals. WAPE is your total forecast error as a share of total actual units. A calibration check asks: do your intervals contain the actual units as often as they claim? Details are in **How you're scored**.
3. A **recommended initial buy quantity** per SKU that trades off stock-out cost against markdown cost. You choose both costs and state them.
4. An **explanation of which attributes drove each forecast**. A buyer must be able to argue with the number.
5. A **named list of the 10 SKUs your model is least confident about**, and why.

*Stretch:* split the buy quantity across the 6 store clusters instead of giving one national number.

Where each one goes:

- Item 1 is your submission file, `submission/R4_predictions.csv`.
- For item 2, the organisers run `evaluate.py` on that file with the hidden test truth.
- Items 3, 4 and 5 go in your presentation.
- The stretch goes in the optional file `submission/R4_cluster_allocation.csv`.

The section **What to submit** gives the details.

---

## Synthetic data notice

All data in this package is **synthetic**. It was generated for the TalentAP Mega Hackathon 2026. Saffron Retail Group, its brands (such as Saffron Essentials, Kavyora and Zarvik), its SKUs and its stores are fictional. Any resemblance to real products or companies is coincidental. The city names in `store_clusters.csv` only describe where each cluster is. Public-holiday dates come from published Indian calendars for 2023–2026. Sale events and wedding-season windows are Saffron's own (fictional) trading calendar.

---

## What's in the box

| File | Rows | What it is |
|---|---|---|
| `data/sku_attributes_history.csv` | 1,200 | Past SKUs (discontinued or mature) with their attributes, launch date and discontinuation date |
| `data/weekly_sales_history.csv` | 283,572 | Weekly units sold per past SKU per store cluster, 2023-07-03 → 2026-06-29 (157 weeks) |
| `data/new_skus.csv` | 150 | The 150 new SKUs to forecast. Same attributes as the past SKUs. They launch 2026-07-06 → 2026-09-28 |
| `data/store_clusters.csv` | 6 | Store cluster definitions: size, city tier, climate zone, region |
| `data/holiday_calendar.csv` | 183 | One row per week, 2023-07-03 → 2026-12-28. It holds a curated list of major retail-relevant holidays and festivals (not every Indian holiday), festival windows, Saffron sale events and the IMD season |
| `data/dev_truth.csv` | 5,136 | A practice "truth" file (actual units) for 107 past SKUs launched 2025-07-07 → 2025-09-29. It has the same format as the hidden test truth |
| `sample_submission.csv` | 1,200 | A valid (but deliberately naive) submission for the 150 new SKUs × 8 weeks. Use it to see the format |
| `evaluate.py` | – | The official scorer. The organisers run this exact file with the hidden test truth |
| `baseline/baseline.py` | – | A simple, honest baseline. It writes a dev submission and a test submission |

1,050 of the past SKUs launched on or after 2023-07-03. For these, the full launch curve (weeks 1–8) is visible in the history. The rest launched earlier. Their launch date is given, but their early weeks fall before the history starts.

---

## Data dictionary

### `data/sku_attributes_history.csv` and `data/new_skus.csv`

Both files have the same columns. `new_skus.csv` has no `discontinued_date`.

| Column | Type | Description | Example | Can be missing? |
|---|---|---|---|---|
| `sku_id` | string | Random product ID. It carries no meaning | `SKU-03S6GKWH` | No |
| `sku_name` | string | Product title as listed online (brand, style, material, product, colour) | `Kavyora Women's Rayon A-Line Kurta - Peach` | No |
| `category` | string | `apparel`, `footwear`, `home_textiles`, `kitchenware` | `apparel` | No |
| `sub_category` | string | One of 12: `kurtas`, `sarees`, `t_shirts`, `jeans`, `winterwear`, `rainwear`, `sneakers`, `ethnic_footwear`, `bedsheets`, `curtains`, `cookware`, `dinnerware` | `kurtas` | No |
| `colour` | string | Main colour | `Mustard Yellow` | No |
| `material` | string | Main fabric or material | `Cotton` | Yes (history only) |
| `price_inr` | int | Selling price in ₹. It stays the same for the first 8 weeks | `1299` | No |
| `price_band` | string | `value`, `mid` or `premium`. Price ranges are set per sub-category | `mid` | No |
| `brand_tier` | string | `private_label` (Saffron's own brands), `national_brand`, `premium_brand` | `national_brand` | No |
| `launch_date` | date | Monday of the launch week (week 1) | `2025-08-11` | No |
| `launch_month` | int | Month of `launch_date` (1–12) | `8` | No |
| `marketing_spend_flag` | int | 1 = a launch marketing campaign ran. It is spread evenly over the launch window (weeks 1–4) | `1` | No |
| `discontinued_date` | date | (history only) Monday of the first week the SKU was no longer sold. Empty = still on sale at the end of the history | `2026-04-27` | Yes |

### `data/weekly_sales_history.csv`

| Column | Type | Description | Example | Can be missing? |
|---|---|---|---|---|
| `sku_id` | string | Joins to `sku_attributes_history.csv` | `SKU-0TBF16XF` | No |
| `week_start` | date | Monday of the sales week (Monday–Sunday) | `2023-07-03` | No |
| `cluster_id` | string | Joins to `store_clusters.csv` | `CL-FQ80` | No |
| `units_sold` | int | Units sold in that cluster that week (all stores in the cluster, store + online orders fulfilled there) | `12` | No |

**Zero rows are included.** Every SKU has one row per cluster for every week it was on sale. These rows run from its launch week (or 2023-07-03 if it launched earlier) up to the week before `discontinued_date` (or 2026-06-29). A `0` means no units were sold.

To get the week number after launch, use: week number *n* = `(week_start − launch_date)/7 + 1`. The launch week is week 1.

### `data/store_clusters.csv`

| Column | Type | Description | Example |
|---|---|---|---|
| `cluster_id` | string | Random cluster ID | `CL-FQ80` |
| `cluster_name` | string | Descriptive name | `Metro North` |
| `n_stores` | int | Number of Saffron stores in the cluster | `24` |
| `city_tiers` | string | City tier of the stores | `Tier 1` |
| `climate_zone` | string | Broad climate description | `north_cold_winter` |
| `region` | string | Region of India | `North` |
| `avg_store_sqft` | int | Average selling area per store (sq ft) | `14500` |
| `example_cities` | string | Example cities in the cluster | `Delhi NCR; Chandigarh` |

### `data/holiday_calendar.csv` (one row per week)

| Column | Type | Description | Example |
|---|---|---|---|
| `week_start`, `week_end` | date | Monday and Sunday of the week | `2026-11-02`, `2026-11-08` |
| `holidays_in_week` | string | Major retail-relevant holidays/festivals that fall in the week (a curated list, not every regional holiday), separated by `; ` (empty if none) | `Diwali` |
| `holiday_scopes` | string | Where each holiday is mainly observed: `national`, `south`, `north_west`, `west_south` (same order as above) | `national` |
| `has_national_holiday` | 0/1 | The week has a national public holiday (Republic Day, Independence Day, Gandhi Jayanti) | `0` |
| `navratri_durga_puja_flag` | 0/1 | The week overlaps the 9 nights of Navratri / Durga Puja, which end the day before Dussehra | `1` |
| `diwali_week_flag` | 0/1 | The week contains Diwali | `1` |
| `festive_sale_flag` | 0/1 | Saffron's pre-Diwali festive sale: the 3 weeks ending with Diwali week | `1` |
| `eoss_sale_flag` | 0/1 | Saffron's end-of-season sale: the 4 weeks starting the first Monday of January and of July | `0` |
| `wedding_season_flag` | 0/1 | Saffron's wedding-season planning window (approx. 15 Nov–15 Dec, 15 Jan–28 Feb, 15 Apr–31 May) | `0` |
| `imd_season` | string | IMD (India Meteorological Department) season of the month that the week's Thursday falls in: `winter` (Jan–Feb), `pre_monsoon` (Mar–May), `monsoon` (Jun–Sep), `post_monsoon` (Oct–Dec) | `post_monsoon` |

### `data/dev_truth.csv` (same format as the hidden test truth)

| Column | Type | Description | Example |
|---|---|---|---|
| `sku_id` | string | SKU being scored | `SKU-03S6GKWH` |
| `week_number` | int | 1–8; week 1 = launch week | `1` |
| `week_start` | date | Monday of that week | `2025-08-11` |
| `cluster_id` | string | Store cluster | `CL-476M` |
| `actual_units` | int | Units sold in that cluster that week | `97` |

`dev_truth.csv` is copied straight from `weekly_sales_history.csv`, so those SKUs' sales are also in the history. If you train on them, your model has already seen the answers. To validate honestly, train only on SKUs that launched **before** 2025-07-07 (the baseline does this).

---

## Know your data

- **Attributes were typed by different merchandisers.** In the history, the same colour can be spelled in different ways or with different capitalisation. A few `material` values are blank. Clean them before you build similarity features. `new_skus.csv` uses the standard spellings.
- **Some past SKUs launched before the history starts.** You see their middle and end, not their launch. Do not treat their first visible week as week 1.
- **Demand is seasonal and regional.** India is not one climate. Winter, monsoon, festivals, weddings and sale events affect categories and clusters differently. The calendar tells you *when* events happen. Working out *how much* they matter is part of the problem.
- **Sales are noisy.** Two SKUs with identical attributes can sell very differently. Some of that spread can never be explained from attributes alone. That is exactly why intervals matter.
- **Some new SKUs are not like anything sold before.** Your least-confident list should catch them.
- **The business changes over time.** Do not assume every year looks the same.
- **The tail end of a SKU's life** can look different from its middle. Here you only need weeks 1–8.
- Assume stock was enough, so units sold ≈ demand. There are no returns in this data.

---

## Train / test split

In this table, "labels" means the actual units sold.

| Part | SKUs | Weeks | Labels |
|---|---|---|---|
| History (train) | 1,200 past SKUs | sales weeks 2023-07-03 → 2026-06-29 | public, cluster × week |
| Dev (practice) | 107 past SKUs launched 2025-07-07 → 2025-09-29 | their weeks 1–8 | public (`dev_truth.csv`) |
| **Test** | **150 new SKUs** launched 2026-07-06 → 2026-09-28 | their weeks 1–8 (up to 2026-11-22) | **hidden** |

The test weeks come after the history ends. No new SKU appears anywhere in the history.

---

## What to submit

Your team zip is named `teamID_R4.zip`. Inside it, put a folder named `submission` with your file(s):

```
teamID_R4.zip                  a zip of your project (a fresh git clone)
├── README.md                  how to set up and run your code
├── submission/
│   ├── R4_predictions.csv          REQUIRED (scored)
│   └── R4_cluster_allocation.csv   optional stretch (reported, not scored)
└── FULL_CODE/                 This folder should contain all of your code:
                               your demo app + the code that created the
                               submission/ files
```

**Your code is required too.** Every team submits one zip of its whole project, as the *Participant Coding Guidelines* explain (zip a fresh `git clone` of your project). The zip holds **all** your code, not only the code that makes your submission files: also the code of the solution you demo (for example a web or mobile app, dashboard, API, command-line tool or notebook). It also holds your own `README.md` that explains how to set up and run everything. It is fine if everything sits inside one project folder in the zip.

- Write your **own** `README.md`. The *Participant Coding Guidelines* (rule 12) list what it must cover. If you built inside this pack's folder, replace this pack's README with yours (rename this one to `PACK_README.md` if you want to keep it).
- Put **all** your code inside a folder named exactly `FULL_CODE/`, at the top of your project: your demo app + the code that created the `submission/` files. At the top of your project, keep only `README.md`, `submission/`, `FULL_CODE/` and your `.gitignore` (plus a `LICENSE` file if you have one).
- Put `submission/` at the top of your project, next to your `README.md`.
- Commit the files in `submission/` to git. Make sure your `.gitignore` does not exclude them (for example with `*.csv` or `*.jsonl`).
- Before you commit, list `data/`, `models/`, `.env`, `.venv/` and `node_modules/` in your `.gitignore`. This keeps the pack's data files and downloaded models out of your zip. Your README should say where to put the data and how to get any models.

### Required: `submission/R4_predictions.csv`

This is the only file that `evaluate.py` scores. Format, with one example row:

```
sku_id,week_number,p10,p50,p90
SKU-0LNJNANY,1,180.0,310.5,520.0
```

What the numbers mean:

- `p50` is your point forecast (your single best guess).
- `p10` and `p90` are the 10th and 90th percentiles (your low and high estimates). So the actual units should fall inside [p10, p90] about 80% of the time.

Checklist. Your file must follow every rule:

1. It has the columns `sku_id`, `week_number`, `p10`, `p50`, `p90`. Extra columns are ignored.
2. It has one row for every new SKU × `week_number` 1–8. That is 1,200 rows. Week 1 is the launch week.
3. Each (sku_id, week_number) pair appears only once.
4. The forecast is **national**: all 6 clusters added together.
5. All values are numbers ≥ 0. Decimals are fine.
6. In every row, `p10 ≤ p50 ≤ p90`.

If your file breaks rule 1, 3, 5 or 6, or has a `week_number` that is not a whole number from 1 to 8, `evaluate.py` stops with an error message and nothing is scored. If rows are missing (rule 2), those SKU-weeks are scored as 0, the worst case.

Check your file before you submit. This command needs no truth file:

```bash
python evaluate.py --submission submission/R4_predictions.csv --check-only
```

### Optional stretch: `submission/R4_cluster_allocation.csv`

This file is *reported but not scored*. It does not change `primary_score`.

- Columns: `sku_id,cluster_id,buy_qty`.
- `buy_qty` is your 8-week buy for each SKU in each cluster.
- `evaluate.py --allocation` reports the fill rate (the share of demand your buy covers), units short and units left over.

### In your presentation

Show these in your presentation:

- your recommended buy quantities;
- your stock-out and markdown costs;
- your attribute explanations;
- your 10 least-confident SKUs.

A table such as `submission/R4_buy_plan.csv` is welcome (optional). The judges assess these under the other rubric criteria.

---

## How you're scored

All metrics use **national weekly units** (`evaluate.py` adds up the clusters in the truth file) over every new SKU × week 1–8. One "SKU-week" is one SKU in one week.

**1. WAPE** (weighted absolute percentage error) checks your `p50`:

- **WAPE** = Σ |actual − p50| / Σ actual
- In words: add up the size of all your `p50` errors, then divide by the total actual units. 0 is perfect. Lower is better.

**2. Coverage** checks how often your range contains the actual units:

- **Coverage** = share of SKU-weeks where p10 ≤ actual ≤ p90 (target **0.80**)
- In words: the best value is exactly 0.80. Both higher and lower lose points.

**3. Interval score** (Winkler score for an 80% interval, α = 0.2) checks how narrow your range is and how badly it misses. It is computed for each SKU-week:

- `IS = (p90 − p10) + (2/α)·max(p10 − actual, 0) + (2/α)·max(actual − p90, 0)`
- **scaled interval score** = mean(IS) / mean(actual)
- In words: you pay for the width of your range. When the actual falls outside the range, you also pay 2/α = 10 times the distance by which it missed. Lower is better.
- α = 0.2 means the [p10, p90] range is meant to miss 20% of the time.

**The final score** combines the three:

```
primary_score = 0.60 × (1 − min(WAPE, 1))
              + 0.25 × (1 − |coverage − 0.80| / 0.80)
              + 0.15 × (1 − min(scaled_interval_score / k, 1))
```

In words: each of the three parts gives a value between 0 and 1, and higher is better. A WAPE of 1 or more gives 0 for the first part. A scaled interval score of k or more gives 0 for the third part.

| Constant | Value |
|---|---|
| weight on WAPE / coverage / interval | 0.60 / 0.25 / 0.15 |
| target coverage | 0.80 |
| α (interval) | 0.20 |
| k (interval-score scale) | 4.0 |

Important points:

- Covering too much (for example 100% with very wide intervals) is penalised in the same way as covering too little, so aim for 80%.
- A zero-width interval (p10 = p50 = p90) that is exactly right counts as covered. So perfect point forecasts with zero-width intervals would score only 0.9375, because they cover 100%. Honest 80% intervals are the best strategy.
- `primary_score` runs from 0 (worst) to 1 (best).
- Missing SKU-weeks are scored as p10 = p50 = p90 = 0, the worst case, and listed in the report. Extra SKUs are ignored.
- The shipped baseline scores about **0.63** on the dev truth.

The score on the hidden test data is **20% of the judging rubric**: Problem framing 20%, Technical soundness 25%, Score on hidden split 20%, Real-world usability 15%, Responsibility 15%, Demo 5%.

---

## Hour Zero quick start

You need Python ≥ 3.9 with `numpy` and `pandas` (`pip install numpy pandas`). If `pip` is not found, see Step 4 of the main Data Guide.

On Mac/Linux, type `python3` instead of `python`.

Open a terminal in this folder (the folder that contains this README). Run these 3 commands, one at a time:

```bash
python baseline/baseline.py
python evaluate.py --submission submission/R4_dev_predictions.csv --truth data/dev_truth.csv --out dev_score.json
python -m json.tool dev_score.json
```

What they do:

1. The first command runs the baseline. It creates a `submission/` folder with the 3 files listed in the table below.
2. The second command scores the dev forecasts against `data/dev_truth.csv`. It prints a report and saves it in `dev_score.json`. Find the line `PRIMARY SCORE`. The baseline scores about **0.63** here. If your number is close to this, your setup works.
3. The third command shows `dev_score.json` in a readable way.

| File the baseline writes | What it is |
|---|---|
| `submission/R4_dev_predictions.csv` | Forecasts for the 107 dev SKUs. Use it for practice scoring (command 2) |
| `submission/R4_predictions.csv` | Forecasts for the 150 new SKUs. This is the **test submission**, and it is valid |
| `submission/R4_cluster_allocation.csv` | An example of the optional stretch file |

Then check the test submission. Use the same command for any test submission you make later. It checks that the file is complete and correctly formatted, and it needs no truth file:

```bash
python evaluate.py --submission submission/R4_predictions.csv --check-only
```

If the file is fine, the last line ends with `Ready to submit.`

---

## Assumptions you may make

You are allowed to assume all of the following:

- Analogous past products are a legitimate proxy. Your team defines the similarity logic.
- Marketing spend, if flagged, is applied uniformly in the launch window.
- Price stays constant during the first 8 weeks.
- No competitor, weather, or social-media data exists.

---

## Licence

Synthetic data generated.#   r t 0 4  
 