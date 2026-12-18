"""Tests for the price lookup and the cost calculation (no network needed)."""

from decimal import Decimal

import pytest

from interview_app.shared.models_be import ModelPricing
from interview_app.shared.pricing_be import calculate_cost, find_model_pricing

# Shaped like OpenRouter's https://openrouter.ai/api/v1/models answer (prices in USD per token)
MODELS_JSON = {
    "data": [
        {"id": "some/other-model", "pricing": {"prompt": "0.000003", "completion": "0.000015"}},
        {
            "id": "openai/gpt-6-luna",
            "pricing": {
                "prompt": "0.0000001",
                "completion": "0.0000005",
                "web_search": "0.01",  # extra fields are ignored
            },
        },
    ]
}


def test_finds_the_prices_of_the_model():
    pricing = find_model_pricing(MODELS_JSON, "openai/gpt-6-luna")

    assert pricing == ModelPricing(prompt=Decimal("0.0000001"), completion=Decimal("0.0000005"))


def test_missing_model_raises_readable_error():
    with pytest.raises(RuntimeError, match="no-such/model"):
        find_model_pricing(MODELS_JSON, "no-such/model")


def test_cost_of_a_real_request_is_exact():
    # Real numbers from a Generate request on 2026-12-09; OpenRouter itself reported $0.0001345
    pricing = ModelPricing(prompt=Decimal("0.0000001"), completion=Decimal("0.0000005"))

    cost = calculate_cost(input_tokens=375, output_tokens=194, pricing=pricing)

    assert cost.input_cost == Decimal("0.0000375")
    assert cost.output_cost == Decimal("0.0000970")
    assert cost.total == Decimal("0.0001345")
