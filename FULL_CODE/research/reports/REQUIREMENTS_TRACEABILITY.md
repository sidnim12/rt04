# RT-04 requirements and evidence

The [official problem page](https://www.zenith2k26.tech/problem-statements/?id=RT-04) and its [published guide](https://www.zenith2k26.tech/problem-statements/R4.md) were checked. The downloaded guide matched PACK_README.md. Sources also include the local prototype building guidelines PDF, public evaluator, baseline and example CSV. The prior team presentation describes a hypothesis.

| Requirement | Implementation or plan | Validation and status |
|---|---|---|
| Forecast unseen products at launch using pack resources | Catalogue, past sales, store groups and known calendar only | read, features and audit verify all joins. 150 targets have no overlap |
| National week 1 through 8, unique sku_id and week_number, finite nonnegative ordered p10 p50 p90 | submission/R4_predictions.csv | Official check-only passed 1,200 rows. Schema and horizon tests passed |
| Score practice and target an 80% central interval | Unchanged evaluate.py. 60% WAPE component, 25% coverage component, 15% scaled interval component | baseline.json and dev.json. Missing counts zero. Hidden evaluation is organizer-only |
| State both costs and initial buy for each item | new_buys.csv, 1 cost unit per missed and per leftover unit by default, two asymmetric scenarios | Empirical quantile checked against exhaustive toy optimization. Present after approval |
| Explain attributes behind each estimate | new_explanations.csv and new_drivers.csv | SHAP sum verified for 1,200 raw predictions. Present alongside scenario adjustment |
| Name ten least confident items with reasons | review.csv ranks total range in units with cost sensitivity | Ten unique items. Retrospective risk_checks.csv. Explain volume bias |
| Optional allocation across six clusters | submission/R4_cluster_allocation.csv with sku_id, cluster_id, buy_qty | 900 unique rows. Integer sum matches each buy. Fill, shortages and leftovers in regional.csv. Excluded from primary |
| Pack assumptions | Fixed price, campaign weeks 1–4, adequate supply and no returns. No external signals | Feature and observation audit. No official monetary costs or purchasing caps found |
| Modular foundation and readiness for confidential on-site changes | Separate preparation, scoring, uncertainty and decisions. Expose configurable costs and dates | Nine tests and notebook execution. Surprise requirements unknown until on site |
| Preliminary automated functionality and code review | Reproducible command, pinned environment, input hashes, isolated methods | Research rerun. Final clean-clone check pending application approval |
| Jury priorities | Problem framing 20%, technical soundness 25%, hidden split 20%, usability 15%, responsibility 15%, demonstration 5% | Final report, failure analysis and jury preparation cover evidence. Live usability, stability and Q&A pending |
| Version control and exclusions | Track submission CSVs. Ignore data/, models/, .env, .venv/, node_modules/ | Verify tracked paths before release. Research pack is external |
| Event delivery | Fresh clone named teamID_R4.zip with own README.md, submission/, FULL_CODE/ containing all demo and generation code, .gitignore and optional LICENSE only at top level | Planned after approval. Include setup, data placement and model training, omit practice CSV from event bundle. Separate Participant Coding Guidelines rule 12 was referenced but its full text was unavailable for independent verification |

No event archive, hidden scoring or production integration was performed. The prototype guidelines encourage preparation and require adaptability. They do not prescribe a model family.
