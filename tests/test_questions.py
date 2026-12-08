import pytest

from interview_app.questions import (
    BASE_RULES,
    COT_PROMPT,
    FEW_SHOT_PROMPT,
    OUTPUT_RULE,
    QUESTIONS_MARKER,
    ROLE_PROMPT,
    SELF_CRITIQUE_PROMPT,
    ZERO_SHOT_PROMPT,
    create_prompt,
    generate_questions,
    split_reasoning,
)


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


def test_prompts_differ_by_one_technique():
    # Every prompt is built on the same zero-shot rules...
    assert ZERO_SHOT_PROMPT in ROLE_PROMPT
    assert ZERO_SHOT_PROMPT in FEW_SHOT_PROMPT
    # ...and only the role prompt gives the AI a role,
    assert "You are" in ROLE_PROMPT
    assert "You are" not in ZERO_SHOT_PROMPT
    assert "You are" not in FEW_SHOT_PROMPT
    # ...and only the few-shot prompt contains examples.
    assert "Example" in FEW_SHOT_PROMPT
    assert "Example" not in ZERO_SHOT_PROMPT
    assert "Example" not in ROLE_PROMPT


def test_zero_shot_is_base_rules_plus_output_rule():
    assert ZERO_SHOT_PROMPT == BASE_RULES + OUTPUT_RULE


def test_reasoning_prompts_use_marker_instead_of_output_rule():
    for prompt in (COT_PROMPT, SELF_CRITIQUE_PROMPT):
        assert prompt.startswith(BASE_RULES)
        assert QUESTIONS_MARKER in prompt
        # The "no text before the list" rule would forbid the reasoning
        assert OUTPUT_RULE not in prompt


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
