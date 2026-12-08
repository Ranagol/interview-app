import pytest

from interview_app.prompts import (
    COT_PROMPT,
    FEW_SHOT_PROMPT,
    QUESTIONS_MARKER,
    ROLE_PROMPT,
    SELF_CRITIQUE_PROMPT,
    ZERO_SHOT_PROMPT,
)
from interview_app.questions import create_prompt, generate_questions, split_reasoning


def test_system_prompt_comes_first():
    messages = create_prompt(["Python"], "Easy", ROLE_PROMPT)

    assert messages[0] == {"role": "system", "content": ROLE_PROMPT}


def test_user_prompt_contains_all_languages_and_difficulty():
    messages = create_prompt(["PHP", "JavaScript"], "Hard", ROLE_PROMPT)

    assert messages[1]["role"] == "user"
    user_prompt = messages[1].get("content")
    assert isinstance(user_prompt, str)
    assert "PHP" in user_prompt
    assert "JavaScript" in user_prompt
    assert "Hard" in user_prompt


def test_only_reasoning_prompts_ask_for_the_questions_marker():
    # The prompts are edited separately, so this guards the one thing the code relies on:
    # split_reasoning() needs the reasoning prompts to ask for the marker line...
    assert QUESTIONS_MARKER in COT_PROMPT
    assert QUESTIONS_MARKER in SELF_CRITIQUE_PROMPT
    # ...and the other prompts must not mention it, or their answers would be split too.
    assert QUESTIONS_MARKER not in ZERO_SHOT_PROMPT
    assert QUESTIONS_MARKER not in ROLE_PROMPT
    assert QUESTIONS_MARKER not in FEW_SHOT_PROMPT


def test_split_reasoning_with_marker():
    text = f"I should focus on APIs.\n\n{QUESTIONS_MARKER}\n1. First?\n2. Second?"

    reasoning, questions = split_reasoning(text)

    assert reasoning == "I should focus on APIs."
    assert questions == "1. First?\n2. Second?"


def test_split_reasoning_without_marker_keeps_everything_as_questions():
    reasoning, questions = split_reasoning("1. First?\n2. Second?")

    assert reasoning == ""
    assert questions == "1. First?\n2. Second?"


def test_missing_env_vars_raise_readable_error(monkeypatch):
    # monkeypatch temporarily removes the variables just for this test
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_MODEL", raising=False)
    monkeypatch.delenv("OPENROUTER_BASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="OPENROUTER_BASE_URL"):
        generate_questions(["Python"], "Easy", ZERO_SHOT_PROMPT)
