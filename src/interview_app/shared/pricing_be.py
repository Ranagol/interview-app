"""Model prices from OpenRouter and the cost of a request. Contains no Streamlit code."""

import json
import urllib.request

from pydantic import ValidationError

from interview_app.shared.models_be import CostBreakdown, ModelPricing

# OpenRouter's public list of all models, including their prices (no API key needed)
MODELS_URL = "https://openrouter.ai/api/v1/models"


# Download the price list and return the prices of one model.
def fetch_model_pricing(model: str) -> ModelPricing:
    try:
        with urllib.request.urlopen(MODELS_URL, timeout=10) as response:
            models_json = json.load(response)
    except (OSError, ValueError) as error:  # no connection, timeout, or not valid JSON
        raise RuntimeError("Could not load the price list from OpenRouter.") from error
    return find_model_pricing(models_json, model)


# Find one model in the price list. Kept separate from the download, so it can be tested
# without the internet.
def find_model_pricing(models_json: dict, model: str) -> ModelPricing:
    for entry in models_json.get("data", []):
        if entry.get("id") == model:
            try:
                return ModelPricing.model_validate(entry["pricing"])
            except (KeyError, ValidationError) as error:
                raise RuntimeError(f"The price list has no valid prices for {model}.") from error
    raise RuntimeError(f"The price list has no entry for {model}.")


# Tokens times price per token, for input and output separately.
# (OpenRouter charges more above 272,000 input tokens; this app sends about 400, so that
# higher price tier is not handled here.)
def calculate_cost(input_tokens: int, output_tokens: int, pricing: ModelPricing) -> CostBreakdown:
    input_cost = input_tokens * pricing.prompt
    output_cost = output_tokens * pricing.completion
    return CostBreakdown(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        input_cost=input_cost,
        output_cost=output_cost,
        total=input_cost + output_cost,
    )
