"""Tests for the LLM settings: validation, and that they really reach the request to OpenRouter."""

import json

import httpx2
import openai
import pytest
from pydantic import ValidationError

from interview_app.models import ModelSettings
from interview_app.prompts import ROLE_PROMPT
from interview_app.question_generator import run_generation

ANSWER_JSON = json.dumps({"reasoning": None, "questions": ["Q1?", "Q2?", "Q3?", "Q4?", "Q5?"]})


@pytest.fixture
def fake_openrouter(monkeypatch):
    """Replaces the network: records each request body and answers like OpenRouter would.

    Set fake_openrouter.finish_reason = "length" to simulate an answer cut off at max_tokens.
    """

    class FakeServer:
        def __init__(self):
            self.requests: list[dict] = []
            self.finish_reason = "stop"

        def handle(self, request):
            self.requests.append(json.loads(request.content))
            return httpx2.Response(200, json={
                "id": "x", "object": "chat.completion", "created": 0, "model": "test-model",
                "choices": [{"index": 0, "finish_reason": self.finish_reason,
                             "message": {"role": "assistant", "content": ANSWER_JSON}}],
                "usage": {"prompt_tokens": 300, "completion_tokens": 42, "total_tokens": 342},
            })

    server = FakeServer()
    real_openai = openai.OpenAI

    def fake_client(**kwargs):
        transport = httpx2.MockTransport(server.handle)
        return real_openai(**kwargs, http_client=httpx2.Client(transport=transport))

    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    monkeypatch.setenv("OPENROUTER_MODEL", "test-model")
    monkeypatch.setenv("OPENROUTER_BASE_URL", "https://example.test/v1")
    monkeypatch.setattr("interview_app.question_generator.OpenAI", fake_client)
    return server


# --- Choosing the model ---


def test_chosen_model_replaces_the_env_model(fake_openrouter):
    result = run_generation(["Python"], "Medium", ROLE_PROMPT, model="openai/gpt-6.1-terra")

    assert fake_openrouter.requests[0]["model"] == "openai/gpt-6.1-terra"
    assert result.model == "openai/gpt-6.1-terra"


def test_without_a_chosen_model_the_env_model_is_used(fake_openrouter):
    result = run_generation(["Python"], "Medium", ROLE_PROMPT)

    assert fake_openrouter.requests[0]["model"] == "test-model"
    assert result.model == "test-model"


# --- ModelSettings validation ---


def test_settings_have_sensible_defaults():
    settings = ModelSettings()

    assert settings.reasoning_effort == "medium"
    assert settings.max_tokens == 2000
    assert settings.verbosity == "medium"
    assert settings.seed is None


def test_settings_reject_unknown_reasoning_effort():
    with pytest.raises(ValidationError):
        ModelSettings.model_validate({"reasoning_effort": "extreme"})


def test_settings_reject_max_tokens_out_of_range():
    with pytest.raises(ValidationError):
        ModelSettings(max_tokens=50)
    with pytest.raises(ValidationError):
        ModelSettings(max_tokens=100_000)


def test_settings_reject_negative_seed():
    with pytest.raises(ValidationError):
        ModelSettings(seed=-1)


# --- The settings in the actual request ---


def test_default_request_sends_no_custom_settings(fake_openrouter):
    run_generation(["Go"], "Easy", ROLE_PROMPT)

    body = fake_openrouter.requests[0]
    assert body["max_tokens"] == 2000  # same as the Generate page
    assert "reasoning_effort" not in body
    assert "verbosity" not in body
    assert "seed" not in body


def test_custom_settings_are_sent(fake_openrouter):
    settings = ModelSettings(reasoning_effort="high", max_tokens=3000, verbosity="low", seed=42)

    run_generation(["Go"], "Easy", ROLE_PROMPT, settings)

    body = fake_openrouter.requests[0]
    assert body["reasoning_effort"] == "high"
    assert body["max_tokens"] == 3000
    assert body["verbosity"] == "low"
    assert body["seed"] == 42


def test_seed_is_not_sent_when_switched_off(fake_openrouter):
    run_generation(["Go"], "Easy", ROLE_PROMPT, ModelSettings(seed=None))

    assert "seed" not in fake_openrouter.requests[0]


def test_result_contains_answer_tokens_and_time(fake_openrouter):
    result = run_generation(["Go"], "Easy", ROLE_PROMPT)

    assert result.answer.questions[0] == "Q1?"
    assert result.input_tokens == 300
    assert result.output_tokens == 42
    assert result.model == "test-model"
    assert result.seconds >= 0


def test_cut_off_answer_gives_readable_error(fake_openrouter):
    fake_openrouter.finish_reason = "length"  # the model hit max_tokens

    with pytest.raises(RuntimeError, match="max tokens"):
        run_generation(["Go"], "Easy", ROLE_PROMPT, ModelSettings(max_tokens=100))
