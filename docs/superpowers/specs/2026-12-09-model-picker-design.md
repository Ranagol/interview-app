# Model Picker on the Generate Page — Design

## Intent
Let the user choose which OpenRouter model writes the questions on the Generate page, instead of
always using `OPENROUTER_MODEL` from `.env`. The `.env` model stays the default. Generate page only.

## Decisions
- **Approaches considered:** A. optional `model` argument on `send_request_to_llm()`, falling back to
  `.env` — **chosen**; B. change `os.environ["OPENROUTER_MODEL"]` at runtime — rejected, it would
  switch the model for the other pages and other browser tabs too; C. load the list live from
  OpenRouter's models API — rejected, an extra download and failure point for a hand-picked list.
- **The list:** 25 model IDs, checked against the live catalog on 2026-12-09. Only models that
  support structured outputs (the app's fixed JSON answer), text in and text out. Dropped for
  having no or only weak structured-output support: `minimax/minimax-m2.7`,
  `nvidia/nemotron-3-ultra-550b-a55b:free`, `nvidia/nemotron-3.5-lightning:free`,
  `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `google/gemma-4-31b-it:free`,
  `google/gemma-4-26b-a4b-it:free`, `recursive/flint-v1.1:free`.
- **Order:** paid models grouped by provider, then the free ones from strongest to weakest.
- **Default:** the `.env` model is selected when the page opens. If it isn't one of the 25, it is
  added at the top of the dropdown. _(Claude's call.)_
- **Model shown with the result:** the caption under the questions says which model wrote them,
  since the questions stay on screen after switching models. _(Claude's call, accepted.)_

## Design
- `constants_be.py`: `MODELS: list[str]` with the 25 IDs.
- `questions_be.py`: `send_request_to_llm(..., model: str | None = None)`; `None` → `.env`.
  `generate_questions()`, the Compare and Tune parameters pages are unchanged.
- `generate_questions_fe.py`: `st.selectbox("Model", ...)` at the top of the card, above Languages; the
  chosen model is passed to `send_request_to_llm()` and saved with the result.

## Tests
- A chosen model replaces the `.env` model in the request; with no choice, the `.env` model is used.
- The dropdown starts on the `.env` model; a `.env` model outside the list is added to it.
- The chosen model reaches `send_request_to_llm()` and is shown with the result.
