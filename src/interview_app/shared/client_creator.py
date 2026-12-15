"""The connection to OpenRouter, shared by the question generator and the chatbot."""

import os

from openai import OpenAI


# Reads the key and URL from .env (main.py loads them into os.environ) and creates the client.
def create_client() -> OpenAI:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    base_url = os.environ.get("OPENROUTER_BASE_URL")

    if not api_key or not base_url:
        raise RuntimeError(
            "OPENROUTER_API_KEY and OPENROUTER_BASE_URL must both be set in your .env file."
        )

    return OpenAI(base_url=base_url, api_key=api_key)


# Decides which model to send the request to: the one the user selected on the Generate question page,
# or, if none was chosen (None), the default model from .env.
def get_model(chosen_model: str | None = None) -> str:
    model = chosen_model or os.environ.get("OPENROUTER_MODEL")

    if not model:
        raise RuntimeError("OPENROUTER_MODEL must be set in your .env file.")

    return model
