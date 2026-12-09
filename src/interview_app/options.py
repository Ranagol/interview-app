"""The languages and difficulties this app supports. To add or remove one, edit the Literal below."""

from typing import Literal, get_args

# The allowed values as types. Literal means "only exactly these strings";
# the Pydantic models in models.py use these to validate requests.
Language = Literal["PHP", "JavaScript", "TypeScript", "Python", "Java", "C#", "Go", "Ruby"]
Difficulty = Literal["Easy", "Medium", "Hard"]

# The same values as plain lists, for the pages' buttons.
# get_args pulls the strings out of the Literal, so they are written only once.
LANGUAGES: list[str] = list(get_args(Language))
DIFFICULTIES: list[str] = list(get_args(Difficulty))

# LLM settings for the "Tune parameters" page. These are the values the .env model
# (openai/gpt-6-luna) accepts; all of them were tried with real calls.
ReasoningEffort = Literal["none", "minimal", "low", "medium", "high", "xhigh", "max"]
Verbosity = Literal["low", "medium", "high"]

REASONING_EFFORTS: list[str] = list(get_args(ReasoningEffort))
VERBOSITIES: list[str] = list(get_args(Verbosity))

# The models for the Generate page's dropdown. Only models that support structured outputs
# (the fixed JSON answer this app asks for), checked against OpenRouter's list on 2026-12-09.
# Paid models grouped by provider, then the free ones from strongest to weakest.
MODELS: list[str] = [
    # Anthropic
    "anthropic/claude-sonnet-5.5",
    "anthropic/claude-haiku-4.5",
    "~anthropic/claude-sonnet-latest",
    # DeepSeek
    "deepseek/deepseek-v4.1-flash",
    "~deepseek/deepseek-flash-latest",
    "~deepseek/deepseek-v4-flash-latest",
    # Google
    "google/gemini-3.8-flash",
    "google/gemini-2.5-flash-lite",
    "~google/gemini-flash-latest",
    "google/gemma-4-31b-it",
    # Mistral
    "mistralai/mistral-large-4-0",
    # OpenAI
    "openai/gpt-6.1-sol",
    "openai/gpt-6.1-terra",
    "openai/gpt-6-luna",
    "openai/gpt-5.4",
    "openai/gpt-5.4-mini",
    "openai/gpt-5.4-nano",
    "openai/gpt-5.2",
    "openai/gpt-4.1-mini",
    "openai/gpt-4o-mini",
    "~openai/gpt-mini-latest",
    # Free
    "particle-ai/particle-1:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "meta/muse-ember-1.1:free",
    "liquid/lfm-3-1.7b:free",
]
