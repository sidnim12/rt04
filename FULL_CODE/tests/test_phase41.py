import csv
import io
from fastapi.testclient import TestClient
import numpy as np
from launchiq.api import app
from launchiq.intake import FIELDS
from launchiq.snapshot import ROOT


def test_fitted_forecast(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = TestClient(app)
    ready = client.get("/api/ready")
    assert ready.status_code == 200, ready.text
    snapshot = ready.json()["snapshot"]
    with (ROOT / "data/new_skus.csv").open(encoding="utf-8-sig") as stream:
        product = next(csv.DictReader(stream))
    product.update(sku_id="NEW-41", material="New fabric")
    body = io.StringIO()
    writer = csv.DictWriter(body, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    writer.writerow(product)
    url = "/api/v1/forecast?snapshot=" + snapshot
    response = client.post(url, content=body.getvalue())
    assert response.status_code == 200, response.text
    assert response.json() == client.post(url, content=body.getvalue()).json()
    result = response.json()["products"][0]
    q = np.array(result["weeks"])
    assert q.shape == (8, 3) and np.isfinite(q).all() and (q >= 0).all() and (np.diff(q) >= 0).all()
    np.testing.assert_allclose(q[:, 1], np.array(result["base"]) + result["calibration_delta"])
    assert len(result["scenario_totals"]) == 123 and sum(result["allocation"].values()) == result["buy"]
    assert client.post(url + "&shortage=-1", content=body.getvalue()).status_code == 422
    assert client.get("/api/products/NEW-41", params={"snapshot": snapshot}).status_code == 404

def test_risk_queue_and_inventory():
    from purchase import recommend
    from launchiq.api import current
    data = current()
    products = data["public"]["products"]
    support = sorted(products, key=lambda p: (-p["analogueDistance"], p["sku_id"]))[:10]
    exposure = sorted(products, key=lambda p: -p["width"])[:10]
    assert {p["sku_id"] for p in support} != {p["sku_id"] for p in exposure}
    for product in support:
        assert product["analogueDistance"] == data["history"]["matches"][product["sku_id"]][0][1]
        totals = data["totals"][product["sku_id"]]
        for u, o in [(1, 1), (3, 1), (1, 3)]:
            order = recommend(totals, u, o)
            # Enumerate every potentially optimal integer, including both ends.
            grid = np.arange(int(np.floor(totals.min())), int(np.ceil(totals.max())) + 1)
            loss = min((u*np.maximum(totals-q,0) + o*np.maximum(q-totals,0)).mean() for q in grid)
            assert abs(loss - order.expected_loss) < 1e-8


def test_unavailable_model(monkeypatch, tmp_path):
    from launchiq import inference
    monkeypatch.setattr(inference, "ROOT", tmp_path)
    inference.fitted.cache_clear()
    client = TestClient(app)
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/ready").status_code == 503
