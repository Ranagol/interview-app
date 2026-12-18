# Model Picker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A "Model" dropdown on the Generate page that overrides `OPENROUTER_MODEL` from `.env` for that page only.

**Architecture:** `send_request_to_llm()` gets an optional `model` argument (falls back to `.env`). The Generate page shows a selectbox built from `MODELS` in `constants_be.py`, preselecting the `.env` model, and passes the choice through.

**Tech Stack:** Python 3.12, Streamlit, openai SDK (OpenRouter), pytest, AppTest.

**Spec:** `docs/superpowers/specs/2026-12-09-model-picker-design.md`

## Global Constraints

- Generate page only; `generate_questions()`, Compare and Tune parameters pages unchanged.
- No commits (the user commits manually).
- After editing Python files: `uv run ruff check --fix`.

## Review Focus

- `.env` model not in the list → it must still be selectable and preselected (test in Task 2).
- `OPENROUTER_MODEL` missing from `.env` → dropdown starts on `MODELS[0]`, no crash.
- Switching the dropdown after generating → old questions stay, labelled with the model that wrote them (test in Task 2).
- `~` alias IDs → price lookup uses the same ID, which exists in the catalog; no special handling.

---

### Task 1: `model` override in `send_request_to_llm`

**Files:**
- Modify: `src/interview_app/questions_be.py`
- Test: `tests/test_settings.py`

**Interfaces:**
- Produces: `send_request_to_llm(languages, difficulty, system_prompt, settings: ModelSettings | None = None, model: str | None = None) -> LLMResponse`; `LLMResponse.model` is the model actually used.

- [ ] **Step 1: Failing tests** in `tests/test_settings.py`, using `fake_openrouter`:
  - `test_chosen_model_replaces_the_env_model`: `send_request_to_llm(["Python"], "Medium", ROLE_PROMPT, model="openai/gpt-6.1-terra")` → `requests[0]["model"] == "openai/gpt-6.1-terra"` and `result.model == "openai/gpt-6.1-terra"`.
  - `test_without_a_chosen_model_the_env_model_is_used`: no `model` → `requests[0]["model"] == "test-model"`.
- [ ] **Step 2:** `uv run pytest tests/test_settings.py -v` → first test FAILS (unexpected keyword `model`).
- [ ] **Step 3:** Add the parameter; `model = model or os.environ.get("OPENROUTER_MODEL")`.
- [ ] **Step 4:** Tests PASS.

### Task 2: `MODELS` list and the Generate page picker

**Files:**
- Modify: `src/interview_app/shared/constants_be.py`, `app_pages/generate_questions_fe.py`
- Test: `tests/test_pages.py`

**Interfaces:**
- Consumes: `send_request_to_llm(..., model=...)` from Task 1.
- Produces: `MODELS: list[str]` (the 25 IDs from the spec, paid by provider then free strongest→weakest).

- [ ] **Step 1: Failing tests** in `tests/test_pages.py` (`monkeypatch.setenv("OPENROUTER_MODEL", ...)`; `fake_send_request_to_llm` gains `model=None` and records it):
  - `test_generate_page_starts_on_the_env_model`: env `openai/gpt-6-luna` → `app.selectbox(key="model").value == "openai/gpt-6-luna"`.
  - `test_generate_page_adds_an_env_model_that_is_not_in_the_list`: env `some/other-model` → value is it, and `options[0] == "some/other-model"`.
  - `test_generate_page_uses_the_chosen_model_and_shows_it`: select `anthropic/claude-sonnet-5.5`, generate → recorded model is it; then select another model → captions still contain `Written by anthropic/claude-sonnet-5.5`.
- [ ] **Step 2:** Run → FAIL (no selectbox).
- [ ] **Step 3:** `MODELS` in `constants_be.py`; in `generate_questions_fe.py` a `st.selectbox("Model", options, index=..., key="model")` above Languages, model passed to `send_request_to_llm`, saved in `st.session_state["generated"]["model"]`, and the cost caption prefixed with `Written by {model} · `. "Price unavailable" caption also names the model.
- [ ] **Step 4:** All tests PASS.

### Task 3: Verify

- [ ] `uv run pytest`, `uv run ruff check --fix`, `uv run pyright` — all clean.
- [ ] Run the app headless (Playwright): dropdown above Languages, preselected `.env` model.
