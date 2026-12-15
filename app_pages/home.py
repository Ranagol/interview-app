"""Page: a welcome page with one main button, and cards linking to the other pages."""

import streamlit as st

st.title(":material/work: Interview prep for web developers")
st.markdown(
    "Get ready for your next web developer interview with questions written by AI. "
    "Pick a language and a difficulty, and start practicing."
)

# The one main action of the app. st.switch_page jumps to another page, like clicking it in the
# navigation bar. (st.page_link can't be styled as a primary button, so a button is used here.)
if st.button(
    "Start practicing", type="primary", icon=":material/arrow_forward:", key="start_practicing"
):
    st.switch_page("app_pages/questions_one_prompt.py")

# The cards are split into two groups, by who they are for. Card titles are bold text,
# not headings, so they sit one level below the group headings.
st.subheader("Practice")
st.caption("For candidates getting ready for an interview.")
with st.container(horizontal=True):
    with st.container(border=True):
        st.markdown("**:material/quiz: Generate questions**")
        st.write("Get 5 interview questions for your language and difficulty.")
        st.page_link("app_pages/questions_one_prompt.py", label="Generate questions", icon=":material/arrow_forward:")

    with st.container(border=True):
        st.markdown("**:material/chat: HR chatbot**")
        st.write("Chat with an experienced recruiter about interviews, preparation and careers.")
        st.page_link("app_pages/chatbot.py", label="Start chatting", icon=":material/arrow_forward:")

st.subheader("Look under the hood")
st.caption("For the curious: see how prompts and model settings change the AI's answers.")
with st.container(horizontal=True):
    with st.container(border=True):
        st.markdown("**:material/compare: Compare prompts**")
        st.write("See how different prompting techniques change the questions.")
        st.page_link("app_pages/questions_compare_prompts.py", label="Compare prompts", icon=":material/arrow_forward:")

    with st.container(border=True):
        st.markdown("**:material/tune: Tune parameters**")
        st.write("See how LLM settings like reasoning effort change the questions.")
        st.page_link("app_pages/questions_parameters.py", label="Tune parameters", icon=":material/arrow_forward:")

with st.container(horizontal=True):
    with st.container(border=True):
        st.markdown("**:material/short_text: Concise vs. detailed**")
        st.write("See how asking for short or detailed questions changes the answers.")
        st.page_link("app_pages/questions_styles.py", label="Compare styles", icon=":material/arrow_forward:")

    with st.container(border=True):
        st.markdown("**:material/assignment: Interviewer guide**")
        st.write("For interviewers: criteria for judging a candidate's answers.")
        st.page_link("app_pages/interviewer_guide.py", label="Generate a guide", icon=":material/arrow_forward:")

# "noqa: SIM117" stops ruff from merging these two "with" lines while the hand scoring card is commented out
with st.container(horizontal=True):  # noqa: SIM117
    with st.container(border=True):
        st.markdown("**:material/shield: Guardrails**")
        st.write("Try prompt injection attacks and see how the guardrails stop them.")
        st.page_link("app_pages/guardrails.py", label="Try an attack", icon=":material/arrow_forward:")

    # Hidden for now: the hand scoring card is not shown on the Home page.
    # with st.container(border=True):
    #     st.markdown("**:material/rate_review: Hand scoring**")
    #     st.write("Score question sets yourself and compare with the LLM judge.")
    #     st.page_link("app_pages/hand_scoring.py", label="Score questions", icon=":material/arrow_forward:")
