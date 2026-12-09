"""Page tests with Streamlit's AppTest: runs the pages headless, with a fake AI (no real calls)."""

from pathlib import Path
from unittest.mock import patch

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from interview_app.models import GenerationResult, ModelSettings, QuestionSet

MAIN = str(Path(__file__).parent.parent / "main.py")
FAKE_ANSWER = QuestionSet(questions=["Q1?", "Q2?", "Q3?", "Q4?", "Q5?"])


@pytest.fixture
def fake_ai():
    """Replace the real AI call; records every call so tests can count them."""
    calls = []

    def fake_generate_questions(languages, difficulty, system_prompt):
        calls.append((languages, difficulty))
        return FAKE_ANSWER

    st.cache_data.clear()  # the compare page's cache must not keep answers from other tests
    with patch("interview_app.question_generator.generate_questions", fake_generate_questions):
        yield calls


def open_page(page: str) -> AppTest:
    app = AppTest.from_file(MAIN).run()
    app.switch_page(f"app_pages/{page}.py").run()
    return app


def questions_shown(app: AppTest) -> int:
    return sum("1. Q1?" in markdown.value for markdown in app.markdown)


def test_generate_page_keeps_questions_after_another_click(fake_ai):
    app = open_page("generate")
    app.button_group[0].set_value(["Python"]).run()
    app.button[0].click().run()  # Generate

    app.button_group[0].set_value(["Python", "PHP"]).run()  # the user clicks another pill

    assert questions_shown(app) == 1
    # The heading still describes the settings that produced the questions, not the new pills
    assert app.subheader[0].value == "Medium questions: Python"


def test_compare_page_keeps_questions_without_new_ai_calls(fake_ai):
    app = open_page("compare")
    app.button_group[0].set_value(["Python"]).run()
    app.button[0].click().run()  # Compare
    assert len(fake_ai) == 5  # one call per prompt

    app.button_group[0].set_value(["Python", "PHP"]).run()  # the user clicks another pill

    assert questions_shown(app) == 5  # all five columns still show their questions
    assert len(fake_ai) == 5  # and no new AI calls were made


def test_compare_page_does_not_retry_failed_calls_on_every_click():
    calls = []

    def failing_generate_questions(languages, difficulty, system_prompt):
        calls.append(1)
        raise RuntimeError("Something went wrong.")

    st.cache_data.clear()
    with patch("interview_app.question_generator.generate_questions", failing_generate_questions):
        app = open_page("compare")
        app.button_group[0].set_value(["Python"]).run()
        app.button[0].click().run()  # Compare: all 5 calls fail
        app.button_group[0].set_value(["Python", "PHP"]).run()  # the user clicks another pill

    assert len(calls) == 5  # errors are not cached, but they must not be retried on every rerun
    assert len(app.error) == 5  # the error messages stay visible


def test_parameters_page_runs_default_and_custom_settings_and_keeps_results():
    calls = []

    def fake_run_generation(languages, difficulty, system_prompt, settings=None):
        calls.append(settings)
        return GenerationResult(answer=FAKE_ANSWER, output_tokens=42, seconds=1.5)

    with patch("interview_app.question_generator.run_generation", fake_run_generation):
        app = open_page("parameters")
        app.button_group[0].set_value(["Python"]).run()
        app.button_group(key="reasoning_effort").set_value("high").run()
        app.slider(key="max_tokens").set_value(3000).run()
        app.button_group(key="verbosity").set_value("low").run()
        app.checkbox(key="use_seed").check().run()
        app.number_input(key="seed").set_value(42).run()
        app.button(key="generate_both").click().run()

        # Left: default settings (None); right: exactly the chosen settings
        assert calls == [
            None,
            ModelSettings(reasoning_effort="high", max_tokens=3000, verbosity="low", seed=42),
        ]
        assert questions_shown(app) == 2
        assert any("42 output tokens · 1.5 s" in caption.value for caption in app.caption)

        # Changing a setting afterwards keeps both results and doesn't call the AI again
        app.button_group(key="reasoning_effort").set_value("low").run()

    assert questions_shown(app) == 2
    assert len(calls) == 2
    # The result is still labelled with the settings that produced it
    assert any("effort high" in caption.value for caption in app.caption)
