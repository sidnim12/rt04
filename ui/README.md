# LaunchIQ frontend

This directory contains the LaunchIQ React UI. It uses the LaunchIQ API for the verified catalogue, forecast evidence and purchasing comparisons. The standalone backend is in the `Test` worktree. The demo API's verified snapshot is separate from the final competition forecast under `submission/` on `main`.

Start the API from the existing `Test` checkout if it is not running:

```powershell
Set-Location 'C:\Siddu\H\My Workspace\rt04-Test'
.\.venv\Scripts\python.exe -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8040
```

In a separate PowerShell window, start the frontend from the root of the `main` checkout:

```powershell
npm.cmd --prefix ui ci
npm.cmd --prefix ui run dev -- --host 127.0.0.1
```

Open the Vite URL (normally http://127.0.0.1:5173/). Use Node 24 for the locked frontend dependencies. Set `LAUNCHIQ_API_TARGET` before starting Vite if the API uses a different port. If catalogue data cannot load, verify the backend's `/api/workspace` endpoint.

To build and check the frontend:

```powershell
npm.cmd --prefix ui run build
npm.cmd --prefix ui run lint
$env:LAUNCHIQ_TEST_URL = 'http://127.0.0.1:5173'
npm.cmd --prefix ui test
```

The tests use an already running frontend and API when `LAUNCHIQ_TEST_URL` is supplied. A static production deployment must route `/api` to a compatible LaunchIQ API on the same origin.
