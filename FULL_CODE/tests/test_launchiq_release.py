import csv
from pathlib import Path

from fastapi.testclient import TestClient

from launchiq.api import app
from launchiq.snapshot import SOURCE, csv_fingerprint_matches
from purchase import recommend

ROOT = Path(__file__).resolve().parents[1]


def test_release_api_matches_submission():
    client = TestClient(app)
    result = client.get("/api/workspace")
    assert result.status_code == 200, result.text
    data = result.json()
    assert data["revision"] == SOURCE
    assert data["role"] == "Final submission snapshot"
    assert data["score"] == 0.737302
    assert data["scenarios"] == 369
    assert len(data["products"]) == 150
    assert sum(p["buy"] for p in data["products"]) == 369032
    assert sorted(p["rank"] for p in data["products"] if "rank" in p) == list(range(1, 11))

    sku = "SKU-0LNJNANY"
    query = {"snapshot": data["snapshot"]}
    response = client.get(f"/api/products/{sku}", params=query)
    assert response.status_code == 200
    actual = response.json()["weeks"]
    with (ROOT.parent / "submission/R4_predictions.csv").open(newline="", encoding="utf-8") as file:
        expected = [r for r in csv.DictReader(file) if r["sku_id"] == sku]
    assert len(actual) == len(expected) == 8
    for shown, saved in zip(actual, expected, strict=True):
        assert shown["week"] == int(saved["week_number"])
        assert all(shown[k] == float(saved[k]) for k in ("p10", "p50", "p90"))
    response = client.post("/api/plan", json={**query, "skus": [sku], "shortage": 3, "leftover": 1})
    assert response.status_code == 200, response.text
    order = response.json()["orders"][0]
    assert order["units"] == recommend(order["totals"], 3, 1).units == 3189
    assert sum(row["buy_qty"] for row in order["allocation"]) == order["units"]
    assert client.get(f"/api/products/{sku}", params={"snapshot": "stale"}).status_code == 409


def test_csv_fingerprint_accepts_line_endings_and_rejects_changed_values():
    from hashlib import sha256

    expected = sha256(b"sku,price\r\na,12\r\n").hexdigest()
    assert csv_fingerprint_matches(b"sku,price\na,12\n", expected)
    assert not csv_fingerprint_matches(b"sku,price\na,13\n", expected)
