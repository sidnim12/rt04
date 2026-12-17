# Resume and Recovery Handoff

## Checkpoint Recovery
1. Read `docs/ui/STATE.md`, `docs/qa/ISSUE_REGISTER.md`, `docs/qa/REQUIREMENTS_MATRIX.md`, and `docs/ui/TEST_EVIDENCE.md`.
2. Check git state: `git status -sb; git log -8 --oneline; git fetch --all --prune`.
3. Confirm active branch is `amaan/ui-from-testing`. Do not touch `main`, `research/improvement-v2`, `submission/`, `data/`, or `evaluate.py`.
4. Resume the highest-priority `Ready` or `In Progress` issue in `docs/qa/ISSUE_REGISTER.md`.

## Startup
```powershell
.\.venv\Scripts\python.exe -m uvicorn launchiq.api:app --host 127.0.0.1 --port 8040
```
Open `http://127.0.0.1:8040/`. For UI changes, rebuild with `npm.cmd --prefix ui run build` first.

## Scope Guardrails
- Keep arbitrary new-SKU inference disabled until the model owner provides a verified fitted pipeline and calibration package (`B5`).
- Keep `research/outputs/`, `submission/`, `data/`, and `evaluate.py` immutable.
- Local commits only on `amaan/ui-from-testing`; no remote pushes or external deployments.
