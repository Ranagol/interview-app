"""Component: a foldable note, pinned to the bottom of the screen, that says what a page demonstrates."""

import streamlit as st

from app_pages.components.task_map_fe import OPTIONAL, REQUIRED


def show_review_note(page: tuple[str, str]) -> None:
    """Show the page's tasks, folded: the required ones first. The page is one from task_map.py."""
    tasks = [f"**Required:** {task}" for task, task_page in REQUIRED if task_page == page]
    tasks += [task for task, task_page in OPTIONAL if task_page == page]
    with st.bottom, st.expander("What this page demonstrates", icon=":material/info:"):
        st.markdown("\n".join(f"- {task}" for task in tasks))
