"""Curated local runbook, no network or execution tools."""

import re

DOCS = {
    "auth": (
        "Authentication",
        "HTTP 401: check the API key is present, valid, and sent using the SDK. Never paste secrets into tickets. Rotate exposed keys.",
    ),
    "rate": (
        "Rate limits",
        "HTTP 429: respect Retry-After when present; use bounded exponential backoff with jitter. Reduce concurrency and request size.",
    ),
    "overload": (
        "Service availability",
        "HTTP 529 or 503: retry transient failures with bounded backoff; escalate persistent outages. Avoid infinite retries.",
    ),
    "schema": (
        "Request validation",
        "HTTP 400: inspect request schema, model identifier, token limits and tool input types. Do not retry unchanged invalid requests.",
    ),
    "tools": (
        "Tool calling",
        "Append the assistant tool_use blocks, execute allowlisted tools, and return tool_result blocks with matching tool_use_id values. Bound the number of turns.",
    ),
    "evaluation": (
        "Evaluation",
        "Use held-out cases with known answers; track task success, citation correctness, escalation, latency and token usage. Separate mocked tests from live results.",
    ),
    "privacy": (
        "Privacy",
        "Minimize submitted data. Redact credentials and personal information. Use approved data sources and retention settings.",
    ),
    "timeout": (
        "Timeouts",
        "Use explicit timeouts, bounded retries and cancellation. Escalate repeated failures and record request identifiers without secrets.",
    ),
}
STOP_WORDS = set(
    "a an and are do does for how http i in is it my of or should the this to use what with".split()
)


def search(query):
    words = set(re.findall(r"[a-z0-9]+", query.lower())) - STOP_WORDS
    scored = []
    for key, (title, body) in DOCS.items():
        score = len(
            words
            & set(re.findall(r"[a-z0-9]+", (key + " " + title + " " + body).lower()))
        )
        if score:
            scored.append((score, key, title, body))
    if scored:
        best = max(row[0] for row in scored)
        scored = [row for row in scored if row[0] == best]
    return [
        {"id": k, "title": t, "text": b}
        for _, k, t, b in sorted(scored, reverse=True)[:3]
    ]


def diagnose(status):
    key = {
        401: "auth",
        429: "rate",
        529: "overload",
        503: "overload",
        400: "schema",
        408: "timeout",
    }.get(status)
    if not key:
        return {
            "escalate": True,
            "reason": "Unknown status; collect sanitized request metadata.",
        }
    title, body = DOCS[key]
    return {"id": key, "title": title, "text": body}
