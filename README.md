# Interview prep for web developers

A Streamlit app that uses an LLM (through [OpenRouter](https://openrouter.ai)) to help with
web developer job interviews and demonstrate basic AI Engineer terms. 

Besides the question generator, the app has pages that show how prompts and model settings
change the answers, an HR chatbot, and a guardrails experiment.

## Pages

**Practice** (for candidates)

| Page | What it does |
|---|---|
| Home | A task map for the review: each course task and the page that shows it |
| Generate questions | Pick a model, a language and a difficulty, get 5 questions, and see what the request cost |
| HR chatbot | A multi-turn chat with an experienced recruiter about interviews, CVs and careers |

**Look under the hood** (how prompts and settings change the answers)

| Page | What it does |
|---|---|
| Compare prompts | The same request with 5 prompting techniques side by side: zero-shot, role, few-shot, chain-of-thought, self-critique |
| Tune parameters | The same request with the model's default settings and with your own (reasoning effort, verbosity, max tokens) |
| Concise vs. detailed | The same request asking for short questions and for detailed ones, with words per question, tokens and time |
| Interviewer guide | For interviewers: criteria for judging a candidate's answers (strong / average / weak, red flags) |
| Guardrails | Prompt injection attacks against a weak model, with and without a chain of guardrails |
<!-- Hidden for now, like the page in the app:
| Hand scoring | Score question sets yourself (keys 1–5) and compare your scores with the LLM judge's |
-->

## How it works

1. The page checks the user's choices with Pydantic (`QuestionRequest` in `models_be.py`).
2. The app builds the messages: a **system prompt** (the LLM's instructions, in `prompts_be.py`)
   and a **user prompt** with the chosen language and difficulty.
3. The request goes to OpenRouter through the `openai` Python package, because OpenRouter
   accepts the same API as OpenAI.
4. `response_format=QuestionSet` makes the model answer in a fixed JSON shape, so the app
   always gets exactly 5 questions back.
5. Streamlit shows the questions. The Generate page also downloads the model's price from
   OpenRouter's models endpoint and shows the cost of the request.

### Guardrails

On the Guardrails page, every message goes through these layers in order, and the first
layer that blocks stops the rest:

1. **Input validation**: not empty, at most 500 characters (plain Python)
2. **Injection keywords**: blocks known attack phrases (plain Python)
3. **LLM scope**: a second model (`OPENROUTER_GUARD_MODEL` in `.env`) labels the message as on topic or off topic
4. **Weak model**: the model that answers (`OPENROUTER_WEAK_MODEL` in `.env`, weak on purpose)
5. **Secret leak check**: blocks an answer that contains the fake secret (plain Python)
6. **LLM answer check**: the second model checks that the answer stayed on topic

## Getting started

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/), the Python package manager this project uses.
2. Get the code and go into the project folder:

   ```bash
   git clone <repository-url>
   cd interview-app
   ```

3. Install Python 3.12 and the dependencies into `.venv/` (uv downloads Python if you don't have it):

   ```bash
   uv sync
   ```

4. Create your `.env` file from the example:

   ```bash
   cp .env.example .env
   ```

5. Open `.env` and replace `my-secret-key` with your own OpenRouter API key
   (create one at [openrouter.ai/keys](https://openrouter.ai/keys)). You can also change the models.
   `.env` is gitignored, so your key is never committed.
6. Start the app:

   ```bash
   uv run streamlit run main.py
   ```

   It opens in your browser at `http://localhost:8501`.

## Prompt evaluation

The `evaluation/` folder measures whether a prompt writes good questions, and whether a new
prompt is better than an old one: a test dataset, an LLM judge that scores the results against
written criteria, a comparison rule, and hand scores to check the judge. The steps and
commands are in [evaluation/README.md](evaluation/README.md).

## Checking the code

```bash
uv run ruff check --fix && uv run pytest && uv run pyright
```

- `ruff`: lint and sort imports
- `pytest`: the tests in `tests/`
- `pyright`: type check

## Project structure

```
main.py                    entry point: loads .env, sets up the navigation bar
app_pages/                 one file per page (only Streamlit code). This is the frontend section.
  components/                parts used by several pages
    review_note_fe.py          the foldable note about what a page demonstrates
    task_map_fe.py             the course tasks and the page that shows each one
src/interview_app/         the logic, no Streamlit code
  questions_be.py            builds the prompt and sends the question request
  interviewer_guide_be.py    the Interviewer guide request
  chatbot_be.py              the HR chatbot's request
  guardrails_be.py           the Guardrails page's layers and attacks
  shared/                    helpers used by several pages, not tied to one page
    client_creator_be.py       the OpenRouter client and the model choice
    prompts_be.py              all system prompts
    models_be.py               Pydantic models for requests and answers
    pricing_be.py              model prices and request cost
    constants_be.py            languages, difficulties, models, token limits
evaluation/                prompt evaluation (see evaluation/README.md)
tests/                     pytest tests
.streamlit/config.toml     picks the app's theme (one line to switch)
.streamlit/themes/         the themes: Dusk (dusk.toml + dusk.css) and Nord (nord.toml)
```

## Tech stack

Python 3.12, Streamlit, OpenRouter (via the `openai` package), Pydantic, python-dotenv, uv.
