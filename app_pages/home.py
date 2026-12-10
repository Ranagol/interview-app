"""Page: a welcome page with one main button, and cards linking to the other pages."""

import streamlit as st

st.title(":material/work: Interview prep for web developers")
st.markdown(
    "Get ready for your next web developer interview with questions written by AI. "
    "Pick your languages and a difficulty, and start practicing."
)

# The one main action of the app. st.switch_page jumps to another page, like clicking it in the
# navigation bar. (st.page_link can't be styled as a primary button, so a button is used here.)
if st.button(
    "Start practicing", type="primary", icon=":material/arrow_forward:", key="start_practicing"
):
    st.switch_page("app_pages/one-prompt.py")

# The cards are split into two groups, by who they are for. Card titles are bold text,
# not headings, so they sit one level below the group headings.
st.subheader("Practice")
st.caption("For candidates getting ready for an interview.")
with st.container(horizontal=True):
    with st.container(border=True):
        st.markdown("**:material/quiz: Generate questions**")
        st.write("Get 5 interview questions for your languages and difficulty.")
        st.page_link("app_pages/one-prompt.py", label="Generate questions", icon=":material/arrow_forward:")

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
        st.page_link("app_pages/compare-prompts.py", label="Compare prompts", icon=":material/arrow_forward:")

    with st.container(border=True):
        st.markdown("**:material/tune: Tune parameters**")
        st.write("See how LLM settings like reasoning effort change the questions.")
        st.page_link("app_pages/change-parameters.py", label="Tune parameters", icon=":material/arrow_forward:")
