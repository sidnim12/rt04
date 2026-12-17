# Resume

Read STATE, CHECKLIST, MASTER_PLAN, DECISIONS, DATA_CONTRACTS, BRANCH_SYNC and TEST_EVIDENCE here. Inspect git status -sb, git log -8, git fetch --all --prune and compare upstream revisions. Read applicable AGENTS before editing. Resume first ready task only. Keep organizer pack, evaluator, research outputs and submission immutable. Local checkout has ignored organizer inputs. Release, inference and experiments are separate.

## Local demonstration

See [setup](README.md) for startup and troubleshooting. Source entry points are launchiq/api.py, snapshot.py, decisions.py, intake.py, ui/src/main.tsx and domain.ts. The aggregate audit is reproducible via extract_audit.py. The first unimplemented capability is arbitrary inference, pending a fitted producer and authority to integrate it. Keep the verified catalogue active. No scheduled jobs or remote deployment. See [demo](DEMO_GUIDE.md) and [release gates](RELEASE_CHECKLIST.md). The prepared local clone for verification is under ignored .lab/clean and should never be packaged.

## Prototype transfer

Use the branch-specific clone command in [setup](README.md). Local installations, test screenshots, organizer data and ZIP, evaluator, caches and compiled output are intentionally absent from the new commits. Existing tracked demo CSVs remain unchanged on this development branch. The .lab/clean and .lab/publish-check clones are disposable test environments, never application dependencies. No secret or environment configuration is required. Run Uvicorn directly from the checkout root after building ui/.

The next feature is B5. Keep arbitrary-product forecasts off until the model owner provides the fitted inference package and approval. A GitHub branch publication does not authorize a release, hosted deployment, model changes or a new research experiment.
