"""Builds the prompts and calls OpenRouter. Contains no Streamlit code."""

import os

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

LANGUAGES = ["PHP", "JavaScript", "TypeScript", "Python", "Java", "C#", "Go", "Ruby"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]

# System prompts hold the fixed rules the model must always follow.
# All three share the same zero-shot rules, so each differs by exactly one technique.

# Zero-shot: only instructions, no role and no examples.
ZERO_SHOT_PROMPT = """Write exactly 5 interview questions for the programming language(s) and difficulty the user gives.

Difficulty levels:
- Easy: core syntax, basic concepts, and everyday web development tasks.
- Medium: practical problem solving, common frameworks and tools, debugging, and best practices.
- Hard: architecture, performance, security, scalability, and tricky edge cases.

Rules:
- Every question must be about web development with the given language(s).
- If several languages are given, spread the questions across them.
- Return only a numbered Markdown list of 5 questions (1. to 5.).
- Do not include answers, hints, explanations, or any text before or after the list."""

# Role: the zero-shot rules, plus a role for the AI to play.
ROLE_PROMPT = (
    "You are an experienced technical interviewer hiring web developers.\n\n" + ZERO_SHOT_PROMPT
)

# Few-shot: the zero-shot rules, plus examples that show the expected style.
FEW_SHOT_PROMPT = (
    ZERO_SHOT_PROMPT
    + """

Example questions (copy their style and level of detail, not their topics):
- Easy: What is the difference between GET and POST requests, and when would you use each?
- Medium: A form sometimes saves the same record twice. How would you find the cause and prevent it?
- Hard: How would you handle user sessions for an app running on several servers behind a load balancer?"""
)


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
        max_tokens=1000,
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