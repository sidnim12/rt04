# LaunchIQ frontend

LaunchIQ uses the adopted Phase 39 release from this checkout. The FastAPI loader checks source fingerprints, forecast and driver keys, all saved buy policies and allocation totals before serving the catalogue. The weekly forecast and allocation must match the files in `../submission/`.

From `FULL_CODE/` in the extracted archive, place the original organizer pack files using `python -m launchiq.provision PATH_TO_ORGANIZER_PACK.zip` if the data pack is missing. Then install dependencies and start the app:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r launchiq/requirements.txt
npm.cmd --prefix ui ci
npm.cmd --prefix ui run build
.\.venv\Scripts\python.exe -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8041
```

Open http://127.0.0.1:8041/. Use Node 24 for the locked frontend dependencies. To work on frontend code, keep the API running and start Vite in a second terminal:

```powershell
npm.cmd --prefix ui run dev -- --host 127.0.0.1
```

Open the Vite URL (normally http://127.0.0.1:5173/). Set `LAUNCHIQ_API_TARGET` before starting Vite if the API uses a different port. If catalogue data cannot load, verify the backend's `/api/workspace` endpoint.

To build and check the frontend:

```powershell
npm.cmd --prefix ui run build
npm.cmd --prefix ui run lint
$env:LAUNCHIQ_TEST_URL = 'http://127.0.0.1:5173'
npm.cmd --prefix ui test
```

The tests use an already running frontend and API when `LAUNCHIQ_TEST_URL` is supplied. A static production deployment must route `/api` to a compatible LaunchIQ API on the same origin.
