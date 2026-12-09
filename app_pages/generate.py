"""Page: the user picks languages and a difficulty, and gets 5 interview questions."""

import streamlit as st
from openai import OpenAIError

# Import the button options from the options module, the prompt from the prompts module,
# and the function from the question_generator module
from interview_app.options import DIFFICULTIES, LANGUAGES
from interview_app.prompts import ROLE_PROMPT
from interview_app.question_generator import generate_questions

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
                answer = generate_questions(languages, difficulty, ROLE_PROMPT)
        except RuntimeError as error:
            # Our own readable errors: missing settings or an empty answer
            st.error(str(error), icon=":material/error:")
        except OpenAIError as error:
            # Problems talking to OpenRouter: wrong key, unknown model, no internet, ...
            st.error(f"Could not reach OpenRouter: {error}", icon=":material/error:")
        else:
            # Display the questions in a subheader and a numbered markdown list
            st.subheader(f"{difficulty} questions: {', '.join(languages)}")
            st.markdown("\n".join(f"{i}. {q}" for i, q in enumerate(answer.questions, start=1)))
