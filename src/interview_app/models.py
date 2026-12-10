"""The Pydantic models: what a valid request to the AI and a valid answer from it look like."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, field_validator

from interview_app.constants import (
    MAX_TOKENS_DEFAULT,
    MAX_TOKENS_HIGHEST,
    MAX_TOKENS_LOWEST,
    Difficulty,
    Language,
    ReasoningEffort,
    Verbosity,
)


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

# A text field the AI must fill in: not empty, spaces stripped from both ends.
FilledText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


# One evaluation criterion of the interviewer guide, e.g. "Security awareness".
class Criterion(BaseModel):
    name: FilledText
    checks: FilledText      # what this criterion checks, in one sentence
    strong: FilledText      # what a strong answer (score 5) sounds like
    average: FilledText     # what an average answer (score 3) sounds like
    weak: FilledText        # what a weak answer (score 1) sounds like
    red_flags: list[FilledText] = Field(min_length=1)  # warning signs, whatever else is said


# The AI's answer on the "Interviewer guide" page: exactly 4 technical and 3 behavioural criteria.
class InterviewerGuide(BaseModel):
    technical: list[Criterion] = Field(min_length=4, max_length=4)
    behavioural: list[Criterion] = Field(min_length=3, max_length=3)


# The LLM's response to one question request
class LLMResponse(BaseModel):
    question_set: QuestionSet         # the 5 questions
    model: str                  # which model answered (needed to look up its price)
    input_tokens: int | None    # tokens we sent: system prompt, security rules and user data
    output_tokens: int | None   # tokens the model produced, including its hidden reasoning
    response_time: float        # how long the request took, in seconds

# The LLM settings chosen on the "Tune parameters" page. Without these, the model uses its own
# defaults (that is what the other pages do).
class ModelSettings(BaseModel):
    reasoning_effort: ReasoningEffort = "medium"  # how much the model thinks before answering
    # upper limit for the answer length
    max_tokens: int = Field(default=MAX_TOKENS_DEFAULT, ge=MAX_TOKENS_LOWEST, le=MAX_TOKENS_HIGHEST)
    verbosity: Verbosity = "medium"  # how detailed and wordy the answer is
    seed: int | None = Field(default=None, ge=0)  # same seed -> (nearly) the same answer


# A model's prices from OpenRouter, in US dollars per token. Decimal instead of float,
# because float can't store numbers like 0.0000001 exactly (money must add up exactly).
# Pydantic turns OpenRouter's price strings ("0.0000001") into Decimal by itself.
class ModelPricing(BaseModel):
    prompt: Decimal  # price of one input token
    completion: Decimal  # price of one output token


# What one request cost, split into input and output.
class CostBreakdown(BaseModel):
    input_tokens: int
    output_tokens: int
    input_cost: Decimal
    output_cost: Decimal
    total: Decimal
