"""Asks OpenRouter for an interviewer guide (evaluation criteria). Contains no Streamlit code."""

from openai import LengthFinishReasonError
from openai.types.chat import ChatCompletionMessageParam
from pydantic import ValidationError

from interview_app.client_creator import create_client, get_model
from interview_app.constants import GUIDE_MAX_TOKENS
from interview_app.models import InterviewerGuide, QuestionRequest
from interview_app.prompts import GUIDE_PROMPT
from interview_app.question_generator import validate_question_parameters


# The system prompt with the rules, and the user's choices wrapped in delimiters,
# the same way the question generator does it.
def create_guide_messages(request: QuestionRequest) -> list[ChatCompletionMessageParam]:
    user_prompt = (
        "<user_input>\n"
        f"Languages: {', '.join(request.languages)}\n"
        f"Difficulty: {request.difficulty}\n"
        "</user_input>"
    )
    return [
        {"role": "system", "content": GUIDE_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


# The page calls this. response_format=InterviewerGuide makes the AI answer in that JSON shape,
# and .parse() checks it. Errors become readable RuntimeErrors, which the page shows.
def send_guide_request(languages: list[str], difficulty: str) -> InterviewerGuide:
    request = validate_question_parameters(languages, difficulty)
    client = create_client()

    try:
        response = client.chat.completions.parse(
            model=get_model(),
            messages=create_guide_messages(request),
            response_format=InterviewerGuide,
            max_tokens=GUIDE_MAX_TOKENS,
        )
    except ValidationError as error:
        raise RuntimeError(
            "The AI's answer did not have the expected format (4 technical and 3 behavioural "
            "criteria). Please try again."
        ) from error
    except LengthFinishReasonError as error:
        raise RuntimeError("The answer was cut off because it was too long. Please try again.") from error

    guide = response.choices[0].message.parsed
    if guide is None:
        raise RuntimeError("The model returned an empty answer. Please try again.")
    return guide
