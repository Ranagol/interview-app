"""Entry point: loads settings and shows the navigation bar with all pages.

Run with:  uv run streamlit run main.py
"""

import streamlit as st
from dotenv import load_dotenv

# Read OPENROUTER_API_KEY, OPENROUTER_MODEL and OPENROUTER_BASE_URL from .env into os.environ
load_dotenv()

# layout="centered" is set on every run, so the Compare page's wide layout
# doesn't stay switched on after navigating to another page
st.set_page_config(
    page_title="Interview question generator", page_icon=":material/quiz:", layout="centered"
)

# Each st.Page is one file in app_pages/; position="top" shows them as a navigation bar
page = st.navigation(
    [
        st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
        st.Page("app_pages/generate.py", title="Generate questions", icon=":material/quiz:"),
        st.Page("app_pages/compare.py", title="Compare prompts", icon=":material/compare:"),
        st.Page("app_pages/parameters.py", title="Tune parameters", icon=":material/tune:"),
    ],
    position="top",
)
page.run()
