# Troubleshooting
- 401: check server-side credentials and model access. Never log keys.
- 429: reduce request rate; SDK retries transient errors. Avoid unbounded retry loops.
- 400: validate the model identifier and request schema.
- Escalation: inspect the reason field and review the runbook. Provider errors intentionally return a generic message.
- Missing dependencies: install requirements inside a clean virtual environment.
- Offline and mocked results are not live Claude results.
