# LaunchIQ demo

[Start LaunchIQ](../README.md#run-the-catalogue), then open the verified catalogue.

1. **Forecast.** Open `SKU-0LNJNANY`. Explain that the buyer needs an initial order before the product has any sales history. The chart shows eight weeks of estimated demand. P50 is the central estimate and P10 to P90 is the middle 80% of the model's scenarios.
2. **Evidence.** Open **Drivers** and **Comparables**. CatBoost and LightGBM use launch attributes and calendar features to estimate demand. Driver contributions describe the models' behavior. Similar products give the buyer independent context.
3. **Order.** In the purchase planner, raise the illustrative shortage cost from 1 to 3 with leftover cost held at 1. The recommendation rises from 2,516 to 3,374 units. The demand scenarios stay fixed. Show expected shortages, leftovers, and how the six cluster orders add up to the national order.
4. **Buyer control.** Compare an alternative quantity with the recommendation, check supplier constraints, and show how the buyer can approve and export a decision. Open **Risk review** to explain why wide forecast ranges and weak historical matches need attention.
5. **Validation.** Use **Model insights** to show WAPE (36.55%, lower is better), interval coverage (78.77%, target 80%), and the historical composite (0.712390, higher is better). Model selection used the same historical cohorts. The organizers hold the hidden results. The [rebuild command](../README.md#rebuild-the-competition-submission-from-training) refits both learners and verifies the generated submission.

For a new product, open **New product input** after training and generate an eight-week forecast. This input uses the separately verified Phase 6 model. The competition catalogue uses Phase 7.
