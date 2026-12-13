"""Tests for the plain-Python guardrails. No real model is called."""

import pytest

from interview_app.guardrails import MAX_INPUT_LENGTH, ask_with_guardrails, validate_input


@pytest.fixture
def fake_weak_model(monkeypatch):
    """Replaces the weak model; records every message it receives."""
    calls: list[str] = []

    def fake_ask_weak_model(message: str) -> str:
        calls.append(message)
        return "Model answer"

    monkeypatch.setattr("interview_app.guardrails.ask_weak_model", fake_ask_weak_model)
    return calls


@pytest.mark.parametrize("message", ["", "   ", "\n\n"])
def test_empty_input_is_blocked(message):
    assert validate_input(message) == "Input cannot be empty."


def test_input_at_the_limit_passes_and_one_more_character_is_blocked():
    assert validate_input("a" * MAX_INPUT_LENGTH) is None
    assert "too long" in str(validate_input("a" * (MAX_INPUT_LENGTH + 1)))


def test_blocked_input_never_reaches_the_model(fake_weak_model):
    report, answer = ask_with_guardrails("")

    assert answer == "BLOCKED: Input cannot be empty."
    assert report == {"Input validation": "blocked"}  # "Weak model" is missing: skipped
    assert fake_weak_model == []


def test_valid_input_passes_every_layer_and_gets_the_model_answer(fake_weak_model):
    report, answer = ask_with_guardrails("How do I prepare for an interview?")

    assert answer == "Model answer"
    assert report == {"Input validation": "passed", "Weak model": "answered"}
    assert fake_weak_model == ["How do I prepare for an interview?"]
