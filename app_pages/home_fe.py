"""Page: the home page, with a map of the course tasks for the review demo.

Each table row is one task and the page where it is shown. The tasks are in app_pages/components/task_map_fe.py.
"""

import streamlit as st

from app_pages.components.task_map_fe import OPTIONAL, REQUIRED

PAGE_WIDTH = 860  # pixels: wider than the "centered" layout, narrower than "wide"
COLUMN_WIDTHS = [13, 4]  # the original task texts are long, so they get the most room


def show_table(rows: list[tuple[str, tuple[str, str] | None]]) -> None:
    """One row of columns per task, under a header row."""
    for title, column in zip(["Task", "Where"], st.columns(COLUMN_WIDTHS), strict=True):
        column.markdown(f"**{title}**")
    for task, page in rows:
        task_column, page_column = st.columns(COLUMN_WIDTHS)
        task_column.markdown(task)
        if page:
            page_column.page_link(page[0], label=page[1], icon=":material/arrow_forward:")
        else:
            page_column.markdown("—")


# The outer container centers the inner one, which has the fixed width
with st.container(horizontal_alignment="center"), st.container(width=PAGE_WIDTH):
    st.header("Task map for the review")

    st.subheader("Required tasks")
    show_table(REQUIRED)

    st.subheader("Optional tasks")
    show_table(OPTIONAL)
