"""Streamlit page: the user picks languages and a difficulty, and gets 5 interview questions.

Run with:  uv run streamlit run main.py
"""

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAIError

# Import the functions and constants from the questions module
from interview_app.questions import DIFFICULTIES, LANGUAGES, generate_questions

# Read OPENROUTER_API_KEY, OPENROUTER_MODEL and OPENROUTER_BASE_URL from .env into os.environ
load_dotenv()

st.set_page_config(page_title="Interview question generator", page_icon=":material/quiz:")

st.title(":material/quiz: Interview question generator")
st.caption("Practice for your next web developer interview with 5 fresh questions.")

with st.container(border=True):
    languages = st.pills("Languages", LANGUAGES, selection_mode="multi")
    difficulty = st.segmented_control(
        "Difficulty", DIFFICULTIES, default="Medium", required=True
    )
    generate = st.button("Generate questions", type="primary", icon=":material/auto_awesome:")

if generate:
    if not languages:
        st.warning("Please choose at least one language.", icon=":material/warning:")
    else:
        try:
            with st.spinner("Writing your questions..."):
                questions = generate_questions(languages, difficulty)
        except RuntimeError as error:
            # Our own readable errors: missing settings or an empty answer
            st.error(str(error), icon=":material/error:")
        except OpenAIError as error:
            # Problems talking to OpenRouter: wrong key, unknown model, no internet, ...
            st.error(f"Could not reach OpenRouter: {error}", icon=":material/error:")
        else:
            # Display the questions in a subheader and markdown block
            st.subheader(f"{difficulty} questions: {', '.join(languages)}")
            st.markdown(questions)
