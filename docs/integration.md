# Integration guide
POST `/resolve` with JSON `{"question":"HTTP 429","live":false}`. The response contains answer, citations, escalation flag, reason, tool names, token counts, latency and mode. GET `/docs-source/rate` retrieves the local runbook entry. GET `/health` indicates server readiness and live-mode configuration, not upstream API health.

Use the offline mode to test UI and API contracts without credentials. For a live evaluation, use a synthetic issue and enable live mode only on a trusted local server. A 403 indicates live mode is disabled. Do not treat a suggested resolution as proof that a customer issue was fixed.
