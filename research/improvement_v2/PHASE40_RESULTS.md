# Phase 40 | Phase 39 release build

[Builder](experiments/V2-P40-001/build_incoming.py) · [Snapshot](experiments/V2-P40-001/build_snapshot.py) · [Registration](experiments/V2-P40-001/README.md)

At the user's direction on 2026-12-18, the Phase 39 leader `breaknovel_v0.5_p1_r1_1_100` replaced the Phase 7 forecast as the submitted and demo forecast.

**Rebuild.** The builder reran the original Phase 17, 30, 32, 33, 38 and 39 functions at the calibration origin, the four historical origins and 2026-07-06. Every historical intermediate matched its archive, with a largest absolute difference of 2.3e-12. Rescored from raw cluster sales with `evaluate.py`, the historical output reproduces 0.737302 (WAPE 33.8778%, coverage 79.9186%, SIS 1.578052). All four periods improved on Phase 7: July 2025 0.7538, October 2025 0.7259, January 2026 0.7295 and April 2026 0.7207.

**Incoming.** The forecast passes `evaluate.py --check-only`. Its national eight-week P50 is 372,854 units, compared with 344,535 for Phase 7. Per-SKU log totals correlate 0.986 with Phase 7. The order at equal costs totals 369,032 units, compared with 344,346. The 369 scenarios per SKU are the 123 calibration error paths applied at offsets of −1, 0 and +1 week, with a market-conditional level shift.

**Buyer outputs.** Orders, review queue and cluster allocation reuse the Phase 6/7 table logic. Drivers still explain the CatBoost and LightGBM base components, which were refitted and asserted equal. Only the final P50 column changed. The review queue keeps nine of its ten products. The Henley T-shirt moved from #1 to #2, and a Women's Cotton Straight Kurta is now #1.

**Weak slices (historical).** Top-quartile bias is −15.27% (Phase 7: −20.85%). Week-1 WAPE is 38.4%, and 46% for campaign launches. Winterwear is the weakest subcategory at 0.650.

**Limits.** The leader was chosen from 738 configurations on the same previously inspected launches, and no registered gate passed. Expect about 0.733 on new data. Hidden performance is unknown. The pipeline uses only organizer data and open-source estimators. The TabPFN idea (51) is not part of it.

**Release checks passed.** 7 Python tests, 19 Playwright tests, UI lint and build, both CLI examples (2,368 and 3,189 units) and the format check with allocation.
