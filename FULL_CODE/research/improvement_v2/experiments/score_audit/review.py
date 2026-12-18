"""Read-only score reconciliation across retained RT-04 experiment artifacts."""

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("research/improvement_v2")
OUT = Path("research/outputs")
ACC, ADV = OUT / "accuracy", OUT / "advanced"
RUNS = ROOT / "results/runs"
ADAPTER = ROOT / "experiments/V2-P00-001"
spec = importlib.util.spec_from_file_location("benchmark_verification", ADAPTER / "verify.py")
benchmark = importlib.util.module_from_spec(spec)
spec.loader.exec_module(benchmark)
pd, np = benchmark.pd, benchmark.np
KEY, Q = benchmark.KEY, benchmark.QUANTILES
METRICS = ["wape", "coverage", "sis"]
PARTS = ["wape_points", "coverage_points", "interval_points"]
COSTS = [(1, 1), (1, 3), (3, 1)]
COST_FIELDS = [f"loss_{u}_{o}" for u, o in COSTS]
ORIGINS = ["2025-07-07", "2025-10-06", "2026-01-05", "2026-04-06"]
FULL = "rolling_338"
FOLDER = {
    "boundary": RUNS / "V2-P01-002/20261216T192000Z-01",
    "power": RUNS / "V2-P02-001/20261216T200700Z-01",
    "refresh": RUNS / "V2-P03-001/20261217T103956Z-01",
    "sales": RUNS / "phase4_sales/screen-01",
    "overlay": RUNS / "V2-P04-003/20261217T105506Z-01",
    "review": RUNS / "V2-P05-001/20261217T112059Z-01",
}


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


class Audit:
    def __init__(self):
        self.sources = {}
        self.measures = {}
        self.pairs = []
        self.limits = []
        self.parity = []
        config = json.loads((ADAPTER / "configuration.json").read_text())
        self.sources.update(benchmark.verify_inputs(config["input_manifest"]))
        self.scorer = benchmark.load_evaluator(config["scorer"])
        expected = dict(W_WAPE=.60, W_COVERAGE=.25, W_INTERVAL=.15,
                        TARGET_COVERAGE=.80, ALPHA=.20, K_INTERVAL=4.0)
        self.constants = {key: getattr(self.scorer, key) for key in expected}
        if self.constants != expected or self.scorer.HORIZON != 8:
            raise ValueError("Official evaluator constants differ from organizer release")
        truth, self.cohorts = benchmark.build_truth(config)
        self.truth = truth.groupby(KEY)["actual_units"].sum().sort_index()
        self.scope_truth = {origin: part.groupby(KEY)["actual_units"].sum().sort_index()
                            for origin, part in truth.groupby("origin")}

    def read(self, path, **kwargs):
        self.sources[str(path).replace("\\", "/")] = digest(path)
        return pd.read_csv(path, **kwargs)

    def file(self, path):
        self.sources[str(path).replace("\\", "/")] = digest(path)
        return path

    def parts(self, wape, coverage, sis):
        ev = self.scorer
        return (ev.W_WAPE * (1 - min(wape, 1.0)),
                ev.W_COVERAGE * max(0.0, 1 - abs(coverage - ev.TARGET_COVERAGE) / ev.TARGET_COVERAGE),
                ev.W_INTERVAL * (1 - min(sis / ev.K_INTERVAL, 1.0)))

    def set(self, family, arm, scope, row, source, status="archived rounded inputs"):
        value = self.measures.setdefault((family, arm, scope), {})
        score = row.get("primary", row.get("score"))
        if pd.notna(score):
            value["primary"] = float(score)
        value.update({k: float(row[k]) for k in METRICS if k in row and pd.notna(row[k])})
        if all(k in value for k in METRICS):
            parts = self.parts(*(value[k] for k in METRICS))
            value.update(zip(PARTS, parts, strict=True))
            value["formula_total"] = sum(parts)
            if "primary" in value and abs(sum(parts) - value["primary"]) > .0000011:
                raise ValueError(f"Official formula mismatch {family}/{arm}/{scope}")
        value.update(score_source=str(source).replace("\\", "/"), score_evidence=status)
        for field in COST_FIELDS:
            archive = field.replace("loss", "cost", 1)
            if archive in row and pd.notna(row[archive]):
                value[field] = float(row[archive])
                value["cost_source"] = str(source).replace("\\", "/")

    def cost(self, family, arm, scope, field, value, source):
        cell = self.measures.setdefault((family, arm, scope), {})
        if pd.notna(value):
            cell[field] = float(value)
            cell["cost_source"] = str(source).replace("\\", "/")

    def raw(self, family, arm, source, reference=None):
        prediction = self.read(source, converters={col: float for col in Q}).set_index(KEY)
        truth = self.truth if reference is None else reference
        if not prediction.index.is_unique or not prediction.index.sort_values().equals(truth.index):
            raise ValueError(f"Exact SKU-week population mismatch {source}")
        frame = self.scorer.validate_submission(prediction[Q].reset_index())
        for c in ("actual", "actual_units"):
            if c in prediction and not np.array_equal(prediction[c], truth.reindex(prediction.index)):
                raise ValueError(f"Embedded truth disagrees {source}")
        scopes = {"pooled": truth}
        for origin, part in self.scope_truth.items():
            if part.index.isin(truth.index).all():
                scopes[origin] = part
        for scope, actual in scopes.items():
            self.raw_scope(family, arm, scope, frame, actual, source)
        return prediction

    def raw_scope(self, family, arm, scope, frame, truth, source):
        scored = self.scorer.score(frame, truth.rename("actual_units").reset_index())
        if scored["n_missing_sku_weeks"] or scored["n_scored_sku_weeks"] != len(truth):
            raise ValueError(f"Official evaluator dropped keys {source}")
        p = frame.set_index(KEY).loc[truth.index]
        y = truth.to_numpy()
        lo, mid, hi = p[Q].to_numpy().T
        w = float(np.abs(y - mid).sum() / y.sum())
        c = float(np.mean((lo <= y) & (y <= hi)))
        s = float(self.scorer.interval_score(lo, hi, y).mean() / y.mean())
        before = self.measures.get((family, arm, scope), {}).get("primary")
        if before is not None:
            self.parity.append(dict(family=family, arm=arm, scope=scope, archived=before,
                                    rescored=scored["primary_score"], delta=scored["primary_score"] - before))
            if abs(scored["primary_score"] - before) > .00000101:
                raise ValueError(f"Archived score discrepancy too large {family}/{arm}/{scope}")
        self.set(family, arm, scope, dict(wape=w, coverage=c, sis=s, primary=scored["primary_score"]),
                 source, "direct official rescore")
        value = self.measures[family, arm, scope]
        if round(value["formula_total"], 6) != scored["primary_score"]:
            raise ValueError("Unrounded formula diverges from scorer")
        value["scored_skus"] = scored["n_scored_skus"]
        value["scored_weeks"] = scored["n_scored_sku_weeks"]

    def pair(self, family, base, treatment, population=FULL, decision="", endpoint="pooled", diagnostic=False):
        self.pairs.append(dict(family=family, baseline=base, treatment=treatment, population=population,
                               decision=decision, endpoint=endpoint, diagnostic=diagnostic))

    def simple_metrics(self, family, path, model="model", period=None, remap=None, **kwargs):
        table = self.read(path, **kwargs)
        for row in table.to_dict("records"):
            scope = row[period] if period else "pooled"
            scope = remap.get(scope, scope) if remap else scope
            self.set(family, row[model], scope, row, path)
        return table

    def alias(self, family, arm, origin_family, origin_arm):
        for (f, a, scope), measure in list(self.measures.items()):
            if (f, a) == (origin_family, origin_arm):
                self.measures[family, arm, scope] = measure.copy()

    def canonical_purchases(self, family, arm, prediction, totals, source):
        from purchase import recommend
        sku_ids = prediction.index.get_level_values("sku_id").unique()
        matrix = np.asarray(totals)
        if matrix.shape != (len(sku_ids), 123) or not np.isfinite(matrix).all() or (matrix < 0).any():
            raise ValueError(f"Invalid eight-week paths {source}")
        observed = self.truth.groupby("sku_id").sum().reindex(sku_ids).to_numpy()
        scopes = {origin: part.index.get_level_values("sku_id").unique() for origin, part in self.scope_truth.items()}
        if family == "V2-P03-001":
            scopes["primary_2026"] = scopes[ORIGINS[2]].union(scopes[ORIGINS[3]])
        scopes["pooled"] = sku_ids
        for u, o in COSTS:
            order = np.asarray([recommend(paths, u, o).units for paths in matrix])
            losses = u * (observed - order).clip(0) + o * (order - observed).clip(0)
            field = f"loss_{u}_{o}"
            for scope, ids in scopes.items():
                value = losses[sku_ids.isin(ids)].mean()
                previous = self.measures.get((family, arm, scope), {}).get(field)
                if previous is not None and abs(previous - value) > 1e-8:
                    raise ValueError(f"Canonical purchase reconciliation mismatch {family}/{arm}/{scope}")
                self.cost(family, arm, scope, field, value, source)


def restore(audit, folder, arm, prediction):
    path = audit.file(folder / f"{arm}_scenarios.npz")
    with np.load(path, allow_pickle=False) as bank:
        ids = prediction.index.get_level_values("sku_id").unique()
        if not ids.equals(pd.Index(bank["sku_ids"])):
            raise ValueError(f"Scenario SKU order mismatch {path}")
        expected = pd.MultiIndex.from_product([ids, range(1, 9)], names=KEY)
        if not prediction.index.equals(expected):
            raise ValueError(f"Incomplete or misordered paths {path}")
        paths = prediction["raw"].to_numpy().reshape(-1, 1, 8) * bank["ratios"]
        if not np.allclose(paths.sum(2), bank["totals"], rtol=1e-13, atol=1e-10):
            raise ValueError(f"Archived scenario totals differ {path}")
        return paths, bank["calibration_sku_ids"]


def modern(a):
    source = ROOT / "MODEL_COMPARISON.csv"
    for row in a.read(source).to_dict("records"):
        archived = {key: row[f"archived_{key}"] for key in ["primary", *METRICS]}
        a.set("references", row["model"], row["origin"], archived, source)
    refs = dict(incumbent_catboost_x3=ADV / "rolling_predictions.csv",
                team_catboost_lightgbm_x3=ACC / "inner_blend.csv",
                frozen_catboost_xgboost_x3=ACC / "frozen_reference.csv")
    for arm, source in refs.items():
        a.raw("references", arm, source)
    a.pair("references", "organizer_matched", "incumbent_catboost_x3", decision="Scientific reference retained")
    for arm, note in [("team_catboost_lightgbm_x3", "Verified working candidate retained"),
                      ("frozen_catboost_xgboost_x3", "Performance archive only, original producer incomplete")]:
        a.pair("references", "incumbent_catboost_x3", arm, decision=note)
    a.pair("references", "team_catboost_lightgbm_x3", "frozen_catboost_xgboost_x3",
           decision="Cross-reference comparison, no promotion")
    for key, family in [("boundary", "V2-P01-002"), ("power", "V2-P02-001")]:
        folder = FOLDER[key]
        source = folder / "metrics.csv"
        archived = a.read(source).query('scope in ["pooled", "origin"]')
        for row in archived.to_dict("records"):
            a.set(family, row["arm"], "pooled" if row["scope"] == "pooled" else row["group"], row, source)
        for arm in ["control", "treatment"]:
            prediction = a.raw(family, arm, folder / f"{arm}_predictions.csv")
            library = folder / f"{arm}_calibration.csv"
            ratios = a.read(library, converters={"ratio": float})["ratio"].to_numpy().reshape(123, 8)
            expected = pd.MultiIndex.from_product([prediction.index.get_level_values(0).unique(), range(1, 9)], names=KEY)
            if not prediction.index.equals(expected):
                raise ValueError(f"Invalid path order {family}")
            totals = (prediction["raw"].to_numpy().reshape(-1, 1, 8) * ratios).sum(axis=2)
            a.canonical_purchases(family, arm, prediction, totals, library)
        a.pair(family, "control", "treatment", decision="Registered screen closed")
        if key == "power":
            for arm in ("control_raw_treatment_x3", "treatment_raw_control_x3"):
                a.pair(family, "control", arm, decision="Crossed-library diagnostic only", diagnostic=True)

    family, folder = "V2-P03-001", FOLDER["refresh"]
    source = folder / "forecast_metrics.csv"
    for row in a.read(source).query('scope in ["pooled", "origin", "primary_2026"]').to_dict("records"):
        a.set(family, row["arm"], row["group"] if row["scope"] == "origin" else row["scope"], row, source)
    for arm, path in [("control", FOLDER["power"] / "control_predictions.csv"), ("refresh", folder / "refresh_predictions.csv")]:
        pred = a.raw(family, arm, path)
        selected = pd.concat([a.scope_truth[x] for x in ORIGINS[2:]]).sort_index()
        a.raw_scope(family, arm, "primary_2026", pred[Q].reset_index(), selected, path)
    source = folder / "purchase_metrics.csv"
    for row in a.read(source).to_dict("records"):
        for arm in ("control", "refresh"):
            a.cost(family, arm, row["origin"], f'loss_{row["shortage_cost"]}_{row["excess_cost"]}',
                   row[f"{arm}_mean_loss"], source)
    a.pair(family, "control", "refresh", endpoint="primary_2026",
           decision="Registered screen closed on affected 2026 panel")

    folder, family = FOLDER["sales"], "phase4_sales"
    metrics = folder / "metrics.csv"
    a.simple_metrics(family, metrics, period="split")
    stored = {}
    for arm in ("control", "holiday", "partial"):
        pred = a.raw(family, arm, folder / f"{arm}.csv")
        paths, donors = restore(a, folder, arm, pred)
        stored[arm] = (pred, paths, donors)
        a.canonical_purchases(family, arm, pred, paths.sum(2), folder / f"{arm}_scenarios.npz")
        if arm != "control":
            a.pair(family, "control", arm, decision="V2-P04-001 closed" if arm == "holiday" else "V2-P04-002 closed")
    family, folder = "V2-P04-003", FOLDER["overlay"]
    a.simple_metrics(family, folder / "metrics.csv", period="split")
    control, control_paths, control_ids = stored["control"]
    holiday, holiday_paths, holiday_ids = stored["holiday"]
    pred = a.raw(family, "holiday_only", folder / "backtest.csv")
    if not (pred.index.equals(control.index) and pred.index.equals(holiday.index)
            and np.array_equal(control_ids, holiday_ids)):
        raise ValueError("Holiday path and calibration donor ordering differs")
    mask = pred["holiday_adjusted"].to_numpy().reshape(-1, 1, 8)
    routed = np.where(mask, holiday_paths, control_paths)
    if not np.allclose(np.quantile(routed, [.1, .5, .9], axis=1).transpose(1, 2, 0).reshape(-1, 3),
                       pred[Q], rtol=1e-13, atol=1e-10):
        raise ValueError("Holiday-only quantiles fail archived scenario reconciliation")
    a.raw(family, "control", FOLDER["sales"] / "control.csv")
    a.canonical_purchases(family, "holiday_only", pred, routed.sum(2), folder / "backtest.csv")
    a.canonical_purchases(family, "control", control, control_paths.sum(2), FOLDER["sales"] / "control_scenarios.npz")
    a.pair(family, "control", "holiday_only", decision="Missed +0.005 gate; retained on feature shortlist")
    a.alias("references", "team_catboost_lightgbm_x3", family, "control")
    a.alias("references", "incumbent_catboost_x3", "V2-P02-001", "control")
    a.alias("V2-P05-001", "width", family, "control")
    a.alias("V2-P05-001", "width_plus_dispersion", family, "control")
    a.pair("V2-P05-001", "width", "width_plus_dispersion", decision="Queue rejected; forecasts and orders identical",
           diagnostic=True)
    a.limits.append(["V2-P01-003", "Candidate reproducibility",
                     "Archive replay had zero forecast change; the later CLI integer rule reconciles buyer outputs."])
    a.limits.append(["V2-P00-001 / V2-P01-001", "Verification and diagnosis",
                     "Reference evidence above; no new model fitted or candidate forecast produced."])


def legacy(a):
    family = "accuracy_screen"
    source = ACC / "comparison.csv"
    table = a.simple_metrics(family, source)
    for row in a.read(ACC / "period_wape.csv").to_dict("records"):
        for origin in ORIGINS:
            if pd.notna(row.get(origin)):
                a.set(family, row["model"], origin, {"wape": row[origin]}, ACC / "period_wape.csv",
                      status="archived WAPE only")
    for arm in table["model"]:
        model = ACC / f"{arm}.csv"
        if model.is_file():
            a.raw(family, arm, model)
        if arm != "incumbent":
            decision = ("Promoted as working candidate" if arm == "inner_blend"
                        else "Legacy screen; prior decision preserved")
            a.pair(family, "incumbent", arm, decision=decision)
    a.pair(family, "inner_blend", "neighbor_curve", decision="Cross-candidate diagnostic", diagnostic=True)

    source = ACC / "knn_sensitivity.csv"
    for row in a.read(source).to_dict("records"):
        arm = f'{row["model"]}_k{row["k"]}'
        a.set("knn_grid", arm, "pooled", row, source)
        a.cost("knn_grid", arm, "pooled", "loss_1_1", row["equal_loss"], source)
        a.pair("knn_grid", "cb", arm, decision="Legacy grid; no promotion")
    a.alias("knn_grid", "cb", "accuracy_screen", "incumbent")

    fold_map = dict(zip(range(2, 6), ORIGINS, strict=True))
    levels = a.read(ADV / "levels.csv")
    for j, level in levels.iterrows():
        family = f"advanced_{j}"
        score = a.simple_metrics(family, ADV / f"scores{j}.csv")
        a.simple_metrics(family, ADV / f"origins{j}.csv", period="fold", remap=fold_map)
        population = FULL if j == 0 else f'stress_{level["field"]}_{level["level"]}'
        paired = dict(x1="gower", adaptive="fixed", gower="prior", recent_local="local", combo="cb")
        for arm in score["model"]:
            if arm != "cb":
                a.pair(family, paired.get(arm, "cb"), arm, population=population,
                       decision="Historical rolling ablation" if j == 0 else "Artificial leave-level-out stress")
        if j == 0:
            a.raw(family, "cb", ADV / "rolling_predictions.csv")
            a.pair(family, "additive", "cb", decision="X3 retained")
            a.pair(family, "sqrt", "cb", decision="X3 retained")
            a.pair(family, "aggregate", "combo", decision="Legacy interaction removal")
            a.pair(family, "no_trend", "combo", decision="Legacy interaction removal")
            a.pair(family, "uniform", "gower", decision="Legacy weighting comparison")
    regret = a.read(ADV / "regret.csv")
    costs = pd.concat([regret.assign(scope="pooled"), regret.assign(scope=regret["fold"].map(fold_map))])
    for (policy, scope, u, o), values in costs.groupby(["policy", "scope", "u", "o"]):
        arm = "base" if policy == "baseline" else policy
        if ("advanced_0", arm, scope) in a.measures:
            a.cost("advanced_0", arm, scope, f"loss_{u}_{o}", values["regret"].mean(), ADV / "regret.csv")

    first = "frozen_week_one"
    for family, filename in [
        (first, "first_week_metrics.csv"),
        ("frozen_launch_volume", "launch_volume_metrics.csv"),
        ("frozen_interval_bounds", "seasonal_folds.csv"),
    ]:
        source = ACC / filename
        b = a.read(source)
        if family == "frozen_interval_bounds":
            b = b.query('group == "all"')
            b = pd.concat([b, a.read(ACC / "seasonal_metrics.csv").query('group == "all"').assign(origin="all")])
        base = "base" if family == "frozen_interval_bounds" else "baseline"
        arm_col = "method" if family == "frozen_interval_bounds" else "model"
        for row in b.to_dict("records"):
            scope = "pooled" if row["origin"] == "all" else row["origin"]
            a.set(family, row[arm_col], scope, row, source)
            if pd.notna(row.get("loss31")):
                a.cost(family, row[arm_col], scope, "loss_3_1", row["loss31"], source)
            if family == "frozen_interval_bounds":
                # This study only changed reported weekly bounds. The underlying frozen orders were fixed.
                value = a.measures[first, "baseline", scope]["loss_3_1"]
                a.cost(family, row[arm_col], scope, "loss_3_1", value, ACC / "first_week_metrics.csv")
        a.raw(family, base, ACC / "frozen_reference.csv")
        for arm in b[arm_col].unique():
            if arm != base:
                a.pair(family, base, arm, decision="Retain frozen control; earlier exploratory screen")
    source = ACC / "first_week_specialist_metrics.csv"
    for row in a.read(source).to_dict("records"):
        a.set(first, row["model"], "pooled", row, source)
        a.cost(first, row["model"], "pooled", "loss_3_1", row["loss31"], source)
        a.pair(first, "baseline", row["model"], decision="Retain frozen control")

    source = Path("research/experiment_results.csv")
    original = a.read(source)
    mapping = {"category": "strict", "sub": "strict", "exact": "sub", "pool": "sub",
               "ordinary": "strict", "weighted": "ordinary", "recent": "weighted", "simple": "weighted",
               "x1": "weighted", "raw": "strict", "log": "raw", "direct": "log", "half": "log",
               "fixed": "log", "adaptive": "fixed", "uncal": "log", "scaled": "log",
               "blend_scaled": "scaled", "x1_scaled": "scaled", "conditional": "scaled", "cqr": "direct"}
    for split, part in original.groupby("split"):
        family, population = "original_" + split, "single_2025_07_107" if split == "dev" else "historical_2026_134"
        for row in part.to_dict("records"):
            a.set(family, row["model"], "pooled", row, source)
            if row["model"] != "strict":
                a.pair(family, mapping[row["model"]], row["model"], population=population,
                       decision="Original exploratory comparison")
        panel = a.scope_truth[ORIGINS[0]] if split == "dev" else pd.concat([a.scope_truth[o] for o in ORIGINS[2:]]).sort_index()
        a.raw(family, "scaled", OUT / f"{split}_predictions.csv", reference=panel)
    source = OUT / "losses.csv"
    for row in a.read(source).to_dict("records"):
        if ("original_" + row["split"], row["policy"], "pooled") in a.measures:
            a.cost("original_" + row["split"], row["policy"], "pooled", f'loss_{row["u"]}_{row["o"]}', row["mean_loss"], source)

    for file, explanation in [
        (ACC / "depth_grid.csv", "Inner selection reports raw WAPE only"),
        (ADV / "sensitivity.csv", "Archived path-count, clipping and scale sensitivity reports primary only"),
        (OUT / "paired.csv", "Original registered pairwise intervals, same model results as experiment_results.csv"),
        (ADV / "pairs.csv", "Advanced pairwise intervals, arms already present in rolling tables"),
        (ADV / "portfolio.csv", "Portfolio policy uses unchanged forecasts"),
        (ADV / "regional_folds.csv", "Allocation-only experiments report regional rather than national forecasting outcomes"),
        (ADV / "queues.csv", "Review-policy metrics use fixed forecasts"),
        (ACC / "seasonal_support.csv", "Support by season and category, without additional candidate forecasts"),
    ]:
        table = a.read(file)
        a.limits.append([str(file).replace("\\", "/"), f"{len(table)} archived rows", explanation])


def comparisons(a):
    rows = []
    fields = [*METRICS, *PARTS, "primary", "formula_total", *COST_FIELDS]
    for pair in a.pairs:
        family, base, treatment = (pair[k] for k in ("family", "baseline", "treatment"))
        scopes = dict.fromkeys([pair["endpoint"], "pooled", *ORIGINS])
        for scope in scopes:
            b, t = (a.measures.get((family, arm, scope), {}) for arm in (base, treatment))
            if not b or not t:
                continue
            values = {}
            for key in fields:
                values[f"baseline_{key}"], values[f"treatment_{key}"] = b.get(key), t.get(key)
                if key in b and key in t:
                    values[f"delta_{key}"] = t[key] - b[key]
                    if key in COST_FIELDS and b[key] > 0:
                        values[f"relative_delta_{key}"] = (t[key] - b[key]) / b[key]
            rows.append(dict(**pair, scope=scope, **values, baseline_evidence=b.get("score_evidence"),
                             treatment_evidence=t.get("score_evidence"), baseline_score_source=b.get("score_source"),
                             treatment_score_source=t.get("score_source"), baseline_cost_source=b.get("cost_source"),
                             treatment_cost_source=t.get("cost_source")))
    rows = pd.DataFrame(rows)
    def count(group):
        origin = group[group["scope"].isin(ORIGINS)]
        out = {}
        for metric, sign in [("primary", 1), ("wape", -1), ("loss_3_1", -1)]:
            values = sign * origin[f"delta_{metric}"].dropna()
            for symbol, predicate in [("better", values.gt(1e-10)), ("worse", values.lt(-1e-10)),
                                      ("flat", values.abs().le(1e-10))]:
                out[f"{metric}_origins_{symbol}"] = int(predicate.sum())
            out[f"{metric}_origins_available"] = len(values)
        return pd.Series(out)
    keys = ["family", "baseline", "treatment", "endpoint"]
    summary = pd.DataFrame([dict(zip(keys, k, strict=True)) | count(g).to_dict()
                            for k, g in rows.groupby(keys, sort=False)])
    return rows.merge(summary, on=keys, validate="many_to_one")


def pareto(a, paired):
    eligible = set()
    full = paired.query('population == "rolling_338" and scope == "pooled" and not diagnostic')
    for p in full.itertuples():
        eligible.update([(p.family, p.treatment), (p.family, p.baseline)])
    official = a.scorer.TARGET_COVERAGE
    rows = []
    for family, arm in sorted(eligible):
        d = a.measures.get((family, arm, "pooled"), {})
        if all(k in d for k in METRICS):
            rows.append(dict(family=family, arm=arm, coverage_deviation=abs(round(d["coverage"], 6) - official),
                             **d))
    rows = pd.DataFrame(rows)
    # Match the official export's precision for dominance to avoid counting sub-rounding artifacts.
    for label, subset, axes in [
        ("forecast_all", rows, ["wape", "coverage_deviation", "sis"]),
        ("forecast_direct", rows.query('score_evidence == "direct official rescore"'),
         ["wape", "coverage_deviation", "sis"]),
        ("forecast_and_purchase_integer", rows.loc[rows["family"].isin(
            ["V2-P01-002", "V2-P02-001", "V2-P03-001", "phase4_sales", "V2-P04-003"])],
         ["wape", "coverage_deviation", "sis", *COST_FIELDS]),
    ]:
        subset = subset.dropna(subset=axes).copy()
        values = subset[axes].to_numpy().round(6)
        for i, x in enumerate(values):
            others = ((values <= x).all(axis=1) & (values < x).any(axis=1)).sum()
            subset.loc[subset.index[i], "dominator_count"] = int(others)
        subset["frontier"] = subset["dominator_count"] == 0
        yield subset.assign(front=label)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    output = parser.parse_args().output
    output.mkdir(parents=True)
    sys.path.insert(0, str(Path.cwd()))
    audit = Audit()
    modern(audit)
    legacy(audit)
    paired = comparisons(audit)
    frontier = pd.concat(pareto(audit, paired), ignore_index=True)
    for name, frame in {
        "pooled_comparisons.csv": paired.loc[paired["scope"].isin(["pooled", "primary_2026"])],
        "origin_comparisons.csv": paired.loc[paired["scope"].isin(ORIGINS)],
        "pareto_fronts.csv": frontier,
        "archive_parity.csv": pd.DataFrame(audit.parity),
        "metric_limits.csv": pd.DataFrame(audit.limits, columns=["study_or_artifact", "record_type", "scope_limit"]),
    }.items():
        frame.to_csv(output / name, index=False, mode="x", float_format="%.12g")
    changes = [name for name, sha in audit.sources.items() if digest(Path(name)) != sha]
    if changes:
        raise ValueError(f"Read-only source fingerprints changed: {changes}")
    with (output / "evidence.json").open("x", encoding="utf-8") as file:
        json.dump(dict(constants=audit.constants, scorer_sha256=digest(Path("evaluate.py")),
                       sources=audit.sources, pair_count=len(audit.pairs), model_fits=0), file, indent=2)
    print(f"{len(audit.pairs)} paired definitions, {len(paired)} scored or partial comparison rows.")
    print(frontier.loc[frontier["frontier"], ["front", "family", "arm", "primary"]].to_string(index=False))


if __name__ == "__main__":
    main()
