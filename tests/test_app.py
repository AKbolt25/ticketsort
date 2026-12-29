import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import rules
from app.main import app

GOOD = {"category": "refund", "urgent": True, "language": "english", "summary": "Wants a refund.", "reply": "Thank you."}


def tool_answer(answer):
    return httpx.Response(200, json={"content": [{"type": "text", "text": "ok"}, {"type": "tool_use", "input": answer}]})


@pytest.fixture
def sort(monkeypatch):
    """Send one ticket while the AI service is replaced by `handler`."""

    def run(handler=None, text="hello", key="test-key"):
        monkeypatch.setenv("ANTHROPIC_API_KEY", key)
        with TestClient(app) as client:
            app.state.http = httpx.AsyncClient(transport=httpx.MockTransport(handler or (lambda _: tool_answer(GOOD))))
            return client.post("/api/triage", json={"text": text})

    return run


def test_ai_answer_is_used(sort):
    seen = {}

    def handler(request):
        seen.update(json.loads(request.content), key=request.headers["x-api-key"])
        return tool_answer(GOOD)

    assert sort(handler, "Where is my refund").json() == GOOD | {"source": "ai"}
    assert seen["key"] == "test-key"
    assert "Where is my refund" in seen["messages"][0]["content"]
    assert seen["tool_choice"]["name"] == seen["tools"][0]["name"]


def timeout(_):
    raise httpx.ReadTimeout("slow")


@pytest.mark.parametrize(
    "handler",
    [
        timeout,
        lambda _: httpx.Response(529),
        lambda _: httpx.Response(200, text="not json"),
        lambda _: httpx.Response(200, json={"content": []}),
        lambda _: tool_answer(GOOD | {"category": "made up"}),
    ],
    ids=["timeout", "overloaded", "not json", "no answer", "unknown category"],
)
def test_falls_back_to_rules(sort, handler):
    result = sort(handler, "my refund please").json()
    assert (result["source"], result["category"]) == ("rules", "refund")


def test_no_key_never_calls_the_service(sort):
    def handler(_):
        pytest.fail("called the AI service without a key")

    assert sort(handler, key="").json()["source"] == "rules"


@pytest.mark.parametrize("text", ["", "   ", "x" * 4001])
def test_bad_input_is_refused(sort, text):
    assert sort(text=text).status_code == 422


@pytest.mark.parametrize(
    "text,language,category",
    [
        ("Where is my parcel", "english", "delivery"),
        ("मेरा पार्सल कहाँ है", "hindi", "delivery"),
        ("Mera parcel kab aayega bhai", "hinglish", "delivery"),
        ("Do you sell hats", "english", "other"),
    ],
)
def test_rules(text, language, category):
    result = rules.classify(text)
    assert (result.language, result.category) == (language, category)
