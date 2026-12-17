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
    assert r["recommended_loss"] <= r["expected_loss"]
    detail = client.get(
        "/api/products/" + ids[0], params={"snapshot": body["snapshot"]}
    ).json()
    assert len(detail["matches"]) == 12
    assert all(len(m["curve"]) == 8 for m in detail["matches"])


def test_preview_bounds():
    from launchiq.api import current
    from launchiq.intake import FIELDS

    url = "/api/preview?snapshot=" + current()["public"]["snapshot"]
    for body, status in [(b"bad", 422), (b"\xff", 422), (b"0" * 262145, 413)]:
        assert client.post(url, content=body).status_code == status
    row = (
        "SKU-0LNJNANY,X,apparel,kurtas,Novel,Novel,-2,mid,national_brand,2026-07-07,7,0"
    )
    result = client.post(url, content=",".join(FIELDS) + "\n" + row).json()["rows"][0]
    assert len(result["errors"]) == 3
    assert len(result["warnings"]) == 2


def test_missing_and_corrupt_files(monkeypatch):
    from pathlib import Path

    from launchiq import api

    original = Path.read_bytes
    try:
        for bad in [None, b"bad"]:

            def read(path, bad=bad):
                if path.name == "scenario_totals.csv":
                    if bad is None:
                        raise FileNotFoundError(2, "Missing", str(path))
                    return bad
                return original(path)

            monkeypatch.setattr(Path, "read_bytes", read)
            assert client.post("/api/refresh").status_code == 503
            result = client.get("/api/workspace")
            assert result.status_code == 503 and "Users" not in result.text
    finally:
        monkeypatch.setattr(Path, "read_bytes", original)
        api.current.cache_clear()
    assert client.get("/api/workspace").status_code == 200


def test_totals_and_review():
    import numpy as np

    from decide import read_totals
    from launchiq.api import current

    d = current()["public"]
    widths = {}
    for p in d["products"]:
        q = np.quantile(read_totals(p["sku_id"]), [0.1, 0.5, 0.9])
        np.testing.assert_allclose(q, [p["low"], p["median"], p["high"]])
        widths[p["sku_id"]] = q[2] - q[0]
    ranked = sorted([p for p in d["products"] if "rank" in p], key=lambda p: p["rank"])
    assert [p["sku_id"] for p in ranked] == sorted(
        widths, key=widths.get, reverse=True
    )[:10]
    audit = client.get("/api/audit", params={"snapshot": d["snapshot"]}).json()
    assert len(audit["rows"]) == 30
    candidate = next(
        r
        for r in audit["rows"]
        if r["scope"] == "pooled" and r["role"] == "Working candidate"
    )
    assert candidate["primary"] == d["score"]
    assert round(candidate["coverage"], 6) == d["coverage"]


def test_nonfinite_json():
    for value in ["1e999", "NaN", "Infinity"]:
        response = client.post(
            "/api/plan",
            content='{"snapshot":"x","skus":["sku"],"shortage":'
            + value
            + ',"leftover":1}',
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 422


def test_qa_p0_guards():
    import numpy as np

    from launchiq.api import current
    from launchiq.decisions import Policy, plan
    from launchiq.intake import FIELDS

    s = current()
    snap = s["public"]["snapshot"]

    # Zero-demand SKU should not raise ZeroDivisionError in fill_rate.
    first_sku = s["public"]["products"][0]["sku_id"]
    zero_snapshot = {
        **s,
        "totals": {**s["totals"], first_sku: np.zeros(123, dtype=float)},
    }
    res = plan(
        zero_snapshot,
        Policy(snapshot=snap, shortage=1, leftover=1, skus=[first_sku]),
    )
    assert res["orders"][0]["units"] == 0
    assert res["orders"][0]["fill_rate"] == 1.0

    # Missing attributes ('?') in historical donors are separated into missing, not differences/same.
    detail = client.get(
        "/api/products/SKU-8YOMBJFK", params={"snapshot": snap}
    ).json()
    assert any("material" in m["missing"] for m in detail["matches"])
    for m in detail["matches"]:
        assert "?" not in m["differences"].values()

    # Blank trailing lines in CSV preview should not create phantom column-count errors.
    row = "NEW-2,Test,apparel,kurtas,Green,Cotton,450,mid,national_brand,2026-07-06,7,1"
    csv_body = ",".join(FIELDS) + "\n" + row + "\n\n"
    preview_res = client.post("/api/preview?snapshot=" + snap, content=csv_body).json()
    assert len(preview_res["rows"]) == 1
    assert preview_res["rows"][0]["errors"] == []

    # Security headers present on responses.
    health_res = client.get("/api/health")
    assert health_res.headers.get("X-Content-Type-Options") == "nosniff"
