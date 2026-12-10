"""Page: for interviewers. The AI writes criteria for judging a candidate's answers."""

import streamlit as st
from openai import OpenAIError

from interview_app.constants import DIFFICULTIES, LANGUAGES
from interview_app.interviewer_guide_generator import send_guide_request
from interview_app.models import Criterion


# Shows one criterion in a bordered card
def show_criterion(criterion: Criterion) -> None:
    with st.container(border=True):
        st.subheader(criterion.name)
        st.caption(criterion.checks)
        st.markdown(
            f"**Strong (5):** {criterion.strong}\n\n"
            f"**Average (3):** {criterion.average}\n\n"
            f"**Weak (1):** {criterion.weak}"
        )
        red_flags = "\n".join(f"- {flag}" for flag in criterion.red_flags)
        st.markdown(f"**Red flags:**\n{red_flags}")


st.title(":material/assignment: Interviewer guide")
st.caption("For interviewers: criteria for judging a candidate in the technical and behavioural interview.")

with st.container(border=True):
    languages = st.pills("Languages", LANGUAGES, selection_mode="multi", default=["PHP"])
    difficulty = st.segmented_control(
        "Difficulty", DIFFICULTIES, default="Medium", required=True
    )
    generate = st.button(
        "Generate guide", type="primary", icon=":material/auto_awesome:", key="generate_guide"
    )

if generate and not languages:
    st.warning("Please choose at least one language.", icon=":material/warning:")
elif generate:
    try:
        with st.spinner("Writing the guide..."):
            guide = send_guide_request(languages, difficulty)
        # Saved in session state, so the guide stays on the page after other clicks
        st.session_state["guide"] = {"languages": languages, "difficulty": difficulty, "guide": guide}
    except RuntimeError as error:
        st.error(str(error), icon=":material/error:")
    except OpenAIError:
        st.error("Could not reach OpenRouter.", icon=":material/error:")

saved = st.session_state.get("guide")
if saved:
    st.caption(f"Showing: {saved['difficulty']} · {', '.join(saved['languages'])}")

    st.header("Technical criteria")
    for criterion in saved["guide"].technical:
        show_criterion(criterion)

    st.header("Behavioural criteria")
    for criterion in saved["guide"].behavioural:
        show_criterion(criterion)
