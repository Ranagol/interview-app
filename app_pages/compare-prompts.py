"""Page: send the same request with different system prompts and compare the answers."""

import streamlit as st
from openai import OpenAIError

from interview_app.constants import DIFFICULTIES, LANGUAGES
from interview_app.models import QuestionSet
from interview_app.prompts import (
    COT_PROMPT,
    FEW_SHOT_PROMPT,
    ROLE_PROMPT,
    SELF_CRITIQUE_PROMPT,
    ZERO_SHOT_PROMPT,
)
from interview_app.question_generator import send_request_to_llm

# The prompts to compare: column title -> system prompt
PROMPTS = {
    "Zero-shot": ZERO_SHOT_PROMPT,
    "Role": ROLE_PROMPT,
    "Few-shot": FEW_SHOT_PROMPT,
    "Chain-of-thought": COT_PROMPT,
    "Self-critique": SELF_CRITIQUE_PROMPT,
}
COLUMN_WIDTH = 420  # pixels; about 3 columns fit on a laptop screen, scroll for the rest


# Cache answers in memory: the same languages + difficulty + prompt text
# returns the saved answer instantly, without a new (paid) API call.
# Errors are not cached, so a failed call is retried on the next "Compare".
@st.cache_data(show_spinner=False, max_entries=100)
def cached_questions(languages: list[str], difficulty: str, system_prompt: str) -> QuestionSet:
    # .question_set: this page only needs the questions, not the tokens or the time
    return send_request_to_llm(languages, difficulty, system_prompt).question_set


st.title(":material/compare: Compare prompts")
st.caption("Send the same request with different prompting techniques and compare the questions.")

with st.container(border=True):
    # PHP starts selected, so one click on the button is enough; it can be unselected
    languages = st.pills("Languages", LANGUAGES, selection_mode="multi", default=["PHP"])
    difficulty = st.segmented_control(
        "Difficulty", DIFFICULTIES, default="Medium", required=True
    )
    compare = st.button("Compare", type="primary", icon=":material/compare:")

if compare and not languages:
    st.warning("Please choose at least one language.", icon=":material/warning:")

# Streamlit reruns this whole script on every click, and the button is only True in the
# one rerun caused by clicking it. So the comparison is saved in st.session_state (which
# survives reruns, one per browser tab): the settings that were compared, plus one result per
# prompt. Every rerun draws from there, so the results stay until the next "Compare".
if compare and languages:
    st.session_state["compared"] = {
        # Sorted, so "PHP + Python" and "Python + PHP" share one cache entry
        "languages": sorted(languages),
        "difficulty": difficulty,
        "results": {},  # prompt name -> QuestionSet, or an error message (str)
    }
compared = st.session_state.get("compared")
if compared:
    st.caption(f"Showing: {compared['difficulty']} · {', '.join(compared['languages'])}")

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

            if compared:
                st.caption("Questions")
                results = compared["results"]
                # Ask the AI only if this prompt has no saved result yet (normally only in the
                # run right after clicking Compare). Errors are saved too, so a failed call is
                # not repeated (and paid for again) on every click; the next Compare retries it.
                if name not in results:
                    try:
                        with st.spinner("Writing questions..."):
                            results[name] = cached_questions(
                                compared["languages"], compared["difficulty"], system_prompt
                            )
                    except RuntimeError as error:
                        results[name] = str(error)
                    except OpenAIError:
                        results[name] = "Could not reach OpenRouter."

                result = results[name]
                if isinstance(result, str):
                    st.error(result, icon=":material/error:")
                else:
                    # Reasoning prompts fill the "reasoning" field; the others leave it empty
                    if result.reasoning:
                        with st.expander("Show reasoning", icon=":material/psychology:"):
                            st.markdown(result.reasoning)
                    st.markdown(
                        "\n".join(f"{i}. {q}" for i, q in enumerate(result.questions, start=1))
                    )
