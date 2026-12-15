# Prompt Comparison Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Top nav bar plus a page comparing zero-shot, role and few-shot prompts side by side.

**Architecture:** `main.py` becomes the `st.navigation` entry point; pages live in `app_pages/`. Prompts live in `questions.py`; the page chooses which one to send.

**Tech Stack:** Python 3.12, uv, Streamlit 1.68, `openai` client → OpenRouter, pytest.

**Spec:** `docs/superpowers/specs/2026-12-08-prompt-comparison-design.md`

## Global Constraints
- `ZERO_SHOT_PROMPT` is the shared base; `ROLE_PROMPT` and `FEW_SHOT_PROMPT` each add one thing.
- Cache only on the comparison page, in memory; key = sorted languages, difficulty, prompt text.
- Main page behaviour unchanged. No commits unless asked.

## Review Focus
1. No language selected on the comparison page → warning, no API calls.
2. One prompt's call fails → error shown in that column only; other columns still render.
3. Same languages in a different order → served from cache (languages sorted).
4. Editing one prompt → only that prompt's column gets a fresh answer.
5. Missing `.env` settings → readable error, not a traceback.

---

### Task 1: Prompts and parameter
**Files:** Modify `src/interview_app/questions.py`, `tests/test_questions.py`
**Produces:** `ZERO_SHOT_PROMPT`, `ROLE_PROMPT`, `FEW_SHOT_PROMPT: str`;
`create_prompt(languages, difficulty, system_prompt) -> list[ChatCompletionMessageParam]`;
`generate_questions(languages, difficulty, system_prompt) -> str`.
- [ ] Update tests for the new parameter; add `test_prompts_differ_by_one_technique` (role text only in `ROLE_PROMPT`, examples only in `FEW_SHOT_PROMPT`, both start from/contain `ZERO_SHOT_PROMPT`).
- [ ] `uv run pytest` → FAIL; implement; `uv run pytest` → PASS.

### Task 2: Navigation and pages
**Files:** Modify `main.py`; Create `app_pages/questions_one_prompt.py`, `app_pages/questions_compare_prompts.py`
- [ ] Move page body to `app_pages/questions_one_prompt.py` (passes `ROLE_PROMPT`); `main.py` → navigation entry point.
- [ ] Build `questions_compare_prompts.py` with `@st.cache_data` wrapper and per-column error handling.
- [ ] AppTest smoke check: both pages render; compare with no language shows warning; one real comparison.
