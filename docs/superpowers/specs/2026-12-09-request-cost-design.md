# Request Cost on the Generate Page — Design

## Intent
Course task: calculate and show the price of a request, using prices from OpenRouter's models
endpoint (https://openrouter.ai/api/v1/models). Generate page only.

## Decisions
- **Approaches considered:** A. full cost after each request (input + output) — **chosen**;
  B. input cost only — leaves out the larger part; C. estimate before sending — output unknown,
  needs a tokenizer.
- Shown under the questions: `375 input tokens · $0.0000375 · 194 output tokens · $0.0000970 ·
  Total: $0.0001345` (7 decimals). "Price unavailable" if the price list can't be loaded.
- Money as `Decimal`. Price list cached for 1 hour (`st.cache_data`).
- Verified 2026-12-09: 375 × $0.0000001 + 194 × $0.0000005 = $0.0001345, equal to the cost
  OpenRouter itself reported for that call.
- Not handled: the higher price tier above 272,000 input tokens (the app uses ~400).

## Design
- `models_be.py`: `ModelPricing` (prompt, completion: Decimal per token), `CostBreakdown`;
  `LLMResponse` gains `input_tokens` and `model`.
- `pricing_be.py` (no Streamlit): `find_model_pricing(models_json, model)`,
  `fetch_model_pricing(model)` (errors → RuntimeError), `calculate_cost(...)`.
- `generate_questions_fe.py`: uses `send_request_to_llm()`; cost saved in session state with the questions.
