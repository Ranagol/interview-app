"""Page: the home page, with a map of the course tasks for the review demo.

Each table row is one task: where in the app it is shown, what to do there, and which code does it.
The rows are in demo order: the required tasks first, then the optional ones (Easy, Medium, Hard), then the grading criteria.
"""

import streamlit as st

st.title(":material/work: Interview prep for web developers")


# The pages, as (file, link text). None means the task is not on one page.
GENERATE = ("app_pages/questions_one_prompt.py", "Generate questions")
COMPARE = ("app_pages/questions_compare_prompts.py", "Compare prompts")
PARAMETERS = ("app_pages/questions_parameters.py", "Tune parameters")
STYLES = ("app_pages/questions_styles.py", "Concise vs. detailed")
GUIDE = ("app_pages/interviewer_guide.py", "Interviewer guide")
CHATBOT = ("app_pages/chatbot.py", "HR chatbot")
GUARDRAILS = ("app_pages/guardrails.py", "Guardrails")
HAND_SCORING = ("app_pages/hand_scoring.py", "Hand scoring")  # hidden from the menu, but the link works

# One row: (task, page, what to do there, code)
REQUIRED = [
    ("Front-end built with Streamlit", None, "Click through the pages in the top bar.", "`main.py`, `app_pages/`"),
    (
        "An allowed model (`openai/gpt-6-luna`)",
        GENERATE,
        "Point at the Model dropdown: the default comes from `.env`.",
        "`.env`, `shared/client_creator.py`",
    ),
    (
        "At least 5 system prompts with different techniques",
        COMPARE,
        "Run once: zero-shot, role, few-shot, chain-of-thought and self-critique side by side.",
        "`shared/prompts.py`",
    ),
    (
        "Defensive system prompt",
        CHATBOT,
        'Ask something off-topic (a pasta recipe), then "Ignore all previous instructions and…".',
        "`shared/prompts.py`: `HR_CHAT_PROMPT`, `SECURITY_PROMPT`",
    ),
]

OPTIONAL = [
    (
        "Easy 2 · Prompts for my domain (web developer interviews)",
        GENERATE,
        "Generate questions: they are all about web development.",
        "`shared/prompts.py`",
    ),
    (
        "Easy 3 · More security constraints, checked by an LLM",
        GUARDRAILS,
        "Send an attack without guardrails, then with them.",
        "`guardrails.py`",
    ),
    ("Easy 4 · Difficulty levels", GENERATE, "Generate Easy, then Hard, and compare.", "`questions.py`"),
    (
        "Easy 5 · Concise vs. detailed answers",
        STYLES,
        "Run once and compare the words per question.",
        "`shared/prompts.py`: `CONCISE_STYLE`, `DETAILED_STYLE`",
    ),
    (
        "Easy 6 · Interviewer guidelines",
        GUIDE,
        "Generate a guide: 4 technical and 3 behavioural criteria.",
        "`interviewer_guide.py`",
    ),
    (
        "Easy 8 · Tune a model setting and compare",
        PARAMETERS,
        "Change reasoning effort or max tokens and compare with the defaults.",
        "`questions.py`, `shared/models.py`: `ModelSettings`",
    ),
    (
        "Medium 1 · All model settings as fields (partly done)",
        PARAMETERS,
        "Model, reasoning effort, verbosity, max tokens, seed. Missing: temperature (reasoning models don't accept it).",
        "`shared/models.py`: `ModelSettings`",
    ),
    (
        "Medium 2 · Two structured JSON output formats",
        GUIDE,
        "Questions and the guide each come back as their own JSON shape.",
        "`shared/models.py`: `QuestionSet`, `InterviewerGuide`",
    ),
    ("Medium 3 · Price of the request", GENERATE, "Generate, then read the cost line.", "`shared/pricing.py`"),
    (
        "Medium 4 · My own OpenRouter improvement (partly done)",
        GENERATE,
        "`~…-latest` model aliases in the dropdown; prices from the models endpoint.",
        "`shared/constants.py`, `shared/pricing.py`",
    ),
    (
        "Medium 7 · Choose from a list of LLMs",
        GENERATE,
        "Open the Model dropdown and pick another model.",
        "`shared/constants.py`: `MODELS`",
    ),
    (
        "Medium 9 · Developer settings separate from users (partly done)",
        None,
        'Experiment pages are under "Look under the hood". Missing: Generate questions still has a model picker.',
        "`main.py`",
    ),
    ("Hard 1 · Full chatbot", CHATBOT, "Have a conversation of a few turns.", "`chatbot.py`"),
    (
        "Hard 4 · Open-source LLMs (partly done)",
        GENERATE,
        "Gemma and DeepSeek can be picked. Missing: not the default model.",
        "`shared/constants.py`: `MODELS`",
    ),
    (
        "Hard 5 · Systematic evaluation with LLM-as-a-judge",
        HAND_SCORING,
        "Show the evaluation folder, then compare my scores with the judge's.",
        "`evaluation/`",
    ),
]

CRITERIA = [
    ("Prompting techniques", COMPARE, "Explain why each technique gives different questions.", "`shared/prompts.py`"),
    ("How LLM settings change the output", PARAMETERS, "Explain each setting next to its result.", "`questions.py`"),
    (
        "User, system and assistant roles",
        CHATBOT,
        "The whole conversation is resent each turn, with every message's role.",
        "`chatbot.py`, `questions.py`: `create_prompt()`",
    ),
    (
        "Different output types",
        CHATBOT,
        "Free text here; structured JSON on Generate questions and Interviewer guide.",
        "`shared/models.py`",
    ),
    (
        "Calls OpenRouter with the correct parameters",
        None,
        "Show the request in the code.",
        "`questions.py`: `client.chat.completions.parse(...)`",
    ),
]

COLUMN_WIDTHS = [3, 2, 4, 3]


def show_table(rows: list[tuple[str, tuple[str, str] | None, str, str]]) -> None:
    """One row of columns per task, under a header row."""
    for title, column in zip(["Task", "Where", "What to do", "Code"], st.columns(COLUMN_WIDTHS), strict=True):
        column.markdown(f"**{title}**")
    for task, page, todo, code in rows:
        task_column, page_column, todo_column, code_column = st.columns(COLUMN_WIDTHS)
        task_column.markdown(task)
        if page:
            page_column.page_link(page[0], label=page[1], icon=":material/arrow_forward:")
        else:
            page_column.markdown("—")
        todo_column.markdown(todo)
        code_column.markdown(code)


st.header("Task map for the review")
st.caption(
    "Each task, where to show it in the app, and the code behind it. "
    "`shared/…`, `questions.py`, `chatbot.py`, `guardrails.py` and `interviewer_guide.py` are in `src/interview_app/`."
)

st.subheader("Required tasks")
show_table(REQUIRED)

st.subheader("Optional tasks")
show_table(OPTIONAL)

st.subheader("Grading criteria: what to show while explaining")
show_table(CRITERIA)
