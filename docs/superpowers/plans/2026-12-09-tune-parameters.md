# Tune Parameters Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A page comparing default vs. user-chosen LLM settings for the same request.
**Architecture:** Settings validated by a Pydantic model, passed through `send_request_to_llm()`;
`generate_questions()` unchanged for existing pages.
**Tech Stack:** Streamlit 1.68, openai 3.66 (`parse`), Pydantic 2.14, pytest + AppTest.
**Spec:** `docs/superpowers/specs/2026-12-09-tune-parameters-design.md`

## Global Constraints
- Model only from `OPENROUTER_MODEL`. Never commit (the user commits manually).
- Existing pages and tests must keep passing unchanged.

## Review Focus
1. `max_tokens` too low → readable "cut off" message, not "Could not reach OpenRouter."
2. Seed switched off → no `seed` sent at all.
3. Default column sends no effort/verbosity/seed (identical to Generate page).
4. Results stay after clicking other widgets; failed calls not retried on rerun.
5. Changing the custom controls after generating doesn't relabel the old result.

### Task 1: Settings in the generator
**Files:** `options.py`, `models.py`, `question_generator.py`, `tests/test_question_generator.py`
**Produces:** `ModelSettings`, `LLMResponse`, `send_request_to_llm(languages, difficulty, system_prompt, settings=None) -> LLMResponse`
- [ ] Tests: settings validation; request body contains/omits the settings; cut-off message → FAIL
- [ ] Implement → PASS

### Task 2: Page
**Files:** `app_pages/change-parameters.py`, `main.py`, `app_pages/home.py`, `tests/test_pages.py`
- [ ] Page test: both results stay, 2 calls, custom settings passed → FAIL
- [ ] Implement page, nav entry, Home card → PASS
- [ ] Hook, real calls, headless browser check
