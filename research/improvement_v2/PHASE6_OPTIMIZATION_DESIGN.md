# Phase 6 design · LightGBM minimum leaf support

**Recommend one controlled screen of LightGBM's minimum leaf support inside the verified 50/50 CatBoost/LightGBM ensemble.** The current pipeline uses `min_child_samples=20` through the pinned LightGBM 4.7.0 default, with 160 trees, 15 leaves, learning rate 0.08 and seed 42. No recoverable team experiment varied this parameter in the 50/50 blend. Greater leaf support may limit splits based on a few similar weekly rows from sparse one-hot categories. It may also smooth away genuine high-demand signals, so the design measures both recent-origin performance and high-volume bias. No numerical gain is established. [Verified model setup](experiments/phase4_sales/run_screen.py#L33) · [Candidate verification](TEAM_CANDIDATE_VERIFICATION.md)

## Prior work and options

| Remaining option | Expected gain and supporting evidence | Complexity and reproducibility | Risk of overfitting validation |
| --- | --- | --- | --- |
| **Controlled LightGBM regularization** | Modest potential with a distinct mechanism. LightGBM already complements CatBoost, and the working blend has a documented weak 2026 profile. Prior CatBoost depth 4 worsened WAPE by 0.91 percentage points, and the five-recipe depth, iterations, rate and L2 search attached to neighbour features selected the incumbent CatBoost settings. These are evidence against repeating that grid. | Low. Change one LightGBM parameter and keep the same two libraries, encoder, explanation code and 50/50 weights. | Low relative to the other options if the grid stays at three settings and selection uses two inner blocks. |
| **Ensemble weight optimization** | Possible small gain. The original July 2024 grid tried CatBoost/XGBoost/LightGBM mixtures with LightGBM weights 0, 0.25 and 0.50 and selected the 50/50 CatBoost/LightGBM blend. It leaves higher LightGBM weights untested. Standalone LightGBM scored 0.6982 against the blend's 0.7022 on the historical panel, so there is limited evidence for a larger shift. | Lowest marginal compute if component outputs are already cached. Historical component curves and the matching X3 bank would need a controlled replay here. A weight change also alters the ratio library and buyer explanations. | Low for a small fixed global grid, higher for period-, category- or volume-specific weights on small cohorts. |
| **Add a complementary learner** | Potentially larger upside with weaker evidence. Standalone XGBoost scored 0.6889 and the earlier equal CatBoost/XGBoost blend scored 0.6928. The stronger 0.715236 frozen reference combines a different CatBoost feature set with XGBoost and has incomplete training provenance. It does not isolate XGBoost's contribution. Direct KNN also trailed boosting. | Medium to high. A new learner adds model selection, calibration, dependencies, explanation and replay work. | Highest if learner, settings and mixing weights are selected together from the same small historical panel. |

The existing working candidate scores 0.702213 with 37.6228% WAPE over 338 historical launches. The earlier research improved pooled WAPE relative to the scientific reference while worsening it in both 2026 cohorts. The shortlist prioritizes a change to a reproducible component with an explicit check for recent-period regressions. [Prior tuning grid](../outputs/accuracy/depth_grid.csv) · [Depth report](../reports/CATBOOST_TUNING_REPORT.md) · [Blend selection code](../src/accuracy_ensemble.py#L38) · [Prior ensemble results](../reports/ENSEMBLE_RESEARCH.md) · [Frozen reference provenance](PERFORMANCE_REFERENCE_PROVENANCE.md)

## Single proposed experiment

Compare `min_child_samples ∈ {20, 40, 80}` in LightGBM. Control is the original implicit default of 20. This parameter governs weekly row support and does not impose a minimum number of distinct SKUs per leaf. Fix CatBoost, the 20 launch features, fold-local one-hot encoding for LightGBM, all other parameters, the log1p objective, unit-space averaging after the clipped inverse, and the 50/50 weights. Retain the original 123-path global X3 construction and calculate each arm's January–April 2025 ratios as `actual / max(raw, 1)`. No early stopping, additional learners, weight search or stacking.

| Inner origin | Target launches, end exclusive | Eligible training SKUs | Target SKUs / launch Mondays | Latest target maturity |
| --- | --- | ---: | ---: | --- |
| 2024-04-01 | 2024-04-01 through 2024-06-30 | 222 | 70 / 12 | 2024-08-19 |
| 2024-07-01 | 2024-07-01 through 2024-10-31 | 295 | 151 / 18 | 2024-12-23 |

1. Fit on complete eight-week trajectories with `launch_date + 56 days <= origin`. Reuse the CatBoost fit within each snapshot. Use only launch-time data and fit the LightGBM column vocabulary on that snapshot's eligible training rows. These cohort counts come from a read-only inventory of organizer records. April targets can enter the July training set after maturity. Both target windows mature before January 6, 2025. [Maturity rule](../src/data.py#L21)
2. Select on **raw weekly WAPE of the blended forecast** on the two inner cohorts. A changed setting must improve pooled inner WAPE by **at least 0.25 percentage points** against 20, with **no worsening in either inner cohort**. Pick the eligible setting with lowest unrounded pooled WAPE, breaking exact ties toward 40. If neither setting qualifies, retain 20 and stop the experiment. Raw WAPE is a screening measure, so the selection leaves the X3 calibration outcomes unused.
3. Freeze the selected parameter and exact inner keys and scores in a hashed selection record before accessing the outer evaluation outcomes. Refit the control at January 6, 2025 and the approved four outer origins. Verify identical 2,704 keys, raw and weekly-quantile parity with the Phase 4 control archive, the four official metrics and signed bias at the same precision, and per-origin and pooled integer purchase mean loss to `1e-9` absolute at 1:1, 1:3 and 3:1. Stop on a parity failure. Use only the chosen challenger in the outer comparison, with its own X3 library from the same 123 calibration launches. [Phase 4 archived control](results/manifests/V2-P04-001/screen-01.md)
4. Score the chosen blend on the same 338 launches and 2,704 rows at the July and October 2025 and January and April 2026 origins. The January–April 2025 labels are reserved for X3, and all four outer cohorts were previously inspected. Use 3,000 paired launch-Monday bootstrap draws stratified by origin, seed 42. Report raw and calibrated performance, signed bias, coverage, SIS, and comparable purchase metrics. A single selected challenger limits repeated selection but supplies no fresh chronological evidence.

### Predefined outer acceptance criteria

All gates apply against the verified 50/50 working candidate:

| Outcome | Required |
| --- | --- |
| Official pooled score | Gain ≥ 0.005 and paired 95% lower bound > 0 |
| Calibrated weekly WAPE | No pooled increase. Each 2026 origin may worsen ≤ 1 percentage point. |
| Weekly uncertainty | Absolute distance from 80% coverage may rise ≤ 1 percentage point. Scaled interval score may rise ≤ 0.05. |
| High-volume safeguard | Increase in absolute signed P50 bias ≤ 2 percentage points in the highest pooled actual-total quartile. Use the same retrospective keys for both arms. Report launch-visible forecast-size slices separately. |
| Realized 3:1 purchase loss | No pooled increase and ≤ 5% relative increase in every outer origin. |
| Realized 1:1 and 1:3 purchase loss | Each pooled increase ≤ 2% relative. |

Use the existing integer purchase rule on the sums of complete eight-week paths. Report the per-origin cost changes, orders, units short, units excess, and total-demand coverage and tail misses. Include launch week, category, and scale diagnostics with counts. A failed gate closes the screen. A pass supports a separate candidate verification proposal and prospective confirmation when new labels exist. The two existing research references retain their roles. [Experiment protocol](EXPERIMENT_PROTOCOL.md) · [Purchase policy](../../purchase.py#L16)

**Proposed ceiling:** one process, four learner threads, **23 fits**, 10 minutes, and 20 MiB. Eight inner fits are two CatBoost and six LightGBM. If a variant qualifies, ten baseline fits across the calibration and four evaluation origins and five additional LightGBM fits complete the comparison using shared CatBoost points. Pin CPython 3.12.12, CatBoost 1.2.10, LightGBM 4.7.0, NumPy 2.5.5 and pandas 3.1.2. Before execution register the command, runner, dependencies, input hashes and source revision. Stop on invalid cohort support, chronology, parity or resource limits. Incoming generation and release are later checkpoints.

## Judging implications

| Criterion | Design evidence and remaining gap |
| --- | --- |
| Problem framing | Evaluate eight-week initial ordering under explicit illustrative shortage and excess costs. |
| Technical soundness | Use a one-parameter ablation, freeze inner selection, require control parity and retain model-specific out-of-time calibration. |
| Hidden split | Apply the official evaluator to historical cohorts. The organizer's hidden results and later fresh chronological outcomes are unavailable. |
| Real-world usability | Require pooled and per-origin buyer loss safeguards. A later candidate replay would refresh the review queue, orders and any linked allocation from one snapshot. |
| Responsibility | Check high-volume underforecasting, preserve both tail diagnostics and distinguish model attributions from X3. |
| Demo | The two-component architecture and buyer API stay compatible. Any later candidate would need recomputed explanations, snapshot checks and a live rehearsal. |

[Judging requirements](../../JUDGING_REQUIREMENTS.md)
