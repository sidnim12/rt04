from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .decisions import Policy, history, neighbours, plan
from .snapshot import load

app = FastAPI(title="LaunchIQ")
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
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


dist = Path(__file__).resolve().parents[1] / "ui/dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True))
