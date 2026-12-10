import pytest
from pydantic import ValidationError

from interview_app.interviewer_guide_generator import create_guide_messages, send_guide_request
from interview_app.models import Criterion, InterviewerGuide, QuestionRequest
from interview_app.prompts import GUIDE_PROMPT

CRITERION = Criterion(
    name="Security awareness",
    checks="Protects apps against common attacks.",
    strong="Explains prepared statements and why escaping alone is not enough.",
    average="Mentions prepared statements but can't explain why they work.",
    weak="Doesn't know what SQL injection is.",
    red_flags=["Builds SQL by joining user input into strings"],
)


def test_guide_needs_exactly_4_technical_and_3_behavioural_criteria():
    InterviewerGuide(technical=[CRITERION] * 4, behavioural=[CRITERION] * 3)  # valid

    with pytest.raises(ValidationError):
        InterviewerGuide(technical=[CRITERION] * 3, behavioural=[CRITERION] * 3)
    with pytest.raises(ValidationError):
        InterviewerGuide(technical=[CRITERION] * 4, behavioural=[CRITERION] * 4)


def test_guide_prompt_has_security_rules():
    assert "<user_input>" in GUIDE_PROMPT
    assert "</user_input>" in GUIDE_PROMPT
    assert "ignore" in GUIDE_PROMPT.lower()


def test_guide_messages_use_guide_prompt_and_delimiters():
    request = QuestionRequest(languages=["PHP", "Python"], difficulty="Medium")
    messages = create_guide_messages(request)

    assert messages[0] == {"role": "system", "content": GUIDE_PROMPT}
    assert messages[1] == {
        "role": "user",
        "content": "<user_input>\nLanguages: PHP, Python\nDifficulty: Medium\n</user_input>",
    }


def test_guide_request_rejects_empty_languages():
    with pytest.raises(RuntimeError, match="Invalid request"):
        send_guide_request([], "Medium")
