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
