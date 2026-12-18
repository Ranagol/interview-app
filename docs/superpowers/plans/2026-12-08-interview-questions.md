# Interview Question Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Streamlit page that generates 5 web-developer interview questions for chosen languages and difficulty via OpenRouter.

**Architecture:** `src/interview_app/questions_be.py` holds prompts, message building and the API call (no Streamlit). `main.py` is the page only. Tests cover message building without network calls.

**Tech Stack:** Python 3.12, uv, Streamlit, `openai` client pointed at OpenRouter, `python-dotenv`, pytest.

**Spec:** `docs/superpowers/specs/2026-12-08-interview-questions-design.md`

## Global Constraints
- Model from env `OPENROUTER_MODEL`, key from env `OPENROUTER_API_KEY`.
- Exactly 5 questions, questions only (no answers).
- Languages: PHP, JavaScript, TypeScript, Python, Java, C#, Go, Ruby. Difficulties: Easy, Medium, Hard.
- Keep code simple; leave `src/interview_app/__init__.py` and its test untouched.
- No commits unless the user asks.

## Review Focus
1. No language selected → warning, no API call.
2. Missing `OPENROUTER_API_KEY` / `OPENROUTER_MODEL` → readable error, not a traceback.
3. API/network failure (bad key, unknown model) → readable error.
4. Model returns empty content → readable error rather than blank page.
5. Multiple languages → all appear in the user prompt.

---

### Task 1: Question logic

**Files:** Create `src/interview_app/questions_be.py`, Test `tests/test_questions.py`

**Interfaces — Produces:**
- `LANGUAGES: list[str]`, `DIFFICULTIES: list[str]`, `SYSTEM_PROMPT: str`
- `create_prompt(languages: list[str], difficulty: str) -> list[dict]`
- `generate_questions(languages: list[str], difficulty: str) -> str` — raises `RuntimeError` for missing env vars or empty reply.

- [ ] Write tests: system message first with `SYSTEM_PROMPT`; user message contains every language and the difficulty; `generate_questions` raises `RuntimeError` when env vars are missing.
- [ ] Run `uv run pytest tests/test_questions.py -v` → FAIL (module missing).
- [ ] Implement `questions_be.py`.
- [ ] Run tests → PASS.

### Task 2: Streamlit page

**Files:** Modify `main.py` (full rewrite)

**Interfaces — Consumes:** everything from Task 1.

- [ ] Write page: `load_dotenv()`, title + intro, multiselect, horizontal radio, button; warning if no language; spinner; `st.markdown` result; `st.error` on `RuntimeError` / `openai.OpenAIError`.
- [ ] Smoke test with Streamlit's `AppTest`: page renders, clicking with no language shows a warning.
