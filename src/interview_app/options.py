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
