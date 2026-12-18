"""Page: for interviewers. The AI writes criteria for judging a candidate's answers."""

import streamlit as st
from openai import OpenAIError

from app_pages.components.review_note_fe import show_review_note
from app_pages.components.task_map_fe import GUIDE
from interview_app.interviewer_guide_be import send_guide_request
from interview_app.shared.constants_be import DIFFICULTIES, LANGUAGES
from interview_app.shared.models_be import Criterion


# Shows one criterion in a bordered card
def show_criterion(criterion: Criterion, key: str) -> None:
    with st.container(border=True, key=key):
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

# Called here, not at the end of the file, so the note stays visible while the AI is writing
show_review_note(GUIDE)

with st.container(border=True, key="card_inputs"):
    language = st.pills("Language", LANGUAGES, selection_mode="single", default="PHP")
    difficulty = st.segmented_control(
        "Difficulty", DIFFICULTIES, default="Medium", required=True
    )
    generate = st.button(
        "Generate guide", type="primary", icon=":material/auto_awesome:", key="generate_guide"
    )

if generate and not language:
    st.warning("Please choose a language.", icon=":material/warning:")
elif generate and language:
    try:
        with st.spinner("Writing the guide..."):
            guide = send_guide_request(language, difficulty)
        # Saved in session state, so the guide stays on the page after other clicks
        st.session_state["guide"] = {"language": language, "difficulty": difficulty, "guide": guide}
    except RuntimeError as error:
        st.error(str(error), icon=":material/error:")
    except OpenAIError as error:
        st.error(f"OpenRouter error: {error}", icon=":material/error:")

saved = st.session_state.get("guide")
if saved:
    st.caption(f"Showing: {saved['difficulty']} · {saved['language']}")

    st.header("Technical criteria")
    for i, criterion in enumerate(saved["guide"].technical, start=1):
        show_criterion(criterion, key=f"card_technical_{i}")

    st.header("Behavioural criteria")
    for i, criterion in enumerate(saved["guide"].behavioural, start=1):
        show_criterion(criterion, key=f"card_behavioural_{i}")
