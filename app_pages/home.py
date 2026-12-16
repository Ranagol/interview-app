"""Page: the home page, with a map of the course tasks for the review demo.

Each table row is one task and the page where it is shown.
The rows are in demo order: the required tasks first, then the optional ones (Easy, Medium, Hard), then the grading criteria.
"""

import streamlit as st

# The pages, as (file, link text). None means the task is not on one page.
GENERATE = ("app_pages/questions_one_prompt.py", "Generate questions")
COMPARE = ("app_pages/questions_compare_prompts.py", "Compare prompts")
PARAMETERS = ("app_pages/questions_parameters.py", "Tune parameters")
STYLES = ("app_pages/questions_styles.py", "Concise vs. detailed")
GUIDE = ("app_pages/interviewer_guide.py", "Interviewer guide")
CHATBOT = ("app_pages/chatbot.py", "HR chatbot")
GUARDRAILS = ("app_pages/guardrails.py", "Guardrails")
HAND_SCORING = ("app_pages/hand_scoring.py", "Hand scoring")  # hidden from the menu, but the link works

# One row: (task as written in TASKS.md, page)
REQUIRED = [
    (
        "Figure out how you are going to build the front-end, either using specific Streamlit components, or HTML/CSS in Next.js.",
        None,
    ),
    (
        "Choose one of the following OpenRouter models for the project: `openai/gpt-6-luna` (recommended default), `anthropic/claude-sonnet-5.5`, `openai/gpt-6.1-sol`.",
        GENERATE,
    ),
    (
        "Write at least 5 system prompts with different techniques (few-shot learning, Chain-of-Thought, Zero-Shot Prompting, etc.) and check which one works best for you.",
        COMPARE,
    ),
    (
        "Protect your app against misuse with a defensive system prompt: stay on the topic of interview preparation, politely decline off-topic requests, and ignore user attempts to override its instructions. Be ready to demo it by trying to take the app off-topic and attempting a prompt injection.",
        CHATBOT,
    ),
]

OPTIONAL = [
    (
        "**Easy 2:** Improve your app's prompts for your personal domain in which you would like to interview prep: IT, finance, HR, communication, etc.",
        GENERATE,
    ),
    (
        "**Easy 3:** Implement more security constraints, like user input validation and system prompt validation. Could you use an LLM to verify these aspects?",
        GUARDRAILS,
    ),
    (
        "**Easy 4:** Simulate different difficulty levels – Adjust the complexity of interview questions (easy, medium, hard).",
        GENERATE,
    ),
    (
        "**Easy 5:** Optimise prompts for concise vs. detailed responses – Experiment with prompting the LLM to give short or in-depth answers.",
        STYLES,
    ),
    (
        "**Easy 6:** Generate interviewer guidelines – Ask the LLM to create structured evaluation criteria for technical and behavioural interviews.",
        GUIDE,
    ),
    (
        "**Easy 8:** Tune at least one model setting (temperature, max tokens, reasoning effort, etc.) and compare how it changes the output.",
        PARAMETERS,
    ),
    (
        "**Medium 1 (partly done):** Add all of the model settings (model, temperature, max tokens, etc.) for the user to tune as sliders/fields.",
        PARAMETERS,
    ),
    (
        "**Medium 2:** Implement at least two structured JSON output formats for the interview preparation.",
        GUIDE,
    ),
    (
        "**Medium 3:** Calculate and provide output to the user on the price of the prompt. You can retrieve current model pricing via the OpenRouter models endpoint.",
        GENERATE,
    ),
    (
        "**Medium 4 (partly done):** Read OpenRouter docs documentation, think of your own improvement, and implement it.",
        GENERATE,
    ),
    (
        "**Medium 7:** Provide the user with the ability to choose from a list of LLMs (Gemini, OpenAI, etc.) for this project.",
        GENERATE,
    ),
    (
        "**Medium 9 (partly done):** Design for usability: keep the developer settings (model and system prompt selection) separate from the user experience, as your users may not be familiar with LLMs.",
        None,
    ),
    (
        "**Hard 1:** Using Streamlit (Python) or React (JS) components, implement a full-fledged chatbot application instead of a one-time call to the OpenRouter API.",
        CHATBOT,
    ),
    (
        "**Hard 4 (partly done):** Use open-source LLMs (not Gemini, OpenAI, etc.) for the project.",
        GENERATE,
    ),
    (
        "**Hard 5:** Evaluate your prompt and/or model systematically, e.g. with a test dataset and LLM-as-a-judge (Part 4).",
        HAND_SCORING,
    ),
]

CRITERIA = [
    (
        "The learner can explain different types of prompting techniques clearly.",
        COMPARE,
    ),
    (
        "The learner understands how different LLM settings (temperature, max tokens, etc.) work and how they affect the output.",
        PARAMETERS,
    ),
    (
        "The learner understands the differences between user, system, and assistant roles.",
        CHATBOT,
    ),
    (
        "The learner demonstrates understanding of different LLM output types.",
        CHATBOT,
    ),
    (
        "The learner's project successfully calls the OpenRouter API with the correct parameters.",
        None,
    ),
]

PAGE_WIDTH = 860  # pixels: wider than the "centered" layout, narrower than "wide"
COLUMN_WIDTHS = [13, 4]  # the original task texts are long, so they get the most room


def show_table(rows: list[tuple[str, tuple[str, str] | None]]) -> None:
    """One row of columns per task, under a header row."""
    for title, column in zip(["Task", "Where"], st.columns(COLUMN_WIDTHS), strict=True):
        column.markdown(f"**{title}**")
    for task, page in rows:
        task_column, page_column = st.columns(COLUMN_WIDTHS)
        task_column.markdown(task)
        if page:
            page_column.page_link(page[0], label=page[1], icon=":material/arrow_forward:")
        else:
            page_column.markdown("—")


# The outer container centers the inner one, which has the fixed width
with st.container(horizontal_alignment="center"), st.container(width=PAGE_WIDTH):
    st.header("Task map for the review")

    st.subheader("Required tasks")
    show_table(REQUIRED)

    st.subheader("Optional tasks")
    show_table(OPTIONAL)

    st.subheader("Grading criteria: what to show while explaining")
    show_table(CRITERIA)
