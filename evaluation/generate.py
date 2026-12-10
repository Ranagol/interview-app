"""Evaluation step 3: runs one prompt version on every case of dataset.json and saves the outputs.

Run with:  uv run python evaluation/generate.py v1
Reads:     evaluation/prompts/v1.txt and evaluation/dataset.json (the model comes from .env)
Writes:    evaluation/results/v1_outputs.json
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAIError

from interview_app.client_creator import get_model
from interview_app.models import LLMResponse, ModelPricing
from interview_app.pricing import calculate_cost, fetch_model_pricing
from interview_app.question_generator import send_request_to_llm

# This is a Path object. It contains the path to exactly this file.
# print(EVAL_DIR)         # /home/andor/learning/streamlit/interview-app/evaluation
EVAL_DIR = Path(__file__).parent


# Runs every case with the relevant prompt of relevant version and saves all outputs in one JSON file.
def generate(version: str, eval_dir: Path = EVAL_DIR) -> Path:

    # eval_dir is a Path object. It can add strings with /.
    output_file_path = eval_dir / "results" / f"{version}_outputs.json"

    # If an output already exists, we must not overwrite it with a new output
    if output_file_path.exists():
        sys.exit(f"{output_file_path} already exists. Delete it to rerun {version}.")

    # A Path object (eval_dir) can read the file at the end of the path
    prompt = (eval_dir / "prompts" / f"{version}.txt").read_text()

    # A list, containing all the 15 test cases from the dataset.json
    cases = json.loads((eval_dir / "dataset.json").read_text())
    model = get_model()
    pricing = fetch_model_pricing(model)  # downloaded once, used for every case

    outputs = []
    # We need a number for every case, so we could display the progress in terminal
    case_counter = 1  

    # A case in this loop is a dictitonary.  Example: {"id": "php-easy", "language": "PHP", "difficulty": "Easy"}
    for case in cases:

        # For every case send request to LLM
        output = run_case_with_llm(case, prompt, version, model, pricing)

        outputs.append(output)
        status = "ok" if output["succeeded"] else f"FAILED: {output['error']}"
        print(f"[{case_counter}/{len(cases)}] {case['id']}: {status}")
        case_counter += 1

    output_file_path.parent.mkdir(exist_ok=True)
    output_file_path.write_text(json.dumps(outputs, indent=2))
    return output_file_path


# Sends one case to the AI. A failed request is saved with its error instead of stopping the run:
# this is the "Request succeeded?" code check from criteria.md.
def run_case_with_llm(case: dict, prompt: str, version: str, model: str, pricing: ModelPricing) -> dict:

    # Here we create a new dictionary, because 'case' must not be changed
    output = {
        "id": case["id"],
        "language": case["language"],
        "difficulty": case["difficulty"],
        "prompt_version": version,
        "model": model,
    }

    try:
        # sends one case to the LLM and stores the answer in result
        result = send_request_to_llm(case["language"], case["difficulty"], prompt)
    except (RuntimeError, OpenAIError) as error:

        # Theoretically, the LLM request could fail (no response). But even then, we must record this
        # So here we do not throw exception, we return what happened in the right format (output)
        # output | {}  -- here we merge the output dictionary with this {} object 
        return output | {
            "succeeded": False,
            "error": str(error),
            "questions": None,
            "input_tokens": None,
            "output_tokens": None,
            "response_time": None,
            "cost": None,
        }

    # If no exception and the request was succesfull, return the output {} merged with this {}
    return output | {
        "succeeded": True,
        "error": None,
        "questions": result.question_set.questions,
        "input_tokens": result.input_tokens,
        "output_tokens": result.output_tokens,
        "response_time": round(result.response_time, 2),
        "cost": calculate_case_cost(result, pricing),
    }


# The cost of one request, or None if OpenRouter did not report the token counts.
# A string keeps the exact Decimal value (a JSON number could be rounded).
def calculate_case_cost(result: LLMResponse, pricing: ModelPricing) -> str | None:
    if result.input_tokens is None or result.output_tokens is None:
        return None
    return str(calculate_cost(result.input_tokens, result.output_tokens, pricing).total)

# This is the starting point for the script
# __name__ will return a string __main__ if this file was started from the terminal. This is important
# because we have tests for this script, and then it is not started from a terminal, and then we 
# expect a different behaviour. So, if this was started in terminal, then...
if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: uv run python evaluation/generate.py <version>   (e.g. v1)")

    # Reads .env and makes OPENROUTER_API_KEY, OPENROUTER_MODEL and OPENROUTER_BASE_URL available, so the script can call OpenRouter.
    load_dotenv()  
    # generate() is the main function that we want to trigger. Runs the 15 cases.
    print(f"Saved: {generate(sys.argv[1])}")
