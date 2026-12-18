"""Candidate forecast API. Official catalogue state remains read-only."""
import csv
import io

import pandas as pd
from fastapi import HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool

from .intake import preview


def predictor():
    try:
        from .inference import fitted
        return fitted()
    except (ImportError, OSError, ValueError, KeyError) as exc:
        raise HTTPException(503, "Install model dependencies and run python -m launchiq.train to provision the verified Phase 6 candidate.") from exc


def register(app, current, verified):
    @app.get("/api/ready")
    def ready():
        snapshot = current()["public"]["snapshot"]
        predictor()
        return {"snapshot": snapshot, "inference": "phase6-season-sub", "ready": True}

    @app.post("/api/v1/forecast")
    async def forecast(request: Request, snapshot: str, shortage: float = Query(1, gt=0, le=1e12),
                       leftover: float = Query(1, gt=0, le=1e12)):
        buf = bytearray()
        async for chunk in request.stream():
            buf.extend(chunk)
            if len(buf) > 262144:
                raise HTTPException(413, "Maximum size is 256 KiB.")
        try:
            text = buf.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(422, "Use UTF-8 CSV.") from exc

        def generate():
            state = verified(snapshot)
            validation = preview(state, text)
            if any(row["errors"] for row in validation["rows"]):
                raise HTTPException(422, detail=validation["rows"])
            products = pd.DataFrame(list(csv.DictReader(io.StringIO(text)))).apply(lambda col: col.str.strip())
            products.sku_id = products.sku_id.str.upper()
            for col in ["price_inr", "launch_month", "marketing_spend_flag"]:
                products[col] = pd.to_numeric(products[col])
            result = predictor().predict(products, state["history"], shortage, leftover)
            return {"model": "phase6-season-sub", "snapshot": snapshot, "products": result}

        return await run_in_threadpool(generate)
