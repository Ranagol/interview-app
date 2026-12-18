"""Tests for the OpenRouter settings: choosing the model, and readable errors for missing .env values."""

import pytest

from interview_app.shared.client_creator_be import create_client, get_model


def test_a_chosen_model_wins_over_the_env_model(monkeypatch):
    monkeypatch.setenv("OPENROUTER_MODEL", "openai/gpt-6-luna")

    assert get_model("anthropic/claude-sonnet-5.5") == "anthropic/claude-sonnet-5.5"


def test_without_a_chosen_model_the_env_model_is_used(monkeypatch):
    monkeypatch.setenv("OPENROUTER_MODEL", "openai/gpt-6-luna")

    assert get_model() == "openai/gpt-6-luna"


def test_missing_env_model_raises_readable_error(monkeypatch):
    monkeypatch.delenv("OPENROUTER_MODEL", raising=False)

    with pytest.raises(RuntimeError, match="OPENROUTER_MODEL"):
        get_model()


def test_missing_key_or_url_raises_readable_error(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    monkeypatch.delenv("OPENROUTER_BASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="OPENROUTER_BASE_URL"):
        create_client()
