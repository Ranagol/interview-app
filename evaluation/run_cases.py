"""Evaluation step 3: runs one prompt version on every case of dataset.json and saves the results.

Run with:  uv run python evaluation/run_cases.py prompt_v1
Reads:     evaluation/02-prompts-for-testing/prompt_v1.txt and evaluation/01-dataset/dataset.json (the model comes from .env)
Writes:    evaluation/03-test-results/result_prompt_v1.json
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAIError

from interview_app.questions_be import send_request_to_llm
from interview_app.shared.client_creator_be import get_model
from interview_app.shared.models_be import LLMResponse, ModelPricing
from interview_app.shared.pricing_be import calculate_cost, fetch_model_pricing

# This is a Path object. It contains the path to exactly this file.
# print(EVAL_DIR)         # /home/andor/learning/streamlit/interview-app/evaluation
EVAL_DIR = Path(__file__).parent


# Runs every case with the relevant prompt of relevant version and saves all results in one JSON file.
def run_cases(prompt_version: str, eval_dir: Path = EVAL_DIR) -> Path:

    # eval_dir is a Path object. It can add strings with /.
    result_file_path = eval_dir / "03-test-results" / f"result_{prompt_version}.json"

    # If a result already exists, we must not overwrite it with a new result
    if result_file_path.exists():
        sys.exit(f"{result_file_path} already exists. Delete it to rerun {prompt_version}.")

    # A Path object (eval_dir) can read the file at the end of the path
    prompt = (eval_dir / "02-prompts-for-testing" / f"{prompt_version}.txt").read_text()

    # A list, containing all the 15 test cases from the dataset.json
    cases = json.loads((eval_dir / "01-dataset" / "dataset.json").read_text())
    model = get_model()
    pricing = fetch_model_pricing(model)  # downloaded once, used for every case

    results = []
    # We need a number for every case, so we could display the progress in terminal
    case_counter = 1  

    # A case in this loop is a dictitonary.  Example: {"id": "php-easy", "language": "PHP", "difficulty": "Easy"}
    for case in cases:

        # For every case send request to LLM
        result = run_case_with_llm(case, prompt, prompt_version, model, pricing)

        results.append(result)
        status = "ok" if result["succeeded"] else f"FAILED: {result['error']}"
        print(f"[{case_counter}/{len(cases)}] {case['id']}: {status}")
        case_counter += 1

    result_file_path.parent.mkdir(exist_ok=True)
    result_file_path.write_text(json.dumps(results, indent=2))
    return result_file_path


# Sends one case to the AI. A failed request is saved with its error instead of stopping the run:
# this is the "Request succeeded?" code check from criteria.md.
def run_case_with_llm(case: dict, prompt: str, prompt_version: str, model: str, pricing: ModelPricing) -> dict:

    # Here we create a new dictionary, because 'case' must not be changed
    result = {
        "id": case["id"],
        "language": case["language"],
        "difficulty": case["difficulty"],
        "prompt_version": prompt_version,
        "model": model,
    }

    try:
        # sends one case to the LLM and stores the answer in llm_response
        llm_response = send_request_to_llm(case["language"], case["difficulty"], prompt)
    except (RuntimeError, OpenAIError) as error:

        # Theoretically, the LLM request could fail (no response). But even then, we must record this
        # So here we do not throw exception, we return what happened in the right format (result)
        # result | {}  -- here we merge the result dictionary with this {} object 
        return result | {
            "succeeded": False,
            "error": str(error),
            "questions": None,
            "input_tokens": None,
            "output_tokens": None,
            "response_time": None,
            "cost": None,
        }

    # If no exception and the request was succesfull, return the result {} merged with this {}
    return result | {
        "succeeded": True,
        "error": None,
        "questions": llm_response.question_set.questions,
        "input_tokens": llm_response.input_tokens,
        "output_tokens": llm_response.output_tokens,
        "response_time": round(llm_response.response_time, 2),
        "cost": calculate_case_cost(llm_response, pricing),
    }


# The cost of one request, or None if OpenRouter did not report the token counts.
# A string keeps the exact Decimal value (a JSON number could be rounded).
def calculate_case_cost(llm_response: LLMResponse, pricing: ModelPricing) -> str | None:
    if llm_response.input_tokens is None or llm_response.output_tokens is None:
        return None
    return str(calculate_cost(llm_response.input_tokens, llm_response.output_tokens, pricing).total)

# This is the starting point for the script
# __name__ will return a string __main__ if this file was started from the terminal. This is important
# because we have tests for this script, and then it is not started from a terminal, and then we 
# expect a different behaviour. So, if this was started in terminal, then...
if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: uv run python evaluation/run_cases.py <prompt_version>   (e.g. prompt_v1)")

    # Reads .env and makes OPENROUTER_API_KEY, OPENROUTER_MODEL and OPENROUTER_BASE_URL available, so the script can call OpenRouter.
    load_dotenv()  
    # run_cases() is the main function that we want to trigger. Runs the 15 cases.
    print(f"Saved: {run_cases(sys.argv[1])}")
