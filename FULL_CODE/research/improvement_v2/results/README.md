# Experiment results

Use `runs/<experiment-id>/<run-id>/` for new predictions, metrics, logs and plots. Run IDs use a UTC timestamp and an attempt number. Retries get a new run ID so earlier evidence remains intact. [Local ignore rules](.gitignore) keep large run files out of routine staging.

Keep a small reviewable manifest for each completed run under `manifests/<experiment-id>/<run-id>.md`. Record the run files and their hashes, OS and dependency versions, command, configuration, revision and input fingerprints. Record where to recover artifacts, and identify files that are local-only. Use the experiment log to point to the manifest and the summary. Reference historical evidence in place and preserve its bytes.
