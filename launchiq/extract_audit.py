"""Extract only historical aggregate metrics from the pinned score audit, without fitting."""

import csv
import io
import json
import subprocess
from pathlib import Path

REVISION = "582ef8e7f62315852c904050a1371db9eaa67b67"


def read(name):
    source = f"{REVISION}:research/improvement_v2/{name}.csv"
    data = subprocess.check_output(["git", "show", source])
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def extract():
    counts = {r["origin"]: int(r["cohort_skus"]) for r in read("MODEL_COMPARISON")}
    result = []
    for table in ["pooled_comparisons", "origin_comparisons"]:
        for r in read("results/score_audit/" + table):
            if r["scope"] not in counts or r["diagnostic"] == "True":
                continue

            def add(name, role, side="treatment", r=r):
                row = {
                    "scope": r["scope"],
                    "launches": counts[r["scope"]],
                    "name": name,
                    "role": role,
                    "evidence": r[side + "_evidence"],
                    "family": r["family"],
                }
                for key in [
                    "primary",
                    "wape",
                    "coverage",
                    "sis",
                    "wape_points",
                    "coverage_points",
                    "interval_points",
                ]:
                    row[key] = float(r[side + "_" + key])
                result.append(row)

            family = r["family"]
            if family == "references":
                if r["baseline"] == "organizer_matched":
                    add("Matched baseline", "Archive", "baseline")
                    add("CatBoost + X3", "Scientific reference")
                elif r["baseline"] == "incumbent_catboost_x3":
                    if r["treatment"] == "team_catboost_lightgbm_x3":
                        add("CatBoost + LightGBM", "Working candidate")
                    elif r["treatment"] == "frozen_catboost_xgboost_x3":
                        add("CatBoost + XGBoost", "Scored only")
            elif family == "V2-P04-003":
                add("Named holiday overlay", "Shortlisted")
            elif r["scope"] == "pooled" and family in (
                "V2-P01-002",
                "V2-P02-001",
                "V2-P03-001",
                "phase4_sales",
            ):
                name = {
                    "V2-P01-002": "Season boundary",
                    "V2-P02-001": "Quarter power",
                    "V2-P03-001": "Rolling X3",
                }.get(family)
                add(
                    name
                    or {
                        "holiday": "Extended holiday history",
                        "partial": "Partial histories",
                    }[r["treatment"]],
                    "Rejected",
                )
    if len(result) != 30:
        raise ValueError("Unexpected audit selection")
    return {"revision": REVISION, "rows": result}


if __name__ == "__main__":
    Path(__file__).with_name("audit.json").write_text(
        json.dumps(extract(), indent=2) + "\n", encoding="utf-8"
    )
