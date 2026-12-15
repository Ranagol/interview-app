# Evaluation instructions

How to measure whether a prompt writes good interview questions, and whether a new prompt is
better than an old one. Every stage has a numbered folder. Go through them in order: each
folder uses what the folders before it contain.

| Folder | What it holds | Who makes it |
|---|---|---|
| `00-criteria` | what "good" means | you |
| `01-dataset` | the test cases | you |
| `02-prompts-for-testing` | the prompts you want to test | you |
| `03-test-results` | what each prompt produced | triggered by `run_cases.py` |
| `04-judge-prompt` | the instructions for the LLM judge | you |
| `05-judge-results` | the judge's scores | triggered by `judge.py` |
| `06-comparison-rule` | when a new prompt counts as better | you |
| `07-comparison-results` | old prompt vs new prompt | triggered by `compare.py` |
| `08-hand-scores` | your own scores, to check the judge | the Hand scoring page |

All terminal commands are run from the project folder (`interview-app/`).

## Before you start

`.env` must contain these four lines (the values are your own):

```
OPENROUTER_API_KEY=...
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-6-luna                   # the model that writes the questions
OPENROUTER_JUDGE_MODEL=anthropic/claude-sonnet-5.5   # the model that scores them
```
You can change the models any time in .env.
The judge is a different model on purpose: a model tends to score its own writing too kindly.

---

## 00-criteria: what "good" means

**File:** `criteria.md`

The 4 criteria every set of 5 questions is scored on, each from 1 to 5:

1. Language match: are the questions about the requested language?
2. Difficulty match: do they fit the requested difficulty?
3. No duplicates: is every question a different question?
4. Interview usefulness: could an interviewer ask them as written?

Every score from 5 down to 1 has its own line, so the same set always gets the same score.

**Why first:** you can't measure "good" before you've written down what it means.
The judge (04) reads this file, so this is the only place the criteria are written.

No command. You write this file by hand.

## 01-dataset: the test cases

**File:** `dataset.json`

15 cases: every language (PHP, JavaScript, TypeScript, Python, Ruby) at every difficulty
(Easy, Medium, Hard). Example: `{"id": "php-easy", "language": "PHP", "difficulty": "Easy"}`.

**Why:** every prompt is tested on exactly the same cases, so the results can be compared.

No command. You write this file by hand. Oooor, you might ask an AI to help with it.

## 02-prompts-for-testing: the prompts

**Files:** `prompt_v1.txt`, `prompt_v2.txt`, ...

Each file is one version of the system prompt that writes the questions. This is what we measure.
To try a change, copy the latest prompt to a new file (`prompt_v3.txt`) and change the copy system prompt by adding more description.

**Why new files:** the old versions stay, so you can always compare against them.

No command. You write these files by hand. Oooor, you might ask an AI to help with it.

## 03-test-results: run a prompt on every case

**Files:** `result_prompt_v1.json`, `result_prompt_v2.json`, ...

Sends every case of `01-dataset` to the model with one prompt from `02`, and saves the
5 questions of each case, plus tokens, response time, cost, and whether the request succeeded.

```bash
uv run python evaluation/run_cases.py prompt_v1
```

Writes `03-test-results/result_prompt_v1.json`. Costs a fraction of a cent.

## 04-judge-prompt: the judge's instructions

**Files:** `judge_prompt_v1.txt`, ...

Tells the judge model how to score. When the judge runs, the text of
`00-criteria/criteria.md` is pasted in at `{criteria}`.

**Why a separate prompt:** scoring 15 cases × 4 criteria by hand for every prompt version
would take too long. The judge applies the same criteria every time.

No command. You write this file by hand. To change the judge, make a new file (`judge_prompt_v2.txt`).

## 05-judge-results: let the judge score

**Files:** `score_prompt_v1_judge_prompt_v1.json`, ...

The judge reads one result file from `03`, and gives each case a reason and a score for
each of the 4 criteria. Cases whose request failed are skipped.

```bash
uv run python evaluation/judge.py prompt_v1 judge_prompt_v1
```

The two names are: which prompt's results to score, and which judge prompt to use.
Writes `05-judge-results/score_prompt_v1_judge_prompt_v1.json`. Costs about $0.10.

## 06-comparison-rule: when is a new prompt better?

**File:** `comparison_rule.md`

A new prompt is better if every request succeeds, no criterion's average drops, and at
least one criterion's average goes up.

**Why written before comparing:** so the rule can't be bent to fit the numbers afterwards.

No command. You write this file by hand, before you compare.

## 07-comparison-results: compare two prompts

**Files:** `comparison_prompt_v1_prompt_v2_judge_prompt_v1.txt`, ...

Puts the scores of two prompts side by side: every case, the average per criterion, per
language and per difficulty, and the verdict with the rule from `06`.

```bash
uv run python evaluation/compare.py prompt_v1 prompt_v2 judge_prompt_v1
```

The three names are: the old prompt, the new prompt, and the judge prompt that scored both.
Only compare scores from the same judge prompt.

## 08-hand-scores: check the judge

**File:** `hand_score_round1.json`

The judge is an LLM too, and can be wrong. Here you score a few cases yourself, blind,
and see where you and the judge disagree.

Start the app and open the **Hand scoring** page:

```bash
uv run streamlit run main.py
```

Press 1–5 on the keyboard to score; the next item appears right away. Backspace goes back
one item. Every press is saved, so you can stop and continue later. After the last score,
the page shows your scores next to the judge's, with the judge's reasons.

The cases of the round are set in `evaluation/hand_scoring.py` (`ROUND` and `ROUND1_CASES`),
and so is the judge prompt whose scores you're compared with (`JUDGE_PROMPT_VERSION`).

**If you disagree a lot:** make the criteria (00) or the judge prompt (04) clearer, score
again (05), and check again on a few fresh cases.

---

## Testing a new prompt, step by step

1. Copy the latest prompt in `02-prompts-for-testing` to `prompt_v3.txt` and change it.
2. Run it on every case:

   ```bash
   uv run python evaluation/run_cases.py prompt_v3
   ```

3. Let the judge score it:

   ```bash
   uv run python evaluation/judge.py prompt_v3 judge_prompt_v1
   ```

4. Compare it with the old prompt:

   ```bash
   uv run python evaluation/compare.py prompt_v1 prompt_v3 judge_prompt_v1
   ```

5. Read the verdict, and the judge's reasons for the cases that changed.

## Rules

- **Nothing is overwritten.** If an output file already exists, the script stops. Delete the
  file to run that step again.
- **Every name says what it is:** `prompt_v1` and `judge_prompt_v1` are file names in `02` and `04`,
  and every output file name repeats them.
- **A new judge prompt means scoring again.** Scores from different judge prompts can't be
  compared, so score every prompt you want to compare with the new judge prompt first.

## Checking the code

```bash
uv run ruff check --fix && uv run pytest && uv run pyright
```
