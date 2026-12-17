# Four-minute buyer demonstration

**0:00–0:35 · Overview (`#overview`)**  
Open LaunchIQ. Saffron Retail needs to set a national initial order before a product records its first sale. The first viewport shows the buyer purpose (“Plan your next product launch”), 150 incoming launches (Jul–Sep 2026), 8-week horizon, 366,421 units at equal 1:1 costs, 10 products flagged for review, and the priority review preview with reasons. Technical metrics stay in Model insights.

**0:35–1:25 · Search & Unified Product Decision Workspace (`Ctrl+K` -> `SKU-0LNJNANY`)**  
Press `Ctrl+K`, type `0LNJNANY`, and press Enter. Above the fold, inspect the **Recommended initial order** (2,739 units at 1:1), **Estimated sales (8 weeks)** (2,739 units; range 1,661–4,405 across 123 joint scenarios), the truthful numeric **Range scale**, and the two plain-language explanations: *Why this sales estimate* (top model associations + calendar holidays such as Independence Day in Week 6 and Onam/Raksha Bandhan in Week 8) and *Why this order quantity*. Switch quickly to `3:1` right in the hero (3,759 units) or switch products via the top **Switch product** control. Below the fold, inspect the weekly forecast band and 8-week calendar table.

**1:25–2:15 · Cost Controls, Override & Allocation (`#product/SKU-0LNJNANY/plan`)**  
Open **Purchase planner**. Compare `1:1` (2,739), `3:1` (3,759), and `1:3` (2,079). Type `3000` in **Override units**: note the last valid decision stays visible while editing until **Calculate** is pressed, then shows the exact modeled expected loss delta and updated six-cluster allocation (`3,759` or `3,000` conserved exactly via descriptive historical shares). Click **Export plan CSV** (planning file only; formula-safe).

**2:15–3:05 · Drivers, Comparables & Risk Review**  
Inspect **Model drivers** (Week 1 attributes in buyer language alongside raw CatBoost/LightGBM vs X3 calibration) and **Comparables** (12 eligible mature launches via weighted Gower distance, context only). Open **Risk review** (`#review`) to inspect the top 10 launches ranked by total 8-week interval width, including `#10 SKU-9QX8XKYN` (unseen material/colour), and record a browser-local buyer note.

**3:05–4:00 · Portfolio, Intake Screening & Judge Evidence**  
Show **Portfolio planner** (`#portfolio`), **New product** (`#input`, honest schema screening without arbitrary inference), **Model insights** (`#insights`, switching pooled vs `2026-01-05` to explain cohort WAPE differences), and **Data & methodology** (`#sources`, pinned SHA-256 verification).
