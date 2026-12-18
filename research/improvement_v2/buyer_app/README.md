# Buyer readiness and review

From the repository root, use a Python environment with NumPy, pandas, FastAPI and Uvicorn. Place the organizer's original `new_skus.csv` and `sku_attributes_history.csv` in `data/`. The verified scenario totals are included in `data/demo/`.

```powershell
python -m pip install numpy==2.5.3 pandas==2.3.3 fastapi==0.115.6 uvicorn==0.34.0
cd research/improvement_v2/buyer_app
npm ci
npm run build
cd ../../..
python -B -m uvicorn research.improvement_v2.buyer_app.api:app --host 127.0.0.1 --port 8765
```

Open http://127.0.0.1:8765/. This read-only view uses the July 2026 national catalogue. Search within the selected tab and select a product to inspect its input checks and demand range. The server checks source hashes on load, calculates total-demand percentiles from 123 paths and ranks width descending with SKU ID as the tie-breaker. Source replacement requires a verified snapshot update and server restart. No order or buyer approval is created by selecting a row.
