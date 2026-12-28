"""Explicit live or offline evaluation; no invented performance numbers."""

import argparse
import json
from pathlib import Path

from .agent import resolve

CASES = [
    ("HTTP 401 authentication error", "auth"),
    ("HTTP 429 rate limit", "rate"),
    ("HTTP 529 overload", "overload"),
    ("HTTP 400 invalid schema", "schema"),
    ("HTTP 408 timeout", "timeout"),
    ("How do tool calling tool_result blocks work?", "tools"),
    ("How do I measure evaluation accuracy?", "evaluation"),
    ("How do I redact credentials for privacy?", "privacy"),
    ("zxqv unknown issue", None),
]


def matches(result, expected):
    """Count deliberate escalations only. Service failures cannot earn credit."""
    if expected is None:
        return result["escalate"] and result["reason"] in {
            "model_escalation",
            "local_lookup",
        }
    return not result["escalate"] and expected in result["citations"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--live", action="store_true")
    p.add_argument("--out", type=Path, default=Path("results/evaluation.json"))
    a = p.parse_args()
    rows = []
    for question, expected in CASES:
        r = resolve(question, a.live)
        rows.append(
            {
                "question": question,
                "expected_source": expected,
                "source_or_escalation_match": matches(r, expected),
                **r,
            }
        )
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(rows, indent=2))
    print(
        json.dumps(
            {
                "mode": "live" if a.live else "offline_demo",
                "cases": len(rows),
                "matches": sum(r["source_or_escalation_match"] for r in rows),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
