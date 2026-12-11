Run Ruff, check and fix imports:            uv run ruff check --fix
Run tests:                                  uv run pytest
Check for type errors:                      uv run pyright

<!-- Run all checks -->
uv run ruff check --fix && uv run pytest && uv run pyright

## Run evaluation

uv run python evaluation/run_cases.py prompt_v1         this is the command for it

## Run the judge

uv run python evaluation/judge.py prompt_v1 judge_prompt_v1

## Steps
1. Create a new prompt, that you want to measure. If prompt_v1.txt exist, you create prompt_v2.txt. Change 
something in this new prompt, so we could measure the results of this change.
2. Run the terminal command     uv run python evaluation/run_cases.py prompt_v2
3. This will result in creating the evaluation/03-test-results/result_prompt_v2.json.