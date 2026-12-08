"""Builds the messages and calls OpenRouter. Contains no Streamlit code and no prompt text
(the system prompts live in prompts.py)."""

import os

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

from interview_app.prompts import QUESTIONS_MARKER

LANGUAGES = ["PHP", "JavaScript", "TypeScript", "Python", "Java", "C#", "Go", "Ruby"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]


# The main function that sends the request to the AI, and receives the AI answer (the 5 questions).
def generate_questions(languages: list[str], difficulty: str, system_prompt: str) -> str:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    model = os.environ.get("OPENROUTER_MODEL")
    base_url = os.environ.get("OPENROUTER_BASE_URL")

    if not api_key or not model or not base_url:
        raise RuntimeError(
            "OPENROUTER_API_KEY, OPENROUTER_MODEL and OPENROUTER_BASE_URL "
            "must all be set in your .env file."
        )

    client = OpenAI(base_url=base_url, api_key=api_key)

    # Send request, receive response
    response = client.chat.completions.create(
        model=model,
        messages=create_prompt(languages, difficulty, system_prompt),
        max_tokens=2000,  # Upper limit; room for the reasoning prompts' extra text
    )

    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("The model returned an empty answer. Please try again.")
    return content

# A helper function to build the prompt for OpenRouter. 
def create_prompt(
    languages: list[str], difficulty: str, system_prompt: str
) -> list[ChatCompletionMessageParam]:
    user_prompt = (
        f"Languages: {', '.join(languages)}\n"
        f"Difficulty: {difficulty}\n"
        "Please write the 5 interview questions."
    )
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

# Split a reasoning answer into (reasoning, questions) at the QUESTIONS_MARKER line.
# Without the marker (normal prompts, or the model ignored the instruction),
# everything is treated as the questions, so nothing gets lost.
def split_reasoning(text: str) -> tuple[str, str]:
    reasoning, marker, questions = text.partition(QUESTIONS_MARKER)
    if not marker:
        return "", text.strip()
    return reasoning.strip(), questions.strip()
