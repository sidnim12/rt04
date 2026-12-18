## Phase 41 research branch

The official catalogue uses the frozen Phase 39 snapshot. New product input uses the separately verified Phase 6 model. Follow the setup below, then validate one product or a batch in New product input. Choose costs, generate the candidate forecast, inspect its weeks and cluster buys, and export CSV. For the current evidence and limitations see [Phase 41 report](FULL_CODE/research/improvement_v2/phase41/REPORT.md).

From FULL_CODE with Python 3.12, install requirements-phase41.txt in the virtual environment, provision the original pack, then run the following before starting the server. Training requires a new models/season_sub directory and verifies the expected forecast fingerprint before publishing the fit.

~~~powershell
& $py -m pip install -r requirements-phase41.txt
& $py -m launchiq.train
& $py -m pytest -q
~~~

GET /api/ready checks the fitted model and verified catalogue. POST /api/v1/forecast accepts the same CSV header as intake, with query parameters snapshot, shortage and leftover. Use the snapshot value returned by /api/workspace. The response contains eight ordered quantile triples per SKU, 123 summed demand scenarios, component predictions, calibration deltas, expected costs, comparable IDs and six cluster quantities. The frozen export remains available through export_submission.py.
