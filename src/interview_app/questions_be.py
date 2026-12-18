"""Builds the messages and calls OpenRouter (for questions). """

import time

from openai import LengthFinishReasonError, OpenAI, omit
from openai.types.chat import ChatCompletionMessageParam, ParsedChatCompletion
from pydantic import ValidationError

from interview_app.shared.client_creator_be import create_client, get_model
from interview_app.shared.constants_be import MAX_TOKENS_DEFAULT
from interview_app.shared.models_be import LLMResponse, ModelSettings, QuestionRequest, QuestionSet
from interview_app.shared.prompts_be import SECURITY_PROMPT


# This is the main function that the pages call to get questions from the LLM.
def send_request_to_llm(
    language: str,                              # Set by the user
    difficulty: str,                            # Set by the user
    system_prompt: str,
    settings: ModelSettings | None = None,      # The LLM settings could be chosen on the "Tune parameters" page
    model: str | None = None,                   # Default model is from .env, but the user can change this in Generate question page
) -> LLMResponse:
    
    questions_parameters = validate_question_parameters(language, difficulty)
    
    client = create_client()

    model = get_model(model)

    # Start measuring the response time here
    start_time = time.perf_counter()

    prompt = create_prompt(questions_parameters, system_prompt)

    response = call_llm(client, model, prompt, settings)

    # We finish measuring the response time here
    response_time = time.perf_counter() - start_time    

    # We have here the desired set of 5 questions.
    question_set: QuestionSet | None = response.choices[0].message.parsed
    
    if question_set is None:
        raise RuntimeError("The model returned an empty answer. Please try again.")
    
    return LLMResponse(
        question_set=question_set,
        model=model,
        input_tokens=response.usage.prompt_tokens if response.usage else None,
        output_tokens=response.usage.completion_tokens if response.usage else None,
        response_time=response_time,
    )

# A helper function to validate the language and difficulty user inputs
def validate_question_parameters(language: str, difficulty: str) -> QuestionRequest:
    try:
        # We validate with Pydantic, create a Pydantic model from the user inputs
        return QuestionRequest.model_validate({"language": language, "difficulty": difficulty})
    except ValidationError as error:
        # error.errors() lists every problem; "loc" is the field, "msg" what is wrong with it
        problems = "; ".join(f"{e['loc'][0]}: {e['msg']}" for e in error.errors())
        # We must transform the ValidationError into a RuntimeError, so Streamlit could display it in a user-friendly way. Otherwise, Streamlit shows a long traceback that is not useful to the user.
        raise RuntimeError(f"Invalid request: {problems}") from error


# A helper function that sends the messages to OpenRouter and returns its response.
# response_format=QuestionSet makes the model answer in that JSON shape, and .parse() checks it.
# "omit" means "don't send this setting at all", so the model uses its own default.
# The two errors .parse() can raise are turned into readable RuntimeErrors for the pages.
def call_llm(
    client: OpenAI,
    model: str,
    messages: list[ChatCompletionMessageParam],
    settings: ModelSettings | None,
) -> ParsedChatCompletion[QuestionSet]:
    try:
        return client.chat.completions.parse(
            model=model,
            messages=messages,
            response_format=QuestionSet,
            max_tokens=settings.max_tokens if settings else MAX_TOKENS_DEFAULT,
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


# A helper function to build the interview question prompt for OpenRouter.There is no chat here,
# this is just a single request - single response thing.
def create_prompt(request: QuestionRequest, system_prompt: str) -> list[ChatCompletionMessageParam]:

    # Every request gets the same security rules, added after the chosen technique prompt.
    # They go last because models tend to weigh the end of the instructions strongly.
    system_message = f"{system_prompt}\n\n{SECURITY_PROMPT.strip()}"

    user_prompt = (
            "<user_input>\n" # Delimiter
            f"Language: {request.language}\n"
            f"Difficulty: {request.difficulty}\n"
            "</user_input>"
    )
    
    return [
        # The system prompt
        {"role": "system", "content": system_message},
        # The user prompt
        {"role": "user", "content": user_prompt},
    ]
