"""Asks OpenRouter for an interviewer guide (evaluation criteria). Contains no Streamlit code."""

from openai import LengthFinishReasonError
from openai.types.chat import ChatCompletionMessageParam
from pydantic import ValidationError

from interview_app.questions_be import validate_question_parameters
from interview_app.shared.client_creator_be import create_client, get_model
from interview_app.shared.constants_be import GUIDE_MAX_TOKENS
from interview_app.shared.models_be import InterviewerGuide, QuestionRequest
from interview_app.shared.prompts_be import GUIDE_PROMPT


# The system prompt with the rules, and the user's choices wrapped in delimiters,
# the same way the question generator does it.
def create_guide_messages(request: QuestionRequest) -> list[ChatCompletionMessageParam]:
    user_prompt = (
        "<user_input>\n"
        f"Language: {request.language}\n"
        f"Difficulty: {request.difficulty}\n"
        "</user_input>"
    )
    return [
        {"role": "system", "content": GUIDE_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


# The page calls this. response_format=InterviewerGuide makes the AI answer in that JSON shape,
# and .parse() checks it. Errors become readable RuntimeErrors, which the page shows.
def send_guide_request(language: str, difficulty: str) -> InterviewerGuide:
    request = validate_question_parameters(language, difficulty)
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
