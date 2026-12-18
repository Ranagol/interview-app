# Interview Question Generator — Design

## Intent
A course project: a Streamlit page that generates 5 interview questions for web developers.
Main goal is learning how the pieces connect; it should still be polished enough for a portfolio.
Code must stay simple.

## Goals
- User picks one or more languages and a difficulty, clicks a button, sees 5 numbered questions.
- Model comes from `OPENROUTER_MODEL` in `.env`; API key from `OPENROUTER_API_KEY`.
- Friendly UX: title + short intro, spinner while generating, clear error messages.

## Non-goals
- No junior/medior/senior level (overlaps with difficulty — dropped).
- No answers, hints, or evaluation — questions only.
- No extras from `TASKS.md` (model settings, JSON output, pricing, chat, etc.).

## Approaches
- **A. Everything in `main.py`** — simplest, but prompt logic is mixed with UI and hard to test.
- **B. Logic module + thin UI (chosen)** — `questions_be.py` holds prompts and the API call, `main.py`
  is the page only. Same size, clearer separation, prompt logic is testable. Picked by the user.

## Design
**`src/interview_app/questions_be.py`** (no Streamlit imports)
- `LANGUAGES` — fixed list: PHP, JavaScript, TypeScript, Python, Java, C#, Go, Ruby.
- `DIFFICULTIES` — `["Easy", "Medium", "Hard"]`.
- `SYSTEM_PROMPT` — the rules: act as a web developer interviewer; return exactly 5 questions as a
  numbered Markdown list, no answers, no intro text; what easy / medium / hard mean.
- `create_prompt(languages, difficulty)` — returns the `[system, user]` message list; the user
  prompt contains only the chosen languages and difficulty.
- `generate_questions(languages, difficulty)` — reads env vars, calls OpenRouter via the `openai`
  client (`base_url="https://openrouter.ai/api/v1"`), returns the text.

**`main.py`** (Streamlit page, run with `uv run streamlit run main.py`)
- `load_dotenv()`, title, one-line intro.
- `st.multiselect` for languages, `st.radio` (horizontal) for difficulty, a "Generate questions" button.
- No language selected → `st.warning`, no API call.
- Missing env vars or API error → `st.error` with a plain-language message.
- Otherwise `st.spinner` while calling, then `st.markdown` of the result.

**`tests/test_questions.py`**
- Tests for `create_prompt` (system prompt first, languages and difficulty appear in user prompt).
  No real API calls.

## Left to the builder
- Exact wording of the prompts and UI text.
- Small details such as `max_tokens` and page config.
- Existing `src/interview_app/__init__.py` (`main()` greeting) and its test stay untouched.
