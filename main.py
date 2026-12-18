"""Entry point: loads settings and shows the navigation bar with all pages.

Run with:  uv run streamlit run main.py
"""

import tomllib
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Read OPENROUTER_API_KEY, OPENROUTER_MODEL and OPENROUTER_BASE_URL from .env into os.environ
load_dotenv()

# Each st.Page is one file in app_pages/. The files end in "_fe" (frontend), but the URLs
# should not, so url_path sets each page's URL by hand (otherwise it comes from the file name).
# The home page needs none: as the default page, it opens at the bare address.
home_page = st.Page("app_pages/home_fe.py", title="Home", icon=":material/home:", default=True)
generate_page = st.Page(
    "app_pages/generate_questions_fe.py",
    title="Generate questions",
    icon=":material/quiz:",
    url_path="generate_questions",
)
compare_page = st.Page(
    "app_pages/compare_prompts_fe.py",
    title="Compare prompts",
    icon=":material/compare:",
    url_path="compare_prompts",
)
parameters_page = st.Page(
    "app_pages/tune_parameters_fe.py",
    title="Tune parameters",
    icon=":material/tune:",
    url_path="tune_parameters",
)
styles_page = st.Page(
    "app_pages/concise_vs_detailed_fe.py",
    title="Concise vs. detailed",
    icon=":material/short_text:",
    url_path="concise_vs_detailed",
)
guide_page = st.Page(
    "app_pages/interviewer_guide_fe.py",
    title="Interviewer guide",
    icon=":material/assignment:",
    url_path="interviewer_guide",
)
chatbot_page = st.Page(
    "app_pages/chatbot_fe.py",
    title="HR chatbot",
    icon=":material/chat:",
    url_path="chatbot",
)
guardrails_page = st.Page(
    "app_pages/guardrails_fe.py",
    title="Guardrails",
    icon=":material/shield:",
    url_path="guardrails",
)
hand_scoring_page = st.Page(
    "app_pages/hand_scoring_fe.py",
    title="Hand scoring",
    icon=":material/rate_review:",
    url_path="hand_scoring",
    visibility="hidden",  # not in the menu for now; still opens at /hand_scoring
)

# position="top" shows the pages as a navigation bar; returns the page the user is on.
page = st.navigation(
    [
        home_page, generate_page, compare_page, parameters_page, styles_page, guide_page, chatbot_page,
        guardrails_page, hand_scoring_page,
    ],
    position="top",
)

# The layout is set exactly once per run, here, for the page that is about to run.
# (Setting "centered" here and "wide" again inside a page sends two conflicting layouts
# on every rerun, which makes the page width jump back and forth.)
# Side-by-side columns need the room. (The home page sets its own, smaller width inside the wide layout.)
WIDE_PAGES = [home_page, compare_page, parameters_page, styles_page, guardrails_page]
st.set_page_config(
    page_title="Interview question generator",
    page_icon=":material/quiz:",
    layout="wide" if page in WIDE_PAGES else "centered",
)
# The app's logo in the top-left corner (a Material icon, so no image file is needed).
# Clicking it goes back to the home page.
st.logo(":material/work:")

# The theme is chosen in .streamlit/config.toml. Streamlit loads its colors and fonts by itself;
# a theme can also have a CSS file with the same name (dusk.toml -> dusk.css), loaded here.
config = tomllib.loads(Path(".streamlit/config.toml").read_text())
theme_css = Path(config["theme"]["base"]).with_suffix(".css")
if theme_css.exists():
    st.html(theme_css)

page.run()


