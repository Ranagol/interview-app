"""Tests for the LLM settings: validation, and that they really reach the request to OpenRouter."""


import pytest
from pydantic import ValidationError

from interview_app.questions_be import send_request_to_llm
from interview_app.shared.models_be import ModelSettings
from interview_app.shared.prompts_be import ROLE_PROMPT

# --- Choosing the model ---


def test_chosen_model_replaces_the_env_model(fake_openrouter):
    result = send_request_to_llm("Python", "Medium", ROLE_PROMPT, model="openai/gpt-6.1-terra")

    assert fake_openrouter.requests[0]["model"] == "openai/gpt-6.1-terra"
    assert result.model == "openai/gpt-6.1-terra"


def test_without_a_chosen_model_the_env_model_is_used(fake_openrouter):
    result = send_request_to_llm("Python", "Medium", ROLE_PROMPT)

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
    send_request_to_llm("Python", "Easy", ROLE_PROMPT)

    body = fake_openrouter.requests[0]
    assert body["max_tokens"] == 2000  # same as the Generate page
    assert "reasoning_effort" not in body
    assert "verbosity" not in body
    assert "seed" not in body


def test_custom_settings_are_sent(fake_openrouter):
    settings = ModelSettings(reasoning_effort="high", max_tokens=3000, verbosity="low", seed=42)

    send_request_to_llm("Python", "Easy", ROLE_PROMPT, settings)

    body = fake_openrouter.requests[0]
    assert body["reasoning_effort"] == "high"
    assert body["max_tokens"] == 3000
    assert body["verbosity"] == "low"
    assert body["seed"] == 42


def test_seed_is_not_sent_when_switched_off(fake_openrouter):
    send_request_to_llm("Python", "Easy", ROLE_PROMPT, ModelSettings(seed=None))

    assert "seed" not in fake_openrouter.requests[0]


def test_result_contains_answer_tokens_and_time(fake_openrouter):
    result = send_request_to_llm("Python", "Easy", ROLE_PROMPT)

    assert result.question_set.questions[0] == "Q1?"
    assert result.input_tokens == 300
    assert result.output_tokens == 42
    assert result.model == "test-model"
    assert result.response_time >= 0


def test_cut_off_answer_gives_readable_error(fake_openrouter):
    fake_openrouter.finish_reason = "length"  # the model hit max_tokens

    with pytest.raises(RuntimeError, match="max tokens"):
        send_request_to_llm("Python", "Easy", ROLE_PROMPT, ModelSettings(max_tokens=100))
