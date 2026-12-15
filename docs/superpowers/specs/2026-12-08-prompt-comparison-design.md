# Prompt Comparison Page — Design

## Intent
Course task: write system prompts with different techniques and see which works best.
The user judges by reading the outputs side by side on a new page.

## Goals
- Top navigation bar (room for more pages later).
- New "Compare prompts" page: same inputs as the main page, one button, results of each prompt
  side by side in labelled, bordered columns.
- Three prompts now, each differing from a shared base by one thing:
  - **Zero-shot** — rules only (current prompt without the role).
  - **Role** — zero-shot + interviewer role (effectively the current prompt; main page keeps it).
  - **Few-shot** — zero-shot + 2–3 language-neutral example questions (style, not topics).
- In-memory cache on the comparison page only (`st.cache_data`), keyed by sorted languages,
  difficulty and prompt text. Errors are not cached. Main page stays uncached.

## Non-goals
- No Chain-of-Thought or other prompts whose output needs special handling (added later).
- No automated scoring; no `TASKS.md` items unless the user asks.

## Approaches
- **`st.navigation` + `app_pages/` (chosen)** — built-in, gives a top nav bar, scales to more pages.
- Legacy `pages/` folder — older pattern, discouraged.
- Hand-made menu — more code for the same result.
- (Earlier, for the comparison itself: a prompt dropdown on the main page or a terminal script were
  rejected — one result at a time / hard to read and show.)

## Design
- `main.py` — entry point: `load_dotenv()`, page config, `st.navigation([...], position="top").run()`.
- `app_pages/questions_one_prompt.py` — the current page, moved from `main.py` unchanged (uses `ROLE_PROMPT`).
- `app_pages/questions_compare_prompts.py` — the comparison page with the cached call.
- `src/interview_app/questions.py` — `ZERO_SHOT_PROMPT`, `ROLE_PROMPT` (replaces `SYSTEM_PROMPT`),
  `FEW_SHOT_PROMPT`; `create_prompt()` and `generate_questions()` take a `system_prompt` parameter.
- Tests updated for the new parameter, plus a test that the prompts differ as intended.

## Addition: Chain-of-Thought and Self-critique
- Zero-shot prompt split into `BASE_RULES` + `OUTPUT_RULE` (zero-shot text unchanged).
- `COT_PROMPT` = `BASE_RULES` + "reason step by step, then `## Questions`, then the list".
- `SELF_CRITIQUE_PROMPT` = `BASE_RULES` + "draft, critique, then `## Questions`, then the final list".
- `split_reasoning(text) -> (reasoning, questions)` splits at the marker; no marker → whole text
  is the questions. Reasoning is shown in a collapsible section on the compare page.
- Compare page shows prompts in rows of 3 columns. `max_tokens` raised to make room for reasoning.
- Rejected alternatives for the 2nd technique: step-back (too close to CoT), JSON output
  (changes format, not thinking).
