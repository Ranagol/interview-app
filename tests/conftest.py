"""Shared test helpers: a fake OpenRouter server, so no test makes a real network call."""

import json

import httpx2
import openai
import pytest

# What the fake model answers by default: a valid set of 5 questions
ANSWER_JSON = json.dumps({"reasoning": None, "questions": ["Q1?", "Q2?", "Q3?", "Q4?", "Q5?"]})


@pytest.fixture
def fake_openrouter(monkeypatch):
    """Replaces the network: records each request body and answers like OpenRouter would.

    Set fake_openrouter.finish_reason = "length" to simulate an answer cut off at max_tokens,
    and fake_openrouter.content to change what the model answers.
    """

    class FakeServer:
        def __init__(self):
            self.requests: list[dict] = []
            self.finish_reason = "stop"
            self.content: str | None = ANSWER_JSON

        def handle(self, request):
            self.requests.append(json.loads(request.content))
            return httpx2.Response(200, json={
                "id": "x", "object": "chat.completion", "created": 0, "model": "test-model",
                "choices": [{"index": 0, "finish_reason": self.finish_reason,
                             "message": {"role": "assistant", "content": self.content}}],
                "usage": {"prompt_tokens": 300, "completion_tokens": 42, "total_tokens": 342},
            })

    server = FakeServer()
    real_openai = openai.OpenAI

    def fake_client(**kwargs):
        transport = httpx2.MockTransport(server.handle)
        return real_openai(**kwargs, http_client=httpx2.Client(transport=transport))

    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    monkeypatch.setenv("OPENROUTER_MODEL", "test-model")
    monkeypatch.setenv("OPENROUTER_GUARD_MODEL", "test-guard-model")
    monkeypatch.setenv("OPENROUTER_WEAK_MODEL", "test-weak-model")
    monkeypatch.setenv("OPENROUTER_BASE_URL", "https://example.test/v1")
    monkeypatch.setattr("interview_app.shared.client_creator_be.OpenAI", fake_client)
    return server
