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

# Streamlit reruns this whole script on every click, and the button is only True in the
# one rerun caused by clicking it. So the result is saved in st.session_state (which survives
# reruns, one per browser tab) and drawn from there on every run, not only after the click.
if generate:
    # A new attempt replaces the previous questions
    st.session_state.pop("generated", None)
    if not languages:
        st.warning("Please choose at least one language.", icon=":material/warning:")
    else:
        try:
            with st.spinner("Writing your questions..."):
                answer = generate_questions(languages, difficulty, ROLE_PROMPT)
        except RuntimeError as error:
            # Our own readable errors: missing settings or an empty answer
            st.error(str(error), icon=":material/error:")
        except OpenAIError:
            # Problems talking to OpenRouter: wrong key, unknown model, no internet, ...
            st.error("Could not reach OpenRouter.", icon=":material/error:")
        else:
            # Save the questions together with the settings that produced them
            st.session_state["generated"] = {
                "answer": answer,
                "languages": languages,
                "difficulty": difficulty,
            }

# Draw the saved questions on every run, so they stay until the next "Generate"
if "generated" in st.session_state:
    generated = st.session_state["generated"]
    # Display the questions in a subheader and a numbered markdown list
    st.subheader(f"{generated['difficulty']} questions: {', '.join(generated['languages'])}")
    st.markdown(
        "\n".join(f"{i}. {q}" for i, q in enumerate(generated["answer"].questions, start=1))
    )
