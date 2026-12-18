"""Evaluation step 4: an LLM judge scores the saved results of one prompt version, using criteria.md.

Run with:  uv run python evaluation/judge.py prompt_v1 judge_prompt_v1
Reads:     evaluation/03-test-results/result_prompt_v1.json, evaluation/04-judge-prompt/judge_prompt_v1.txt and evaluation/00-criteria/criteria.md
           (the judge model comes from OPENROUTER_JUDGE_MODEL in .env)
Writes:    evaluation/05-judge-results/score_prompt_v1_judge_prompt_v1.json
"""

import json
import os
import sys
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from pydantic import BaseModel, ValidationError

from interview_app.shared.client_creator_be import create_client

EVAL_DIR = Path(__file__).parent


# The judge's answer for one criterion. "reason" comes first, so the judge explains before it scores.
class CriterionScore(BaseModel):
    reason: str
    score: Literal[1, 2, 3, 4, 5]


# The judge must answer with JSON in exactly this shape: one reason and score per criterion.
class JudgeResponse(BaseModel):
    language_match: CriterionScore
    difficulty_match: CriterionScore
    no_duplicates: CriterionScore
    interview_usefulness: CriterionScore


# Scores every saved result of one prompt version and saves all scores in one JSON file.
def judge(prompt_version: str, judge_prompt_version: str, eval_dir: Path = EVAL_DIR) -> Path:
    score_file_path = eval_dir / "05-judge-results" / f"score_{prompt_version}_{judge_prompt_version}.json"

    # Saved scores must never be overwritten, same rule as in run_cases.py
    if score_file_path.exists():
        sys.exit(f"{score_file_path} already exists. Delete it to rerun the judge.")

    model = os.environ.get("OPENROUTER_JUDGE_MODEL")
    if not model:
        sys.exit("OPENROUTER_JUDGE_MODEL must be set in your .env file.")

    results = json.loads((eval_dir / "03-test-results" / f"result_{prompt_version}.json").read_text())

    # The criteria are pasted into the judge prompt, so they are written in only one place: criteria.md
    criteria = (eval_dir / "00-criteria" / "criteria.md").read_text()
    prompt = (eval_dir / "04-judge-prompt" / f"{judge_prompt_version}.txt").read_text()
    system_prompt = prompt.replace("{criteria}", criteria)

    client = create_client()

    scores = []
    for counter, result in enumerate(results, start=1):
        case_score = judge_case(client, model, system_prompt, result, judge_prompt_version)
        scores.append(case_score)
        status = "ok" if case_score["judged"] else f"NOT JUDGED: {case_score['error']}"
        print(f"[{counter}/{len(results)}] {result['id']}: {status}")

    score_file_path.parent.mkdir(exist_ok=True)
    score_file_path.write_text(json.dumps(scores, indent=2))
    return score_file_path


# Scores one case. A case that can't be scored is saved with the reason instead of stopping the run.
def judge_case(client: OpenAI, model: str, system_prompt: str, result: dict, judge_prompt_version: str) -> dict:
    case_score = {
        "id": result["id"],
        "language": result["language"],
        "difficulty": result["difficulty"],
        "prompt_version": result["prompt_version"],
        "judge_prompt_version": judge_prompt_version,
        "judge_model": model,
    }

    # The question request failed in step 3, so there are no questions to score
    if not result["succeeded"]:
        return case_score | {"judged": False, "error": "The request failed, no questions to judge.", "scores": None}

    try:
        judge_response = ask_judge(client, model, system_prompt, result)
    except (RuntimeError, OpenAIError, ValidationError) as error:
        return case_score | {"judged": False, "error": str(error), "scores": None}

    return case_score | {"judged": True, "error": None, "scores": judge_response.model_dump()}


# Sends the requested language, difficulty and the numbered questions to the judge model.
# response_format=JudgeResponse makes the judge answer in that JSON shape, and .parse() checks it.
def ask_judge(client: OpenAI, model: str, system_prompt: str, result: dict) -> JudgeResponse:
    # Numbered, so the judge can name them in its reasons ("Q3 is generic")
    questions = "\n".join(f"Q{number}: {question}" for number, question in enumerate(result["questions"], start=1))

    user_prompt = f"Language: {result['language']}\nDifficulty: {result['difficulty']}\n\nQuestions:\n{questions}"

    response = client.chat.completions.parse(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format=JudgeResponse,
    )

    judge_response = response.choices[0].message.parsed
    if judge_response is None:
        raise RuntimeError("The judge returned an empty answer.")
    return judge_response


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: uv run python evaluation/judge.py <prompt_version> <judge_prompt_version>   (e.g. prompt_v1 judge_prompt_v1)")

    # Reads .env: OPENROUTER_API_KEY, OPENROUTER_BASE_URL and OPENROUTER_JUDGE_MODEL
    load_dotenv()
    print(f"Saved: {judge(sys.argv[1], sys.argv[2])}")
