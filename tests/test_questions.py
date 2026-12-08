import pytest

from interview_app.questions import SYSTEM_PROMPT, build_messages, generate_questions


def test_system_prompt_comes_first():
    messages = build_messages(["Python"], "Easy")

    assert messages[0] == {"role": "system", "content": SYSTEM_PROMPT}


def test_user_prompt_contains_all_languages_and_difficulty():
    messages = build_messages(["PHP", "JavaScript"], "Hard")

    user_prompt = messages[1]["content"]
    assert messages[1]["role"] == "user"
    assert "PHP" in user_prompt
    assert "JavaScript" in user_prompt
    assert "Hard" in user_prompt


def test_missing_env_vars_raise_readable_error(monkeypatch):
    # monkeypatch temporarily removes the variables just for this test
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_MODEL", raising=False)

    with pytest.raises(RuntimeError, match="OPENROUTER_API_KEY"):
        generate_questions(["Python"], "Easy")
