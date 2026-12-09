"""Builds the messages and calls OpenRouter. Contains no Streamlit code, no prompt text
(the system prompts live in prompts.py) and no Pydantic models (they live in models.py)."""

import os
import time

from openai import LengthFinishReasonError, OpenAI, omit
from openai.types.chat import ChatCompletionMessageParam
from pydantic import ValidationError

from interview_app.models import GenerationResult, ModelSettings, QuestionRequest, QuestionSet
from interview_app.prompts import SECURITY_PROMPT


# The main function that sends the request to the AI, and receives the AI answer (the 5 questions).
# Used by the Generate and Compare pages: default settings, and only the questions are needed.
def generate_questions(languages: list[str], difficulty: str, system_prompt: str) -> QuestionSet:
    return run_generation(languages, difficulty, system_prompt).answer


# Does the actual work. settings=None means "the model's own defaults" (like the Generate page);
# with settings, the chosen values are sent too (the "Tune parameters" page).
# Returns the questions plus the output tokens and seconds, to compare different settings.
# model=None means "the model from .env"; the Generate page passes the model picked in its dropdown.
def run_generation(
    languages: list[str],
    difficulty: str,
    system_prompt: str,
    settings: ModelSettings | None = None,
    model: str | None = None,
) -> GenerationResult:

    # Check the input first; an invalid request is never sent.
    # model_validate raises a ValidationError by itself if the data is invalid;
    # we turn it into a readable RuntimeError, which the pages show as an error message.
    try:
        request = QuestionRequest.model_validate({"languages": languages, "difficulty": difficulty})
    except ValidationError as error:
        # error.errors() lists every problem; "loc" is the field, "msg" what is wrong with it
        problems = "; ".join(f"{e['loc'][0]}: {e['msg']}" for e in error.errors())
        raise RuntimeError(f"Invalid request: {problems}") from error

    api_key = os.environ.get("OPENROUTER_API_KEY")
    model = model or os.environ.get("OPENROUTER_MODEL")
    base_url = os.environ.get("OPENROUTER_BASE_URL")

    if not api_key or not model or not base_url:
        raise RuntimeError(
            "OPENROUTER_API_KEY, OPENROUTER_MODEL and OPENROUTER_BASE_URL "
            "must all be set in your .env file."
        )

    client = OpenAI(base_url=base_url, api_key=api_key)

    # Send request, receive response. response_format turns QuestionSet into a JSON schema
    # the model must follow, and .parse() checks the answer against QuestionSet.
    # "omit" means "don't send this setting at all", so the model uses its own default.
    start = time.perf_counter()
    try:
        response = client.chat.completions.parse(
            model=model,
            messages=create_prompt(request, system_prompt),
            response_format=QuestionSet,
            # Upper limit; 2000 leaves room for the reasoning prompts' extra text
            max_tokens=settings.max_tokens if settings else 2000,
            reasoning_effort=settings.reasoning_effort if settings else omit,
            verbosity=settings.verbosity if settings else omit,
            seed=settings.seed if settings and settings.seed is not None else omit,
        )
    except ValidationError:
        raise RuntimeError(
            "The AI's answer did not have the expected format (exactly 5 different questions). "
            "Please try again."
        )
    except LengthFinishReasonError as error:
        raise RuntimeError(
            "The answer was cut off because it reached the max tokens limit. "
            "Raise max tokens and try again."
        ) from error
    seconds = time.perf_counter() - start

    answer = response.choices[0].message.parsed
    if answer is None:
        raise RuntimeError("The model returned an empty answer. Please try again.")
    return GenerationResult(
        answer=answer,
        model=model,
        input_tokens=response.usage.prompt_tokens if response.usage else None,
        output_tokens=response.usage.completion_tokens if response.usage else None,
        seconds=seconds,
    )

# A helper function to build the prompt for OpenRouter.
def create_prompt(request: QuestionRequest, system_prompt: str) -> list[ChatCompletionMessageParam]:

    # Every request gets the same security rules, added after the chosen technique prompt.
    # They go last because models tend to weigh the end of the instructions strongly.
    system_message = f"{system_prompt}\n\n{SECURITY_PROMPT.strip()}"

    # The user's data is wrapped in <user_input> tags (delimiters), so the model can clearly
    # tell where the user's data starts and ends, separate from the instructions.
    user_prompt = (
            "<user_input>\n"
            f"Languages: {', '.join(request.languages)}\n"
            f"Difficulty: {request.difficulty}\n"
            "</user_input>"
    )
    
    return [
        {"role": "system", "content": system_message},
        {"role": "user", "content": user_prompt},
    ]
