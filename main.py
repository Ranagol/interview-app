"""Entry point: loads settings and shows the navigation bar with all pages.

Run with:  uv run streamlit run main.py
"""

import streamlit as st
from dotenv import load_dotenv

# Read OPENROUTER_API_KEY, OPENROUTER_MODEL and OPENROUTER_BASE_URL from .env into os.environ
load_dotenv()

# Each st.Page is one file in app_pages/
home_page = st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True)
generate_page = st.Page("app_pages/questions_one_prompt.py", title="Generate questions", icon=":material/quiz:")
compare_page = st.Page("app_pages/questions_compare_prompts.py", title="Compare prompts", icon=":material/compare:")
parameters_page = st.Page(
    "app_pages/questions_parameters.py", title="Tune parameters", icon=":material/tune:"
)
styles_page = st.Page(
    "app_pages/questions_styles.py", title="Concise vs. detailed", icon=":material/short_text:"
)
guide_page = st.Page(
    "app_pages/interviewer_guide.py", title="Interviewer guide", icon=":material/assignment:"
)
chatbot_page = st.Page("app_pages/chatbot.py", title="HR chatbot", icon=":material/chat:")
guardrails_page = st.Page("app_pages/guardrails.py", title="Guardrails", icon=":material/shield:")
hand_scoring_page = st.Page(
    "app_pages/hand_scoring.py",
    title="Hand scoring",
    icon=":material/rate_review:",
    visibility="hidden",  # not in the menu for now; still opens at /hand_scoring
)

# position="top" shows the pages as a navigation bar; returns the page the user is on.
# Pages under "" are plain links; each other key becomes one dropdown menu in the bar.
page = st.navigation(
    {
        "": [home_page, generate_page, chatbot_page],
        "Look under the hood": [
            compare_page, parameters_page, styles_page, guide_page, guardrails_page, hand_scoring_page,
        ],
    },
    position="top",
)

# The layout is set exactly once per run, here, for the page that is about to run.
# (Setting "centered" here and "wide" again inside a page sends two conflicting layouts
# on every rerun, which makes the page width jump back and forth.)
# side-by-side columns need the room (the home page has the 4-column task map)
WIDE_PAGES = [home_page, compare_page, parameters_page, styles_page, guardrails_page]
st.set_page_config(
    page_title="Interview question generator",
    page_icon=":material/quiz:",
    layout="wide" if page in WIDE_PAGES else "centered",
)
# The app's logo in the top-left corner (a Material icon, so no image file is needed).
# Clicking it goes back to the home page.
st.logo(":material/work:")
page.run()


