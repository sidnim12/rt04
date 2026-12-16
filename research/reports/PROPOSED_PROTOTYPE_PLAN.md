# Prototype proposal · awaiting approval

Keep development on main after approval. Review selected modules individually. Do not merge the research history or move organizer data into Git.

## Proposed flow

~~~text
Catalogue + known calendar + completed launch panels
    → log CatBoost → weekly estimates and attribute contributions
    → calibration library → joint scenarios → national weekly forecast CSV
    → scenario totals → cost-based buy and exposure review
                        → optional six-cluster allocation
~~~

| Boundary | Inputs | Outputs and validation |
|---|---|---|
| Data preparation | Six supplied CSVs, as-of date | Unique SKU-week features and complete historical panels. Reject bad joins. Isolate practice labels |
| Forecast | Available product attributes, age and calendar, mature sales | Nonnegative weekly estimates and signed driver explanations. Record snapshot |
| Calibration | Out-of-time residual library, forecast | Product by scenario by eight weeks. Ordered weekly percentiles. Derive totals before quantiles |
| Purchase | Scenario totals and two positive costs | Integer buy, expected units short and left, probabilities, expected cost. Validate empirical optimum |
| Review | Total range, scenario purchases, novelty and drivers | Ten named products and concrete reasons. Flag unseen levels separately |
| Regional option | National buy and six shares | Integer quantities with exact conservation and explicit fallback |
| Export | Validated predictions and optional split | Check exact official columns, keys, nonnegativity, row count and evaluate.py result |

## Buyer experience

**Required outcomes.** Weekly national forecasts, evaluation evidence, stated costs and one initial buy per product, attribute explanations and ten named uncertain decisions. The dashboard format is a proposal.

**Recommended workflow.** Start with one buyer question, how much to order. Show product name and SKU code, expected total, recommended purchase and units. Open a weekly chart with a labeled central 80% range and a separate distribution of totals. Explain the strongest factors in ordinary language. Let the buyer change shortage and excess costs and see only the order change. Open the review queue and export results. Clearly distinguish synthetic practice, historical holdout and unknown launches.

**Options.** Regional split, accessible light and dark themes, plain-language glossary, keyboard navigation, reduced motion and About with the repository link. Add comparison cards only if users need them.

**Avoid.** A gate or reconstructed-neighbor dependency, unverifiable confidence scores, causal claims, adding weekly p90 values, label leakage and decorative complexity. Do not reuse the earlier demo's interval target.

## Delivery after approval

Use Python, pandas, NumPy and CatBoost. Consider the existing Streamlit shell for display only after the interface decision. Keep training separate from interaction, cache the validated forecast snapshot and recompute only decision outputs during cost changes. Use pytest for data and decisions, the original evaluator for exports and a fresh clone for the release rehearsal. Exercise missing files, invalid cost inputs, unseen attributes, small screens, keyboard access, theme contrast and repeated navigation. Show a failure alongside a success in the live walkthrough.

Keep dates, cost policies, calendars and allocation constraints configurable for on-site surprises. Verify new requirements and Participant Coding Guidelines rule 12 before archiving. Put demo and generator code together in FULL_CODE/, ship the two permitted CSVs under submission/ if allocation is selected, and follow the [release checklist](REQUIREMENTS_TRACEABILITY.md). No application or final archive has been built in this research branch.

## Second-stage decision

Follow [the revised recommendation](FINAL_ARCHITECTURE_RECOMMENDATION.md) if approved. Use main for production changes and testing for product checks. Keep Test independent. Expose two separate review signals, absolute exposure and familiarity. Historical analogues are optional context and should display price mismatches. Keep unknowns visible. Defer automatic family mapping, elapsed-time removal and local calibration. The optional subcategory split must conserve the national buy. Validate any actual procurement costs, replenishment or quantity caps before enabling a budget policy. Recheck AI assistance and coding rules before on-site delivery.
