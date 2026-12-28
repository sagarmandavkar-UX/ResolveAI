from types import SimpleNamespace as N

from fastapi.testclient import TestClient

from resolveai.agent import demo, redact, run
from resolveai.api import app


def block(name, args, i):
    return N(type="tool_use", name=name, input=args, id=str(i))


def response(*blocks):
    return N(content=list(blocks), usage=N(input_tokens=10, output_tokens=5))


def fake(*responses):
    it = iter(responses)
    return N(messages=N(create=lambda **kw: next(it)))


def test_tool_loop():
    r = run(
        "429",
        fake(
            response(block("diagnose_status", {"status": 429}, 1)),
            response(
                block(
                    "submit_resolution",
                    {"answer": "Back off", "citations": ["rate"], "escalate": False},
                    2,
                )
            ),
        ),
        "mock",
    )
    assert not r["escalate"] and r["citations"] == ["rate"] and r["input_tokens"] == 20


def test_fabricated_citation():
    r = run(
        "help",
        fake(
            response(
                block(
                    "submit_resolution",
                    {"answer": "fake", "citations": ["rate"], "escalate": False},
                    1,
                )
            )
        ),
        "mock",
    )
    assert r["escalate"]


def test_provider_failure():
    assert run("help", fake(), "mock")["escalate"]


def test_turn_budget():
    assert (
        run(
            "help",
            fake(response(block("search_docs", {"query": "rate"}, 1))),
            "mock",
            1,
        )["reason"]
        == "turn_budget"
    )


def test_redaction():
    assert "sk-abcdefghijklmnop" not in redact("key sk-abcdefghijklmnop")


def test_offline():
    assert demo("HTTP 429")["citations"] == ["rate"] and demo("zxqv")["escalate"]


def test_api(monkeypatch):
    monkeypatch.delenv("RESOLVEAI_ENABLE_LIVE", raising=False)
    c = TestClient(app)
    assert c.get("/").status_code == 200
    assert c.post("/resolve", json={"question": "401"}).json()["mode"] == "offline_demo"
    assert c.post("/resolve", json={"question": "401", "live": True}).status_code == 403
    assert c.post("/resolve", json={"question": ""}).status_code == 422
    assert c.get("/docs-source/auth").status_code == 200


def test_same_turn_citation_is_unseen():
    calls = response(
        block("diagnose_status", {"status": 429}, 1),
        block(
            "submit_resolution",
            {"answer": "Retry", "citations": ["rate"], "escalate": False},
            2,
        ),
    )
    assert run("HTTP 429", fake(calls), "mock")["reason"] == "invalid_submission"


def test_no_credit_for_failed_requests():
    from resolveai.evaluate import matches

    assert not matches(run("help", fake(), "mock"), None)
    assert not matches({"escalate": True, "citations": ["auth"]}, "auth")


def test_unknown_http_code():
    assert demo("HTTP 418. What should I do?")["escalate"]


def test_offline_cases():
    from resolveai.evaluate import CASES, matches

    for question, expected in CASES:
        result = demo(question)
        assert matches(result, expected), question
        assert result["citations"] == ([expected] if expected else [])


def test_sdk_round_trip():
    """Exercise the real SDK against a local mock transport, without credentials."""
    import json

    import httpx
    from anthropic import Anthropic

    requests = []
    calls = [
        ("diagnose_status", {"status": 429}),
        (
            "submit_resolution",
            {"answer": "Back off", "citations": ["rate"], "escalate": False},
        ),
    ]

    def reply(request):
        index = len(requests)
        requests.append(json.loads(request.content))
        name, args = calls[index]
        return httpx.Response(
            200,
            json={
                "id": f"msg_{index}",
                "type": "message",
                "role": "assistant",
                "model": "mock",
                "content": [
                    {
                        "type": "tool_use",
                        "id": f"call_{index}",
                        "name": name,
                        "input": args,
                    }
                ],
                "stop_reason": "tool_use",
                "stop_sequence": None,
                "usage": {"input_tokens": 10, "output_tokens": 5},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(reply)) as http:
        client = Anthropic(api_key="mock", http_client=http, max_retries=0)
        result = run("HTTP 429", client, "mock")
    assert result["reason"] == "grounded_ids"
    assert len(requests) == 2
    message = requests[1]["messages"][-1]
    assert message["role"] == "user"
    payload = message["content"][0]
    assert payload["type"] == "tool_result" and payload["tool_use_id"] == "call_0"
    assert json.loads(payload["content"])["id"] == "rate"
