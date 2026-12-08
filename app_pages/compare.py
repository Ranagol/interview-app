"""Page: send the same request with different system prompts and compare the answers."""

import streamlit as st
from openai import OpenAIError

from interview_app.questions import (
    DIFFICULTIES,
    FEW_SHOT_PROMPT,
    LANGUAGES,
    ROLE_PROMPT,
    ZERO_SHOT_PROMPT,
    generate_questions,
)

# The prompts to compare: column title -> system prompt
PROMPTS = {
    "Zero-shot": ZERO_SHOT_PROMPT,
    "Role": ROLE_PROMPT,
    "Few-shot": FEW_SHOT_PROMPT,
}


# Cache answers in memory: the same languages + difficulty + prompt text
# returns the saved answer instantly, without a new (paid) API call.
# Errors are not cached, so a failed call is retried on the next click.
@st.cache_data(show_spinner=False, max_entries=100)
def cached_questions(languages: list[str], difficulty: str, system_prompt: str) -> str:
    return generate_questions(languages, difficulty, system_prompt)


# Wide layout gives the side-by-side columns more room
st.set_page_config(layout="wide")

st.title(":material/compare: Compare prompts")
st.caption("Send the same request with different prompting techniques and compare the questions.")

with st.container(border=True):
    languages = st.pills("Languages", LANGUAGES, selection_mode="multi")
    difficulty = st.segmented_control(
        "Difficulty", DIFFICULTIES, default="Medium", required=True
    )
    compare = st.button("Compare", type="primary", icon=":material/compare:")

if compare and not languages:
    st.warning("Please choose at least one language.", icon=":material/warning:")

# One column per prompt. The prompt is always shown; the questions appear
# below it after clicking Compare, each column as soon as its answer arrives.
columns = st.columns(len(PROMPTS))
for column, (name, system_prompt) in zip(columns, PROMPTS.items()):
    with column, st.container(border=True):
        st.subheader(name)
        st.caption("System prompt")
        st.code(system_prompt, language=None, wrap_lines=True)

        if compare and languages:
            st.caption("Questions")
            try:
                with st.spinner("Writing questions..."):
                    # Sorted, so "PHP + Python" and "Python + PHP" share one cache entry
                    questions = cached_questions(sorted(languages), difficulty, system_prompt)
            except RuntimeError as error:
                st.error(str(error), icon=":material/error:")
            except OpenAIError as error:
                st.error(f"Could not reach OpenRouter: {error}", icon=":material/error:")
            else:
                st.markdown(questions)
