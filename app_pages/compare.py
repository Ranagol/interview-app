"""Page: send the same request with different system prompts and compare the answers."""

import streamlit as st
from openai import OpenAIError

from interview_app.models import QuestionSet
from interview_app.options import DIFFICULTIES, LANGUAGES
from interview_app.prompts import (
    COT_PROMPT,
    FEW_SHOT_PROMPT,
    ROLE_PROMPT,
    SELF_CRITIQUE_PROMPT,
    ZERO_SHOT_PROMPT,
)
from interview_app.question_generator import generate_questions

# The prompts to compare: column title -> system prompt
PROMPTS = {
    "Zero-shot": ZERO_SHOT_PROMPT,
    "Role": ROLE_PROMPT,
    "Few-shot": FEW_SHOT_PROMPT,
    "Chain-of-Thought": COT_PROMPT,
    "Self-critique": SELF_CRITIQUE_PROMPT,
}
COLUMN_WIDTH = 420  # pixels; about 3 columns fit on a laptop screen, scroll for the rest


# Cache answers in memory: the same languages + difficulty + prompt text
# returns the saved answer instantly, without a new (paid) API call.
# Errors are not cached, so a failed call is retried on the next click.
@st.cache_data(show_spinner=False, max_entries=100)
def cached_questions(languages: list[str], difficulty: str, system_prompt: str) -> QuestionSet:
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

# Every Streamlit container is at most as wide as the page, so the row of prompts below
# would get its own scrollbar at its bottom edge (moving as the row grows), and the input
# section above could never be wider than the page.
# This CSS lets the page's main content block grow to the width of its widest content
# (the prompt row). Everything inside then stretches to that width, so the input section
# is exactly as wide as the prompt row, and the page's own scrollbar (always at the bottom
# of the window) scrolls sideways.
# - max-content: as wide as the widest content; min-width keeps it at least page-wide
# - align-self: start at the left edge, so nothing is cut off when scrolling left
st.html(
    """<style>
    .stMainBlockContainer {
        width: max-content !important;
        min-width: 100% !important;
        align-self: flex-start !important;
    }
    </style>"""
)

# One column per prompt, all in a single row. wrap=False keeps them on one line.
# The prompt is always shown; the questions appear below it after clicking Compare,
# each column as soon as its answer arrives.
with st.container(horizontal=True, wrap=False):
    for name, system_prompt in PROMPTS.items():
        with st.container(border=True, width=COLUMN_WIDTH):
            st.subheader(name)
            st.caption("System prompt")
            st.code(system_prompt, language=None, wrap_lines=True)

            if compare and languages:
                st.caption("Questions")
                try:
                    with st.spinner("Writing questions..."):
                        # Sorted, so "PHP + Python" and "Python + PHP" share one cache entry
                        answer = cached_questions(sorted(languages), difficulty, system_prompt)
                except RuntimeError as error:
                    st.error(str(error), icon=":material/error:")
                except OpenAIError as error:
                    st.error(f"Could not reach OpenRouter: {error}", icon=":material/error:")
                else:
                    # Reasoning prompts fill the "reasoning" field; the others leave it empty
                    if answer.reasoning:
                        with st.expander("Show reasoning", icon=":material/psychology:"):
                            st.markdown(answer.reasoning)
                    st.markdown(
                        "\n".join(f"{i}. {q}" for i, q in enumerate(answer.questions, start=1))
                    )
