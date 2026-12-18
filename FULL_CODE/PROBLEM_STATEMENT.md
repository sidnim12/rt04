# ZENITH ’26 RT-04 · New-product demand forecasting

Saffron Retail Group is a fictional Indian omnichannel retailer with about 120 stores across six clusters. Its buyers launch new apparel, footwear, home textiles and kitchenware each season. They must commit to an initial order before a SKU has sales history. Excess stock may need markdowns, while too little stock can cut a launch short.

Forecast the first eight weeks of national unit demand for 150 new SKUs. Use their launch attributes and the supplied historical launches to learn which past products are relevant. National demand includes all six store clusters, including online orders fulfilled within them. [Official RT-04 problem statement](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

## Data pack

| File | Rows | Contents |
| --- | ---: | --- |
| `data/sku_attributes_history.csv` | 1,200 | Historical catalogue with launch dates and discontinuation dates where applicable |
| `data/weekly_sales_history.csv` | 283,572 | Weekly units by historical SKU and cluster, from 2023-07-03 through 2026-06-29 (157 weeks) |
| `data/new_skus.csv` | 150 | Incoming catalogue for launches from 2026-07-06 through 2026-09-28 |
| `data/store_clusters.csv` | 6 | Store counts, city tiers, climates, regions, selling area and example cities |
| `data/holiday_calendar.csv` | 183 | Monday-start weeks from 2023-07-03 through 2026-12-28, with holidays, sales, wedding windows and seasons |
| `data/dev_truth.csv` | 5,136 | Cluster-level actuals for 107 practice launches from 2025-07-07 through 2025-09-29 |
| `sample_submission.csv` | 1,200 | Example of the required incoming forecast format |
| `evaluate.py` | | Organizer scorer and format checker |
| `baseline/baseline.py` | | Organizer baseline for practice and incoming forecasts, with example allocation |

The 1,050 historical SKUs launched on or after 2023-07-03 have visible eight-week launch curves. The rest entered the observation window after launch. Sales history records zeros explicitly for active weeks. An absent row outside the observed selling period does not represent zero demand. For dates measured in days, derive launch week as `1 + (week_start - launch_date) / 7`.

The practice truth is copied from the sales history. For a practice score, hold those SKUs out and train on SKUs launched before 2025-07-07 using outcomes available at the forecast cutoff. The 150 test SKUs are absent from history. Their hidden truth covers weeks 1–8 through 2026-11-22 and is held by the organizers. [Official statement and data pack](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

### Field reference

| Data | Fields and interpretation |
| --- | --- |
| Historical and incoming catalogue | `sku_id` is a randomly assigned identifier. `sku_name` is the product title. `category` and `sub_category` specify the product taxonomy. `colour` and `material` describe the item. `price_inr` is an integer and `price_band` (`value`, `mid`, `premium`) is defined within each subcategory. `brand_tier` is `private_label`, `national_brand` or `premium_brand`. `launch_date` is the Monday of week 1 and `launch_month` is 1–12. `marketing_spend_flag` identifies a launch campaign. The history also has `discontinued_date`, the first Monday off sale, which is blank for SKUs still on sale at the cutoff. Historical `material` values can be missing and historical colour spellings can vary. |
| History | `sku_id`, `week_start`, `cluster_id`, `units_sold`. Weeks run Monday through Sunday. Sales include store and online orders fulfilled by the cluster. Rows end before discontinuation or at the history cutoff, whichever comes first. |
| Clusters | `cluster_id`, `cluster_name`, `n_stores`, `city_tiers`, `climate_zone`, `region`, `avg_store_sqft`, `example_cities`. |
| Calendar | `week_start`, `week_end`, `holidays_in_week`, `holiday_scopes`, `has_national_holiday`, `navratri_durga_puja_flag`, `diwali_week_flag`, `festive_sale_flag`, `eoss_sale_flag`, `wedding_season_flag`, `imd_season`. Holiday names and scopes are semicolon-delimited lists in matching order, with scopes `national`, `south`, `north_west` and `west_south`. The national-holiday flag covers Republic Day, Independence Day and Gandhi Jayanti. |
| Practice and hidden truth | `sku_id`, `week_number`, `week_start`, `cluster_id`, `actual_units`. Sum `actual_units` across clusters for the corresponding national SKU-week. |

The four categories are `apparel`, `footwear`, `home_textiles` and `kitchenware`. The 12 subcategories are `kurtas`, `sarees`, `t_shirts`, `jeans`, `winterwear`, `rainwear`, `sneakers`, `ethnic_footwear`, `bedsheets`, `curtains`, `cookware` and `dinnerware`.

Navratri and Durga Puja flags cover weeks that overlap the nine-night period before Dussehra. The festive sale spans the three weeks ending in Diwali week. End-of-season sales span four weeks starting on the first Monday of January and July. The approximate wedding windows are November 15–December 15, January 15–February 28 and April 15–May 31. The week’s Thursday determines its IMD season: `winter` (January–February), `pre_monsoon` (March–May), `monsoon` (June–September) or `post_monsoon` (October–December). [Official data dictionary](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

## Assumptions and scope

- Treat observed units sold as demand under the pack’s adequate-stock assumption. The data exclude returns. Price is fixed for weeks 1–8 and flagged launch marketing is spread evenly over weeks 1–4.
- Learn from the supplied historical products, catalogue and calendar. The challenge provides no competitor, weather or social-media feeds. Sales vary across years, clusters and seasonal events. Similar-looking products can sell very differently, and some incoming items have few precedents.
- The pack uses synthetic retail data generated for the event. The company, brands, products, stores and trading events are fictional. Public holiday dates are drawn from published Indian calendars for 2023–2026.
- The buyer decision is an initial buy and the forecasting horizon is eight weeks. Cluster allocation is the only stretch specified on the public page. [Official assumptions and scope](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

## Deliverables

1. **Forecast.** Submit `submission/R4_predictions.csv` with header `sku_id,week_number,p10,p50,p90`. Include exactly 1,200 rows, one per incoming SKU and integer launch week 1–8. Each key is unique. Produce finite, nonnegative numeric quantiles satisfying `p10 <= p50 <= p90`. Decimals are allowed. P50 is the point forecast. P10–P90 is the central 80% prediction interval. Extra columns are ignored by the scorer.
2. **Score.** Organizers use the supplied `evaluate.py` and hidden truth. Run the format check locally and use practice truth for development scoring.
3. **Initial buys.** Present a recommended initial order for every SKU. State the chosen shortage and markdown costs and the units in which they are expressed.
4. **Explanations.** Show which attributes drove each forecast in terms a buyer can challenge.
5. **Review list.** Name ten SKUs with the lowest forecast confidence and explain the reason for each.

Items 3–5 go in the presentation. The organizer welcomes an optional `submission/R4_buy_plan.csv`. The optional cluster stretch, `submission/R4_cluster_allocation.csv`, uses `sku_id,cluster_id,buy_qty` for eight-week buys. The scorer’s `--allocation` report gives fill rate, units short and units left over. Allocation has no effect on the primary score. [Official deliverables](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

## Scoring

All forecast metrics compare national SKU-week quantities, with cluster actuals added first. Let `y` be the actual national units for a SKU-week.

```text
WAPE = sum(abs(y - p50)) / sum(y)
coverage = fraction of rows with p10 <= y <= p90
interval_score = (p90 - p10) + 10 * max(p10 - y, 0) + 10 * max(y - p90, 0)
scaled_interval_score = mean(interval_score) / mean(y)

primary_score = 0.60 * (1 - min(WAPE, 1))
              + 0.25 * (1 - abs(coverage - 0.80) / 0.80)
              + 0.15 * (1 - min(scaled_interval_score / 4, 1))
```

The interval score uses the Winkler formula with `alpha = 0.20`. Coverage above or below 80% reduces the coverage component. An exact zero-width forecast still counts as covered. Exact zero-width forecasts for every row yield a score of 0.9375 because coverage is 100%. The evaluator rejects malformed columns or quantiles, duplicate keys and launch weeks outside the integer range 1–8. If a SKU-week in the truth is missing from the submission, the evaluator uses zero for all three forecast quantiles and lists the missing row in the report. Forecast keys outside the truth are ignored during scoring. Use the format check to verify completeness before release. [Official scoring specification](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

| Jury criterion | Weight |
| --- | ---: |
| Problem framing | 20% |
| Technical soundness | 25% |
| Hidden forecast score | 20% |
| Real-world usability | 15% |
| Responsibility | 15% |
| Demo | 5% |

## Organizer quick start

From a separate extracted copy of the [organizer ZIP](https://www.zenith2k26.tech/packs/R4_New_Product_Demand_Forecasting.zip), use Python 3.9 or later with NumPy and pandas. The baseline writes the dev forecast, incoming forecast and example cluster allocation under `submission/`, so run it in the extracted pack to preserve the repo’s tracked files.

```bash
python -m pip install numpy pandas
python baseline/baseline.py
python evaluate.py --submission submission/R4_dev_predictions.csv --truth data/dev_truth.csv --out dev_score.json
python -m json.tool dev_score.json
python evaluate.py --submission submission/R4_predictions.csv --check-only
```

The organizer reports a dev baseline score of about 0.63. Check-only requires the pack catalogue to validate all expected keys and runs without test truth. [Official quick start](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

## Release archive

Create one `teamID_R4.zip` from a fresh clone of the release project, using the assigned team ID. One enclosing project folder is accepted. The project root contains the team’s `README.md`, `submission/`, `FULL_CODE/`, `.gitignore` and optionally `LICENSE`. Put both the demo and the generator for the submission files under `FULL_CODE/`. Commit the selected submission CSVs and ensure ignore rules allow them. Exclude the organizer data, downloaded models, secrets and local dependencies using `data/`, `models/`, `.env`, `.venv/` and `node_modules/` in `.gitignore`. The team README must explain how to set up and run the solution, where to put the data and how to obtain any models. The public brief refers to Rule 12 for further README requirements. [Official archive instructions](https://www.zenith2k26.tech/problem-statements/?id=RT-04)

See [Judging requirements](JUDGING_REQUIREMENTS.md) for repository evidence and release checks.
