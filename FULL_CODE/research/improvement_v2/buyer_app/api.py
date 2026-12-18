"""Read-only RT-04 buyer readiness API. Run with the repository on PYTHONPATH."""
import csv
import hashlib
import io
import math
from collections import Counter
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from research.src.data import CAT, ALIASES

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "data"
HASHES = {
    "new_skus.csv": "653b083e8ef23d1c438c3985cdb5fc7ea3bd0d968880f7f0aaa46b04aa5a4a56",
    "sku_attributes_history.csv": "bb7a88b8a689eb1dd9a1478e4e7872a5bbe051d4ec3fefb87e94640b10d40f6e",
    "demo/scenario_totals.csv": "a8d196641af47467abbb630ef071053c105b850891f1c4f08a60d8d040641c3a",
}
app = FastAPI(title="RT-04 buyer desk")


def read_verified(name):
    data = (DATA / name).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != HASHES[name]:
        raise ValueError(f"Source mismatch: {name}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


def normalize(value):
    token = value.strip().lower()
    return ALIASES.get(token, token)


def check(row, vocabulary, counts):
    errors, warnings = [], []
    if not row["sku_id"] or counts[row["sku_id"]] != 1:
        errors.append("Product ID is missing or duplicated.")
    if not row["sku_name"].strip():
        warnings.append("Product name is missing. Verify its identity before review.")
    for field in CAT:
        value = normalize(row[field])
        if not value:
            (warnings if field == "material" else errors).append(f"Missing {field}.")
        elif value not in vocabulary[field]:
            warnings.append(f"Unfamiliar {field}: {row[field]}. No matching value in eligible training launches.")
    try:
        price = float(row["price_inr"])
        if not math.isfinite(price) or price <= 0:
            raise ValueError
    except ValueError:
        errors.append("Retail price must be a positive finite number.")
    try:
        launch = date.fromisoformat(row["launch_date"])
        if launch.weekday() or int(row["launch_month"]) != launch.month:
            raise ValueError
    except ValueError:
        errors.append("Check launch date, Monday alignment and launch month.")
    if row["marketing_spend_flag"] not in {"0", "1"}:
        errors.append("Marketing flag must be 0 or 1.")
    return errors, warnings


def interval(values):
    if len(values) != 123 or not all(math.isfinite(v) and v >= 0 for v in values):
        raise ValueError("Invalid demand paths")
    values.sort()
    def percentile(p):
        index = (len(values) - 1) * p
        i = int(index)
        return values[i] + (index-i) * (values[i+1]-values[i])
    return percentile(.1), percentile(.9)


@lru_cache(maxsize=1)
def catalogue():
    products = read_verified("new_skus.csv")
    counts = Counter(p["sku_id"] for p in products)
    history = [h for h in read_verified("sku_attributes_history.csv")
               if date(2023, 7, 3) <= date.fromisoformat(h["launch_date"]) <= date(2026, 7, 6)-timedelta(days=56)]
    vocabulary = {k: {normalize(h[k]) for h in history} for k in CAT}
    ranges = {}
    for record in read_verified("demo/scenario_totals.csv"):
        sku = record.pop("sku_id")
        if sku in ranges:
            raise ValueError("Duplicate scenario record")
        ranges[sku] = interval([float(v) for v in record.values()])
    if set(ranges) != set(counts):
        raise ValueError("Scenario and catalogue IDs differ")
    ranked = sorted(ranges, key=lambda k: (-(ranges[k][1]-ranges[k][0]), k))
    ranks = {sku: i for i, sku in enumerate(ranked[:10], 1)}
    items = []
    for product in products:
        sku = product["sku_id"]
        errors, warnings = check(product, vocabulary, counts)
        low, high = ranges[sku]
        items.append(dict(**product, errors=errors, warnings=warnings,
                          status="Blocked" if errors else "Check details" if warnings else "Ready",
                          low=low, high=high, width=high-low, rank=ranks.get(sku)))
    return {"snapshot": "RT-04 · July 2026", "items":sorted(items,key=lambda p:(p["rank"] or 11,p["sku_name"],p["sku_id"]))}


@app.get("/api/catalogue")
def get_catalogue():
    try:
        return catalogue()
    except (OSError, ValueError, KeyError) as exc:
        raise HTTPException(503, "Catalogue unavailable. Restore the verified catalogue and scenario files, then retry.") from exc


@app.get("/")
def home():
    return FileResponse(HERE / "index.html")


@app.get("/style.css")
def stylesheet():
    return FileResponse(HERE / "style.css")


app.mount("/assets", StaticFiles(directory=HERE / "dist", check_dir=False), name="assets")
