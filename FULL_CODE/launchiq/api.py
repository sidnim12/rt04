import json
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .decisions import Policy, history, neighbours, plan
from .intake import preview
from .snapshot import load

app = FastAPI(title="LaunchIQ")
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)
app.add_middleware(GZipMiddleware, minimum_size=1024)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # Do not echo raw invalid values (including NaN and infinity) into JSON.
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Check the snapshot, SKU selection, positive costs and whole-unit overrides."
        },
    )


@app.get("/api/health")
def health():
    return {"status": "online"}


@lru_cache(maxsize=1)
def current():
    try:
        s = load()
        s["history"] = history(s["public"]["products"])
        return s
    except (OSError, ValueError, KeyError, AssertionError) as exc:
        name = (
            Path(exc.filename).name
            if isinstance(exc, OSError) and exc.filename
            else "snapshot"
        )
        raise HTTPException(
            503,
            f"Could not verify {name}. Restore the original R4 pack and tracked candidate files, then retry.",
        ) from exc


def verified(snapshot: str):
    data = current()
    if data["public"]["snapshot"] != snapshot:
        raise HTTPException(409, "Snapshot changed. Refresh the workspace.")
    return data


@app.get("/api/workspace")
def workspace():
    return current()["public"]


@app.get("/api/products/{sku}")
def detail(sku: str, snapshot: str):
    data = verified(snapshot)
    if sku not in data["weekly"]:
        raise HTTPException(404, "Unknown SKU")
    return {
        "snapshot": snapshot,
        "weeks": data["weekly"][sku],
        "matches": neighbours(data["history"], sku),
    }


@app.post("/api/plan")
def calculate(policy: Policy):
    return plan(verified(policy.snapshot), policy)


@app.post("/api/preview")
async def validate_input(request: Request, snapshot: str):
    buf = bytearray()
    async for part in request.stream():
        if len(buf) + len(part) > 262144:
            raise HTTPException(413, "Maximum size is 256 KiB.")
        buf.extend(part)
    try:
        text = buf.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(422, "Use UTF-8 CSV.") from exc
    return preview(verified(snapshot), text)


@app.get("/api/audit")
def audit(snapshot: str):
    verified(snapshot)
    try:
        content = json.loads(Path(__file__).with_name("audit.json").read_text(encoding="utf-8"))
        return {"snapshot": snapshot, **content}
    except (ValueError, OSError) as exc:
        raise HTTPException(503, "Restore launchiq/audit.json from Git.") from exc


@app.post("/api/refresh")
def refresh():
    from sys import modules
    inference = modules.get("launchiq.inference")
    if inference is not None:
        inference.fitted.cache_clear()
    current.cache_clear()
    return {"snapshot": current()["public"]["snapshot"]}


from .forecast_api import register

register(app, current, verified)

dist = Path(__file__).resolve().parents[1] / "ui/dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True))
