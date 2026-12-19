# LaunchIQ | How many should we buy?

ZENITH ’26 · MLRIT · RT-04 · Team ZE2K26334 · One presenter · Live demonstration

## 1. What the team built

Saffron Retail’s buyer has to commit stock across six store clusters for 150 new products. Each product has zero sales of its own. There is useful history for other launches. The buyer needs to decide how much of that history transfers and which mistake would cost more.

**The strongest demonstration is a controlled comparison.** Hold the product, its launch date and every demand scenario fixed. Change one cost. The order moves by 821 units. The buyer can see what those extra units protect and what risk they introduce.

### From catalogue to order

1. **Learn from past launches.** The organizer’s synthetic catalogue contains 1,200 historical products. 1,050 have observable eight-week launches. At each forecast date the training examples must already have completed those weeks. Product attributes, campaign timing and calendar features are available before launch.
2. **Estimate volume and timing.** CatBoost and LightGBM learn weekly sales patterns. A regional model and adjustments for recent launches, category volume, unusual products and event timing refine the total and its weekly distribution. The React app reads saved forecasts through FastAPI. Changing penalties runs the buying calculation live.
3. **Model errors over time.** Keep each of 123 historical eight-week error patterns together. Use its original timing and two one-week shifts, with adjustments for price, brand and campaign. That makes 369 related scenarios. Weekly percentiles give the national forecast. Sum all eight weeks within each scenario before calculating order quantities. Adding eight weekly medians can give a different answer.
4. **Price each mistake.** For each candidate order, average the cost of missing units and excess units over those totals. The optimal demand percentile is shortage cost divided by the sum of both costs. The code compares the two adjacent whole-unit orders. The buyer can override the result. Historical subcategory sales shares split the chosen quantity across clusters.

### Screen map and rehearsal route

| Screen | What the buyer can do | Stage direction |
|---|---|---|
| Home, About, Buyer trust | Understand the purpose and safeguards | Start on Home. Ignore the preview product. |
| Overview | Inspect 150 launches, starting stock, weekly demand or launch counts and category mix | Use the product count and open the catalogue. |
| Catalogue | Filter by product attributes, campaign or date, sort, or search | Open SKU-0LNJNANY. |
| Demand forecast | Inspect eight weekly estimates, ranges, calendar and order presets | Show the central line and shaded band. |
| Model drivers | Inspect each tree model’s strongest weekly association | Use week one only. |
| Comparables | Compare with 12 similar historical launches | Use one as a reality check. |
| Purchase planner | Set costs, compare risk, override units, check supplier terms and inspect six allocations | Spend the longest here. |
| Ten to review | Inspect named exceptions, reasons and browser-local notes | Show all ten entries and discuss one. |
| Order plan | Select products, inspect totals and export CSV | Show the full equal-cost plan. |
| Accuracy & limits | Inspect historical errors, coverage and period comparisons | Interpret one error and one coverage measure. |
| Data & method | Inspect snapshot provenance and checks | Keep available via the workspace menu for questions. |

The supplier check, overrides, notes, downloads and snapshot recheck are reserve features. I inspected the implementation and opened the supplier panel. I did not execute exports, save notes, test every input or retrain the models.

### Version checks that matter on stage

- The running app on port 8041 showed **344,346**. That build and the old seven-minute script are stale. The current rt04-release workspace tested on port 8043 showed **369,032**, snapshot **X3-6fb49ffeae**, and **2,368** for the kurta. Check these before speaking.
- The ZIP and current workspace share the forecast and allocation CSVs. The official format check passed all 1,200 forecast keys. The allocation has 900 rows. The current workspace also includes an optional buy-plan CSV. The ZIP lacks it and uses a different review method. Use the matching review passage below. Do not claim the newer review logic shipped in that ZIP.
- The current Overview still says “Widest sales ranges” under the ten. The current Risk review page and generator use novelty and other warning signals. Use the detailed page. The drivers tab also calls 369 scenarios past launches and displays a simplified equal-weight explanation. The release README describes a 51.8/48.2 base blend. Avoid quoting the panel’s weights or treating its component explanations as a full decomposition.

## 2. Presentation strategy

**Timing status.** The [RT-04 guide](https://www.zenith2k26.tech/problem-statements/R4.md) requires buy quantities, both cost assumptions, attribute explanations and ten least-confident products. Neither that guide nor the [organizer listing](https://api.unstop.com/hackathons/zenith26-mlr-institute-of-technology-mlrit-hyderabad-1790028) gave a numeric live time limit in the material checked. Seven minutes is the old team script. Ten minutes is the requested rehearsal target. Q&A time remains unconfirmed.

Use the live app as the visual throughout. An optional opening slide can show one blank purchase order reading **150 new products · Sales history 0 · Order quantity ____**. No slide changes during the demonstration. Hold back the second quantity until the jury has a reason to predict its direction.

| Time | Jury question | Rubric |
|---|---|---|
| 0:00–1:30 | Why is a single sales estimate insufficient? | Framing 20% |
| 1:30–3:40 | What evidence exists before launch? | Technical soundness 25% |
| 3:40–6:35 | What would I buy and what could go wrong? | Usability 15% and demo 5% |
| 6:35–8:00 | Which products deserve a second opinion? | Responsibility 15% |
| 8:00–9:30 | What has actually been tested? | Technical evidence and hidden split 20%, scored by organizers |
| 9:30–10:00 | Can I explain the purchase? | Return to the original decision |

The old script’s strongest choices were one product, concrete costs and an honest ending. Keep those. Remove the filter tour, rejected-model list, revision recital and obsolete calibration figures. Give the recovered time to the jury’s prediction, the price of extra stock and the decision to challenge an unfamiliar product.

## 3. Rehearsal script

**Read only the blockquotes.** Italics are actions. Times include navigation and silence. Use the current workspace unless demonstrating the archived ZIP. Pre-open the kurta in a second tab at **/#product/SKU-0LNJNANY**. Keep the planner at 1:1, override blank, and the portfolio on all 150. Have the review list and historical results ready in backup tabs.

### Part A · The first purchase order

#### 0:00–0:40 · 40 seconds | The blank order

*Face the jury. Leave the pointer still. Use the optional slide or Home. Before starting, set the backup tab to Purchase planner → 3:1 for the close. Leave the main tab at 1:1.*

> Imagine you're a retail buyer about to launch 150 new products. None of them has sold a single unit yet. How much inventory would you order?

*Pause for three seconds. Let someone answer if they want to.*

> Let’s make that a little harder. Your supplier needs a number today. The first customer walks in next week. By the time you know what sells, you’ve already committed the money.

#### 0:40–1:30 · 50 seconds | Two buyers

*Show Home. Keep eye contact through the question.*

> Take one off-white kurta. Buy too few and the customer who came in for it leaves empty-handed. Buy too many and you might be marking down a rack of unsold stock just to make room for the next collection.
>
> Suppose two buyers look at last season’s kurtas and agree on how much this one might sell. One can clear leftovers easily. The other has almost no room for unsold stock.
>
> Should they place the same order?

*Pause for two seconds.*

> We built LaunchIQ to help Saffron Retail answer that question. Let me show you.

### Part B · The live buying decision

#### 1:30–2:00 · 30 seconds | Find the product

*Click Open workspace. Point to 150. Click Explore catalogue. In Earliest launch order, select Kavyora Women’s Khadi Anarkali Kurta – Off White. Use the backup tab if sorting differs.*

> Here are all 150 launches across four categories. The buyer can see the season’s starting stock at equal costs. We’ll come back to that plan. First, let’s see whether we can defend even one line of it.
>
> Here’s our kurta. It sells for ₹1,349 and has a campaign scheduled for its first four weeks.

#### 2:00–2:55 · 55 seconds | Separate what might sell from what to buy

*Stay on Demand forecast. Point to Estimated sales, then the range. Trace weeks one to three. Expand Week-by-week numbers and calendar if the chart is hard to read.*

> Our middle estimate is 2,368 units nationally over eight weeks. But look at the range around it. Roughly 1,545 to 3,809. Imagine being responsible for the stock at either end of that range.
>
> The chart shows when demand might arrive. Week one is around 331 units. By week three it’s around 473. The shaded band shows the middle 80 percent of our scenarios for each week. Actual sales can still fall outside it.
>
> A buyer could reasonably ask, “You’ve never sold this kurta. Where did that line come from?”

#### 2:55–3:40 · 45 seconds | Give the buyer a way to challenge it

*Click Model drivers. Stay on Week 1. Point to Product subcategory and Colour. Click Comparables and show the first Rangvali match.*

> We do have experience selling other products. We learn from their launch dates, prices, materials, campaigns and the way sales changed week by week.
>
> Here, one model associates the kurta category with higher first-week sales. The other associates this colour with a lower estimate. That’s a pattern in past data. It doesn’t prove changing the colour would change sales.
>
> And here’s an off-white khadi kurta that actually launched. A buyer can ask whether that comparison makes sense. Selecting it here leaves our forecast unchanged.

#### 3:40–4:30 · 50 seconds | Establish the first order

*Click Purchase planner. Confirm 1:1. Point to Recommended initial order, then stockout chance. Give the jury time to notice 49.9%.*

> Let’s place the order. For this example, every unit we’re short costs us one point. Every unit left over also costs one point. These are illustrative penalties. A retailer would supply its own costs.
>
> With equal penalties, LaunchIQ recommends 2,368 units. There’s a surprising number right below that. In about half our scenarios, we still run short.

*Pause.*

> How can that be a sensible order? Because running short by one unit and running short by a thousand both count as a stockout. The buyer pays for how many units are missing. Leftovers count too.

#### 4:30–5:25 · 55 seconds | Change one assumption

*Keep the 1:1 result visible until the question lands.*

> Now imagine the buyer tells us, “This is a featured launch. For every sale we miss, I’d be willing to carry three leftover units.” Which way should the order move?

*Wait two seconds. Click the 3:1 preset under Cost assumptions. It recalculates automatically. Wait for Active policy 3:1. Point at the number and stop moving the mouse.*

> Three thousand, one hundred and eighty-nine.

*Pause for two seconds.*

> That’s 821 extra kurtas. The customer hasn’t changed. We haven’t sold a single unit or changed our demand forecast. We changed what a mistake costs the buyer.
>
> The chance of running short in our scenarios drops from about one in two to one in four. What did we give up to get there?

#### 5:25–6:10 · 45 seconds | Show the price of protection

*Scroll to Compare orders. Keep “All losses use your 3:1 costs” visible. Trace the first two rows across the Short and Left over columns.*

> Expected shortages fall from 479 units to 170. Expected leftovers rise from 274 to 786. Those extra units need space and cash.
>
> To compare fairly, we’ve priced both orders using the same three-to-one penalties. Keeping the old order would cost about 1,711 points on average. The new order costs about 1,295.
>
> That difference is what the model estimates under our assumptions. We haven’t measured any rupees saved. The buyer can now decide whether that trade is worth making.

#### 6:10–6:35 · 25 seconds | Turn a quantity into a plan

*Point to Split by store cluster and the reconciliation beneath it. Scroll back to Override units and the collapsed supplier check. Leave inputs blank.*

> We split those 3,189 units across six store clusters using past shares for kurtas. The pieces add back to the national order. If a supplier quotes a minimum quantity or a pack size, the buyer can check those terms and test a different quantity before committing.

#### 6:35–7:25 · 50 seconds | Know when to question the model

*Click Ten to review. Use only the passage matching the visible first product. Show the name, SKU and reason. For the current workspace, switch to the ten-row table in the cue card for the final sentence. For the ZIP, scroll through its own list instead.*

**Current workspace · Trailvik · SKU-9QX8XKYN**

> Now we have 149 other decisions. If you had time to investigate just ten, where would you start?
>
> I’d start here, with this navy T-shirt. We have 108 earlier T-shirt launches to learn from. How many used this bamboo blend?

*Pause.*

> Zero. The system can still produce an estimate, but the buyer deserves to know how little direct evidence supports it. I’d ask the merchandising team what they know about customer response to this fabric before signing off.
>
> Each entry gives the buyer a product, a reason to question it and a place to record the decision.

**ZIP alternative · Mint-green cotton kurta · SKU-5SDGH3BC**

> We have 149 other decisions. If we can investigate just ten, where are the most units at stake?
>
> Here’s the mint-green kurta. Its eight-week range goes from about 8,143 to 19,926 units. I’d want a second opinion before committing to an order with that much exposure.
>
> This version ranks the ten widest ranges in units. That tends to put high-volume launches first. It can miss a smaller product made with an unfamiliar material, so we’d also check unfamiliar attributes separately. The reason beside each product gives the buyer a starting point for that conversation.

#### 7:25–8:00 · 35 seconds | Return to the season

*Click Order plan. Confirm 150 selected and 1:1. Point to the kurta row, total and Export plan CSV. Do not download.*

> We’re back at the season plan. Notice that this page has its own equal-cost policy. Our three-to-one experiment on the kurta hasn’t silently changed the whole catalogue.
>
> At equal costs, the starting plan is 369,032 units. The team can select a group, inspect expected shortages and leftovers, and export a line for each product. Before I’d take that plan to a buying meeting, I’d ask one more question. How well did this work in the past?

#### 8:00–8:45 · 45 seconds | Explain the evidence

*Click Accuracy & limits. Point to the period dates. Keep the table collapsed.*

> We turned the clock back four times. At each date we learned from launches whose first eight weeks were already complete, then forecast products launching later.
>
> CatBoost and LightGBM learn the basic sales patterns. Regional demand and the launch calendar help refine how much sells and when.
>
> To capture uncertainty, we took the eight-week mistakes from 123 earlier launches. We also let each pattern arrive a week early or late. That gives us 369 scenarios, all linked to real patterns in the supplied history. We compare orders across those scenarios.

#### 8:45–9:30 · 45 seconds | Give the jury a reason to trust your limits

*Point to the three headline metrics in turn. Move away from the screen for the final sentence.*

> Across 338 historical launches, our absolute weekly errors added up to about 34 percent of actual units sold. Our 80 percent ranges contained actual weekly sales 79.92 percent of the time.
>
> The organizer’s scoring formula combines error, coverage and the quality of those ranges. We scored 0.7373 historically. We used those same periods to choose between versions, so that figure may be optimistic. The hidden result is still unknown.
>
> One weakness matters especially to a buyer. We underestimated the biggest launches by about 15 percent. That’s where I’d ask for another opinion.

#### 9:30–10:00 · 30 seconds | Close the order

*Return to the kurta planner in the backup tab. Show 3:1 with the equal-cost reference. Face the jury. Slow down.*

> So, should those two buyers place the same order?

*Pause.*

> At equal costs, I’d buy 2,368. At three to one, I’d buy 3,189. I can explain those extra 821 units and what I risk if they don’t sell.
>
> That’s what LaunchIQ gives a buyer before the first sale. An order they can defend.

*Stop. Leave the comparison visible for questions.*

## 4. Jury review and rehearsal notes

**Timing check.** Roughly 1,090 spoken words with one review passage. At 125 words per minute that leaves about 75 seconds for clicks, numbers and pauses. This is a pacing estimate, not a timed live rehearsal. Reach the cost change by 4:30 and the results by 8:00. If behind, drop the comparable and the supplier check first.

| Potential weakness | Revision built into the script |
|---|---|
| A rhetorical opener can fall flat | The supplier deadline makes silence useful. If a juror offers a number, say “Let’s see what would make that a good order.” |
| The first three minutes could become a product tour | Follow one identifiable kurta. Show one attribute disagreement and one comparable. |
| A larger order can sound like a sales prediction | Keep the central estimate visible. Pause at the change and show both costs in the same comparison table. |
| A jury may hear “savings” or “guarantee” | Use modeled penalty points, name the extra leftovers and leave rupees out of the loss comparison. |
| A packed review screen hides the human decision | Ask how many bamboo-blend launches exist. Show the full list separately. |
| A metrics-heavy ending can lose nontechnical judges | Explain coverage and error in units, acknowledge selection bias, then return to the purchase order. |

### Questions worth rehearsing

**Why does 3:1 give the 75th percentile?** One more unit avoids three points if demand exceeds stock and costs one point if it sits unsold. The balance occurs when about one quarter of scenarios still run short. We compare the whole units on either side of that threshold.

**How can 49.9% stockout risk coexist with 81.4% fill?** The first counts scenarios with any shortfall. The second measures the share of demand units served across scenarios. A small shortfall counts as a stockout even if most demand is met. The corresponding 3:1 figures are 24.9% and 93.4%.

**What if markdown risk dominates?** Click 1:3. The same kurta falls to 1,903 units. Restore 3:1 for the close. Evaluate the alternatives under one common penalty policy.

**What improved over the previous model?** The historical composite moved from 0.712390 to 0.737302, with WAPE falling from 36.55% to 33.88%. The newer pipeline scored higher in all four periods. The team compared 738 variants using these periods, so a fresh period is needed to measure generalization independently.

**Can you get good coverage just by widening the band?** Yes, which is why the evaluator also penalizes excessive width and misses outside it. The composite weights weekly error skill at 60%, coverage closeness at 25% and interval skill at 15%. The separate jury rubric assigns 20% to the hidden result.

**Why trust 369 scenarios from 123 examples?** Shifting timing tests earlier and later peaks while retaining related weekly errors. It adds no independent observations. Aggregate coverage cannot establish calibration for every material or category. Week one, campaign launches, winterwear and high sellers deserve caution.

**What does the driver chart actually explain?** It shows example contributions inside the base models before later adjustments. In week one the displayed components are 319 and 278 units. The final median is 331. The panel alone cannot reconcile the entire pipeline.

**Are the ten guaranteed to be the worst forecasts?** No. The current list ranks warning signals such as unseen materials or colours, prices outside history, few close matches, model disagreement and historical category error. This is a review heuristic. The packaged ZIP ranks absolute spread, which favors large launches.

**Does this optimize procurement across the company?** Each SKU is optimized separately under a single initial purchase, fixed per-unit penalties and the modeled eight-week demand. Cluster allocation uses historical shares. The supplier panel checks terms for one product. There is no joint budget optimization or measured production ROI. A next test would compare buyer orders and recommendations prospectively using actual margin and markdown costs.

**If the UI stalls**, switch to the prepared planner tab. If the whole server fails, use the comparison table on the cue card and say “These are the saved results from the same kurta demonstration.” Open the local buy-plan CSV for the product list and explanation evidence. Do not describe a saved result as a live calculation.

### Working references

[Challenge](FULL_CODE/PROBLEM_STATEMENT.md) · [Organizer guide and rubric](https://www.zenith2k26.tech/problem-statements/R4.md) · [Earlier script](FULL_CODE/DEMO_SCRIPT.md) · [Rehearsal card](LaunchIQ-Cue-Card.md)

The presentation uses the later release workspace described above. The Phase 7 build in this repository produces different numbers. For the release evidence, see `README.md`, `FULL_CODE/generate.py`, `FULL_CODE/purchase.py`, `FULL_CODE/launchiq/decisions.py` and `submission/R4_buy_plan.csv` in the current release workspace.
