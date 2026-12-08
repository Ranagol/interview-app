import pytest

from interview_app.questions import SYSTEM_PROMPT, create_prompt, generate_questions


def test_system_prompt_comes_first():
    messages = create_prompt(["Python"], "Easy")

    assert messages[0] == {"role": "system", "content": SYSTEM_PROMPT}


def test_user_prompt_contains_all_languages_and_difficulty():
    messages = create_prompt(["PHP", "JavaScript"], "Hard")

    assert messages[1]["role"] == "user"
    user_prompt = messages[1].get("content")
    assert isinstance(user_prompt, str)
    assert "PHP" in user_prompt
    assert "JavaScript" in user_prompt
    assert "Hard" in user_prompt


def test_missing_env_vars_raise_readable_error(monkeypatch):
    # monkeypatch temporarily removes the variables just for this test
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_MODEL", raising=False)
    monkeypatch.delenv("OPENROUTER_BASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="OPENROUTER_BASE_URL"):
        generate_questions(["Python"], "Easy")
