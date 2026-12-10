# CLAUDE.md

## Tech stack
Python, Streamlit, OpenRouter

## App description
This app can generate job interview questions for web developers. The user states whether he is 
junior/medior/senior, his his desired programming language(s)(example: PHP, JS, Python), and the 
difficulty level (easy/medium/hard). The app then needs to call OpenRouter, write a system prompt as 
the instructions for an LLM, and write his own prompt. The output should be 5 interview questions.
And this should be displayed for the user with Streamlit.

## Tooling

- Package/env manager: **uv**. Python 3.12 (`.python-version`); the project venv is `.venv/`.
- Build backend: `uv_build` with a `src/` layout (package `interview_app`).
- Runtime dependencies: `streamlit`, `openai` (used as the OpenRouter client), `python-dotenv`, `pydantic` (request/response validation).

```bash
uv sync                    # install/refresh the venv from uv.lock
uv add <pkg>               # add a dependency (updates pyproject.toml + uv.lock)
uv run streamlit run main.py   # run the app
uv run pytest              # run the tests
uv run pyright             # type-check (settings in [tool.pyright], pyproject.toml)
uv run ruff check --fix    # lint + sort imports (settings in [tool.ruff], pyproject.toml)
```

After editing Python files, run `uv run ruff check --fix` so imports stay sorted.

## Streamlit skill

`.claude/skills/developing-with-streamlit` (and the mirror in `.agents/skills/`) is a symlink into the user's global Python 3.10 site-packages Streamlit install, not the project venv. Load that skill for any Streamlit work. If the symlink is broken (e.g. global Streamlit removed/upgraded), it will need re-pointing.

## Secrets

`.env` exists locally and is gitignored; `.streamlit/secrets.toml` is also gitignored (`.streamlit/config.toml` is meant to be committed).

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.
- When possible, do only one thing in one code line 
- Names of functions, variables and classes must be short, descriptive, so it helps understanding the code 
- 

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarifi-cation.

---

