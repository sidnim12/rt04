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
