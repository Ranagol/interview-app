"""Builds the prompts and calls OpenRouter. Contains no Streamlit code."""

import os

from openai import OpenAI

LANGUAGES = ["PHP", "JavaScript", "TypeScript", "Python", "Java", "C#", "Go", "Ruby"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]

# The system prompt holds the fixed rules the model must always follow.
SYSTEM_PROMPT = """You are an experienced technical interviewer hiring web developers.

Write exactly 5 interview questions for the programming language(s) and difficulty the user gives.

Difficulty levels:
- Easy: core syntax, basic concepts, and everyday web development tasks.
- Medium: practical problem solving, common frameworks and tools, debugging, and best practices.
- Hard: architecture, performance, security, scalability, and tricky edge cases.

Rules:
- Every question must be about web development with the given language(s).
- If several languages are given, spread the questions across them.
- Return only a numbered Markdown list of 5 questions (1. to 5.).
- Do not include answers, hints, explanations, or any text before or after the list."""


def build_messages(languages: list[str], difficulty: str) -> list[dict]:
    """Combine the fixed system prompt with this user's choices."""
    user_prompt = (
        f"Languages: {', '.join(languages)}\n"
        f"Difficulty: {difficulty}\n"
        "Please write the 5 interview questions."
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


def generate_questions(languages: list[str], difficulty: str) -> str:
    """Ask the model for 5 questions and return them as Markdown text."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    model = os.environ.get("OPENROUTER_MODEL")
    if not api_key or not model:
        raise RuntimeError(
            "OPENROUTER_API_KEY and OPENROUTER_MODEL must both be set in your .env file."
        )

    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=build_messages(languages, difficulty),
        max_tokens=1000,
    )

    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("The model returned an empty answer. Please try again.")
    return content
