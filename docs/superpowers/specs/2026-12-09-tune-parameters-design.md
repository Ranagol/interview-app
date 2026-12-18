# Tune Parameters Page — Design

## Intent
Course demonstration: show how LLM settings change the answer to the same task. Not a production
feature; keep it simple.

## Goals
- New page `app_pages/tune_parameters_fe.py` ("Tune parameters", `:material/tune:`), in the nav bar and as a
  third card on Home.
- Shared inputs (languages, difficulty) and one "Generate both" button.
- Two columns, same prompt (`ROLE_PROMPT`), run one after the other:
  - **Default settings**: exactly like the Generate page.
  - **Custom settings**: reasoning effort, max tokens, verbosity, optional seed.
- Under each answer: output tokens and seconds.
- Results kept in `st.session_state` (no cache: every click is a fresh experiment).

## Non-goals
- No model choice; the `.env` model is used. No `temperature`/`top_p` (the model doesn't support them).
- No true parallel requests (threads add complexity for a few seconds saved).

## Approaches (for which settings to offer)
- A. Page adapts to any model via OpenRouter's model list — rejected: more than a demo needs.
- B. Hard-coded controls for the `.env` model — **chosen by the user**.
- C. Show every setting always — rejected: unsupported settings are silently ignored, misleading.

## Design
- `constants_be.py`: `ReasoningEffort` (none, minimal, low, medium, high, xhigh, max) and `Verbosity`
  (low, medium, high) Literals + lists. All values verified with real calls on 2026-12-09.
- `models_be.py`: `ModelSettings` (effort, `max_tokens` 100–8000, verbosity, `seed` optional ≥ 0) and
  `LLMResponse` (answer, output tokens, seconds).
- `questions_be.py`: `send_request_to_llm(..., settings=None) -> LLMResponse` holds the logic;
  `generate_questions()` keeps its signature and returns `send_request_to_llm(...).answer`, so the other
  pages are unchanged. A cut-off answer (`LengthFinishReasonError`) becomes a readable RuntimeError.
- `main.py` + `home_fe.py`: register the page, add a Home card.
- Tests: `ModelSettings` validation; the settings really reach the HTTP request (fake transport);
  cut-off message; page test with a fake `send_request_to_llm`.
