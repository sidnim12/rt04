# LaunchIQ demo script (7 minutes)

**Before you start:**
- Build the UI and start the app (see [Run the app](README.md#run-the-app)). It is served at `http://127.0.0.1:8041`.
- Open the browser at full width on the **Home** page.
- In another tab, open the kurta: `#product/SKU-0LNJNANY`.

---

## Step 1 · Home (0:00–0:30) · *framing*
**On screen:** "Know what could sell. Buy with a plan." and the 8-week preview chart.

**Say:** "A buyer has to order stock for a new product before it has sold a single unit. There's no sales history to go on. LaunchIQ uses 1,050 past launches to estimate national sales for the first 8 weeks, shows how wide the uncertainty is, and turns that into an order quantity. The buyer makes the final call."

**Click:** **Open workspace**.

## Step 2 · Overview (0:30–1:05)
**Point at the three headline numbers:**
- 150 incoming products in 4 categories, launching July–September 2026.
- 344,346 units of starting stock at equal costs.
- 10 products flagged for review.

**Say:** "This is the whole launch season at a glance. The chart adds up the central estimates week by week, and you can switch it to show how many products launch each week. Below it is the category mix: mostly apparel, then footwear, home textiles and kitchenware."

**Click:** **Catalogue**.

## Step 3 · Catalogue (1:05–1:20) · *usability*
**Say:** "You can filter all 150 products by category, subcategory, launch date or campaign, sort by widest range or largest order, or search with Ctrl K."

**Click:** **Kavyora Women's Khadi Anarkali Kurta – Off White** (first row).

## Step 4 · Demand forecast (1:20–2:15) · *technical*
**Point at the top card:**
- Estimated sales: **2,516 units** over 8 weeks.
- 80% range: **1,527–4,155**.

**Say:** "2,516 is the central estimate. The range comes from replaying the model's real past errors on this forecast, using 123 earlier launches. That gives 123 possible 8-week totals, and the range covers the middle 80% of them."

**Click** the cost buttons and say what happens:
- **3:1** → order jumps to **3,374**: "If a missed sale costs three times a leftover unit, buy more."
- **1:3** → order drops to **2,044**.
- **1:1** → back to 2,516.

Then explain the chart and the weekly table:
- **Chart:** "The campaign runs weeks 1–4, so sales peak in week 2 and then fade."
- **Open "Week-by-week numbers and calendar":** "Week 1 is 292 units. The calendar column shows the end-of-season sale in weeks 1–4, Independence Day in week 6, and Onam and Raksha Bandhan in week 8."

**Click:** **Model drivers**.

## Step 5 · Model drivers (2:15–3:00) · *technical + responsibility*
**Say:** "Two models make the forecast, CatBoost and LightGBM, and we average them."

**Point at week 1:**
- **CatBoost: Product subcategory +0.24** → "Being a kurta raises its estimate by about 27%. Its forecast is 319."
- **LightGBM: Colour −0.22** → "Off-white lowers its estimate by about 20%. Its forecast is 278."
- **Bottom line:** "The two average to 298, and calibration brings week 1 to 292."

**Click** **Week 6**: "Later weeks are driven mostly by the typical sales curve after launch, which the model learned from how complete product lifetimes sell."

**Say (responsibility):** "These are associations, not causes. A buyer can push back, for example: is off-white really weaker?"

**Click:** **Purchase planner**.

## Step 6 · Purchase planner (3:00–4:00) · *core decision*
**Point at the order card:**
- Recommended order **2,516**.
- Fill **81.4%**, stockout chance **50.4%**.

**Say:** "With equal costs, the best order is the middle of the range. It gives the lowest expected cost: about 507 units short against 300 left over."

**Point at Compare orders:**

| Costs | Order | Expected cost |
|---|---:|---:|
| 1:1 | 2,516 | 807 |
| 3:1 | 3,374 | 1,042 |
| 1:3 | 2,044 | 913 |

**Say:** "Every row is scored under the same costs, so you're comparing like with like."

**Override:**
1. Type **3000** in Override units and click **Calculate**.
2. A **Your plan** row appears showing the higher expected cost.
3. **Say:** "The buyer can override, and the app shows what that override costs."

**Optionally:** open **Check your budget and supplier terms**, the pack-size and minimum-order check.

**Scroll to Split by store cluster:** "The national order is split across 6 store clusters using past sales shares for this subcategory, and the split adds up exactly to the order. That split is our submitted cluster allocation file."

Before moving on, clear the override.

**Click:** **Comparables**.

## Step 7 · Comparables (4:00–4:25) · *responsibility*
**Say:** "These are the 12 most similar past launches. The closest is a Rangvali khadi A-line kurta, also off-white. It differs in having no campaign and a ₹1,749 price. The chart shows how it actually sold against our forecast. Comparables are context only and don't change the forecast. Past sales may also have been capped by stock."

**Click:** **Ten to review** (top shortcut bar).

## Step 8 · Ten to review (4:25–5:10) · *responsibility*
**Say:** "These are the ten widest ranges. Wide means more units are at stake, not a worse forecast."

**Point at #1, the Henley T-shirt:**
- Range **6,356–17,139**.
- Order moves from **8,428 (1:3) to 14,134 (3:1)**: "here the cost choice really matters."
- **Also check:**
  - "big sellers ran about 21% above forecast", which is our known bias on high-volume launches;
  - "campaign launch: week one is least accurate".

**Show** the buyer note and the **Reviewed** tick: "Notes stay in this browser. They never change the model or the ranking."

**Click:** **Order plan**.

## Step 9 · Order plan (5:10–5:40) · *usability*
**Point at the plan totals:**
- **344,346** planned units.
- About **72,213** expected units short.
- About **39,766** expected units left over.

**Say:** "This is the whole season. Pick products by category or just the priority 10, change costs once for everything, and export a CSV. Exports are planning records and never place real orders."

**Click:** **Accuracy & limits**.

## Step 10 · Accuracy & limits (5:40–6:30) · *technical + honesty*
**Point at the three headline numbers:**
- Official score **0.712390** on 338 past launches.
- WAPE **36.55%**.
- Coverage **78.77%**, against an 80% target.

**Say:** "We scored every model on the organiser's official evaluator, using four later quarters the model never trained on. The matched baseline scores 0.621."

**Click** **Show all 16 models**: "We list rejected ideas too: sale and festival lifts, Tweedie, seed bagging. An XGBoost blend scored 0.715, but we couldn't reproduce it, so we didn't submit it."

**Point at "Where the model struggles":** "Week one, winterwear, unseen materials or colours, and big sellers. Real results for these 150 launches aren't known yet."

**Click:** **Data & method** (sidebar ☰).

## Step 11 · Data & method (6:30–6:50) · *trust*
**Click** **Recheck snapshot**: "Every file the app reads is checked against its fingerprint, and the forecasts match our submission exactly, revision e05ab10."

## Step 12 · Close (6:50–7:00)
**Say:** "For each new product, LaunchIQ answers three questions: how much could it sell, how sure are we, and how much should we order given what a shortage or a leftover costs us. The buyer always decides."

---

## Likely questions

| Question | Answer |
|---|---|
| Why is the range so wide? | "Our past error is about 37%, and we report it honestly. Each range runs from about 0.6× to 1.65× its central estimate, so bigger sellers get wider ranges." |
| Why not order the central estimate? | "At equal costs, that's exactly what we order. When costs differ, we order more or less to minimise expected cost." |
| How is the score calculated? | "60% from weekly error (WAPE), 25% from how close coverage is to 80%, and 15% from how wide and well placed the range is (SIS)." |
| What's new in the final model? | "A lifetime sales-shape feature, learned from how products keep selling after week 8. It improved 3 of the 4 test quarters: 0.7105 → 0.7124." |
| Is the improvement significant? | "Its confidence interval includes zero, and October 2025 got slightly worse. We say that on the page." |
| Where do the costs come from? | "They're illustrative. The buyer sets the real ratio." |
| Why cluster shares rather than cluster forecasts? | "The task is a national forecast. We use past subcategory sales shares to split it across clusters, and they don't capture separate regional uncertainty." |
