# LaunchIQ demo script (guided 2 minutes, full 7 minutes)

**Before you start:**
- Build the UI and start the app (see [Run the app](README.md#run-the-app)). It is served at `http://127.0.0.1:8041`.
- Open the browser at full width on the **Home** page.
- In another tab, open the kurta: `#product/SKU-0LNJNANY`.

Each step has three parts: what to **say**, what to **click**, and **what the numbers mean**. The last part is background for you and for jury questions; you don't need to read it aloud.

---

## The pipeline in one paragraph (know this before you start)

1. **Forecast.** Two models, CatBoost and LightGBM, each predict weekly national sales for weeks 1–8 from the product's attributes (category, subcategory, colour, material, price, brand tier, campaign) and the calendar (season, sales, holidays). They are trained on 1,050 past launches with complete eight-week sales. Their two forecasts are averaged. This is the **raw forecast**. A regional model and four adjustments then refine it: recent launch surprises, expected category-month volume, signals for likely breakout and novel products, and an event-adjusted weekly sales profile.
2. **Uncertainty (X3).** We took 123 earlier launches (January–April 2025) and recorded, week by week, how far reality was from the model: actual ÷ forecast. That gives 123 "error paths", each eight weeks long. Each path is also used one week earlier and one week later, and nudged for the product's price, brand tier and campaign. Multiplying the forecast by each path gives **369 possible futures** for the new product.
3. **Ranges.** From those 369 futures we read percentiles. **P50** is the middle one (the central estimate). **P10** is the value 10% of futures fall below; **P90** the value 10% rise above. P10–P90 is the **80% range**.
4. **Order (X9).** The buyer sets a cost for each unit short (missed sale) and each unit left over (unsold stock). We pick the order that gives the lowest average cost across the 369 futures.

---

## Guided demo (90–120 seconds)

Use this when time is short. It runs inside the real workspace and every number on screen comes from the live API, so it stays correct if the snapshot changes.

**Start:** on Home, click **Start guided demo** (or open `#tour`). A panel appears bottom right with **Back**, **Next** and an exit button. Keys: **→** / **←** step while the panel has focus, **Esc** exits. Exiting or finishing returns to the page you started from and removes the highlight.

| Step | Page it opens | Highlight | Say |
|---|---|---|---|
| 1 | Kurta forecast (`#product/SKU-0LNJNANY`) | Weekly ribbon | "No sales yet. The line is the weekly central estimate, the band its 80% range. The yellow board is the order this implies at equal costs." |
| 2 | Kurta drivers | Driver panel | "Each model's strongest attribute for week 1. Associations, not causes. The yellow column is the calibrated forecast we use." |
| 3 | Henley T-shirt order at 1:3 (`#product/SKU-UWQXF3RJ/plan?costs=1:3`) | Cost curve | "Expected cost for every order quantity. Leftovers hurt 3×, so the best order is low." |
| 4 | Same, at 3:1 | Cost curve | "Flip the costs. The curve tilts, the best order slides right; the board says what it was before." |
| 5 | Same | Scenario dots | "The 369 futures did not move. Costs change where you cut, never the demand." |
| 6 | Same, with the 1:1 order as an override | Cost curve | "A buyer keeps the equal-cost order. The red flag and shaded wedge show its extra expected cost; the table compares every risk." |
| 7 | Same | Cluster split | "The order split across six clusters by past share. It always adds back to the national total." |
| 8 | Review (`#review`) | #10, the campaign T-shirt | "Flagged for width, and it uses a material or colour no past launch has." |
| 9 | Evidence (`#insights`) | "Where it is weaker" | "Scores on past launches, each with its direction. The limits are real." |

Press **Finish** on step 9. To restart, click **Start guided demo** again.

---

## Step 1 · Home (0:00–0:30) · *framing*
**On screen:** "No sales yet. Eight weeks to call.", the yellow order board and the kurta's 8-week ribbon.

**Say:** "A buyer has to order stock for a new product before it has sold a single unit. There's no sales history to go on. LaunchIQ uses 1,050 past launches to estimate national sales for the first 8 weeks, shows how wide the uncertainty is, and turns that into an order quantity. The buyer makes the final call."

**Click:** **Open workspace**.

**What the numbers mean**
- **Ribbon:** the line is the weekly central estimate (P50); the blue band is the weekly 80% range (P10–P90) for the featured kurta. Hover or tab across the eight stops for exact values.
- **Board:** the kurta's order at equal costs, from the live snapshot. If the server is down, the page still explains the method and shows a retry.
- **"National":** every figure is the total across all six store clusters.

## Step 2 · Overview (0:30–1:05)
**Point at the headline line:**
- 150 launches in 4 categories, launching July–September 2026.
- 3,69,032 units to buy at equal costs.
- The summed 80% range of every launch.
- 10 to review.

**Say:** "This is the whole launch season at a glance. The top five products to review are listed first. Beside them is units by category: mostly apparel. The chart below adds up the central estimates by calendar week."

**Click:** **Catalogue**.

**What the numbers mean**
- **Starting stock 3,69,032:** the sum of each product's recommended order at **equal costs (1:1)**, where one unit short costs the same as one unit left over. At 1:1 each order equals that product's 8-week central estimate.
- **Needs review 10:** the ten products whose 8-week range (P90 − P10) is widest in units.
- **Weekly chart:** for each calendar week, the sum of every launched product's weekly P50. It's a planning total, not a range. P10s and P90s can't be added up across products, which is why the chart says "sum of central estimates".
- **Category mix:** counts of the 150 products (Apparel 82, Footwear 24, Home textiles 22, Kitchenware 22).

## Step 3 · Catalogue (1:05–1:20) · *usability*
**Say:** "You can filter all 150 products by category, subcategory, launch date or campaign, sort by widest range or largest order, or search with Ctrl K."

**Click:** **Kavyora Women's Khadi Anarkali Kurta – Off White** (first row).

**What the numbers mean**
- **Estimated sales:** the 8-week central estimate (P50 of the 369 eight-week totals).
- **Estimated range:** the 8-week P10–P90.
- **Review status:** "Needs review #n" if the product is in the widest-ten list.

## Step 4 · Demand forecast (1:20–2:15) · *technical*
**Point at the yellow board and the ribbon:**
- Order at 1:1: **2,368 units**, which equals the 8-week central estimate.
- 80% range: **1,545–3,809** (in the ribbon's heading).

**Say:** "2,368 is the central estimate. The range comes from replaying the model's real past errors on this forecast, using 123 earlier launches at three timings. That gives 369 possible 8-week totals, and the range covers the middle 80% of them."

**Click** the cost buttons on the board and say what happens:
- **3:1** → order jumps to **3,189**: "If a missed sale costs three times a leftover unit, buy more."
- **1:3** → order drops to **1,903**.
- **1:1** → back to 2,368.

Then explain the chart and the weekly table:
- **Chart:** "The campaign runs weeks 1–4, so sales peak in weeks 2–3 and then fade."
- **Open "Week-by-week numbers":** "Week 1 is 331 units. The calendar column shows the end-of-season sale in weeks 1–4, Independence Day in week 6, and Onam and Raksha Bandhan in week 8."

**Click:** the **Drivers** tab.

**What the numbers mean**
- **2,368 (8-week central estimate):** each of the 369 futures is summed over eight weeks first; 2,368 is the middle of those 369 totals.
- **Why it's not the sum of the weekly P50s:** those add to 2,356. A median of totals is not the total of medians. The 8-week figure is the right one for an order covering eight weeks.
- **1,545–3,809:** about 10% of the 369 futures total less than 1,545 and about 10% more than 3,809. Every product's range is roughly 0.65× to 1.65× its central estimate, because the same 123 error paths are applied to all products.
- **Scenario dots:** below the ribbon, each dot is one of the 369 eight-week totals. Red dots are futures where the order runs short.
- **Observed / Prediction / Assumption tags:** what kind of number each panel holds.
- **Cost ratio (e.g. 3:1):** shortage cost : leftover cost. Only the ratio matters; the numbers are illustrative, not rupees.
- **Why the order moves:** the order is set at a percentile of the 369 futures equal to shortage ÷ (shortage + leftover).
  - At 1:1 that is 50%, the median (2,368).
  - At 3:1 it is 75%, a higher order (3,189).
  - At 1:3 it is 25%, a lower order (1,903).
- **Weekly table:** P10/P50/P90 for each week, taken from the 369 futures week by week. "Calendar" lists that week's holidays and retail events from the organiser's calendar.

## Step 5 · Model drivers (2:15–3:00) · *technical + responsibility*
**Say:** "Two models make the forecast, CatBoost and LightGBM, and we average them."

**Point at week 1:**
- **CatBoost: Subcategory, raises ×1.27** → "Being a kurta raises its estimate by about 27%. Its forecast is 319."
- **LightGBM: Colour, lowers ×0.81** → "Off-white lowers its estimate by about 20%. Its forecast is 278."
- **Yellow column:** "The two average to 298. The adjustments and calibration bring week 1 to 331."

**Click** **W6**: "Later weeks are driven mostly by the typical sales curve after launch, which the model learned from how complete product lifetimes sell."

**Say (responsibility):** "These are associations, not causes. A buyer can push back, for example: is off-white really weaker?"

**Click:** the **Order** tab.

**What the numbers mean**
- **The multiplier (×1.27, ×0.81):** e to the power of a SHAP contribution, the amount one attribute pushes that model's prediction up or down compared with its average prediction.
  - Both models predict log(1 + units), so the number is on a log scale.
  - To read it as a percentage, take e to that power: e^0.2376 ≈ 1.27 (about 27% higher); e^−0.2151 ≈ 0.81 (about 19–20% lower).
- **Which attribute is shown:** only the single strongest contribution for each model in that week. All other attributes also contribute but aren't shown.
- **"Model forecast" (319 and 278):** each model's own week-1 forecast in units.
- **Average 298 → 331:** 298 is the 50/50 average of the two models (the raw forecast). The regional model, the four adjustments and the 369 week-1 error paths move it to 331, the final week-1 central estimate. The campaign profile puts more of this kurta's sales in weeks 1–4.
- **"Raw model average 2,364 → 2,368 after calibration":** the same idea over eight weeks. For most products the final forecast is higher than the raw average because the models historically ran low.
- **Most frequent drivers across the 8 weeks:** the attributes that appear most often as the top driver across the 16 model-weeks, marked "raises", "lowers" or "mixed".
- **Lifetime sales shape ("typical sales curve by week after launch"):** the final model's new feature. It encodes how products in each category typically sell in week 1, 2, 3 and so on after launch, learned from full product lifetimes.

## Step 6 · Purchase planner (3:00–4:00) · *core decision*
**Point at the yellow board and the cost curve:**
- Best order **2,368**, marked BEST at the lowest point of the curve.
- The tag "Matches server optimum": the curve is recomputed in the browser and checked against `/api/plan`.
- Fill **81.4%**, stockout chance **49.9%** (in the comparison table).

**Say:** "With equal costs, the best order is the middle of the range. It gives the lowest expected cost: about 479 units short against 274 left over."

**Point at "Orders under other cost views":**

| Costs | Order | Expected cost |
|---|---:|---:|
| 1:1 | 2,368 | 753 |
| 3:1 | 3,189 | 956 |
| 1:3 | 1,903 | 861 |

**Say:** "Every row is scored under the same costs, so you're comparing like with like."

**Override:**
1. Type **3000** in **Your order**, or click or drag on the curve (arrow keys step it, Esc clears it).
2. A red YOURS flag appears with a shaded wedge for the extra expected cost, and the comparison table gains a **Your override** column.
3. **Say:** "The buyer can override, and the app shows what that override costs."

**Optionally:** open the supplier check, the pack-size and minimum-order check.

**Scroll to Split by store cluster:** "The national order is split across 6 store clusters using past sales shares for this subcategory, and the split adds up exactly to the order. That split is our submitted cluster allocation file."

Before moving on, click **Use best order**. The URL keeps costs and override, so `#product/SKU-0LNJNANY/plan?costs=3:1&override=3000` is a shareable deep link.

**Click:** the **Comparables** tab.

**What the numbers mean**
- **Expected short (479):** across the 369 futures, the average number of units of demand you couldn't serve with 2,368 in stock. Futures where demand is below the order count as 0.
- **Expected left over (274):** the average number of unsold units at the end of week 8, across the 369 futures.
- **Expected cost (753):** shortage cost × expected short + leftover cost × expected left = 1 × 479 + 1 × 274. It is in cost units, not rupees.
- **Fill 81.4%:** the share of demand you'd serve on average: 1 − expected short ÷ average demand across the futures.
- **Stockout chance 49.9%:** the share of the 369 futures in which demand exceeds the order (184 of 369). At 1:1 the order sits at the median, so this is about 50% by design.
- **Compare orders table:** each preset's order (the best order for that cost ratio), all scored with **your current** costs. At 1:1 costs the 3:1 order (3,189) leaves about 170 short and 786 left over, costing 956, worse than 753. That's why it isn't recommended at 1:1.
- **Override:** the same metrics recalculated for the quantity the buyer typed in, so the cost of overriding is visible.
- **Supplier check:** checks the order against a budget, unit cost, pack size and minimum order the buyer enters. The rounded alternatives are recalculated in the browser.
- **Cluster split:** each cluster gets the share of this subcategory's historical first-eight-week sales that it accounted for. Rounding is done by largest remainder, so the six numbers add up exactly to the national order. It's a split of the order, not a separate forecast per cluster.

## Step 7 · Comparables (4:00–4:25) · *responsibility*
**Say:** "These are the 12 most similar past launches. The closest is a Rangvali khadi A-line kurta, also off-white. It differs in having no campaign and a ₹1,749 price. The chart shows how it actually sold against our forecast. Comparables are context only and don't change the forecast. Past sales may also have been capped by stock."

**Click:** **Review** in the top bar.

**What the numbers mean**
- **Distance (e.g. 0.07):** weighted Gower distance over eight attributes. 0 means identical; 1 means different on everything.
  - Weights: subcategory 6, price 3, season 2, brand tier 1, campaign 1, launch month 1, material 0.7, colour 0.4. So a different subcategory counts far more than a different colour.
  - Each attribute contributes a mismatch between 0 and 1. Text fields either match (0) or don't (1). Price difference is divided by the full price range of past products. Launch month is circular, so December and January are one month apart.
  - The distance is the weighted average of those mismatches over the attributes both products have.
- **Differs in:** the attributes where the past product doesn't match this one, with its value and ours.
- **Chart:** the past product's actual national weekly sales next to our weekly P50 for this product.

## Step 8 · Ten to review (4:25–5:10) · *responsibility*
**Say:** "These are the ten widest ranges in units. The note at the top explains why that favours big sellers: wide means more units at stake, not a worse forecast."

**Point at #2, the Henley T-shirt:**
- Range **8,098–19,819**.
- Order moves from **9,925 (1:3) to 16,602 (3:1)**: "here the cost choice really matters."
- **Also check:**
  - "big sellers ran about 15% above forecast", which is our known bias on high-volume launches;
  - "campaign launch: week one is least accurate".

**Show** the buyer note and the **Reviewed** tick: "Notes stay in this browser. They never change the model or the ranking."

**Click:** **Portfolio**.

**What the numbers mean**
- **How the ten are chosen:** ranked by the width of the 8-week range in units, P90 − P10 (11,721 wide for the Henley T-shirt).
- **Why "wide" means "big", not "worse":** every product's range is about the same multiple of its central estimate. So the widest ranges belong to the biggest sellers, where the most units are at risk.
- **Order moves 9,925 → 16,602:** the best order at 1:3 costs vs at 3:1 costs. The gap (6,677 units) is how much the decision depends on the cost choice.
- **"Big sellers ran ~15% above forecast":** in historical testing, the top quarter of launches by volume sold more than our P50 (bias −15.27%). Shown for products with a central estimate of 3,000 units or more.
- **"Week one is least accurate":** historical week-1 error (WAPE) was 38%, against about 32–34% for weeks 2–8. Campaign launches reached 46% in week 1.
- **"Unseen material or colour":** that material or colour never appeared among the 1,050 past launches the model trained on. 9 of the 150 products have this; one is in the top ten (#10).
- **"Winterwear: weaker past accuracy":** winterwear had the worst historical score of any subcategory (0.650, WAPE 39.9%).

## Step 9 · Order plan (5:10–5:40) · *usability*
**Point at the plan totals:**
- **3,69,032** planned units.
- About **77,188** expected units short.
- About **40,166** expected units left over.

**Say:** "This is the whole season. Pick products by category or just the ten to review, set costs once for everything, override any line in the table, and export a CSV. Exports are planning records and never place real orders."

**Click:** **Evidence**.

**What the numbers mean**
- **Planned units:** the sum of each selected product's recommended (or overridden) order at the chosen costs.
- **Expected short and left over:** the sum of each product's expected short and expected left over.
- **These are sums, not a combined range.** We don't compute a portfolio-level P10–P90, because adding percentiles across products isn't valid.
- **Expected short is larger than expected left over at 1:1:** demand futures are skewed upward (the upside runs further than the downside), so the average shortfall above the median exceeds the average surplus below it.

## Step 10 · Accuracy & limits (5:40–6:30) · *technical + honesty*
**Point at the three headline numbers:**
- Official score **0.737302** on 338 past launches.
- WAPE **33.88%**.
- Coverage **79.92%**, against an 80% target.

**Say:** "We scored every model on the organiser's official evaluator, using four later quarters the model never trained on. The matched baseline scores 0.621."

**Click** **Show all**: "We list rejected ideas too: sale and festival lifts, Tweedie, seed bagging. An XGBoost blend scored 0.715, but we couldn't reproduce it, so we didn't submit it."

**Point at "Where it is weaker":** "Week one, winterwear, unseen materials or colours, and big sellers. Real results for these 150 launches aren't known yet."

**Click:** **Data**.

**What the numbers mean**
- **How it was tested:** we pretended to be at four past dates (July 2025, October 2025, January 2026, April 2026). At each date the model trained only on launches already complete, then forecast the next quarter's launches. That gave 338 launches and 2,704 product-weeks, scored against what actually sold.
- **WAPE 33.88%:** weighted absolute percentage error, the total of |actual − P50| across all product-weeks divided by total actual units. Lower is better. 33.88% means the weekly misses add up to about 34% of what was actually sold.
- **Coverage 79.92%:** the share of product-weeks where actual sales landed inside P10–P90. The target is 80%; above or below loses points.
- **SIS 1.58:** scaled interval score. For each product-week, the range width plus 10× any amount by which actual sales fell outside the range, averaged and divided by average sales. Lower is better; it rewards ranges that are narrow but still contain the actual.
- **Official score formula:** 0.60 × (1 − WAPE) + 0.25 × (1 − |coverage − 0.80| ÷ 0.80) + 0.15 × (1 − SIS ÷ 4).
  - For the final model: 0.3967 + 0.2497 + 0.0908 = 0.7373.
  - 1.0 would be perfect.
- **Baseline 0.621:** the organiser's simple baseline method under the same test.
- **"Highlighted row" breakdown:** the three parts of the score above for the highlighted model.
- **Statuses:** "Final submission" is what we submitted; "Previous submission" is the CatBoost/LightGBM blend with the lifetime-shape feature; "Earlier submission" is the version before that; "Rejected" ideas scored lower; "Not reproducible" means the score exists but the run can't be recreated.

## Step 11 · Data & method (6:30–6:50) · *trust*
**Click** **Recheck snapshot**: "Every file the app reads is checked against its fingerprint, and the forecasts match our submission exactly, revision 5c7bd11."

**What the numbers mean**
- **Fingerprint (SHA-256 hash):** a unique code computed from each file's exact contents. If any byte changes, the code changes, and the app refuses to load.
- **Snapshot ID (X3-ce3715d6b8):** a code built from all those fingerprints together, naming this exact set of files.
- **Revision 5c7bd11:** the Git commit the research branch started from. The Phase 39 and Phase 40 code that produced these forecasts sits on top of it.
- **1,050 / 123 / four quarters:** the 1,050 past launches used for training, the 123 launches that supply the error paths, and the four later quarters used for testing.

## Step 12 · Close (6:50–7:00)
**Say:** "For each new product, LaunchIQ answers three questions: how much could it sell, how sure are we, and how much should we order given what a shortage or a leftover costs us. The buyer always decides."

---

## Likely questions

| Question | Answer |
|---|---|
| Why is the range so wide? | "Our past error is about 34%, and we report it honestly. Each range runs from about 0.65× to 1.65× its central estimate, so bigger sellers get wider ranges." |
| Why not order the central estimate? | "At equal costs, that's exactly what we order. When costs differ, we order more or less to minimise expected cost." |
| How is the score calculated? | "60% from weekly error (WAPE), 25% from how close coverage is to 80%, and 15% from how wide and well placed the range is (SIS)." |
| What's new in the final model? | "A regional model plus adjustments for launch surprises, category volume, breakout and novel products, and an event-adjusted weekly profile. It improved all 4 test quarters: 0.7124 → 0.7373. It was picked from 738 variants on the same launches, so we expect about 0.733 on new data." |
| Is the improvement significant? | "Against the strongest earlier blend, its confidence interval includes zero, and it was selected on the same historical launches. We say that on the page." |
| Where do the costs come from? | "They're illustrative. The buyer sets the real ratio." |
| Why cluster shares rather than cluster forecasts? | "The task is a national forecast. We use past subcategory sales shares to split it across clusters, and they don't capture separate regional uncertainty." |
| Why is the stockout chance 50% at 1:1? | "At equal costs the best order is the median future, so half the futures sell more than that by design. Raise the shortage cost if that's too risky." |
| What does +0.24 mean? | "It's on the model's log scale: e^0.24 ≈ 1.27, so that attribute lifts this model's estimate by about 27% compared with its average." |
