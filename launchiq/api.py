from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI(title="LaunchIQ")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])


@app.get("/api/health")
def health():
    return {"status": "online"}


dist = Path(__file__).resolve().parents[1] / "ui/dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True))
