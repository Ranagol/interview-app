# Evaluation step 3: generation script (short design)

## Why
Course Hard task 3: evaluate the prompt systematically with a test dataset and an LLM judge.
This step produces the outputs the judge will score later, labeled by prompt version,
so prompt versions can be compared on the same 15 cases.

## Goals / non-goals
- Goal: run one prompt version on all 15 cases of `evaluation/dataset.json` and save every output.
- Non-goals (later steps): judging, comparing, choosing the model per run, repeated runs per case.
- Anti-goal: touching the app. The evaluation prompt lives only in `evaluation/`.

## Approach
A plain Python script run from the terminal. It reuses the app's `send_request_to_llm`,
so the security rules and the "exactly 5 different questions" check work exactly as in the app.

## Decided together
- Prompt versions are text files: `evaluation/prompts/v1.txt`, `v2.txt`, ... Old versions are never edited.
- `v1.txt` is an exact copy of `ROLE_PROMPT` from `src/interview_app/shared/prompts_be.py`.
- The model is always the one from `.env` (no model choice per run).
- Each case runs once.
- Saved per case: questions, model, tokens, response time and cost.

## Design
- Run: `uv run python evaluation/run_cases.py v1`
- The script loads `.env`, reads `evaluation/prompts/<version>.txt` and `evaluation/dataset.json`.
- For each case it calls `send_request_to_llm(language, difficulty, prompt)` and prints one progress line.
- Cost uses the existing `fetch_model_pricing` (once per run) and `calculate_cost`.
- A failed request (format error, cut-off answer, API error) does not stop the run.
  The case is saved with `"succeeded": false` and the error message. This is the code check.
- Output: `evaluation/results/<version>_outputs.json`, a list with one entry per case:

```json
{
  "id": "php-easy",
  "language": "PHP",
  "difficulty": "Easy",
  "prompt_version": "v1",
  "model": "openai/gpt-6-luna",
  "succeeded": true,
  "error": null,
  "questions": ["...", "...", "...", "...", "..."],
  "input_tokens": 410,
  "output_tokens": 230,
  "response_time": 3.2,
  "cost": "0.00041"
}
```

## Claude's calls (check these)
- If the results file for that version already exists, the script stops with a message
  instead of overwriting it, so judged outputs can't be replaced by accident. Delete the file to rerun.
- Cost is saved as a string, so the exact `Decimal` value survives JSON.
- One unit test with a fake `send_request_to_llm` (no real API calls): checks the file is written
  and a failed case is recorded instead of stopping the run.
