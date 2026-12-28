# ResolveAI

[![CI](https://github.com/sagarmandavkar-UX/ResolveAI/actions/workflows/ci.yml/badge.svg)](https://github.com/sagarmandavkar-UX/ResolveAI/actions/workflows/ci.yml)

ResolveAI is a Python and FastAPI prototype for troubleshooting API integrations. It can look up a status code, cite a local runbook entry, or flag a question for human review.

Try **“My integration returns HTTP 429. Should I retry?”** The offline demo links to the rate-limit guidance and suggests bounded retries. Try **“HTTP 418”** next. The runbook has no matching entry, so the demo flags the case for review. It never opens a ticket.

## Quick start

Use Python 3.11 or 3.12. The default demo runs without an API key.

```bash
git clone https://github.com/sagarmandavkar-UX/ResolveAI.git
cd ResolveAI
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn resolveai.api:app --host 127.0.0.1 --port 8000
```

Open the [demo](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/docs). To try the API from another terminal, run

```bash
curl -s http://127.0.0.1:8000/resolve \
  -H 'Content-Type: application/json' \
  -d '{"question":"HTTP 429","live":false}'
```

## How it works

- **Offline demo** uses a deterministic lookup across eight local runbook entries. It makes no model calls.
- **Live mode** uses the Anthropic Python SDK and the Claude Messages API. Claude can call `search_docs` or `diagnose_status` and then `submit_resolution`. The loop allows six model turns.
- **Citation checks** accept only source IDs returned in earlier turns. This verifies the source was available to the model. A reviewer still needs to check whether the source supports the advice.
- **Human review** is a response flag. Invalid submissions, provider failures and exhausted turns each have a distinct reason code.

For live mode, set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in the server environment, set `RESOLVEAI_ENABLE_LIVE=1`, restart the server, and select live mode in the UI. Live requests incur charges. The CLI uses its own explicit `--live` flag.

Keep the server local and use synthetic examples. Redaction is best effort. Never submit secrets or private data. Public deployment would require authentication, quotas, budget limits and abuse monitoring.

## Tests and evaluation

```bash
python -m pytest -q
python -m resolveai.evaluate
```

The test suite exercises the API, tool calls, redaction, citation rules and fallback behavior. A mock HTTP transport exercises the real SDK without contacting Anthropic. The [offline evaluation](evidence/offline-evaluation.json) matched the expected source or escalation on 9 of 9 curated cases. This measures runbook routing only. Live Claude answer quality is unverified.

To run a paid evaluation with configured credentials, use `python -m resolveai.evaluate --live --out results/live.json`. Review the answers alongside their citations, latency, token use and escalation reasons.

## Claude Code Skills

These optional development aids run separately from the FastAPI agent.

| Skill | Use |
| --- | --- |
| [api-troubleshooter](.claude/skills/api-troubleshooter/SKILL.md) | Diagnose a synthetic API failure and outline a reproduction plan. |
| [llm-evaluator](.claude/skills/llm-evaluator/SKILL.md) | Design a rubric and check a set of answers against it. |
| [architecture-reviewer](.claude/skills/architecture-reviewer/SKILL.md) | Review tool boundaries, failure handling and deployment risks. |

[Architecture](docs/architecture.md) · [Integration guide](docs/integration.md) · [Troubleshooting](docs/troubleshooting.md) · [Skill validation checklist](docs/skill-validation.md) · [Dockerfile](Dockerfile)

ResolveAI is an independent portfolio project.
