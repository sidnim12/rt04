from fastapi.testclient import TestClient

from launchiq.api import app

client = TestClient(app)


def test_health():
    assert client.get("/api/health").json()["status"] == "online"


def test_contract():
    data = client.get("/api/workspace").json()
    assert len(data["products"]) == 150
    assert sum(p["buy"] for p in data["products"]) == 366421
    assert sorted(p["rank"] for p in data["products"] if "rank" in p) == list(
        range(1, 11)
    )
    for p in data["products"]:
        res = client.get(
            "/api/products/" + p["sku_id"], params={"snapshot": data["snapshot"]}
        ).json()
        assert [r["week"] for r in res["weeks"]] == list(range(1, 9))
        assert all(0 <= r["p10"] <= r["p50"] <= r["p90"] for r in res["weeks"])
    assert client.get("/api/products/unknown?snapshot=other").status_code == 409
    assert (
        client.get(
            "/api/products/unknown", params={"snapshot": data["snapshot"]}
        ).status_code
        == 404
    )


def test_decisions():
    import numpy as np

    from decide import read_totals
    from launchiq.api import current
    from launchiq.decisions import allocation
    from purchase import recommend

    s = current()
    ids = list(s["totals"])
    body = {
        "snapshot": s["public"]["snapshot"],
        "shortage": 1,
        "leftover": 1,
        "skus": ids,
    }
    assert sum(p["unseen"] for p in s["public"]["products"]) == 9
    saved = {sku: read_totals(sku) for sku in ids}
    for u, o in [(1, 1), (3, 1), (1, 3), (2, 1), (5, 1)]:
        result = client.post(
            "/api/plan", json={**body, "shortage": u, "leftover": o}
        ).json()
        for order in result["orders"]:
            sku = order["sku"]
            expected = recommend(saved[sku], u, o)
            assert order["units"] == expected.units
            assert np.isclose(order["expected_loss"], expected.expected_loss)
            clusters = allocation(s["history"], sku, order["units"])
            assert (
                len(clusters) == 6
                and sum(c["buy_qty"] for c in clusters) == expected.units
            )
    assert recommend([0.5], 1, 1).units == 0
    for bad in [0, -2, True, "1", "nan", "inf", None]:
        assert (
            client.post("/api/plan", json={**body, "shortage": bad}).status_code == 422
        )
    assert client.post("/api/plan", json={**body, "skus": ["fake"]}).status_code == 404
    r = client.post(
        "/api/plan", json={**body, "skus": [ids[0]], "overrides": {ids[0]: 3000}}
    ).json()["orders"][0]
    assert sum(c["buy_qty"] for c in r["allocation"]) == 3000
    assert r["recommended"] == 2739
    detail = client.get(
        "/api/products/" + ids[0], params={"snapshot": body["snapshot"]}
    ).json()
    assert len(detail["matches"]) == 12
    assert all(len(m["curve"]) == 8 for m in detail["matches"])
