"""The Pydantic models: what a valid request to the AI and a valid answer from it look like."""

from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, field_validator

from interview_app.options import Difficulty, Language


# What we send: validated before anything goes to the AI.
class QuestionRequest(BaseModel):
    languages: list[Language] = Field(min_length=1)  # at least one, only known languages
    difficulty: Difficulty

    # It makes sure no language appears twice, for example ["Python", "Python"].
    @field_validator("languages")
    @classmethod
    def no_duplicates(cls, languages: list[Language]) -> list[Language]:
        if len(set(languages)) != len(languages):
            raise ValueError("each language may only be chosen once")
        return languages


# What we expect back: the AI must answer with JSON in exactly this shape.
# "reasoning" comes first, so the reasoning prompts think before writing the questions.
# It is optional: the other prompts set it to null, which becomes None here.
# (In the JSON schema sent to the AI the field is still required, but may be null.)
class QuestionSet(BaseModel):
    reasoning: str | None = None
    questions: list[
        Annotated[
            # The question must be a string
            str, 
            # The question must be at least 1 character long, and whitespace is stripped from both ends.
            StringConstraints(strip_whitespace=True, min_length=1)
        ]
        # There has to be exactly 5 questions, no more, no less.
    ] = (Field(min_length=5, max_length=5))

    # It makes sure no question appears twice. Comparing in lowercase also catches
    # "What is PHP?" and "what is php?". Spaces are already stripped by StringConstraints,
    # which runs before this validator.
    @field_validator("questions")
    @classmethod
    def no_duplicate_questions(cls, questions: list[str]) -> list[str]:
        if len({question.lower() for question in questions}) != len(questions):
            raise ValueError("each question may only appear once")
        return questions
